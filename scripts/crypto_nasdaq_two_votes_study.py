"""Reproducible analysis for the crypto-nasdaq-trend-two-votes unit paper (#2989).

Reads the recorded backtests for ``crypto-nasdaq-trend-two-votes`` and
``crypto-nasdaq-trend``. Writes structured metrics to
``papers/crypto-nasdaq-trend-two-votes/results.jsonl``.
"""

from __future__ import annotations

import json
import math
import random
from pathlib import Path
from typing import Any

import numpy as np

from open_familyoffice.evaluation.stats.bootstrap import circular_batch
from open_familyoffice.evaluation.stats.metrics import dsr, psr
from open_familyoffice.evaluation.stats.selection import _lrv_root
from open_familyoffice.evaluation.verdict import alphas

ROOT = Path(__file__).resolve().parent.parent
CHILD_BT = ROOT / "backtests" / "crypto-nasdaq-trend-two-votes.json"
PARENT_BT = ROOT / "backtests" / "crypto-nasdaq-trend.json"
OUT = ROOT / "papers" / "crypto-nasdaq-trend-two-votes" / "results.jsonl"

PPY = 365.25
IYER_SPLIT = "2022-01-11"
Z_ALPHA = 1.6448536269514722
Z_POWER = 0.8416212335729143
POWER_CONST = (Z_ALPHA + Z_POWER) ** 2


def _series_stats(r: np.ndarray, rf: np.ndarray, ppy: float = PPY) -> dict[str, float]:
    """Compute annualized return, volatility, Sharpe over bills, and max drawdown.

    Args:
        r: Simple periodic return array.
        rf: Risk-free bill return array.
        ppy: Periods per year for annualization.

    Returns:
        Summary statistics dictionary for the return series.
    """
    w = np.cumprod(1.0 + r)
    yrs = len(r) / ppy
    cagr = float(w[-1] ** (1.0 / yrs) - 1.0)
    ex = r - rf
    mu = float(np.mean(ex))
    sd = float(np.std(ex, ddof=1))
    sr_p = mu / sd if sd > 0.0 else 0.0
    # Prepend initial wealth 1.0 so an opening loss counts toward max drawdown.
    peak = np.maximum.accumulate(np.concatenate([[1.0], w]))
    mdd = float(np.min(np.concatenate([[1.0], w]) / peak - 1.0))
    ac1 = float(np.corrcoef(ex[:-1], ex[1:])[0, 1]) if len(ex) > 2 else 0.0
    return {
        "n": int(len(r)),
        "total": float(w[-1] - 1.0),
        "cagr": cagr,
        "vol": sd * math.sqrt(ppy),
        "sr_period": sr_p,
        "sr_ann": sr_p * math.sqrt(ppy),
        "mdd": mdd,
        "ac1": ac1,
    }


def _stepm_detail(d_arr: np.ndarray, block: int, lags: int, reps: int, seed: int) -> dict[str, Any]:
    """Compute studentized StepM t-statistics, critical values, and FWER p-values.

    Args:
        d_arr: Alpha matrix of shape ``(trials, periods)``.
        block: Circular bootstrap block length.
        lags: Newey-West lag truncation order.
        reps: Number of bootstrap replicates.
        seed: Random seed for block draws.

    Returns:
        Dictionary of t-statistics, cutoffs, p-values, and pass flags.
    """
    m, n = d_arr.shape
    mu = d_arr.mean(axis=1)
    centered = d_arr - mu[:, None]
    err = _lrv_root(centered, lags)
    z = mu / err
    # Process bootstrap replicates in chunks to keep memory bounded and reproducible.
    rng = random.Random(seed)
    dev = np.empty((reps, m))
    for start in range(0, reps, 500):
        cnt = min(500, reps - start)
        idx = circular_batch(n, block, cnt, rng)
        sample = centered[:, idx]
        s_mu = sample.mean(axis=2)
        sample -= s_mu[:, :, None]
        s_err = np.maximum(_lrv_root(sample, lags), 1e-300)
        dev[start : start + cnt] = (s_mu / s_err).T
    mx = dev.max(axis=1)
    root_n = math.sqrt(n)
    q90 = float(np.quantile(mx, 0.90))
    q95 = float(np.quantile(mx, 0.95))
    return {
        "n": int(n),
        "parent_alpha_bp": float(mu[0] * 1e4),
        "child_alpha_bp": float(mu[1] * 1e4),
        "child_alpha_ann": float(mu[1] * PPY),
        "parent_t": float(z[0] * root_n),
        "child_t": float(z[1] * root_n),
        "q90_t": float(q90 * root_n),
        "q95_t": float(q95 * root_n),
        "p_fwer_child": float((mx >= z[1]).mean()),
        "p_fwer_parent": float((mx >= z[0]).mean()),
        "pass_10": bool(z[1] > q90),
        "pass_05": bool(z[1] > q95),
    }


def _paired_sharpe_bootstrap(
    r1: np.ndarray,
    r2: np.ndarray,
    rf: np.ndarray,
    *,
    ppy: float = PPY,
    block: int = 30,
    reps: int = 5000,
    seed: int = 0,
) -> dict[str, float]:
    """Run paired circular block bootstrap for the annualized Sharpe ratio difference.

    Args:
        r1: First strategy return series.
        r2: Comparison return series.
        rf: Risk-free bill return series.
        ppy: Periods per year for annualization.
        block: Circular bootstrap block length.
        reps: Number of bootstrap replicates.
        seed: Random seed for block draws.

    Returns:
        Dictionary with Sharpe difference, SE, 95% interval, and tail share.
    """
    e1 = r1 - rf
    e2 = r2 - rf
    n = len(e1)
    sr1 = float(np.mean(e1) / np.std(e1, ddof=1)) * math.sqrt(ppy)
    sr2 = float(np.mean(e2) / np.std(e2, ddof=1)) * math.sqrt(ppy)
    diff = sr1 - sr2
    # Resample both excess-return series with identical block indices to preserve correlation.
    rng = random.Random(seed)
    diffs = np.empty(reps)
    for start in range(0, reps, 500):
        cnt = min(500, reps - start)
        idx = circular_batch(n, block, cnt, rng)
        s1 = e1[idx]
        s2 = e2[idx]
        d1 = s1.mean(axis=1) / np.maximum(s1.std(axis=1, ddof=1), 1e-12)
        d2 = s2.mean(axis=1) / np.maximum(s2.std(axis=1, ddof=1), 1e-12)
        diffs[start : start + cnt] = (d1 - d2) * math.sqrt(ppy)
    corr = float(np.corrcoef(e1, e2)[0, 1])
    return {
        "sr1": sr1,
        "sr2": sr2,
        "diff": diff,
        "boot_se": float(np.std(diffs, ddof=1)),
        "ci_lo": float(np.quantile(diffs, 0.025)),
        "ci_hi": float(np.quantile(diffs, 0.975)),
        "p_le_zero": float((diffs <= 0.0).mean()),
        "corr": corr,
    }


def _monthly_compound(times: list[str], arr: np.ndarray) -> tuple[list[str], np.ndarray]:
    """Compound daily returns into calendar-month returns.

    Args:
        times: ISO timestamp strings for each daily bar.
        arr: Daily simple return array.

    Returns:
        Tuple of ``YYYY-MM`` month labels and compounded monthly returns.
    """
    months: list[str] = []
    vals: list[float] = []
    cur = times[0][:7]
    acc = 1.0
    for t, v in zip(times, arr, strict=True):
        ym = t[:7]
        if ym != cur:
            months.append(cur)
            vals.append(acc - 1.0)
            cur = ym
            acc = 1.0
        acc *= 1.0 + float(v)
    months.append(cur)
    vals.append(acc - 1.0)
    return months, np.array(vals)


def _stepm_records(  # long-function: assembles six StepM stability perturbation blocks
    times: list[str],
    p_ret: list[float],
    c_ret: list[float],
    b_ret: list[float],
    bills: list[float],
    split_idx: int,
) -> list[dict[str, Any]]:
    """Build all StepM stability records (baseline, end-date, seeds, blocks, LOO, split).

    Args:
        times: Daily bar ISO timestamps.
        p_ret: Parent strategy daily returns.
        c_ret: Child two-votes daily returns.
        b_ret: Monthly-reset 1/N benchmark daily returns.
        bills: Daily Treasury bill returns.
        split_idx: First index strictly after the Iyer (2022) publication date.

    Returns:
        List of JSONL records covering all StepM stability tests.
    """
    rows: list[dict[str, Any]] = []
    n = len(c_ret)
    full_al = np.array(alphas([p_ret, c_ret], b_ret, cash=False, bills=bills))
    # Baseline with 10,000 replicates and harness 1,000-rep seed-0 match.
    for kind, reps in (("stepm_baseline", 10000), ("stepm_harness", 1000)):
        d = _stepm_detail(full_al, 5, 5, reps, 0)
        rows.append({"kind": kind, "reps": reps, "block": 5, "lags": 5, **d})
    # End-date sensitivity over the last 15 days at the harness setting.
    for k in range(15):
        sub = np.array(
            alphas(
                [p_ret[: n - k], c_ret[: n - k]], b_ret[: n - k], cash=False, bills=bills[: n - k]
            )
        )
        d = _stepm_detail(sub, 5, 5, 1000, 0)
        rows.append({"kind": "stepm_end_date", "drop_days": k, "end": times[n - 1 - k][:10], **d})
    # Seed sensitivity across 50 seeds at the harness setting (reps=1000).
    res_50 = [_stepm_detail(full_al, 5, 5, 1000, s) for s in range(50)]
    pvals = [r["p_fwer_child"] for r in res_50]
    rows.append(
        {
            "kind": "stepm_seeds",
            "seeds": 50,
            "reps": 1000,
            "pass_10": sum(int(r["pass_10"]) for r in res_50),
            "pass_05": sum(int(r["pass_05"]) for r in res_50),
            "p_min": float(min(pvals)),
            "p_median": float(np.median(pvals)),
            "p_max": float(max(pvals)),
        }
    )
    # Block-length and Newey-West lag sensitivity.
    for blk, lg in ((1, 0), (5, 5), (10, 10), (20, 20), (30, 30), (60, 30)):
        d = _stepm_detail(full_al, blk, lg, 5000, 0)
        rows.append({"kind": "stepm_block", "block": blk, "lags": lg, "reps": 5000, **d})
    # Leave-one-year-out sensitivity.
    for yr in sorted({t[:4] for t in times}):
        keep = [i for i, t in enumerate(times) if t[:4] != yr]
        sub = np.array(
            alphas(
                [[p_ret[i] for i in keep], [c_ret[i] for i in keep]],
                [b_ret[i] for i in keep],
                cash=False,
                bills=[bills[i] for i in keep],
            )
        )
        rows.append(
            {"kind": "stepm_loo_year", "dropped_year": yr, **_stepm_detail(sub, 5, 5, 3000, 0)}
        )
    # Pre- vs post-Iyer split.
    for label, sl in (("pre_iyer", slice(0, split_idx)), ("post_iyer", slice(split_idx, n))):
        sub = np.array(alphas([p_ret[sl], c_ret[sl]], b_ret[sl], cash=False, bills=bills[sl]))
        rows.append({"kind": "stepm_split", "era": label, **_stepm_detail(sub, 5, 5, 5000, 0)})
    return rows


def _matched_and_yearly_records(  # long-function: builds matched-risk, era, yearly, and path rows
    times: list[str],
    c_ret: np.ndarray,
    p_ret: np.ndarray,
    b_ret: np.ndarray,
    bills: np.ndarray,
    mean_exp: float,
    beta_b: float,
    split_idx: int,
) -> list[dict[str, Any]]:
    """Build matched-risk, era, yearly, monthly, bootstrap, and path records.

    Args:
        times: Daily bar ISO timestamps.
        c_ret: Child two-votes daily returns.
        p_ret: Parent strategy daily returns.
        b_ret: Monthly-reset 1/N benchmark daily returns.
        bills: Daily Treasury bill returns.
        mean_exp: Mean gross exposure of the two-votes strategy.
        beta_b: Benchmark beta of the two-votes strategy.
        split_idx: First index strictly after the Iyer (2022) publication date.

    Returns:
        List of JSONL records for matched-risk, era, yearly, and path summaries.
    """
    rows: list[dict[str, Any]] = []
    vol_c = float(np.std(c_ret - bills, ddof=1))
    vol_b = float(np.std(b_ret - bills, ddof=1))
    k_down_vol = vol_c / vol_b
    k_up_vol = vol_b / vol_c
    k_up_exp = 1.0 / mean_exp
    # Matched-risk and matched-exposure portfolios over the full 3,939-day span.
    b_exp = mean_exp * b_ret + (1.0 - mean_exp) * bills
    b_beta = beta_b * b_ret + (1.0 - beta_b) * bills
    b_vol = k_down_vol * b_ret + (1.0 - k_down_vol) * bills
    tv_up = bills + k_up_vol * (c_ret - bills)
    portfolios = [
        ("two_votes", "Two-votes (net)", 1.0, 0.0, c_ret),
        ("parent", "Parent QQQ-only (net)", 1.0, 0.0, p_ret),
        ("bench", "Monthly 1/N BTC-ETH", 1.0, 0.0, b_ret),
        ("bench_exp", "Bench at 68.7% exposure", mean_exp, 0.0, b_exp),
        ("bench_beta", "Bench at 0.70 beta", beta_b, 0.0, b_beta),
        ("bench_vol", "Bench at matched vol", k_down_vol, 0.0, b_vol),
        ("tv_vol_0bp", "Two-votes at bench vol (0 bp)", k_up_vol, 0.0, tv_up),
        (
            "tv_vol_150bp",
            "Two-votes at bench vol (150 bp)",
            k_up_vol,
            150.0,
            tv_up - (k_up_vol - 1.0) * (0.015 / PPY),
        ),
        (
            "tv_vol_500bp",
            "Two-votes at bench vol (500 bp)",
            k_up_vol,
            500.0,
            tv_up - (k_up_vol - 1.0) * (0.050 / PPY),
        ),
        (
            "tv_exp_0bp",
            "Two-votes at 100% exposure (0 bp)",
            k_up_exp,
            0.0,
            bills + k_up_exp * (c_ret - bills),
        ),
    ]
    for key, label, scale, spread_bp, series in portfolios:
        st = _series_stats(series, bills)
        rows.append(
            {
                "kind": "portfolio",
                "id": key,
                "label": label,
                "scale": scale,
                "spread_bp": spread_bp,
                **st,
            }
        )
    # Pre- vs post-Iyer performance for key series.
    eras = (
        ("full", slice(None)),
        ("pre_iyer", slice(0, split_idx)),
        ("post_iyer", slice(split_idx, None)),
    )
    era_series = (
        ("two_votes", c_ret),
        ("parent", p_ret),
        ("bench", b_ret),
        ("bench_exp", b_exp),
        ("bench_vol", b_vol),
    )
    for era, sl in eras:
        for key, series in era_series:
            rows.append(
                {"kind": "era", "era": era, "id": key, **_series_stats(series[sl], bills[sl])}
            )
        for pair, other in (("two_votes_vs_bench", b_ret), ("two_votes_vs_parent", p_ret)):
            bt = _paired_sharpe_bootstrap(c_ret[sl], other[sl], bills[sl])
            rows.append({"kind": "bootstrap_sr", "era": era, "pair": pair, **bt})
    # Monthly compounded comparison.
    months, mc = _monthly_compound(times, c_ret)
    _, mp = _monthly_compound(times, p_ret)
    _, mb = _monthly_compound(times, b_ret)
    _, mrf = _monthly_compound(times, bills)
    for key, series in (("two_votes", mc), ("parent", mp), ("bench", mb)):
        rows.append({"kind": "monthly_summary", "id": key, **_series_stats(series, mrf, ppy=12.0)})
    rows.append(
        {
            "kind": "bootstrap_sr_monthly",
            "pair": "two_votes_vs_bench",
            **_paired_sharpe_bootstrap(mc, mb, mrf, ppy=12.0, block=6),
        }
    )
    # Calendar-year breakdown.
    for yr in sorted({t[:4] for t in times}):
        idx = [i for i, t in enumerate(times) if t[:4] == yr]
        rc, rp, rb, rf = c_ret[idx], p_ret[idx], b_ret[idx], bills[idx]
        rows.append(
            {
                "kind": "yearly",
                "year": int(yr),
                "n": len(idx),
                "in_market_frac": float(np.mean(np.abs(rc - rf) > 1e-7)),
                "two_votes": float(np.prod(1.0 + rc) - 1.0),
                "parent": float(np.prod(1.0 + rp) - 1.0),
                "bench": float(np.prod(1.0 + rb) - 1.0),
                "bench_exp": float(np.prod(1.0 + mean_exp * rb + (1.0 - mean_exp) * rf) - 1.0),
            }
        )
    # Monthly cumulative wealth and drawdown paths for figures.
    wc = np.cumprod(1.0 + mc)
    wp = np.cumprod(1.0 + mp)
    wb = np.cumprod(1.0 + mb)
    wb_exp = np.cumprod(1.0 + mean_exp * mb + (1.0 - mean_exp) * mrf)
    for i, ym in enumerate(months):
        rows.append(
            {
                "kind": "monthly_path",
                "month": ym,
                "w_two_votes": float(wc[i]),
                "w_parent": float(wp[i]),
                "w_bench": float(wb[i]),
                "w_bench_exp": float(wb_exp[i]),
                "dd_two_votes": float(wc[i] / np.max(wc[: i + 1]) - 1.0),
                "dd_bench": float(wb[i] / np.max(wb[: i + 1]) - 1.0),
                "dd_bench_exp": float(wb_exp[i] / np.max(wb_exp[: i + 1]) - 1.0),
            }
        )
    return rows


def main() -> None:  # long-function: loads backtests, computes metadata, and writes results.jsonl
    """Run the study and write ``results.jsonl``."""
    child = json.loads(CHILD_BT.read_text())
    parent = json.loads(PARENT_BT.read_text())
    times = [r[0] for r in child["series"]]
    c_list = [float(r[1]) for r in child["series"]]
    b_list = [float(r[2]) for r in child["series"]]
    rf_list = [float(x) for x in child["bills"]]
    p_map = {r[0]: float(r[1]) for r in parent["series"]}
    p_list = [p_map[t] for t in times]

    c_ret = np.array(c_list)
    p_ret = np.array(p_list)
    b_ret = np.array(b_list)
    bills = np.array(rf_list)
    split_idx = next(i for i, t in enumerate(times) if t[:10] > IYER_SPLIT)
    mean_exp = float(child["metrics"]["mean gross exposure"])
    beta_b = float(child["metrics"]["beta, benchmark"])

    # Compute DSR (1 trial vs 2 family trials) and paper-trading horizons.
    c_ex = [r - f for r, f in zip(c_list, rf_list, strict=True)]
    p_ex = [r - f for r, f in zip(p_list, rf_list, strict=True)]
    sr_c_p = float(np.mean(c_ex) / np.std(c_ex, ddof=1))
    sr_p_p = float(np.mean(p_ex) / np.std(p_ex, ddof=1))
    sr_b_p = float(np.mean(b_ret - bills) / np.std(b_ret - bills, ddof=1))
    sr_var = float(np.var([sr_c_p, sr_p_p], ddof=1))
    corr_cb = float(np.corrcoef(c_ret - bills, b_ret - bills)[0, 1])
    sr_c_ann = sr_c_p * math.sqrt(PPY)
    sr_b_ann = sr_b_p * math.sqrt(PPY)
    dsr_gap = sr_c_ann - sr_b_ann
    # Annualized variance of the Sharpe difference under bivariate normality.
    var_diff = 2.0 * (1.0 - corr_cb) + 0.5 * (
        sr_c_ann**2 + sr_b_ann**2 - 2.0 * corr_cb**2 * sr_c_ann * sr_b_ann
    )
    meta = {
        "kind": "meta",
        "start": times[0][:10],
        "end": times[-1][:10],
        "n": len(times),
        "years": len(times) / PPY,
        "pre_iyer_n": split_idx,
        "post_iyer_n": len(times) - split_idx,
        "mean_gross_exposure": mean_exp,
        "time_in_market": float(child["metrics"]["time in market"]),
        "beta_benchmark": beta_b,
        "null_percentile": float(child["metrics"]["exposure null percentile"]),
        "null_p_value": float(child["metrics"]["exposure null p-value"]),
        "psr_1trial": float(psr(c_ex)),
        "dsr_2trials": float(dsr(c_ex, 2, sr_var)),
        "corr_bench": corr_cb,
        "years_abs_full": POWER_CONST / (sr_c_ann**2),
        "years_diff_full": POWER_CONST * var_diff / (dsr_gap**2),
        "years_abs_post_iyer": POWER_CONST / (0.1172689**2),
        "harness_sharpe_gap_after_tax": 0.003503,
        "harness_mean_excess_after_tax": -0.000308,
    }

    records: list[dict[str, Any]] = [meta]
    records.extend(_stepm_records(times, p_list, c_list, b_list, rf_list, split_idx))
    records.extend(
        _matched_and_yearly_records(times, c_ret, p_ret, b_ret, bills, mean_exp, beta_b, split_idx)
    )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(json.dumps(r) for r in records) + "\n")
    print(f"Wrote {len(records)} rows to {OUT}")


if __name__ == "__main__":
    main()
