"""Time-series momentum rules and pre-registered trial family (#652).

Implements Moskowitz et al.'s (2012) 12-month trend rule with 60-day EWMA
volatility scaled to 40% a year. Also implements Hurst et al.'s (2017) 1/3/12
blend and Huang et al.'s (2020) expanding-mean TSH benchmark. Every target
reads strictly past bars with zero look-ahead.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Any

import numpy as np

from open_familyoffice.costs import cash
from open_familyoffice.data.markets.actions import CLOSE, DIVIDEND
from open_familyoffice.evaluation.stats import metrics
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies import Data, Targets

ANN_DAYS = 252.0  # trading days per year for annualised performance ratios

ALL_TICKERS: tuple[str, ...] = (
    "SPY",
    "QQQ",
    "IWM",
    "EEM",
    "TLT",
    "HYG",
    "EURUSD",
    "USDJPY",
    "CL",
    "GC",
    "HG",
    "SI",
)
NO_FUT_TICKERS: tuple[str, ...] = ("SPY", "QQQ", "IWM", "EEM", "TLT", "HYG", "EURUSD", "USDJPY")
ETF_TICKERS: tuple[str, ...] = ("SPY", "QQQ", "IWM", "EEM", "TLT", "HYG")
FUT_TICKERS: tuple[str, ...] = ("CL", "GC", "HG", "SI")
UNFUNDED: frozenset[str] = frozenset(("EURUSD", "USDJPY", "CL", "GC", "HG", "SI"))
ASSET_CLASSES: dict[str, tuple[str, ...]] = {
    "EQ": ("SPY", "QQQ", "IWM", "EEM"),
    "FI": ("TLT", "HYG"),
    "FX": ("EURUSD", "USDJPY"),
    "CM": ("CL", "GC", "HG", "SI"),
}

TARGET_VOL = 0.40  # Moskowitz, Ooi and Pedersen (2012) 40% annual volatility target
COM = 60.0  # 60-day centre of mass for exponentially weighted daily variance
DELTA = COM / (COM + 1.0)  # decay factor satisfying delta / (1 - delta) = 60
ANN_VOL_DAYS = 261.0  # MOP (2012) Eq. 1 annualisation factor
LOOKBACK_12M = 252  # trading days in a 12-month lookback
LOOKBACK_3M = 63  # trading days in a 3-month lookback
LOOKBACK_1M = 21  # trading days in a 1-month lookback
MIN_VOL_DAYS = 60  # minimum daily returns before estimating EWMA volatility
VOL_FLOOR = 0.01  # guard against degenerate near-zero volatility estimates
MAX_ASSET_WT = 10.0  # safety ceiling on a single asset's raw 0.40 / sigma weight
BALANCED_START = "2008-05-01"  # first month after all 12 instruments have 12m history


@dataclass(frozen=True)
class Variant:
    """One pre-registered trial in the #652 time-series momentum family.

    Attributes:
        name: Short slug for results tables and figures.
        tickers: Ordered instrument universe traded by the variant.
        kind: Signal and sizing rule identifier.
        cap: Declared maximum gross exposure cap (at least 1).
        start_date: Optional ISO date before which the variant holds cash.
        venue: Default cost model id (``ibkr-us-stocks`` or ``ibkr-us-futures``).
    """

    name: str
    tickers: tuple[str, ...]
    kind: str
    cap: float = 10.0
    start_date: str | None = None
    venue: str = "ibkr-us-stocks"


# All 12 pre-registered trials logged in one ledger family (#7, #652).
VARIANTS: tuple[Variant, ...] = (
    Variant("tsmom-12-full", ALL_TICKERS, "tsmom12", 10.0),
    Variant("tsmom-8-nofut", NO_FUT_TICKERS, "tsmom12", 10.0),
    Variant("tsmom-6-etfs", ETF_TICKERS, "tsmom12", 10.0),
    Variant("tsmom-4-futures", FUT_TICKERS, "tsmom12", 10.0, venue="ibkr-us-futures"),
    Variant("tsmom-12-balanced", ALL_TICKERS, "tsmom12", 10.0, start_date=BALANCED_START),
    Variant("tsmom-12-cap1", ALL_TICKERS, "tsmom12_cap", 1.0),
    Variant("tsmom-12-cap2", ALL_TICKERS, "tsmom12_cap", 2.0),
    Variant("tsmom-12-ew", ALL_TICKERS, "tsmom12_ew", 1.0),
    Variant("tsmom-12-blend1312", ALL_TICKERS, "blend1312", 10.0),
    Variant("tsmom-12-longonly", ALL_TICKERS, "longonly", 10.0),
    Variant("tsmom-12-shortonly", ALL_TICKERS, "shortonly", 10.0),
    Variant("tsh-12-full", ALL_TICKERS, "tsh", 10.0),
)


def daily_rf_map(records: Sequence[dict[str, Any]]) -> dict[str, float]:
    """Map ISO dates to daily decimal risk-free returns from FRED DTB3 records.

    Args:
        records: Stored DTB3 JSONL lines.

    Returns:
        Mapping of ``YYYY-MM-DD`` to daily decimal Treasury bill return.
    """
    out: dict[str, float] = {}
    for line in records:
        val = line["values"].get("value")
        if val is not None and math.isfinite(val):
            out[line["time"][:10]] = float(val) / 100.0 / 252.0
    return out


def ewma_vol(returns: np.ndarray, *, delta: float = DELTA) -> float:
    """MOP (2012) Eq. 1 annualised EWMA daily volatility with 60-day centre of mass.

    Args:
        returns: Chronological 1-D array of strictly past daily returns.
        delta: Decay factor (default ``60 / 61``).

    Returns:
        Annualised volatility estimate, floored at :data:`VOL_FLOOR`.
    """
    n = len(returns)
    if n < MIN_VOL_DAYS:
        return float("nan")
    # Truncate weights past 600 trading days where delta^k < 5e-5 for speed.
    tail = returns[-600:] if n > 600 else returns
    k = len(tail)
    exponents = np.arange(k - 1, -1, -1, dtype=float)
    weights = (1.0 - delta) * np.power(delta, exponents)
    weights /= weights.sum()
    mean = float(np.dot(weights, tail))
    var = float(np.dot(weights, (tail - mean) ** 2))
    return max(math.sqrt(ANN_VOL_DAYS * max(var, 0.0)), VOL_FLOOR)


def daily_total_returns(bars: Sequence[Bar]) -> tuple[list[str], np.ndarray]:
    """Compute daily total returns including dividends from point-in-time bars.

    Args:
        bars: Chronological price bars known at the rebalance timestamp.

    Returns:
        Tuple of ISO date strings and matching 1-D float array of daily returns.
    """
    dates: list[str] = []
    rets: list[float] = []
    prev: float | None = None
    for bar in bars:
        close = bar.values.get(CLOSE)
        if close is None or close <= 0:
            continue
        if prev is not None:
            div = bar.values.get(DIVIDEND, 0.0) or 0.0
            rets.append((close + div) / prev - 1.0)
            dates.append(bar.time[:10])
        prev = close
    return dates, np.asarray(rets, dtype=float)


def _excess_series(
    dates: Sequence[str], rets: np.ndarray, rf_by_day: Mapping[str, float], ticker: str
) -> np.ndarray:
    """Daily excess returns over DTB3 for funded ETFs, raw returns for FX and futures.

    Args:
        dates: ISO date string for each return observation.
        rets: Daily total return array.
        rf_by_day: Daily decimal risk-free rates by ISO date.
        ticker: Instrument identifier.

    Returns:
        Daily excess return array.
    """
    if ticker in UNFUNDED:
        return rets
    rf = np.fromiter((rf_by_day.get(d, 0.0) for d in dates), dtype=float, count=len(dates))
    return rets - rf


def _cum_return(series: np.ndarray, window: int) -> float:
    """Compounded return over the trailing ``window`` daily observations.

    Args:
        series: Daily return array.
        window: Trailing observation count.

    Returns:
        Compounded return over the window, or NaN if insufficient history.
    """
    if len(series) < window:
        return float("nan")
    return float(np.prod(1.0 + series[-window:]) - 1.0)


def _signal(kind: str, excess: np.ndarray) -> float:
    """Direction signal in ``[-1, 1]`` for one instrument from strictly past returns.

    Args:
        kind: Variant rule identifier.
        excess: Daily excess return array up to the rebalance date.

    Returns:
        Signed direction scalar, or NaN when history is shorter than 12 months.
    """
    if len(excess) < LOOKBACK_12M:
        return float("nan")
    if kind == "tsh":
        # Huang et al. (2020) Time-Series History: sign of expanding historical mean.
        mean_ret = float(excess.mean())
        return 1.0 if mean_ret >= 0.0 else -1.0
    if kind == "blend1312":
        # Hurst, Ooi and Pedersen (2017) equal blend of 1-, 3- and 12-month trend signs.
        r1 = _cum_return(excess, LOOKBACK_1M)
        r3 = _cum_return(excess, LOOKBACK_3M)
        r12 = _cum_return(excess, LOOKBACK_12M)
        signs = [1.0 if r >= 0.0 else -1.0 for r in (r1, r3, r12)]
        return sum(signs) / 3.0
    r12 = _cum_return(excess, LOOKBACK_12M)
    sign12 = 1.0 if r12 >= 0.0 else -1.0
    if kind == "longonly":
        return max(sign12, 0.0)
    if kind == "shortonly":
        return min(sign12, 0.0)
    return sign12


def _scale_weights(raw: dict[str, float], cap: float) -> dict[str, float]:
    """Scale raw weights proportionally only if gross exposure exceeds ``cap``.

    Args:
        raw: Uncapped instrument target weights.
        cap: Maximum permitted gross exposure.

    Returns:
        Target weights with summed absolute weight at most ``cap``.
    """
    gross = sum(abs(w) for w in raw.values())
    if gross <= cap or gross <= 0.0:
        return raw
    scale = (cap - 1e-9) / gross
    return {t: w * scale for t, w in raw.items()}


def _incremental_returns(
    cache: dict[str, tuple[int, str, float, float, list[str], list[float]]],
    ticker: str,
    bars: Sequence[Bar],
) -> tuple[list[str], np.ndarray]:
    """Incrementally extend cached daily total returns when basis is unchanged.

    Args:
        cache: Mutable per-ticker return cache across forward rebalances.
        ticker: Instrument identifier.
        bars: Chronological point-in-time bars known at the rebalance date.
    """
    if not bars:
        return [], np.empty(0, dtype=float)
    first_c = float(bars[0].values.get(CLOSE, 0.0) or 0.0)
    last_c = float(bars[-1].values.get(CLOSE, 0.0) or 0.0)
    hit = cache.get(ticker)
    # Reuse prefix when length grows monotonically on the same split-adjusted basis.
    if hit is not None and len(bars) >= hit[0] and hit[2] == first_c:
        prev_len, prev_t, _, prev_last, dates, rets_list = hit
        if len(bars) == prev_len and bars[-1].time == prev_t and last_c == prev_last:
            return dates, np.asarray(rets_list, dtype=float)
        if bars[prev_len - 1].time == prev_t:
            prev = prev_last
            for bar in bars[prev_len:]:
                close = bar.values.get(CLOSE)
                if close is None or close <= 0:
                    continue
                if prev > 0:
                    div = bar.values.get(DIVIDEND, 0.0) or 0.0
                    rets_list.append((close + div) / prev - 1.0)
                    dates.append(bar.time[:10])
                prev = close
            cache[ticker] = (len(bars), bars[-1].time, first_c, prev, dates, rets_list)
            return dates, np.asarray(rets_list, dtype=float)
    dates, rets = daily_total_returns(bars)
    cache[ticker] = (len(bars), bars[-1].time, first_c, last_c, dates, rets.tolist())
    return dates, rets


def make_targets(variant: Variant, rf_by_day: Mapping[str, float]) -> Targets:
    """Build a point-in-time harness ``Targets`` function for one TSMOM variant.

    Args:
        variant: Pre-registered variant specification.
        rf_by_day: Daily decimal Treasury bill rates by ISO date.

    Returns:
        Callable matching ``open_familyoffice.strategies.Targets``.
    """
    # Retain incremental per-ticker return prefixes across forward monthly rebalances.
    cache: dict[str, tuple[int, str, float, float, list[str], list[float]]] = {}

    def targets(data: Data, now: datetime) -> dict[str, float]:
        """Compute target portfolio weights strictly from bars known at ``now``.

        Args:
            data: Point-in-time strategy data accessor.
            now: Rebalance timestamp.
        """
        if variant.start_date is not None and now.strftime("%Y-%m-%d") < variant.start_date:
            return {}
        active: dict[str, tuple[float, float]] = {}
        # Compute past-only signal and 60-day COM EWMA volatility for each active ticker.
        for ticker in variant.tickers:
            dates, rets = _incremental_returns(cache, ticker, data.ticker(ticker))
            if len(rets) < LOOKBACK_12M:
                continue
            excess = _excess_series(dates, rets, rf_by_day, ticker)
            sig = _signal(variant.kind, excess)
            vol = ewma_vol(rets)
            if math.isfinite(sig) and math.isfinite(vol):
                active[ticker] = (sig, vol)
        if not active:
            return {}
        n = len(active)
        if variant.kind == "tsmom12_ew":
            raw = {t: sig / n for t, (sig, _vol) in active.items() if sig != 0.0}
            return _scale_weights(raw, variant.cap)
        raw = {
            t: (sig * min(TARGET_VOL / vol, MAX_ASSET_WT)) / n
            for t, (sig, vol) in active.items()
            if sig != 0.0
        }
        return _scale_weights(raw, variant.cap)

    return targets


def make_passive_vol_targets(
    tickers: Sequence[str], cap: float = 10.0, start_date: str | None = None
) -> Targets:
    """MOP (2012) passive equal-volatility long benchmark (always +1, 40% vol target).

    Args:
        tickers: Ordered instrument universe.
        cap: Maximum gross exposure cap.
        start_date: Optional ISO date before which the benchmark holds cash.

    Returns:
        Callable matching ``open_familyoffice.strategies.Targets``.
    """

    def targets(data: Data, now: datetime) -> dict[str, float]:
        """Always-long equal-volatility weights using strictly past daily returns.

        Args:
            data: Point-in-time strategy data accessor.
            now: Rebalance timestamp.
        """
        if start_date is not None and now.strftime("%Y-%m-%d") < start_date:
            return {}
        vols: dict[str, float] = {}
        # Estimate 60-day COM EWMA volatility for every instrument with 12m history.
        for ticker in tickers:
            _dates, rets = daily_total_returns(data.ticker(ticker))
            if len(rets) < LOOKBACK_12M:
                continue
            vol = ewma_vol(rets)
            if math.isfinite(vol):
                vols[ticker] = vol
        if not vols:
            return {}
        n = len(vols)
        raw = {t: min(TARGET_VOL / vol, MAX_ASSET_WT) / n for t, vol in vols.items()}
        return _scale_weights(raw, cap)

    return targets


def risk_metrics(
    returns: Sequence[float], bills: Sequence[float], *, with_dd_se: bool = True
) -> dict[str, float]:
    """Annualised return, volatility, Sharpe (Lo SE), Sortino (De Capitani SE) and max DD.

    Args:
        returns: Daily period returns.
        bills: Daily Treasury bill returns on identical periods.
        with_dd_se: Whether to compute circular-block bootstrap SE for max drawdown.
    """
    n = len(returns)
    ann_ret = math.prod(1.0 + r for r in returns) ** (ANN_DAYS / n) - 1.0
    sr_est, sr_ex, sort_est = (
        metrics.sharpe(returns),
        cash.excess_sharpe(returns, bills),
        metrics.sortino(returns),
    )
    # Circular-block bootstrap preserves serial correlation in drawdown spells.
    if with_dd_se:
        dd_est = metrics.bootstrapped(metrics.max_drawdown, returns, block=21, reps=300, seed=0)
        max_dd, max_dd_se = dd_est.value, dd_est.se or 0.0
    else:
        max_dd, max_dd_se = metrics.max_drawdown(returns), 0.0
    scale = math.sqrt(ANN_DAYS)
    return {
        "ann_ret": ann_ret,
        "ann_vol": statistics.stdev(returns) * scale,
        "sharpe_ann": sr_est.value * scale,
        "sharpe_se_ann": (sr_est.se or 0.0) * scale,
        "excess_sharpe_ann": sr_ex.value * scale,
        "excess_sharpe_se_ann": (sr_ex.se or 0.0) * scale,
        "sortino_ann": sort_est.value * scale,
        "sortino_se_ann": (sort_est.se or 0.0) * scale,
        "max_dd": max_dd,
        "max_dd_se": max_dd_se,
    }


def exposure_stats(held: Sequence[dict[str, float]]) -> dict[str, float]:
    """Gross, long, short and net exposure distributions plus monthly turnover.

    Args:
        held: Daily held weights from ``Run.held``.
    """
    gross = np.array([sum(abs(w) for w in h.values()) for h in held], dtype=float)
    longs = np.array([sum(w for w in h.values() if w > 0.0) for h in held], dtype=float)
    shorts = np.array([sum(-w for w in h.values() if w < 0.0) for h in held], dtype=float)
    # Sum daily absolute weight changes across all tickers for turnover.
    dw = sum(
        abs(cur.get(k, 0.0) - prev.get(k, 0.0))
        for prev, cur in zip(held[:-1], held[1:], strict=True)
        for k in set(prev) | set(cur)
    )
    return {
        "mean_gross": float(gross.mean()),
        "gross_p90": float(np.percentile(gross, 90)),
        "gross_max": float(gross.max()),
        "mean_long": float(longs.mean()),
        "mean_short": float(shorts.mean()),
        "mean_net": float((longs - shorts).mean()),
        "monthly_turnover": float(dw / (len(held) / 21.0)),
    }
