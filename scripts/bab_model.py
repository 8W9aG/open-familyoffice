"""Betting Against Beta (BAB) estimation, weighting and financing rules (#588).

Implements Frazzini and Pedersen's (2010, 2014) rule and Novy-Marx and Velikov's
(2018, 2022) comparison variants on the repo's harness.
"""

from __future__ import annotations

import bisect
import math
import statistics
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime
from itertools import pairwise

import numpy as np

from open_familyoffice.data.markets import paydates
from open_familyoffice.data.markets.align import trading_date
from open_familyoffice.evaluation.harness import Market, Run

MIN_BETA = 0.20  # floor on beta_L/beta_H (caps one leg at 5x capital, above FP's 4.8x)


@dataclass(frozen=True)
class BabSpec:
    """One BAB construction variant recorded as a trial in the ledger (#588).

    Attributes:
        name: Short trial identifier.
        window: Trailing trading days in the rolling beta regression.
        min_days: Minimum valid overlapping days required for an asset beta.
        lags: Dimson (1979) daily market lags summed with the contemporaneous slope.
        shrink: Vasicek shrinkage weight toward 1 (0.5 in Frazzini & Pedersen 2010).
        weighting: ``rank`` (FP rank weights), ``equal`` (equal-weighted halves),
            ``unlevered`` (FP ratio scaled to 1x gross), or ``plain`` (NMV 1:1 neutral).
    """

    name: str
    window: int = 252
    min_days: int = 200
    lags: int = 5
    shrink: float = 0.5
    weighting: str = "rank"


def daily_returns(m: Market, tickers: Sequence[str]) -> tuple[list[date], dict[str, np.ndarray]]:
    """Each ticker's daily total return array on ``m.times``, NaN where unlisted.

    Args:
        m: The market.
        tickers: Tickers to extract.

    Returns:
        Trading dates for each period end, and per-ticker return arrays.
    """
    ex_divs = paydates.by_bar(m.dividends, m.times)
    dates = [trading_date(t) for t in m.times[1:]]
    out: dict[str, np.ndarray] = {}
    # Compute total return per bar using the same close+dividend rule as simulate.
    for ticker in tickers:
        closes = m.closes[ticker]
        vals = np.full(len(dates), np.nan, dtype=float)
        for i, (start, end) in enumerate(pairwise(m.times)):
            if start in closes and end in closes:
                div = sum(ex_divs.get(end, {}).get(ticker, {}).values())
                vals[i] = (closes[end] + div) / closes[start] - 1.0
        out[ticker] = vals
    return dates, out


def dimson_betas(
    excess: Mapping[str, np.ndarray],
    mkt: np.ndarray,
    end_idx: int,
    spec: BabSpec,
) -> dict[str, float]:
    """Shrunk Dimson betas estimated strictly on indices ``< end_idx``.

    Args:
        excess: Per-ticker daily excess return arrays aligned with ``mkt``.
        mkt: Daily market excess return array (NaN where unavailable).
        end_idx: Exclusive end index (strictly before the rebalance date).
        spec: Window, minimum observations, Dimson lags and shrinkage weight.

    Returns:
        Mapping of ticker id to shrunk beta for every ticker with enough data.
    """
    lo = max(0, end_idx - spec.window)
    length = end_idx - lo
    if length < spec.min_days + spec.lags:
        return {}
    # Build lagged market regressors [1, m_t, m_{t-1}, ..., m_{t-L}] once per rebalance.
    rows = length - spec.lags
    cols = [np.ones(rows, dtype=float)]
    for lag in range(spec.lags + 1):
        start = lo + spec.lags - lag
        cols.append(mkt[start : start + rows])
    x_full = np.column_stack(cols)
    mkt_ok = np.all(np.isfinite(x_full), axis=1)
    if int(mkt_ok.sum()) < spec.min_days:
        return {}
    betas: dict[str, float] = {}
    full_tickers: list[str] = []
    full_cols: list[np.ndarray] = []
    # Batch assets with complete finite windows into one lstsq call for speed.
    for ticker, arr in excess.items():
        y = arr[lo + spec.lags : end_idx]
        ok = mkt_ok & np.isfinite(y)
        count = int(ok.sum())
        if count < spec.min_days:
            continue
        if count == int(mkt_ok.sum()):
            full_tickers.append(ticker)
            full_cols.append(y[mkt_ok])
        else:
            coef, *_ = np.linalg.lstsq(x_full[ok], y[ok], rcond=None)
            betas[ticker] = _shrink(float(coef[1:].sum()), spec.shrink)
    if full_tickers:
        y_mat = np.column_stack(full_cols)
        coefs, *_ = np.linalg.lstsq(x_full[mkt_ok], y_mat, rcond=None)
        raw = coefs[1:, :].sum(axis=0)
        for ticker, b_ts in zip(full_tickers, raw, strict=True):
            betas[ticker] = _shrink(float(b_ts), spec.shrink)
    return betas


def _shrink(beta_ts: float, weight: float) -> float:
    """Apply Vasicek shrinkage toward 1 and floor at :data:`MIN_BETA`.

    Args:
        beta_ts: Time-series Dimson beta estimate.
        weight: Shrinkage weight toward 1.

    Returns:
        Shrunk beta, floored at :data:`MIN_BETA`.
    """
    return max(MIN_BETA, (1.0 - weight) * beta_ts + weight)


def bab_weights(betas: Mapping[str, float], weighting: str = "rank") -> dict[str, float]:
    """Portfolio weights from cross-sectional betas for one rebalance date.

    Args:
        betas: Shrunk beta per eligible ticker.
        weighting: ``rank``, ``equal``, ``unlevered`` or ``plain``.

    Returns:
        Target weight per ticker, or empty when fewer than 2 tickers qualify.
    """
    if len(betas) < 2:
        return {}
    items = sorted(betas.items(), key=lambda p: (p[1], p[0]))
    n = len(items)
    ranks = _average_ranks([b for _, b in items])
    z_bar = (n + 1.0) / 2.0
    low = [(t, b, z_bar - z) for (t, b), z in zip(items, ranks, strict=True) if z < z_bar]
    high = [(t, b, z - z_bar) for (t, b), z in zip(items, ranks, strict=True) if z > z_bar]
    if not low or not high:
        return {}
    # Assign raw within-half weights summing to 1 on each leg.
    if weighting in ("equal", "plain"):
        w_low = [(t, b, 1.0 / len(low)) for t, b, _ in low]
        w_high = [(t, b, 1.0 / len(high)) for t, b, _ in high]
    else:
        sum_l = sum(d for _, _, d in low)
        sum_h = sum(d for _, _, d in high)
        w_low = [(t, b, d / sum_l) for t, b, d in low]
        w_high = [(t, b, d / sum_h) for t, b, d in high]
    if weighting == "plain":
        return {t: 0.5 * w for t, _, w in w_low} | {t: -0.5 * w for t, _, w in w_high}
    beta_l = max(MIN_BETA, sum(w * b for _, b, w in w_low))
    beta_h = max(MIN_BETA, sum(w * b for _, b, w in w_high))
    long_scale = 1.0 / beta_l
    short_scale = 1.0 / beta_h
    if weighting == "unlevered":
        gross = long_scale + short_scale
        long_scale /= gross
        short_scale /= gross
    return {t: long_scale * w for t, _, w in w_low} | {t: -short_scale * w for t, _, w in w_high}


def _average_ranks(values: Sequence[float]) -> list[float]:
    """1-based average ranks for a sorted sequence (tie-safe).

    Args:
        values: Sorted numeric sequence.

    Returns:
        1-based ranks with ties given their mean rank.
    """
    n = len(values)
    ranks = [0.0] * n
    i = 0
    # Group equal values so tied betas share their average rank.
    while i < n:
        j = i + 1
        while j < n and values[j] == values[i]:
            j += 1
        avg = (i + 1 + j) / 2.0
        for k in range(i, j):
            ranks[k] = avg
        i = j
    return ranks


def precompute_schedule(
    m: Market,
    tickers: Sequence[str],
    excess: Mapping[str, np.ndarray],
    mkt: np.ndarray,
    spec: BabSpec,
) -> tuple[dict[datetime, dict[str, float]], list[float]]:
    """Precompute monthly target weights and cross-sectional beta spreads.

    Each month's rebalance uses only daily excess returns strictly before that
    bar's timestamp, so no future return ever enters beta estimation.

    Args:
        m: The market.
        tickers: Eligible universe tickers.
        excess: Per-ticker daily excess returns on ``m.times[1:]``.
        mkt: Daily market excess returns on ``m.times[1:]``.
        spec: BAB specification.

    Returns:
        Mapping from first trading bar of each month to target weights, and
        the cross-sectional beta spread (beta_H - beta_L) at each rebalance.
    """
    del tickers
    schedule: dict[datetime, dict[str, float]] = {}
    spreads: list[float] = []
    last_ym: tuple[int, int] | None = None
    # Rebalance on the first trading bar of each calendar month, matching schedule.due.
    for idx, now in enumerate(m.times[:-1]):
        ym = (now.year, now.month)
        if ym == last_ym:
            continue
        last_ym = ym
        # idx corresponds to returns m.times[0..idx], all strictly ending <= now.
        betas = dimson_betas(excess, mkt, idx, spec)
        weights = bab_weights(betas, spec.weighting)
        schedule[now] = weights
        if weights:
            longs = [betas[t] for t, w in weights.items() if w > 0]
            shorts = [betas[t] for t, w in weights.items() if w < 0]
            if longs and shorts:
                spreads.append(statistics.fmean(shorts) - statistics.fmean(longs))
    return schedule, spreads


def segregated_returns(
    run: Run,
    times: Sequence[datetime],
    margin_spread: float,
    rebate_haircut: float,
    *,
    zero_rebate: bool = False,
    days_in_year: int = 360,
) -> tuple[float, ...]:
    """Adjust a harness run for retail segregated short-sale collateral (#588).

    Under ``cash.financing`` (prime-broker netting), short proceeds offset long
    borrowing and earn the bill rate. Under segregated retail collateral, long
    notional above 1 pays ``margin_spread`` without offset from short proceeds,
    and short proceeds earn ``r_f - rebate_haircut`` (or 0 when ``zero_rebate``).

    Args:
        run: Harness run already net of prime-broker ``margin_spread`` and borrow fee.
        times: The market's timestamps (``len(times) == len(run.returns) + 1``).
        margin_spread: Annual margin spread over bills.
        rebate_haircut: Annual rebate haircut on short proceeds when ``zero_rebate`` is False.
        zero_rebate: When True, short proceeds earn 0% (forfeiting the full bill rate).
        days_in_year: Day-count convention for financing rates.

    Returns:
        Adjusted daily net returns.
    """
    bills = run.bills or (0.0,) * len(run.returns)
    out: list[float] = []
    # Deduct only the incremental drag beyond cash.financing's netted margin charge.
    for i, (start, end) in enumerate(pairwise(times)):
        days = (end - start).total_seconds() / 86_400.0
        held = run.held[i]
        long_gross = sum(w for w in held.values() if w > 0)
        short_gross = sum(-w for w in held.values() if w < 0)
        netted_borrow = max(long_gross - short_gross - 1.0, 0.0)
        seg_borrow = max(long_gross - 1.0, 0.0)
        extra_margin = max(seg_borrow - netted_borrow, 0.0) * margin_spread * days / days_in_year
        rebate_drag = (
            short_gross * max(bills[i], 0.0)
            if zero_rebate
            else short_gross * rebate_haircut * days / days_in_year
        )
        out.append(run.returns[i] - extra_margin - rebate_drag)
    return tuple(out)


def compound_monthly(times: Sequence[str], returns: Sequence[float]) -> list[tuple[str, float]]:
    """Compound daily returns into calendar-month ``YYYY-MM`` returns.

    Args:
        times: ISO 8601 end timestamps of daily periods.
        returns: Daily returns.

    Returns:
        List of ``(YYYY-MM, monthly_return)`` pairs in chronological order.
    """
    months: list[tuple[str, float]] = []
    cur_ym, acc = "", 1.0
    # Compound sequentially across calendar months.
    for t, r in zip(times, returns, strict=True):
        ym = t[:7]
        if ym != cur_ym:
            if cur_ym:
                months.append((cur_ym, acc - 1.0))
            cur_ym, acc = ym, 1.0 + r
        else:
            acc *= 1.0 + r
    if cur_ym:
        months.append((cur_ym, acc - 1.0))
    return months


def annual_stats(
    returns: Sequence[float],
    bills: Sequence[float],
    years: float,
) -> dict[str, float]:
    """Annualised return, excess return, volatility, Sharpe ratio and max drawdown.

    Args:
        returns: Daily net returns.
        bills: Daily bill returns on the same periods.
        years: Calendar span in years.

    Returns:
        Summary statistics dictionary.
    """
    n = len(returns)
    per_year = n / years
    excess = [r - b for r, b in zip(returns, bills, strict=True)]
    mean_ex = statistics.fmean(excess)
    sd_ex = statistics.pstdev(excess)
    equity, peak, mdd = 1.0, 1.0, 0.0
    for r in returns:
        equity *= 1.0 + r
        peak = max(peak, equity)
        mdd = min(mdd, equity / peak - 1.0)
    ex_eq = 1.0
    for e in excess:
        ex_eq *= 1.0 + e
    # Newey-West t-statistic (5 lags) on daily excess returns.
    t_stat = _nw_tstat(excess, lags=min(5, n - 1))
    return {
        "cagr": equity ** (1.0 / years) - 1.0 if equity > 0 else -1.0,
        "excess_ann": mean_ex * per_year,
        "excess_cagr": ex_eq ** (1.0 / years) - 1.0 if ex_eq > 0 else -1.0,
        "vol_ann": sd_ex * math.sqrt(per_year),
        "sharpe_excess": (mean_ex / sd_ex * math.sqrt(per_year)) if sd_ex > 0 else 0.0,
        "t_stat_nw": t_stat,
        "max_drawdown": mdd,
    }


def _nw_tstat(values: Sequence[float], lags: int) -> float:
    """Newey-West (Bartlett) t-statistic for mean == 0.

    Args:
        values: Series of returns.
        lags: Bartlett truncation lag.

    Returns:
        HAC t-statistic, or 0.0 when variance is non-positive.
    """
    arr = np.asarray(values, dtype=float)
    n = len(arr)
    mean = float(arr.mean())
    d = arr - mean
    gamma0 = float(np.dot(d, d)) / n
    var = gamma0
    # Add Bartlett-weighted autocovariances up to lags.
    for lag in range(1, lags + 1):
        w = 1.0 - lag / (lags + 1.0)
        cov = float(np.dot(d[lag:], d[:-lag])) / n
        var += 2.0 * w * cov
    if var <= 0.0:
        return 0.0
    return mean / math.sqrt(var / n)


def lookup_series(dates: Sequence[date], series: Sequence[tuple[date, float]]) -> np.ndarray:
    """Align a sorted ``(date, value)`` series onto ``dates`` (exact or last prior).

    Args:
        dates: Target trading dates.
        series: Sorted ``(date, value)`` pairs.

    Returns:
        NumPy array aligned to ``dates``, NaN before the first observation.
    """
    keys = [d for d, _ in series]
    out = np.full(len(dates), np.nan, dtype=float)
    # Binary search each target date so lookups stay strictly point-in-time.
    for i, d in enumerate(dates):
        pos = bisect.bisect_right(keys, d) - 1
        if pos >= 0:
            out[i] = series[pos][1]
    return out
