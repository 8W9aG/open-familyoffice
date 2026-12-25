"""Core retirement-rule evaluators and metrics for ``scripts/retirement_rules_study.py``."""

from __future__ import annotations

import math
import statistics
from typing import Any

from open_familyoffice.autocorrelation import MAX_RHO
from open_familyoffice.evaluation.stats.metrics import psr_from
from open_familyoffice.sizing.sprt import LOWER, MIN_OBS, llr_from_stats

PSR_FLOOR = 0.05
CHECKS_PER_YEAR = 12
RULES = ("DD-1.5x", "DD-3.0x", "PSR-break", "PSR-zero", "SPRT", "Reset-SPRT")


def max_drawdown(returns: list[float]) -> float:
    """Compute peak-to-trough maximum drawdown of a simple return series.

    Args:
        returns: Chronological sequence of simple period returns.

    Returns:
        Maximum fractional peak-to-trough loss in ``[0, 1]``.
    """
    eq, peak, mdd = 1.0, 1.0, 0.0
    for r in returns:
        eq *= 1.0 + r
        peak = max(peak, eq)
        if peak > 0.0:
            mdd = max(mdd, 1.0 - eq / peak)
    return mdd


def annual_sharpe(excess: list[float], per_year: float) -> float | None:
    """Compute annualised Sharpe ratio from excess returns.

    Args:
        excess: Chronological sequence of excess period returns.
        per_year: Number of return periods per calendar year.

    Returns:
        Annualised Sharpe ratio, or ``None`` if variance is zero or fewer than 2 bars.
    """
    if len(excess) < 2:
        return None
    sd = statistics.stdev(excess)
    return None if sd <= 0.0 else (statistics.fmean(excess) / sd) * math.sqrt(per_year)


def wilson(hits: int, total: int) -> list[float]:
    """Return the 95% Wilson score interval for a binomial proportion.

    Args:
        hits: Number of positive outcomes.
        total: Total number of trials.

    Returns:
        Two-element list ``[low, high]`` rounded to four decimals.
    """
    if total == 0:
        return [0.0, 0.0]
    p, z = hits / total, 1.959963984540054
    denom = 1.0 + z * z / total
    centre = (p + z * z / (2.0 * total)) / denom
    half = z * math.sqrt(p * (1.0 - p) / total + z * z / (4.0 * total * total)) / denom
    return [round(max(0.0, centre - half), 4), round(min(1.0, centre + half), 4)]


def first_dd_flag(returns: list[float], threshold: float) -> int | None:
    """Return the first index where peak-to-trough drawdown reaches ``threshold``.

    Args:
        returns: Chronological sequence of simple period returns.
        threshold: Fractional drawdown threshold in ``(0, 1)``.

    Returns:
        Zero-based bar index of the first breach, or ``None`` if never breached.
    """
    if threshold >= 1.0:
        return None
    eq, peak = 1.0, 1.0
    for idx, r in enumerate(returns):
        eq *= 1.0 + r
        peak = max(peak, eq)
        if peak > 0.0 and (1.0 - eq / peak) >= threshold:
            return idx
    return None


def _check_indices(n: int, per_year: float) -> list[int]:
    """Return monthly check indices starting at or after ``MIN_OBS``.

    Args:
        n: Total number of forward bars.
        per_year: Number of return periods per calendar year.

    Returns:
        Sorted list of zero-based bar indices where statistical checks run.
    """
    step = max(1, round(per_year / CHECKS_PER_YEAR))
    return [i for i in range(step - 1, n, step) if (i + 1) >= MIN_OBS]


def _fast_psr(
    n: int,
    s1: float,
    s2: float,
    s3: float,
    s4: float,
    sxy: float,
    first: float,
    last: float,
    threshold: float,
) -> float | None:
    """Compute exact 2026 AR(1) PSR in O(1) from running power sums and lag-1 sum.

    Args:
        n: Number of observations so far.
        s1: Running sum of excess returns.
        s2: Running sum of squared excess returns.
        s3: Running sum of cubed excess returns.
        s4: Running sum of fourth-power excess returns.
        sxy: Running sum of adjacent products ``r_t * r_{t-1}``.
        first: First excess return in the series.
        last: Latest excess return in the series.
        threshold: Per-period benchmark Sharpe ratio.

    Returns:
        Probabilistic Sharpe ratio in ``[0, 1]``, or ``None`` if degenerate.
    """
    mean = s1 / n
    m2 = s2 / n - mean * mean
    if m2 <= 1e-24:
        return None
    sd_sample = math.sqrt(m2 * n / (n - 1))
    sr = mean / sd_sample
    m3 = s3 / n - 3.0 * mean * (s2 / n) + 2.0 * mean**3
    m4 = s4 / n - 4.0 * mean * (s3 / n) + 6.0 * mean * mean * (s2 / n) - 3.0 * mean**4
    skew = m3 / (m2**1.5)
    kurt = m4 / (m2 * m2)
    cov_num = sxy - mean * (2.0 * s1 - first - last) + (n - 1) * mean * mean
    den = n * m2
    rho = max(-MAX_RHO, min(MAX_RHO, cov_num / den)) if den > 0.0 else 0.0
    try:
        return psr_from(sr, n, skew, kurt, threshold, rho)
    except ValueError:
        return None


def first_stat_flags(  # long-function: runs 4 statistical rules in one O(T) pass
    excess: list[float], per_year: float, planned_sr: float
) -> dict[str, int | None]:
    """Run PSR-break, PSR-zero, SPRT, and Reset-SPRT on one forward excess-return series.

    Args:
        excess: Chronological sequence of forward excess returns.
        per_year: Number of return periods per calendar year.
        planned_sr: Planned live annualised Sharpe ratio under ``H_1``.

    Returns:
        Mapping from statistical rule name to first trigger index (or ``None``).
    """
    checks = _check_indices(len(excess), per_year)
    sr_plan_per_bar = planned_sr / math.sqrt(per_year)
    flags: dict[str, int | None] = {
        "PSR-break": None,
        "PSR-zero": None,
        "SPRT": None,
        "Reset-SPRT": None,
    }
    # Step 1: track running power sums for O(1) SPRT, Reset-SPRT, and exact AR(1) PSR.
    s1 = s2 = s3 = s4 = sxy = 0.0
    prev_llr = cusum = 0.0
    prev_r = 0.0
    first_r = excess[0] if excess else 0.0
    check_set = set(checks)
    for idx, r in enumerate(excess):
        r2 = r * r
        s1 += r
        s2 += r2
        s3 += r2 * r
        s4 += r2 * r2
        if idx > 0:
            sxy += r * prev_r
        prev_r = r
        if idx not in check_set:
            continue
        n = idx + 1
        # Step 2: evaluate SPRT and Reset-SPRT at this monthly check.
        llr = llr_from_stats(n, s1, s2, planned_sr, per_year)
        cusum = min(0.0, cusum + (llr - prev_llr))
        prev_llr = llr
        if flags["SPRT"] is None and llr <= LOWER:
            flags["SPRT"] = idx
        if flags["Reset-SPRT"] is None and cusum <= LOWER:
            flags["Reset-SPRT"] = idx
        # Step 3: evaluate 2026 non-normal AR(1) PSR floors at this monthly check.
        if flags["PSR-break"] is None:
            p_val = _fast_psr(n, s1, s2, s3, s4, sxy, first_r, r, sr_plan_per_bar)
            if p_val is not None and p_val <= PSR_FLOOR:
                flags["PSR-break"] = idx
        if flags["PSR-zero"] is None:
            p_val = _fast_psr(n, s1, s2, s3, s4, sxy, first_r, r, 0.0)
            if p_val is not None and p_val <= PSR_FLOOR:
                flags["PSR-zero"] = idx
    return flags


def eval_path(  # long-function: computes rule flags and post-flag outcomes
    rets: list[float],
    bills: list[float],
    per_year: float,
    dd_bt: float,
    sr_bt: float,
    plan_mult: float = 0.5,
) -> dict[str, dict[str, Any]]:
    """Evaluate all six retirement rules on one forward return path.

    Args:
        rets: Chronological forward net returns.
        bills: Matched risk-free bill returns per bar.
        per_year: Number of return periods per calendar year.
        dd_bt: Backtest maximum drawdown in ``(0, 1)``.
        sr_bt: Backtest annualised Sharpe ratio.
        plan_mult: Planned decay multiplier applied to ``sr_bt``.

    Returns:
        Mapping from each rule name to its trigger, recovery, and stopped-path metrics.
    """
    excess = [r - rf for r, rf in zip(rets, bills, strict=True)]
    planned_sr = max(0.05, sr_bt * plan_mult)
    # Step 1: find first trigger index for drawdown and statistical rules.
    idx_map: dict[str, int | None] = {
        "DD-1.5x": first_dd_flag(rets, 1.5 * dd_bt),
        "DD-3.0x": first_dd_flag(rets, 3.0 * dd_bt),
    }
    idx_map.update(first_stat_flags(excess, per_year, planned_sr))
    # Step 2: compute full equity curve so post-flag recovery and stopped metrics are exact.
    eq = [1.0]
    for r in rets:
        eq.append(eq[-1] * (1.0 + r))
    full_mdd = max_drawdown(rets)
    out: dict[str, dict[str, Any]] = {}
    for rule, fidx in idx_map.items():
        if fidx is None:
            out[rule] = {
                "flagged": False,
                "years": None,
                "recovered_hwm": False,
                "recovered_pos_sr": False,
                "post_sufficient": False,
                "stopped_sr": annual_sharpe(excess, per_year),
                "stopped_mdd": full_mdd,
            }
            continue
        # Step 3: measure post-flag recovery (new high-water mark and positive post-flag Sharpe).
        peak_at_flag = max(eq[: fidx + 2])
        rem_eq = eq[fidx + 2 :]
        recovered_hwm = any(v >= peak_at_flag for v in rem_eq)
        rem_excess = excess[fidx + 1 :]
        post_sufficient = len(rem_excess) >= round(per_year)
        post_sr = annual_sharpe(rem_excess, per_year) if post_sufficient else None
        stopped_rets = rets[: fidx + 1] + bills[fidx + 1 :]
        stopped_excess = excess[: fidx + 1] + [0.0] * (len(excess) - fidx - 1)
        out[rule] = {
            "flagged": True,
            "years": (fidx + 1) / per_year,
            "recovered_hwm": recovered_hwm,
            "recovered_pos_sr": bool(post_sr is not None and post_sr > 0.0),
            "post_sufficient": post_sufficient,
            "stopped_sr": annual_sharpe(stopped_excess, per_year),
            "stopped_mdd": max_drawdown(stopped_rets),
        }
    return out
