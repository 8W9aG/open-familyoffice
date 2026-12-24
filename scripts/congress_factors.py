"""Factor-model regressions and paired block-bootstrap errors for Congress trades (#1765).

``papers/congress-trades`` benchmarks filing-date trades against SPY and combines buy and sell
errors as if independent. This module adds two checks without changing :mod:`congress_buys`.

First, it builds daily calendar-time portfolios for each hold and weight. It regresses them on
the Fama–French five factors plus momentum (#330) with Newey–West HAC errors. Second, it runs a
paired circular block bootstrap over filing weeks for purchases minus sales. That bootstrap
accounts for shared filing weeks and multi-week holding overlap.
"""

from __future__ import annotations

import math
import random
from collections import defaultdict
from collections.abc import Mapping, Sequence
from datetime import date, timedelta
from typing import Any

import congress_buys as cb
import numpy as np

from open_familyoffice.evaluation.factors import fit as factor_fit
from open_familyoffice.evaluation.stats.bootstrap import circular_batch
from open_familyoffice.evaluation.stats.scoring import default_lags
from open_familyoffice.units import Source

DATASET = "french-library"
FACTOR_NAMES = ("Mkt-RF", "SMB", "HML", "RMW", "CMA", "Mom")
FACTOR_SOURCES: dict[str, Source] = {
    "Mkt-RF": Source(DATASET, "ff5.Mkt-RF"),
    "SMB": Source(DATASET, "ff5.SMB"),
    "HML": Source(DATASET, "ff5.HML"),
    "RMW": Source(DATASET, "ff5.RMW"),
    "CMA": Source(DATASET, "ff5.CMA"),
    "Mom": Source(DATASET, "mom.Mom"),
}
RF_SOURCE = Source(DATASET, "ff5.RF")
TRADING_DAYS_PER_YEAR = 252
BOOTSTRAP_REPS = 10_000
LAST = "2026-11-29"  # last filing day in papers/congress-trades/results.jsonl

# Result row kinds owned by this study in papers/congress-trades/results.jsonl.
KINDS = (
    "factor-sample",
    "factor-benchmark",
    "factor-trial",
    "factor-chamber",
    "overlap-trial",
    "overlap-owner",
    "overlap-chamber",
)


def two_sided(mean: float, se: float) -> float:
    """Two-sided normal p-value for ``mean / se``.

    Args:
        mean: Point estimate.
        se: Standard error.

    Returns:
        ``P(|Z| >= |mean / se|)``, or NaN when ``se`` is not finite and positive.
    """
    if not (math.isfinite(se) and se > 0):
        return math.nan
    return math.erfc(abs(mean / se) / math.sqrt(2))


def one_sided(mean: float, se: float) -> float:
    """One-sided normal p-value that ``mean`` exceeds zero.

    Args:
        mean: Point estimate.
        se: Standard error.

    Returns:
        ``P(Z >= mean / se)``, or NaN when ``se`` is not finite and positive.
    """
    if not (math.isfinite(se) and se > 0):
        return math.nan
    return cb.one_sided(mean, se)


def block_weeks(hold: int) -> int:
    """Calendar-week overlap block length for a holding period of ``hold`` trading days.

    Args:
        hold: Holding period in trading days (for example, 20, 60, or 120).

    Returns:
        Integer block length in weeks, at least 1.
    """
    return max(1, round(hold / 5))


def _daily_returns(prices: np.ndarray) -> np.ndarray:
    """Simple close-to-close daily returns for each column of ``prices``.

    Args:
        prices: Array of adjusted closes shaped ``(n_days, n_tickers)``.

    Returns:
        Array of the same shape with NaN on row 0 and wherever either close is NaN.
    """
    out = np.full_like(prices, np.nan, dtype=float)
    if len(prices) > 1:
        out[1:] = prices[1:] / prices[:-1] - 1.0
    return out


def _accumulate_events(
    events: Sequence[cb.Event],
    p: cb.Panel,
    daily: np.ndarray,
    column: Mapping[str, int],
    hold: int,
    net: bool,
    *,
    use_amount: bool = False,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Accumulate weighted daily returns for ``events`` across their holding windows.

    Args:
        events: Trades on one side.
        p: Price panel.
        daily: Close-to-close daily returns shaped ``(n_days, n_tickers)``.
        column: Ticker-to-column mapping.
        hold: Holding horizon in trading days.
        net: Whether to amortise round-trip trading costs across holding days.
        use_amount: Whether to weight each trade by ``e.amount`` instead of 1.

    Returns:
        Tuple of ``(num, den, count)`` arrays of length ``len(p.days)``.
    """
    n_days = len(p.days)
    num, den = np.zeros(n_days, dtype=float), np.zeros(n_days, dtype=float)
    count = np.zeros(n_days, dtype=int)
    # Accumulate each priced trade's daily returns across its active holding window.
    for e in events:
        j = column.get(e.ticker)
        start = p.entry(e.filed) if j is not None else n_days
        if j is None or start >= n_days or not math.isfinite(float(p.prices[start, j])):
            continue
        stop = min(start + hold + 1, n_days)
        if start + 1 >= stop:
            continue
        r_slice = daily[start + 1 : stop, j]
        ok = np.isfinite(r_slice)
        if np.any(ok):
            drag = float(cb.cost(float(p.prices[start, j]))) / hold if net else 0.0
            w_i = float(e.amount) if use_amount else 1.0
            idx = np.flatnonzero(ok) + (start + 1)
            num[idx] += w_i * (r_slice[ok] - drag)
            den[idx] += w_i
            count[idx] += 1
    return num, den, count


def _accumulate_member_day(
    events: Sequence[cb.Event],
    p: cb.Panel,
    daily: np.ndarray,
    column: Mapping[str, int],
    hold: int,
    net: bool,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Accumulate member-equal-weighted daily returns across active members.

    Args:
        events: Trades on one side.
        p: Price panel.
        daily: Close-to-close daily returns shaped ``(n_days, n_tickers)``.
        column: Ticker-to-column mapping.
        hold: Holding horizon in trading days.
        net: Whether to amortise round-trip trading costs across holding days.

    Returns:
        Tuple of ``(num, den, count)`` arrays of length ``len(p.days)``.
    """
    n_days = len(p.days)
    by_member: dict[str, list[cb.Event]] = defaultdict(list)
    for e in events:
        by_member[e.member].append(e)
    num, den = np.zeros(n_days, dtype=float), np.zeros(n_days, dtype=float)
    count = np.zeros(n_days, dtype=int)
    # Average each member's active trades first so every active member counts once per day.
    for member_events in by_member.values():
        m_num, m_den, m_cnt = _accumulate_events(member_events, p, daily, column, hold, net)
        active = m_den > 0
        if np.any(active):
            num[active] += m_num[active] / m_den[active]
            den[active] += 1.0
            count[active] += m_cnt[active]
    return num, den, count


def calendar_returns(
    p: cb.Panel,
    chosen: Sequence[cb.Event],
    hold: int,
    weight: str,
    *,
    net: bool = True,
) -> tuple[list[str], np.ndarray, np.ndarray]:
    """Build a daily calendar-time portfolio from filing-date events.

    Args:
        p: Price panel.
        chosen: Events on one side (for example, purchases or sales).
        hold: Holding period in trading days.
        weight: One of ``"equal"``, ``"amount"``, or ``"member"``.
        net: Whether to subtract amortised round-trip costs.

    Returns:
        ``(days, returns, active_counts)`` for every trading day with at least one active trade.

    Raises:
        ValueError: ``weight`` is not one of :data:`congress_buys.WEIGHTS`.
    """
    if weight not in cb.WEIGHTS:
        raise ValueError(f"no weight {weight!r}: one of {cb.WEIGHTS}")
    daily = _daily_returns(p.prices)
    column = {s: j for j, s in enumerate(p.tickers)}
    if weight == "member":
        num, den, count = _accumulate_member_day(chosen, p, daily, column, hold, net)
    else:
        num, den, count = _accumulate_events(
            chosen, p, daily, column, hold, net, use_amount=weight == "amount"
        )
    active = den > 0
    days = [p.days[i] for i in np.flatnonzero(active)]
    return days, num[active] / den[active], count[active]


def spread_series(
    days_a: Sequence[str],
    ret_a: np.ndarray,
    days_b: Sequence[str],
    ret_b: np.ndarray,
) -> tuple[list[str], np.ndarray]:
    """Align two daily calendar-time return series and return ``a - b`` on shared days.

    Args:
        days_a: Trading days for series ``a``.
        ret_a: Daily returns for series ``a``.
        days_b: Trading days for series ``b``.
        ret_b: Daily returns for series ``b``.

    Returns:
        Sorted shared days and daily return differences ``ret_a - ret_b``.
    """
    map_b = dict(zip(days_b, ret_b, strict=True))
    shared_days: list[str] = []
    diffs: list[float] = []
    for d, ra in zip(days_a, ret_a, strict=True):
        if d in map_b:
            shared_days.append(d)
            diffs.append(float(ra - map_b[d]))
    return shared_days, np.array(diffs, dtype=float)


def _align_factors(
    days: Sequence[str],
    returns: Sequence[float] | np.ndarray,
    factors: Mapping[str, Mapping[str, float]],
    rf: Mapping[str, float] | None,
) -> tuple[list[str], list[float], list[list[float]]]:
    """Align portfolio returns with every factor (and optional RF) on shared dates.

    Args:
        days: Trading days for ``returns``.
        returns: Daily portfolio returns.
        factors: Factor return maps keyed by :data:`FACTOR_NAMES`.
        rf: Daily risk-free rate map, or None for zero-cost spreads.

    Returns:
        ``(aligned_days, excess_returns, factor_columns)``.
    """
    aligned_days: list[str] = []
    y: list[float] = []
    cols: list[list[float]] = [[] for _ in FACTOR_NAMES]
    for d, r in zip(days, returns, strict=True):
        if not math.isfinite(r):
            continue
        if rf is not None and d not in rf:
            continue
        if any(d not in factors[name] for name in FACTOR_NAMES):
            continue
        aligned_days.append(d)
        y.append(float(r - rf[d]) if rf is not None else float(r))
        for col, name in zip(cols, FACTOR_NAMES, strict=True):
            col.append(float(factors[name][d]))
    return aligned_days, y, cols


def _scaled_alpha(value: float, se: float, scale: float) -> dict[str, float]:
    """Scale a daily alpha and its HAC standard error by ``scale`` trading days.

    Args:
        value: Daily alpha estimate.
        se: Daily HAC standard error.
        scale: Multiplier (1 for daily, ``hold`` for horizon, 252 for annual).

    Returns:
        Dict with ``value``, ``se``, ``t``, ``p_one`` and ``p_two``.
    """
    t_val = value / se if math.isfinite(se) and se > 0 else math.nan
    return {"value": float(value * scale), "se": float(se * scale), "t": float(t_val),
            "p_one": one_sided(value, se), "p_two": two_sided(value, se)}  # fmt: skip


def factor_regression(
    days: Sequence[str],
    returns: Sequence[float] | np.ndarray,
    factors: Mapping[str, Mapping[str, float]],
    rf: Mapping[str, float] | None,
    hold: int,
    *,
    lags: int | None = None,
) -> dict[str, Any]:
    """Regress daily portfolio returns on FF5 + momentum with Newey–West HAC errors.

    Args:
        days: Trading days for ``returns``, ascending ISO 8601.
        returns: Daily portfolio returns.
        factors: Mapping from factor name in :data:`FACTOR_NAMES` to ``{day: value}``.
        rf: Daily risk-free rate ``{day: value}`` to subtract, or None for zero-cost spreads.
        hold: Holding horizon in trading days, used for implied ``hold``-day alpha.
        lags: Newey–West lag count; None uses
            :func:`open_familyoffice.evaluation.stats.scoring.default_lags`.

    Returns:
        Dictionary of sample counts, Newey–West lag, R-squared, daily/annual/hold alphas,
        and loadings for every factor in :data:`FACTOR_NAMES`.

    Raises:
        ValueError: Fewer aligned days remain than ``len(FACTOR_NAMES) + 2``.
    """
    aligned_days, y, cols = _align_factors(days, returns, factors, rf)
    n = len(y)
    if n <= len(FACTOR_NAMES) + 1:
        raise ValueError(f"need more than {len(FACTOR_NAMES) + 1} aligned days, got {n}")
    used_lags = min(default_lags(n) if lags is None else lags, n - 1)
    estimates, r2 = factor_fit(y, cols, used_lags)
    alpha = estimates[0]
    se_daily = alpha.se if alpha.se is not None else math.nan
    # Assemble per-factor loadings with two-sided HAC tests.
    loadings: dict[str, dict[str, float]] = {}
    for name, est in zip(FACTOR_NAMES, estimates[1:], strict=True):
        se = est.se if est.se is not None else math.nan
        t_val = est.value / se if math.isfinite(se) and se > 0 else math.nan
        loadings[name] = {"value": float(est.value), "se": float(se), "t": float(t_val),
                          "p_two": two_sided(est.value, se)}  # fmt: skip
    return {"n_days": n, "left_out": len(days) - n, "lags": used_lags,
            "span": [aligned_days[0], aligned_days[-1]], "r2": float(r2),
            "mean_daily": float(np.mean(y)),
            "alpha_daily": _scaled_alpha(alpha.value, se_daily, 1.0),
            "alpha_annual": _scaled_alpha(alpha.value, se_daily, TRADING_DAYS_PER_YEAR),
            "alpha_hold": _scaled_alpha(alpha.value, se_daily, hold),
            "loadings": loadings}  # fmt: skip


def iso_week_grid(first_day: str, last_day: str) -> list[str]:
    """Contiguous chronological list of ISO weeks from ``first_day`` through ``last_day``.

    Args:
        first_day: Earliest ISO 8601 date string.
        last_day: Latest ISO 8601 date string.

    Returns:
        Ascending list of unique ``YYYY-Www`` week labels with no skipped calendar weeks.
    """
    d0 = date.fromisoformat(first_day[:10])
    d1 = date.fromisoformat(last_day[:10])
    monday0 = d0 - timedelta(days=d0.weekday())
    monday1 = d1 - timedelta(days=d1.weekday())
    weeks: list[str] = []
    cur = monday0
    while cur <= monday1:
        y, w, _ = cur.isocalendar()
        weeks.append(f"{y}-W{w:02d}")
        cur += timedelta(days=7)
    return weeks


def _weekly_totals(
    kept: Sequence[cb.Event],
    returns: np.ndarray,
    weights: np.ndarray,
    index: Mapping[str, int],
) -> tuple[np.ndarray, np.ndarray]:
    """Sum weighted returns and weights by filing week on a fixed grid.

    Args:
        kept: Kept events.
        returns: Event abnormal returns.
        weights: Event weights.
        index: Mapping from ISO week string to grid index.

    Returns:
        ``(num, den)`` arrays of length ``len(index)``.
    """
    num = np.zeros(len(index), dtype=float)
    den = np.zeros(len(index), dtype=float)
    for e, r, w in zip(kept, returns, weights, strict=True):
        g = index[cb.week(e.filed)]
        num[g] += float(w * r)
        den[g] += float(w)
    return num, den


def _bootstrap_summary(
    diff: float,
    boot_a: np.ndarray,
    boot_b: np.ndarray,
) -> dict[str, Any]:
    """Summarise paired bootstrap draws of ``boot_a - boot_b``.

    Args:
        diff: Observed mean difference.
        boot_a: Bootstrapped means for side ``a``.
        boot_b: Bootstrapped means for side ``b``.

    Returns:
        Bootstrap SE, p-values, 95% CI, side SEs and correlation.
    """
    boot_diff = boot_a - boot_b
    se = float(np.std(boot_diff, ddof=1))
    se_a = float(np.std(boot_a, ddof=1))
    se_b = float(np.std(boot_b, ddof=1))
    corr = float(np.corrcoef(boot_a, boot_b)[0, 1]) if se_a > 0 and se_b > 0 else math.nan
    centered = np.abs(boot_diff - float(np.mean(boot_diff)))
    p_boot = float((1 + np.sum(centered >= abs(diff))) / (1 + len(boot_diff)))
    lo, hi = np.quantile(boot_diff, [0.025, 0.975])
    return {"reps": int(len(boot_diff)), "se": se, "p": two_sided(diff, se), "p_boot": p_boot,
            "ci95": [float(lo), float(hi)], "se_a": se_a, "se_b": se_b, "corr": corr}  # fmt: skip


def overlap_difference(
    returns: cb.Returns,
    side_a: Sequence[cb.Event],
    side_b: Sequence[cb.Event],
    weight: str,
    *,
    block: int,
    reps: int = BOOTSTRAP_REPS,
    seed: int = cb.SEED,
) -> dict[str, Any]:
    """Paired circular block bootstrap over filing weeks for ``mean(a) - mean(b)``.

    Resamples contiguous blocks of ISO filing weeks jointly for both sides so shared filing
    weeks and multi-week holding overlap enter the standard error directly.

    Args:
        returns: Pre-computed event abnormal returns at one hold.
        side_a: Events on the first side (for example, purchases).
        side_b: Events on the second side (for example, sales).
        weight: One of :data:`congress_buys.WEIGHTS`.
        block: Circular block length in calendar weeks.
        reps: Number of bootstrap draws.
        seed: Random seed for :func:`open_familyoffice.evaluation.stats.bootstrap.circular_batch`.

    Returns:
        Point estimate, paired block-bootstrap SE, normal and bootstrap two-sided p-values,
        95% percentile CI, buy/sell bootstrap correlation, and the independent-samples baseline.

    Raises:
        ValueError: Either side has no priced events.
    """
    kept_a, r_a = returns.of(side_a)
    kept_b, r_b = returns.of(side_b)
    if not kept_a or not kept_b:
        raise ValueError("both sides must have at least one priced event")
    w_a, w_b = cb.weights(kept_a, weight), cb.weights(kept_b, weight)
    mean_a, mean_b = float((w_a @ r_a) / w_a.sum()), float((w_b @ r_b) / w_b.sum())
    diff = mean_a - mean_b
    # Compute the independent-samples baseline from Table 1 for direct comparison.
    indep = cb.difference(cb.side(returns, side_a, weight), cb.side(returns, side_b, weight))
    grid = iso_week_grid(
        min(kept_a[0].filed, kept_b[0].filed), max(kept_a[-1].filed, kept_b[-1].filed)
    )
    index = {w: i for i, w in enumerate(grid)}
    num_a, den_a = _weekly_totals(kept_a, r_a, w_a, index)
    num_b, den_b = _weekly_totals(kept_b, r_b, w_b, index)

    used_block = max(1, min(block, len(grid)))
    idx = circular_batch(len(grid), used_block, reps, random.Random(seed))
    den_a_boot, den_b_boot = den_a[idx].sum(axis=1), den_b[idx].sum(axis=1)
    valid = (den_a_boot > 0) & (den_b_boot > 0)
    boot_a = num_a[idx[valid]].sum(axis=1) / den_a_boot[valid]
    boot_b = num_b[idx[valid]].sum(axis=1) / den_b_boot[valid]
    return {"n_a": len(kept_a), "n_b": len(kept_b), "weeks": len(grid), "block": used_block,
            "mean_a": mean_a, "mean_b": mean_b, "mean": diff,
            **_bootstrap_summary(diff, boot_a, boot_b),
            "indep_se": float(indep["se"]), "indep_p": float(indep["p"])}  # fmt: skip
