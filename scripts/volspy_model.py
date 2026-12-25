"""Volatility-managed SPY model and Kenneth French century analysis (#605).

Implements Moreira and Muir's (2017) inverse-variance rule and its pre-registered variants.
Also implements Cederburg et al.'s (2020) real-time expanding scale and mean-variance mix.
Every signal reads strictly completed previous calendar months with zero look-ahead.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Any

import numpy as np

from open_familyoffice.data.markets.actions import CLOSE, DIVIDEND
from open_familyoffice.store.store import Bar

TARGET_VOL = 0.16  # 16% annual long-run US equity volatility target, fixed in advance
TARGET_VAR = TARGET_VOL**2  # 0.0256 annualised variance
TRADING_DAYS_MONTH = 22.0  # Moreira and Muir (2017) 22-day monthly variance scaling
MONTHS_PER_YEAR = 12.0
MIN_MONTH_DAYS = 5  # skip partial opening months with too few daily returns
AR1_BURN_IN = 24  # minimum past months before fitting expanding AR(1) variance model
EXPAND_BURN_IN = 60  # minimum past months on SPY for expanding variance matching
COWY_BURN_IN = 120  # Cederburg et al. (2020) 120-month training window for the real-time mix
GAMMA = 5.0  # Cederburg et al. (2020) mean-variance risk aversion


@dataclass(frozen=True)
class Variant:
    """One pre-registered volatility-scaling variant in the #605 trial family.

    Attributes:
        name: Short slug for results and figures.
        kind: One of ``inv_var``, ``inv_vol``, ``exp_var``, ``expanding`` or ``cowy_mix``.
        cap: Maximum gross exposure allowed (declared as strategy gross cap).
        target_vol: Ex-ante annual volatility target for fixed-scale variants.
        burn_in: Minimum past months before expanding estimates take over.
    """

    name: str
    kind: str
    cap: float
    target_vol: float = TARGET_VOL
    burn_in: int = EXPAND_BURN_IN


# All 12 pre-registered variants tested on SPY and logged in one trial ledger (#7).
VARIANTS: tuple[Variant, ...] = (
    Variant("inv-var-cap1", "inv_var", 1.0),
    Variant("inv-var-cap1.5", "inv_var", 1.5),
    Variant("inv-var-cap2", "inv_var", 2.0),
    Variant("inv-var-uncapped", "inv_var", 10.0),
    Variant("inv-vol-cap1", "inv_vol", 1.0),
    Variant("inv-vol-cap1.5", "inv_vol", 1.5),
    Variant("inv-vol-uncapped", "inv_vol", 10.0),
    Variant("exp-var-cap1.5", "exp_var", 1.5, burn_in=AR1_BURN_IN),
    Variant("exp-var-uncapped", "exp_var", 10.0, burn_in=AR1_BURN_IN),
    Variant("expanding-cap1.5", "expanding", 1.5, burn_in=EXPAND_BURN_IN),
    Variant("expanding-cap5", "expanding", 5.0, burn_in=EXPAND_BURN_IN),
    Variant("cowy-mix", "cowy_mix", 5.0, burn_in=COWY_BURN_IN),
)


@dataclass(frozen=True)
class MonthStats:
    """Realised variance and return of one completed calendar month.

    Attributes:
        ym: ``(year, month)`` pair.
        rv2: Annualised non-demeaned realised variance (12 * 22 / N * sum(r^2)).
        ret: Compounded total return of the calendar month.
        excess: Monthly return in excess of the month's risk-free return.
        rf: Compounded risk-free return of the calendar month.
        days: Number of daily returns in the month.
    """

    ym: tuple[int, int]
    rv2: float
    ret: float
    excess: float
    rf: float
    days: int


def bill_by_month(records: Sequence[dict[str, Any]]) -> dict[tuple[int, int], float]:
    """Approximate monthly risk-free return from daily DTB3 percent-per-year records.

    Args:
        records: Stored DTB3 JSONL lines.

    Returns:
        Mapping of ``(year, month)`` to monthly decimal risk-free return.
    """
    grouped: dict[tuple[int, int], list[float]] = {}
    for line in records:
        val = line["values"].get("value")
        if val is not None and math.isfinite(val):
            day = line["time"][:10]
            ym = (int(day[:4]), int(day[5:7]))
            grouped.setdefault(ym, []).append(float(val))
    return {ym: (sum(vs) / len(vs)) / 100.0 / 12.0 for ym, vs in grouped.items()}


def ar1_expected_var(rv2s: Sequence[float], burn_in: int = AR1_BURN_IN) -> float:
    """One-step-ahead expanding AR(1) forecast of annualised variance in log space.

    Args:
        rv2s: Past monthly annualised realised variances in chronological order.
        burn_in: Minimum months required before fitting OLS.

    Returns:
        Forecasted annualised variance for the next month.
    """
    if len(rv2s) < burn_in:
        return rv2s[-1]
    logs = np.log(np.asarray(rv2s, dtype=float))
    x, y = logs[:-1], logs[1:]
    xm, ym = float(x.mean()), float(y.mean())
    dx = x - xm
    denom = float(np.dot(dx, dx))
    if denom <= 0:
        return rv2s[-1]
    slope = float(np.dot(dx, y - ym)) / denom
    intercept = ym - slope * xm
    resid = y - (intercept + slope * x)
    s2 = float(np.dot(resid, resid)) / max(len(resid) - 2, 1)
    pred_log = intercept + slope * float(logs[-1]) + 0.5 * s2
    return float(math.exp(pred_log))


def expanding_scale(months: Sequence[MonthStats], target_var: float, burn_in: int) -> float:
    """Real-time scale c matching trailing unscaled and scaled volatility (Cederburg et al., 2020).

    Args:
        months: Strictly completed past months in chronological order.
        target_var: Ex-ante variance constant used during the burn-in period.
        burn_in: Minimum paired months before switching from ``target_var`` to expanding c.

    Returns:
        Positive scaling constant ``c`` computed without look-ahead.
    """
    if len(months) <= burn_in:
        return target_var
    unscaled = np.array([m.excess for m in months[1:]], dtype=float)
    raw_scaled = np.array(
        [months[i].excess / months[i - 1].rv2 for i in range(1, len(months))], dtype=float
    )
    sd_u = float(unscaled.std(ddof=1))
    sd_s = float(raw_scaled.std(ddof=1))
    if sd_s <= 0 or sd_u <= 0:
        return target_var
    return sd_u / sd_s


def cowy_mix_weight(
    months: Sequence[MonthStats], cap: float, burn_in: int = COWY_BURN_IN, gamma: float = GAMMA
) -> float:
    """Cederburg et al. (2020) real-time mean-variance mix of scaled and unscaled market.

    Args:
        months: Strictly completed past months in chronological order.
        cap: Symmetric gross exposure limit ``|w| <= cap``.
        burn_in: Training window length in months (default 120).
        gamma: Mean-variance risk aversion parameter (default 5).

    Returns:
        Effective market weight for the next month, clipped to ``[-cap, cap]``.
    """
    if len(months) <= burn_in:
        return 1.0
    c_val = expanding_scale(months, TARGET_VAR, burn_in)
    f_unscaled = np.array([m.excess for m in months[1:]], dtype=float)
    f_scaled = np.array(
        [(c_val / months[i - 1].rv2) * months[i].excess for i in range(1, len(months))],
        dtype=float,
    )
    mat = np.vstack([f_scaled, f_unscaled])
    mu = mat.mean(axis=1)
    cov = np.cov(mat, ddof=1)
    # Regularise slightly only if singular so the 2x2 inverse never explodes.
    if float(np.linalg.det(cov)) <= 1e-18:
        return 1.0
    w_mv = np.linalg.solve(cov, mu) / gamma
    eff = float(w_mv[0]) * (c_val / months[-1].rv2) + float(w_mv[1])
    return float(max(-cap, min(cap, eff)))


def weight_from_months(months: Sequence[MonthStats], variant: Variant) -> float:
    """Compute the next month's SPY weight from strictly past completed months.

    Args:
        months: Strictly completed past months in chronological order.
        variant: The pre-registered variant specification.

    Returns:
        Signed SPY weight within ``[-variant.cap, variant.cap]``.
    """
    if not months:
        return 0.0
    last_rv2 = months[-1].rv2
    target_var = variant.target_vol**2
    if variant.kind == "inv_var":
        raw = target_var / last_rv2
    elif variant.kind == "inv_vol":
        raw = variant.target_vol / math.sqrt(last_rv2)
    elif variant.kind == "exp_var":
        raw = target_var / ar1_expected_var([m.rv2 for m in months], variant.burn_in)
    elif variant.kind == "expanding":
        raw = expanding_scale(months, target_var, variant.burn_in) / last_rv2
    elif variant.kind == "cowy_mix":
        return cowy_mix_weight(months, variant.cap, variant.burn_in)
    else:
        raise ValueError(f"unknown variant kind {variant.kind!r}")
    return float(min(variant.cap, max(0.0, raw)))


def _sync_buckets(bars: Sequence[Bar], state: dict[str, Any]) -> None:
    """Incrementally update per-month daily return buckets from newly visible bars.

    Args:
        bars: Daily bars in chronological order on one share basis.
        state: Mutable incremental cache holding ``n``, ``first``, ``prev`` and ``buckets``.
    """
    first_c = bars[0].values.get(CLOSE)
    if len(bars) < state["n"] or first_c != state["first"]:
        state.update({"n": 0, "first": first_c, "prev": None, "buckets": {}, "stats": {}})
    buckets: dict[tuple[int, int], list[float]] = state["buckets"]
    prev_close: float | None = state["prev"]
    for bar in bars[state["n"] :]:
        close = bar.values.get(CLOSE)
        if close is None or close <= 0:
            continue
        div = bar.values.get(DIVIDEND, 0.0)
        ym = (int(bar.time[:4]), int(bar.time[5:7]))
        if prev_close is not None:
            buckets.setdefault(ym, []).append((close + div) / prev_close - 1.0)
        prev_close = close
    state["n"], state["prev"] = len(bars), prev_close


def make_targets(
    variant: Variant, bill_records: Sequence[dict[str, Any]]
) -> Callable[[Any, datetime], dict[str, float]]:
    """Build a harness-compatible ``targets(data, now)`` callable for one SPY variant.

    Args:
        variant: The pre-registered variant specification.
        bill_records: Daily DTB3 records for monthly excess-return calculations.

    Returns:
        A ``(data, now) -> dict[str, float]`` function reading only bars before ``now``.
    """
    rf_map = bill_by_month(bill_records)
    # Cache per-month return buckets incrementally; reset if split basis changes.
    state: dict[str, Any] = {"n": 0, "first": None, "prev": None, "buckets": {}, "stats": {}}

    def targets(data: Any, now: datetime) -> dict[str, float]:
        """Target SPY weight at ``now`` from strictly previous calendar months.

        Args:
            data: Point-in-time strategy data feed up to ``now``.
            now: Current rebalance timestamp.

        Returns:
            Mapping ``{"SPY": weight}`` or empty mapping when no weight is held.
        """
        bars = data.ticker("SPY")
        if not bars:
            return {}
        _sync_buckets(bars, state)
        # Only strictly completed calendar months before ``now`` enter the variance estimate.
        before = (now.year, now.month)
        buckets: dict[tuple[int, int], list[float]] = state["buckets"]
        stats: dict[tuple[int, int], MonthStats] = state["stats"]
        for ym in sorted(k for k in buckets if k < before and k not in stats):
            rets = buckets[ym]
            if len(rets) < MIN_MONTH_DAYS:
                continue
            rv2 = MONTHS_PER_YEAR * (TRADING_DAYS_MONTH / len(rets)) * sum(r * r for r in rets)
            if rv2 <= 0:
                continue
            comp = math.prod(1.0 + r for r in rets) - 1.0
            rf = rf_map.get(ym, 0.0)
            stats[ym] = MonthStats(ym, rv2, comp, comp - rf, rf, len(rets))
        months = [stats[k] for k in sorted(k for k in stats if k < before)]
        w = weight_from_months(months, variant)
        return {"SPY": w} if w != 0.0 else {}

    return targets


def spanning_ols(
    managed: Sequence[float] | np.ndarray[Any, Any],
    market: Sequence[float] | np.ndarray[Any, Any],
) -> dict[str, float]:
    """White HC0 spanning regression of monthly managed excess returns on market excess returns.

    Args:
        managed: Monthly excess returns of the volatility-managed portfolio.
        market: Monthly excess returns of the unscaled market factor.

    Returns:
        Annualised alpha, HC0 standard error, t-stat, beta, appraisal ratio and R-squared.
    """
    y = np.asarray(managed, dtype=float)
    x = np.asarray(market, dtype=float)
    n = len(y)
    design = np.column_stack([np.ones(n), x])
    xtx_inv = np.linalg.inv(design.T @ design)
    coef = xtx_inv @ (design.T @ y)
    resid = y - design @ coef
    # White (1980) heteroscedasticity-consistent covariance matches Moreira and Muir (2017).
    meat = (design.T * (resid * resid)) @ design
    cov = xtx_inv @ meat @ xtx_inv
    se = np.sqrt(np.diag(cov))
    alpha_ann = float(coef[0]) * MONTHS_PER_YEAR
    se_ann = float(se[0]) * MONTHS_PER_YEAR
    t_stat = float(coef[0] / se[0]) if se[0] > 0 else 0.0
    sd_eps = float(resid.std(ddof=2))
    appraisal = (float(coef[0]) / sd_eps) * math.sqrt(MONTHS_PER_YEAR) if sd_eps > 0 else 0.0
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    r2 = 1.0 - float(np.dot(resid, resid)) / ss_tot if ss_tot > 0 else 0.0
    return {
        "alpha_ann": alpha_ann,
        "alpha_se": se_ann,
        "alpha_t": t_stat,
        "beta": float(coef[1]),
        "appraisal": appraisal,
        "r2": r2,
    }


def cer_annual(excess: Sequence[float] | np.ndarray[Any, Any], gamma: float = GAMMA) -> float:
    """Annualised certainty-equivalent excess return: 12 * (mean - gamma / 2 * var).

    Args:
        excess: Monthly excess returns.
        gamma: Mean-variance risk aversion (default 5).

    Returns:
        Annualised CER in decimal units.
    """
    arr = np.asarray(excess, dtype=float)
    return float(MONTHS_PER_YEAR * (arr.mean() - 0.5 * gamma * arr.var(ddof=1)))


def french_months(
    mkt_records: Sequence[dict[str, Any]], rf_records: Sequence[dict[str, Any]]
) -> list[MonthStats]:
    """Convert daily Kenneth French ``ff3.Mkt-RF`` and ``ff3.RF`` records to monthly stats.

    Args:
        mkt_records: Stored daily ``ff3.Mkt-RF`` JSONL lines (decimal returns).
        rf_records: Stored daily ``ff3.RF`` JSONL lines (decimal returns).

    Returns:
        Monthly statistics in chronological order from 1926 onward.
    """
    rf_day = {r["time"][:10]: float(r["values"]["value"]) for r in rf_records}
    buckets: dict[tuple[int, int], list[tuple[float, float]]] = {}
    for line in mkt_records:
        day = line["time"][:10]
        if day not in rf_day:
            continue
        ym = (int(day[:4]), int(day[5:7]))
        buckets.setdefault(ym, []).append((float(line["values"]["value"]), rf_day[day]))
    out: list[MonthStats] = []
    # Scale each month's squared excess returns to an annualised 21-day variance basis.
    for ym in sorted(buckets):
        pairs = buckets[ym]
        if len(pairs) < MIN_MONTH_DAYS:
            continue
        ex_days = [p[0] for p in pairs]
        rf_days = [p[1] for p in pairs]
        rv2 = MONTHS_PER_YEAR * (TRADING_DAYS_MONTH / len(ex_days)) * sum(r * r for r in ex_days)
        if rv2 <= 0:
            continue
        comp_mkt = math.prod(1.0 + e + r for e, r in pairs) - 1.0
        comp_rf = math.prod(1.0 + r for r in rf_days) - 1.0
        out.append(MonthStats(ym, rv2, comp_mkt, comp_mkt - comp_rf, comp_rf, len(pairs)))
    return out
