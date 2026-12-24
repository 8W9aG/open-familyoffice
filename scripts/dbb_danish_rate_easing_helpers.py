"""Statistical helpers for the ``dbb-danish-rate-easing`` empirical study."""

from __future__ import annotations

import math
from statistics import NormalDist

import numpy as np
import studentised_gap

from open_familyoffice.evaluation.stats import metrics


def newey_west_t(values: np.ndarray, lags: int = 5) -> float:
    """Compute the Newey-West HAC t-statistic for a zero mean.

    Args:
        values: Sample return or difference series.
        lags: Number of Bartlett-weighted autocovariance lags.
    """
    n = len(values)
    if n < 2:
        return 0.0
    # Subtract the sample mean before accumulating lagged autocovariances.
    mean = float(np.mean(values))
    centered = values - mean
    gamma0 = float(np.dot(centered, centered) / n)
    long_run = gamma0
    for lag in range(1, min(lags, n - 1) + 1):
        weight = 1.0 - lag / (lags + 1.0)
        cov = float(np.dot(centered[lag:], centered[:-lag]) / n)
        long_run += 2.0 * weight * cov
    if long_run <= 0.0:
        return 0.0
    return mean / math.sqrt(long_run / n)


def series_stats(
    returns: np.ndarray,
    bills: np.ndarray,
    ann: float = 252.0,
) -> dict[str, float]:
    """Compute return, volatility, Sharpe, Sortino, and drawdown metrics.

    Args:
        returns: Period return series.
        bills: Matched risk-free bill return series.
        ann: Number of periods per year.
    """
    n = len(returns)
    excess = returns - bills
    # Compound cumulative wealth to compute CAGR and peak-to-trough drawdown.
    wealth = np.cumprod(1.0 + returns)
    total = float(wealth[-1] - 1.0)
    years = n / ann
    cagr = (1.0 + total) ** (1.0 / years) - 1.0 if 1.0 + total > 0 else -1.0
    vol = float(np.std(returns, ddof=1) * math.sqrt(ann))
    ex_std = float(np.std(excess, ddof=1))
    mean_ex = float(np.mean(excess))
    sr_daily = mean_ex / ex_std if ex_std > 0 else 0.0
    sr_naive = sr_daily * math.sqrt(ann)
    ex_list = excess.tolist()
    sr_lo = sr_daily * float(metrics.annual(ex_list, ann)) if ex_std > 0 else 0.0
    downside = excess[excess < 0.0]
    down_std = float(np.sqrt(np.mean(downside**2))) if len(downside) else 0.0
    sortino = (mean_ex / down_std) * math.sqrt(ann) if down_std > 0 else 0.0
    peaks = np.maximum.accumulate(np.concatenate([[1.0], wealth]))[1:]
    mdd = float(np.min(wealth / peaks - 1.0))
    return {
        "n": float(n),
        "total": total,
        "ending_wealth": float(wealth[-1]),
        "cagr": cagr,
        "vol": vol,
        "mean_ex_ann": mean_ex * ann,
        "sr_daily": sr_daily,
        "sr_naive": sr_naive,
        "sr_lo": sr_lo,
        "sortino": sortino,
        "max_drawdown": mdd,
    }


def block_bootstrap_sr_diff(
    ex_a: np.ndarray,
    ex_b: np.ndarray,
    block: int = 63,
    draws: int = 5000,
    seed: int = 0,
    ann: float = 252.0,
) -> dict[str, float]:
    """Run a paired circular block bootstrap for a Sharpe ratio difference.

    Args:
        ex_a: First excess-return series.
        ex_b: Second excess-return series.
        block: Circular block length in periods.
        draws: Number of bootstrap replicates.
        seed: Random generator seed.
        ann: Number of periods per year.

    Returns:
        The difference, its 95% percentile interval, the share of draws at or below zero, the
        spread of the draws, and the two-sided p-value of Ledoit and Wolf's studentised test
        in the same blocks (#4022).
    """
    rng = np.random.default_rng(seed)
    m = len(ex_a)
    n_blocks = math.ceil(m / block)
    # Sample shared circular block indices so both series stay paired.
    starts = rng.integers(0, m, size=(draws, n_blocks))
    offsets = np.arange(block)
    idx = (starts[:, :, None] + offsets[None, None, :]).reshape(draws, -1)[:, :m] % m
    aa = ex_a[idx]
    bb = ex_b[idx]
    sra = (aa.mean(axis=1) / aa.std(axis=1, ddof=1)) * math.sqrt(ann)
    srb = (bb.mean(axis=1) / bb.std(axis=1, ddof=1)) * math.sqrt(ann)
    diffs = sra - srb
    obs = (
        float(ex_a.mean() / ex_a.std(ddof=1)) - float(ex_b.mean() / ex_b.std(ddof=1))
    ) * math.sqrt(ann)
    lo, hi = np.percentile(diffs, [2.5, 97.5])
    return {
        "obs_diff": obs,
        "ci_low": float(lo),
        "ci_high": float(hi),
        "p_le_zero": float(np.mean(diffs <= 0.0)),
        "se": float(np.std(diffs, ddof=1)),
        "p_studentised": studentised_gap.p_value(ex_a, ex_b, block),
    }


def monthly_aggregate(
    dates: list[str],
    r_strat: np.ndarray,
    r_bh: np.ndarray,
    bills: np.ndarray,
    in_mkt: np.ndarray,
) -> dict[str, object]:
    """Aggregate daily returns and gate state to calendar months.

    Args:
        dates: ISO date strings for each daily bar.
        r_strat: Daily strategy net returns.
        r_bh: Daily benchmark returns.
        bills: Daily Treasury bill returns.
        in_mkt: Boolean array marking in-market days.
    """
    buckets: dict[str, list[int]] = {}
    for idx, dt in enumerate(dates):
        buckets.setdefault(dt[:7], []).append(idx)
    months = sorted(buckets.keys())
    # Compound each calendar month's daily returns and classify gate state.
    m_strat = np.array([np.prod(1.0 + r_strat[buckets[ym]]) - 1.0 for ym in months])
    m_bh = np.array([np.prod(1.0 + r_bh[buckets[ym]]) - 1.0 for ym in months])
    m_bill = np.array([np.prod(1.0 + bills[buckets[ym]]) - 1.0 for ym in months])
    m_in = np.array([float(np.mean(in_mkt[buckets[ym]])) > 0.5 for ym in months])
    return {
        "months": months,
        "strat": m_strat,
        "bh": m_bh,
        "bill": m_bill,
        "in_mkt": m_in,
    }


def placebo_monthly(  # long-function: computes permutation and shift distributions together
    ex_bh_m: np.ndarray,
    in_m: np.ndarray,
    draws: int = 2000,
    seed: int = 1,
) -> dict[str, object]:
    """Test a monthly gate against random permutations and circular shifts.

    Args:
        ex_bh_m: Monthly benchmark excess returns over bills.
        in_m: Boolean array marking in-market months.
        draws: Number of random permutations.
        seed: Random generator seed.
    """

    def _sr(mask: np.ndarray) -> float:
        """Compute monthly Sharpe for a boolean gate mask.

        Args:
            mask: Boolean array selecting active months.
        """
        gated = np.where(mask, ex_bh_m, 0.0)
        sd = float(np.std(gated, ddof=1))
        return float(np.mean(gated) / sd * math.sqrt(12.0)) if sd > 0 else 0.0

    # Measure in-market versus out-of-market excess returns and Welch t.
    in_vals = ex_bh_m[in_m]
    out_vals = ex_bh_m[~in_m]
    obs_sr = _sr(in_m)
    obs_gap = float(np.mean(in_vals) - np.mean(out_vals))
    se_gap = math.sqrt(
        float(np.var(in_vals, ddof=1)) / len(in_vals)
        + float(np.var(out_vals, ddof=1)) / len(out_vals)
    )
    welch_t = obs_gap / se_gap if se_gap > 0 else 0.0

    rng = np.random.default_rng(seed)
    perm_srs = np.empty(draws, dtype=float)
    perm_gaps = np.empty(draws, dtype=float)
    for i in range(draws):
        perm = rng.permutation(in_m)
        perm_srs[i] = _sr(perm)
        perm_gaps[i] = float(np.mean(ex_bh_m[perm]) - np.mean(ex_bh_m[~perm]))

    k = len(in_m)
    shift_srs = np.array([_sr(np.roll(in_m, s)) for s in range(1, k)], dtype=float)
    shift_gaps = np.array(
        [
            float(np.mean(ex_bh_m[np.roll(in_m, s)]) - np.mean(ex_bh_m[~np.roll(in_m, s)]))
            for s in range(1, k)
        ],
        dtype=float,
    )
    return {
        "n_months": int(k),
        "n_in": int(np.sum(in_m)),
        "n_out": int(np.sum(~in_m)),
        "mean_in_ex": float(np.mean(in_vals)),
        "median_in_ex": float(np.median(in_vals)),
        "mean_out_ex": float(np.mean(out_vals)),
        "median_out_ex": float(np.median(out_vals)),
        "obs_gap_ex": obs_gap,
        "welch_t_ex": welch_t,
        "obs_sr": obs_sr,
        "perm_sr_median": float(np.median(perm_srs)),
        "perm_sr_p95": float(np.percentile(perm_srs, 95.0)),
        "perm_sr_p": float(np.mean(perm_srs >= obs_sr)),
        "perm_gap_p": float(np.mean(perm_gaps >= obs_gap)),
        "shift_sr_ge": int(np.sum(shift_srs >= obs_sr)),
        "shift_sr_max": float(np.max(shift_srs)),
        "shift_sr_p": float((int(np.sum(shift_srs >= obs_sr)) + 1) / k),
        "shift_gap_ge": int(np.sum(shift_gaps >= obs_gap)),
        "shift_gap_p": float((int(np.sum(shift_gaps >= obs_gap)) + 1) / k),
        "n_shifts": int(k - 1),
        "perm_srs_list": perm_srs.tolist(),
        "shift_srs_list": shift_srs.tolist(),
    }


def paper_trading_years(
    sr_annual: float,
    alpha: float = 0.05,
    power: float = 0.80,
    paired_corr: float | None = None,
) -> float:
    """Compute required years at given power for a Sharpe or paired gap.

    Args:
        sr_annual: Target annualised Sharpe ratio or paired Sharpe lead.
        alpha: One-sided significance level.
        power: Target statistical power.
        paired_corr: Correlation between strategy and benchmark excess returns.
    """
    z_a = NormalDist().inv_cdf(1.0 - alpha)
    z_b = NormalDist().inv_cdf(power)
    if sr_annual <= 0.0:
        return math.inf
    factor = 2.0 * (1.0 - paired_corr) if paired_corr is not None else 1.0
    return float(((z_a + z_b) ** 2) * factor / (sr_annual**2))


def build_trades_and_spells(  # long-function: records in-market trades and out-of-market spells
    dates: list[str],
    r_strat: np.ndarray,
    r_bh: np.ndarray,
    bills: np.ndarray,
    trades: list[list[int]],
) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    """Build per-trade and out-of-market spell records.

    Args:
        dates: ISO date strings for each daily bar.
        r_strat: Daily strategy net returns.
        r_bh: Daily benchmark returns.
        bills: Daily Treasury bill returns.
        trades: Inclusive [start, end] index pairs for each trade.
    """
    trade_rows: list[dict[str, object]] = []
    spell_rows: list[dict[str, object]] = []
    n = len(dates)
    # Record every inclusive in-market trade from the backtest JSON.
    for idx, (start, end) in enumerate(trades, 1):
        sl = slice(start, end + 1)
        era = (
            "post"
            if dates[start] >= "2020-01-01"
            else ("span" if dates[end] >= "2020-01-01" else "pre")
        )
        trade_rows.append(
            {
                "kind": "trade",
                "trade_num": idx,
                "era": era,
                "start": dates[start],
                "end": dates[end],
                "days": int(end - start + 1),
                "rule_return": float(np.prod(1.0 + r_strat[sl]) - 1.0),
                "dbb_return": float(np.prod(1.0 + r_bh[sl]) - 1.0),
                "bill_return": float(np.prod(1.0 + bills[sl]) - 1.0),
            }
        )
    prev = 0
    spell_idx = 0
    for start, end in trades:
        if start > prev:
            spell_idx += 1
            sl = slice(prev, start)
            era = (
                "post"
                if dates[prev] >= "2020-01-01"
                else ("span" if dates[start - 1] >= "2020-01-01" else "pre")
            )
            bh_r = float(np.prod(1.0 + r_bh[sl]) - 1.0)
            bl_r = float(np.prod(1.0 + bills[sl]) - 1.0)
            spell_rows.append(
                {
                    "kind": "out_spell",
                    "spell_num": spell_idx,
                    "era": era,
                    "start": dates[prev],
                    "end": dates[start - 1],
                    "days": int(start - prev),
                    "dbb_return": bh_r,
                    "bill_return": bl_r,
                    "avoided": bl_r - bh_r,
                }
            )
        prev = end + 1
    if prev < n:
        spell_idx += 1
        sl = slice(prev, n)
        bh_r = float(np.prod(1.0 + r_bh[sl]) - 1.0)
        bl_r = float(np.prod(1.0 + bills[sl]) - 1.0)
        spell_rows.append(
            {
                "kind": "out_spell",
                "spell_num": spell_idx,
                "era": "post",
                "start": dates[prev],
                "end": dates[n - 1],
                "days": int(n - prev),
                "dbb_return": bh_r,
                "bill_return": bl_r,
                "avoided": bl_r - bh_r,
            }
        )
    return trade_rows, spell_rows
