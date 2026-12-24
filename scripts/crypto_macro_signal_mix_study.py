"""Reproducible empirical study of the ``crypto-macro-signal-mix`` portfolio (#2982).

Reads recorded backtests for ``crypto-macro-signal-mix`` and ``crypto-signal-mix``.
Computes matched-exposure, member, StepM, DSR, crisis, and Lo (2002) results.
"""

from __future__ import annotations

import json
import math
import random
from collections import defaultdict
from datetime import date
from pathlib import Path
from statistics import NormalDist
from typing import Any

import numpy as np

from open_familyoffice.evaluation.stats.bootstrap import circular_batch
from open_familyoffice.evaluation.stats.selection import stepm

ROOT = Path(__file__).resolve().parent.parent
PORTFOLIO_JSON = ROOT / "backtests/portfolios/crypto-macro-signal-mix.json"
PREDECESSOR_JSON = ROOT / "backtests/portfolios/crypto-signal-mix.json"
OUT_PATH = ROOT / "papers/crypto-macro-signal-mix/results.jsonl"
ANNUAL = 365.0
SQRT_ANNUAL = math.sqrt(ANNUAL)
MEMBERS = (
    "crypto-momentum-180d",
    "crypto-m2-liquidity",
    "crypto-dollar-falling",
    "crypto-vix-calm",
)
CRISES = (
    ("2018_winter", "2017-12-17", "2018-12-15"),
    ("2020_covid", "2020-02-13", "2020-03-16"),
    ("2022_tightening", "2021-11-10", "2022-11-21"),
    ("2026_drawdown", "2025-10-06", "2026-12-12"),
)


def _series_stats(r: np.ndarray, rf: np.ndarray, bench: np.ndarray | None = None) -> dict[str, Any]:
    """Compute return, risk, Sharpe, drawdown, and CAPM statistics for a daily series.

    Args:
        r: Daily net return array.
        rf: Daily three-month Treasury bill return array.
        bench: Optional daily benchmark return array for CAPM beta and alpha.

    Returns:
        Dictionary of summary metrics.
    """
    n, ex = len(r), r - rf
    mean_d, ex_mean_d = float(r.mean()), float(ex.mean())
    std_d, ex_std_d = float(r.std(ddof=1)), float(ex.std(ddof=1))
    sr_ex_d = ex_mean_d / ex_std_d if ex_std_d > 0 else 0.0
    sr_raw_d = mean_d / std_d if std_d > 0 else 0.0
    eq = np.cumprod(1.0 + r)
    cagr = float(eq[-1] ** (ANNUAL / n) - 1.0) if eq[-1] > 0 else -1.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min())
    # Downside deviation uses zero-capped excess returns over bills.
    down_std = float(np.sqrt(np.mean(np.minimum(ex, 0.0) ** 2)))
    sortino = (ex_mean_d / down_std * SQRT_ANNUAL) if down_std > 0 else 0.0
    z = (ex - ex_mean_d) / ex_std_d if ex_std_d > 0 else np.zeros_like(ex)
    ac1 = float(np.corrcoef(ex[:-1], ex[1:])[0, 1]) if n > 2 else 0.0
    out: dict[str, Any] = dict(
        n=n, total_return=round(float(eq[-1] - 1.0), 6), cagr=round(cagr, 6),
        ann_vol=round(std_d * SQRT_ANNUAL, 6), sr_ex_daily=round(sr_ex_d, 6),
        sr_ex_ann=round(sr_ex_d * SQRT_ANNUAL, 4), sr_raw_ann=round(sr_raw_d * SQRT_ANNUAL, 4),
        sortino_ann=round(sortino, 4), max_dd=round(mdd, 6), mean_bp=round(mean_d * 1e4, 4),
        ex_mean_bp=round(ex_mean_d * 1e4, 4), skew=round(float(np.mean(z**3)), 4),
        ex_kurt=round(float(np.mean(z**4) - 3.0), 4), ac1=round(ac1, 4),
    )  # fmt: skip
    if bench is not None:
        ex_b = bench - rf
        var_b = float(np.var(ex_b, ddof=1))
        beta = float(np.cov(ex, ex_b, ddof=1)[0, 1] / var_b) if var_b > 0 else 0.0
        alpha_d = float((ex - beta * ex_b).mean())
        out.update(
            beta_bench=round(beta, 4),
            alpha_bp_day=round(alpha_d * 1e4, 4),
            alpha_ann=round(alpha_d * ANNUAL, 4),
        )
    return out


def _stepm_detail(alpha: np.ndarray, block: int, lags: int, reps: int, seed: int) -> dict[str, Any]:
    """Run Romano-Wolf StepM and compute exact p-value and critical values.

    Args:
        alpha: CAPM alpha series.
        block: Circular block length.
        lags: Newey-West truncation lag.
        reps: Bootstrap replicate count.
        seed: Random seed.

    Returns:
        Dictionary with t-statistic, p-value, critical values, and rejection flags.
    """
    n = len(alpha)
    centered = alpha - alpha.mean()
    # Newey-West Bartlett long-run variance for observed t-stat and bootstrap draws.
    var = float(np.dot(centered, centered) / n)
    for k in range(1, min(lags, n - 1) + 1):
        var += 2.0 * (1.0 - k / (lags + 1.0)) * float(np.dot(centered[k:], centered[:-k]) / n)
    t_obs = float(alpha.mean() / math.sqrt(var / n)) if var > 0.0 else 0.0
    idx = circular_batch(n, block, reps, random.Random(seed))
    samples = centered[idx]
    means = samples.mean(axis=1)
    xc = samples - means[:, None]
    lrv = np.einsum("ij,ij->i", xc, xc) / n
    for k in range(1, min(lags, n - 1) + 1):
        lrv += 2.0 * (1.0 - k / (lags + 1.0)) * np.einsum("ij,ij->i", xc[:, k:], xc[:, :-k]) / n
    t_boot = means / np.sqrt(np.maximum(lrv, 1e-30) / n)
    p_val = float((np.sum(t_boot >= t_obs) + 1.0) / (reps + 1.0))
    rej10 = bool(stepm([alpha.tolist()], [0.0] * n, 0.10, block, lags, reps=reps, seed=seed))
    rej05 = bool(stepm([alpha.tolist()], [0.0] * n, 0.05, block, lags, reps=reps, seed=seed))
    return dict(
        block=block, lags=lags, reps=reps, seed=seed,
        alpha_bp_day=round(float(alpha.mean() * 1e4), 4), t_stat=round(t_obs, 4),
        p_value=round(p_val, 4), crit_10=round(float(np.quantile(t_boot, 0.90)), 4),
        crit_05=round(float(np.quantile(t_boot, 0.95)), 4), reject_10=rej10, reject_05=rej05,
    )  # fmt: skip


def _monthly_compound(dates: list[str], arr: np.ndarray) -> np.ndarray:
    """Compound daily returns into calendar-month returns.

    Args:
        dates: ISO date strings matching ``arr``.
        arr: Daily return array.

    Returns:
        Compounded monthly return array ordered chronologically.
    """
    buckets: dict[str, list[float]] = defaultdict(list)
    for d, v in zip(dates, arr, strict=True):
        buckets[d[:7]].append(float(v))
    return np.array(
        [math.prod(1.0 + x for x in buckets[m]) - 1.0 for m in sorted(buckets)], dtype=float
    )


def _paired_boot_sr(
    ex_a: np.ndarray, ex_b: np.ndarray, block: int, draws: int, scale: float, seed: int
) -> dict[str, Any]:
    """Run paired circular block bootstrap for the annualized Sharpe difference.

    Args:
        ex_a: Excess return series A.
        ex_b: Excess return series B.
        block: Circular block length.
        draws: Bootstrap draw count.
        scale: Annualization factor (``sqrt(365)`` for daily, ``sqrt(12)`` for monthly).
        seed: Random seed.

    Returns:
        Observed Sharpe difference, bootstrap SE, 95% CI, and one-sided p-value.
    """
    obs = float((ex_a.mean() / ex_a.std(ddof=1) - ex_b.mean() / ex_b.std(ddof=1)) * scale)
    idx = circular_batch(len(ex_a), block, draws, random.Random(seed))
    sa = ex_a[idx].mean(axis=1) / ex_a[idx].std(axis=1, ddof=1) * scale
    sb = ex_b[idx].mean(axis=1) / ex_b[idx].std(axis=1, ddof=1) * scale
    diff = sa - sb
    return dict(
        delta_sr=round(obs, 4), boot_se=round(float(diff.std(ddof=1)), 4),
        ci_low=round(float(np.percentile(diff, 2.5)), 4),
        ci_high=round(float(np.percentile(diff, 97.5)), 4),
        p_le_zero=round(float((diff <= 0.0).mean()), 4), draws=draws, block=block,
    )  # fmt: skip


def _dsr_rows(r_p: np.ndarray, r_pred: np.ndarray, rf: np.ndarray) -> list[dict[str, Any]]:
    """Compute Bailey and Lopez de Prado (2014) DSR sensitivity across trial counts.

    Args:
        r_p: Portfolio daily returns.
        r_pred: Predecessor portfolio daily returns.
        rf: Daily bill returns.

    Returns:
        List of DSR sensitivity rows.
    """
    ex_p = r_p - rf
    sr_p_d = float(ex_p.mean() / ex_p.std(ddof=1))
    sr_pred_d = float((r_pred - rf).mean() / (r_pred - rf).std(ddof=1))
    z = (ex_p - ex_p.mean()) / ex_p.std(ddof=1)
    skew, ex_kurt = float(np.mean(z**3)), float(np.mean(z**4) - 3.0)
    fam_std = float(np.std([sr_p_d, sr_pred_d], ddof=1))
    gamma, norm = 0.5772156649015329, NormalDist()
    grid = (
        ("recorded_1_trial", 1, 0.0),
        ("portfolio_family_2_trials", 2, fam_std),
        ("member_search_13_low_var", 13, 0.010),
        ("member_search_13_med_var", 13, 0.015),
        ("member_search_13_high_var", 13, 0.020),
        ("broad_crypto_50_med_var", 50, 0.015),
    )
    rows: list[dict[str, Any]] = []
    for label, n_tr, std_sr in grid:
        if n_tr <= 1 or std_sr <= 0.0:
            sr0 = 0.0
        else:
            z1 = norm.inv_cdf(1.0 - 1.0 / n_tr)
            z2 = norm.inv_cdf(1.0 - 1.0 / (n_tr * math.e))
            sr0 = float(std_sr * ((1.0 - gamma) * z1 + gamma * z2))
        denom_sq = 1.0 - skew * sr_p_d + ((ex_kurt + 2.0) / 4.0) * (sr_p_d**2)
        z_dsr = (sr_p_d - sr0) * math.sqrt(len(r_p) - 1.0) / math.sqrt(max(denom_sq, 1e-12))
        dsr_v = float(0.5 * (1.0 + math.erf(z_dsr / math.sqrt(2.0))))
        rows.append(dict(
            kind="dsr_sensitivity", scenario=label, trials=n_tr,
            trial_sr_std_daily=round(std_sr, 6), sr0_daily=round(sr0, 6),
            sr0_ann=round(sr0 * SQRT_ANNUAL, 4), dsr=round(dsr_v, 4),
        ))  # fmt: skip
    return rows


def _matched_rows(
    dates: list[str], r_p: np.ndarray, r_b: np.ndarray, rf: np.ndarray, exp_p: float, beta_p: float
) -> list[dict[str, Any]]:
    """Build matched-exposure, matched-beta, matched-vol, and paired bootstrap rows.

    Args:
        dates: Daily ISO date strings.
        r_p: Portfolio daily returns.
        r_b: Benchmark daily returns.
        rf: Daily bill returns.
        exp_p: Portfolio mean gross exposure.
        beta_p: Portfolio CAPM beta to benchmark.

    Returns:
        List of structured result rows.
    """
    rows: list[dict[str, Any]] = []
    vol_ratio = float(r_p.std(ddof=1) / r_b.std(ddof=1))
    ex_p, ex_b = r_p - rf, r_b - rf
    variants = [
        ("portfolio_net", 1.0, 0.0, r_p),
        ("benchmark_100", 1.0, 0.0, r_b),
        ("bench_matched_exposure", exp_p, 0.0, rf + exp_p * ex_b),
        ("bench_matched_beta", beta_p, 0.0, rf + beta_p * ex_b),
        ("bench_matched_vol", vol_ratio, 0.0, rf + vol_ratio * ex_b),
    ]
    # Scale portfolio up to 100% exposure and benchmark volatility under financing spreads.
    for tag, mult in (("port_scaled_exposure", 1.0 / exp_p), ("port_scaled_vol", 1.0 / vol_ratio)):
        for sp in (0, 150, 500):
            fin = (mult - 1.0) * (sp / 1e4) / ANNUAL
            variants.append((f"{tag}_{sp}bp", mult, float(sp), rf + mult * ex_p - fin))
    for name, scale, sp, series in variants:
        rows.append(dict(
            kind="matched_exposure", variant=name, scale=round(scale, 4),
            financing_bp=sp, **_series_stats(series, rf, r_b),
        ))  # fmt: skip
    mp = _monthly_compound(dates, r_p)
    mb = _monthly_compound(dates, r_b)
    mrf = _monthly_compound(dates, rf)
    rows.append(dict(
        kind="paired_bootstrap", comparison="portfolio_vs_benchmark_daily",
        **_paired_boot_sr(ex_p, ex_b, 30, 5000, SQRT_ANNUAL, 42),
    ))  # fmt: skip
    rows.append(dict(
        kind="paired_bootstrap", comparison="portfolio_vs_benchmark_monthly",
        **_paired_boot_sr(mp - mrf, mb - mrf, 6, 5000, math.sqrt(12.0), 43),
    ))  # fmt: skip
    return rows


def _member_rows(
    dates: list[str],
    r_p: np.ndarray,
    r_b: np.ndarray,
    rf: np.ndarray,
    members: dict[str, np.ndarray],
) -> list[dict[str, Any]]:
    """Build member correlations, contributions, combinations, and cadence-drag rows.

    Args:
        dates: Daily ISO date strings.
        r_p: Portfolio daily returns.
        r_b: Benchmark daily returns.
        rf: Daily bill returns.
        members: Mapping of member id to daily return array.

    Returns:
        List of structured result rows.
    """
    rows: list[dict[str, Any]] = []
    ex_p, ew_all = r_p - rf, sum(members.values()) / 4.0
    for idx_m, name in enumerate(MEMBERS):
        bt = _paired_boot_sr(ex_p, members[name] - rf, 30, 5000, SQRT_ANNUAL, 100 + idx_m)
        rows.append({"kind": "paired_bootstrap", "comparison": f"portfolio_vs_{name}", **bt})
    all_series = {**members, "portfolio_net": r_p, "benchmark": r_b}
    keys = list(all_series)
    corr = np.corrcoef(np.vstack([all_series[k] for k in keys]))
    for i, k1 in enumerate(keys):
        c_row = {k2: round(float(corr[i, j]), 4) for j, k2 in enumerate(keys)}
        rows.append({"kind": "correlation", "series": k1, **c_row})
    # Leave-one-out and two-sleeve macro combinations from standalone member series.
    combos: list[tuple[str, tuple[str, ...]]] = [("ew_all_4_standalone", MEMBERS)]
    combos.extend((f"drop_{d}", tuple(m for m in MEMBERS if m != d)) for d in MEMBERS)
    combos.append(("dollar_plus_vix", ("crypto-dollar-falling", "crypto-vix-calm")))
    for cname, kept in combos:
        comb = sum(members[m] for m in kept) / len(kept)
        st = _series_stats(comb, rf, r_b)
        rows.append({"kind": "member_combo", "combo": cname, "members": list(kept), **st})
    diff = r_p - ew_all
    dows = np.array([date.fromisoformat(d).weekday() for d in dates])
    for dow, dname in enumerate(("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")):
        mask = dows == dow
        rows.append(dict(
            kind="cadence_drag_dow", day=dname, n=int(mask.sum()),
            mean_diff_bp=round(float(diff[mask].mean() * 1e4), 4),
            std_diff_bp=round(float(diff[mask].std(ddof=1) * 1e4), 4),
            frac_neg=round(float((diff[mask] < 0.0).mean()), 4),
        ))  # fmt: skip
    return rows


def _stepm_rows(
    dates: list[str], r_p: np.ndarray, r_b: np.ndarray, rf: np.ndarray
) -> list[dict[str, Any]]:
    """Build StepM baseline, seed sweep, block/lag grid, leave-one-year-out, and splits.

    Args:
        dates: Daily ISO date strings.
        r_p: Portfolio daily returns.
        r_b: Benchmark daily returns.
        rf: Daily bill returns.

    Returns:
        List of structured StepM and subsample rows.
    """
    rows: list[dict[str, Any]] = []
    ex_p, ex_b = r_p - rf, r_b - rf
    beta = float(np.cov(ex_p, ex_b, ddof=1)[0, 1] / np.var(ex_b, ddof=1))
    alpha = ex_p - beta * ex_b
    for lbl, reps in (("harness_1k", 1000), ("high_prec_10k", 10000)):
        rows.append({"kind": "stepm_baseline", "label": lbl, **_stepm_detail(alpha, 5, 5, reps, 0)})
    # 50-seed stability sweep at harness (1,000 reps) and high-precision (10,000 reps).
    zeros, a_list = [0.0] * len(alpha), [alpha.tolist()]
    for reps in (1000, 10000):
        p10 = sum(bool(stepm(a_list, zeros, 0.10, 5, 5, reps=reps, seed=s)) for s in range(50))
        p05 = sum(bool(stepm(a_list, zeros, 0.05, 5, 5, reps=reps, seed=s)) for s in range(50))
        rows.append(dict(kind="stepm_seeds", reps=reps, seeds=50, pass_10=p10, pass_05=p05))
    for b, lag in ((1, 0), (5, 2), (5, 5), (10, 5), (20, 10), (30, 15), (60, 30)):
        rows.append({"kind": "stepm_grid", **_stepm_detail(alpha, b, lag, 5000, 0)})
    for yr in sorted({d[:4] for d in dates}):
        mask = np.array([d[:4] != yr for d in dates])
        ep, eb = ex_p[mask], ex_b[mask]
        bt = float(np.cov(ep, eb, ddof=1)[0, 1] / np.var(eb, ddof=1))
        det = _stepm_detail(ep - bt * eb, 5, 5, 2000, 0)
        rows.append({"kind": "stepm_loyo", "dropped_year": yr, **det})
    for label, cut in (("iyer_2022", "2022-01-11"), ("post_2020", "2020-01-01")):
        m_pre = np.array([d < cut for d in dates])
        for side, mask in (("pre", m_pre), ("post", ~m_pre)):
            ep, eb = ex_p[mask], ex_b[mask]
            bt = float(np.cov(ep, eb, ddof=1)[0, 1] / np.var(eb, ddof=1))
            srp = float(ep.mean() / ep.std(ddof=1) * SQRT_ANNUAL)
            srb = float(eb.mean() / eb.std(ddof=1) * SQRT_ANNUAL)
            pc = float(np.prod(1.0 + r_p[mask]) ** (ANNUAL / mask.sum()) - 1.0)
            bc = float(np.prod(1.0 + r_b[mask]) ** (ANNUAL / mask.sum()) - 1.0)
            rows.append(dict(
                kind="regime_split", split=label, side=side, cutoff=cut, n=int(mask.sum()),
                port_sr_ex_ann=round(srp, 4), bench_sr_ex_ann=round(srb, 4),
                delta_sr_ann=round(srp - srb, 4), port_cagr=round(pc, 4),
                bench_cagr=round(bc, 4), **_stepm_detail(ep - bt * eb, 5, 5, 2000, 0),
            ))  # fmt: skip
    return rows


def _window_rows(
    dates: list[str], tracked: tuple[tuple[str, np.ndarray], ...]
) -> list[dict[str, Any]]:
    """Build annual and crisis-window return and drawdown rows.

    Args:
        dates: Daily ISO date strings.
        tracked: Sequence of ``(tag, daily_returns)`` pairs.

    Returns:
        List of annual and crisis-window rows.
    """
    rows: list[dict[str, Any]] = []
    for yr in sorted({d[:4] for d in dates}):
        mask = np.array([d[:4] == yr for d in dates])
        row: dict[str, Any] = {"kind": "annual", "year": yr, "n": int(mask.sum())}
        for tag, arr in tracked:
            eq = np.cumprod(1.0 + arr[mask])
            row[f"{tag}_ret"] = round(float(eq[-1] - 1.0), 4)
            row[f"{tag}_mdd"] = round(float((eq / np.maximum.accumulate(eq) - 1.0).min()), 4)
        rows.append(row)
    for cname, s0, s1 in CRISES:
        mask = np.array([s0 <= d <= s1 for d in dates])
        row = {"kind": "crisis", "window": cname, "start": s0, "end": s1, "n": int(mask.sum())}
        for tag, arr in tracked:
            eq = np.cumprod(1.0 + arr[mask])
            row[f"{tag}_ret"] = round(float(eq[-1] - 1.0), 4)
            row[f"{tag}_mdd"] = round(float((eq / np.maximum.accumulate(eq) - 1.0).min()), 4)
        rows.append(row)
    return rows


def main() -> None:  # long-function: orchestrates study and writes results.jsonl
    """Run the full study and write results to ``papers/crypto-macro-signal-mix/results.jsonl``."""
    port = json.loads(PORTFOLIO_JSON.read_text())
    pred = json.loads(PREDECESSOR_JSON.read_text())
    dates = [row[0][:10] for row in port["series"]]
    r_p = np.array([row[1] for row in port["series"]], dtype=float)
    r_b = np.array([row[2] for row in port["series"]], dtype=float)
    rf = np.array(port["bills"], dtype=float)
    r_pred = np.array([row[1] for row in pred["series"]], dtype=float)
    members = {m: np.array(port["members"][m], dtype=float) for m in MEMBERS}
    ew_all = sum(members.values()) / 4.0

    rows: list[dict[str, Any]] = []
    named = [
        ("crypto-macro-signal-mix", r_p),
        ("buy_and_hold_weekly_reset", r_b),
        ("crypto-signal-mix", r_pred),
        ("ew_standalone_members", ew_all),
        *((m, members[m]) for m in MEMBERS),
    ]
    for name, arr in named:
        b_arg = None if name == "buy_and_hold_weekly_reset" else r_b
        rows.append({"kind": "summary", "series": name, **_series_stats(arr, rf, b_arg)})
    pm, ff = port["metrics"], port["factors"]["FF5 + momentum"]
    rows.append(dict(
        kind="recorded_harness", start=dates[0], end=dates[-1], periods=len(dates),
        verdict=port["verdict"], after_tax_sharpe_gap_daily=0.001257,
        after_tax_sharpe_gap_ann=round(0.001257 * SQRT_ANNUAL, 4),
        after_tax_mean_excess_daily=-0.000592,
        mean_gross_exposure=round(float(pm["mean gross exposure"]), 6),
        time_in_market=round(float(pm["time in market"]), 6),
        turnover=round(float(pm["turnover"]), 6), costs_multiple=round(float(pm["costs"]), 4),
        exposure_null_p=float(pm["exposure null p-value"]), tail_exponent=2.19,
        tail_exponent_se=0.15, ff5_alpha=ff["alpha"], ff5_mkt=ff["loadings"]["Mkt-RF"],
        ff5_rmw=ff["loadings"]["RMW"], ff5_r2=ff["r2"],
    ))  # fmt: skip

    exp_p, beta_p = float(pm["mean gross exposure"]), float(pm["beta, benchmark"])
    rows.extend(_matched_rows(dates, r_p, r_b, rf, exp_p, beta_p))
    rows.extend(_member_rows(dates, r_p, r_b, rf, members))
    rows.extend(_stepm_rows(dates, r_p, r_b, rf))
    rows.extend(_dsr_rows(r_p, r_pred, rf))
    tracked = (("port", r_p), ("bench", r_b), ("ew", ew_all), *((m, members[m]) for m in MEMBERS))
    rows.extend(_window_rows(dates, tracked))

    # Lo (2002) paper-trading horizons at 5% one-sided alpha, 80% power.
    ex_p = r_p - rf
    k_pow = (1.6448536269514722 + 0.8416212335729143) ** 2
    sr_ann_p = float(ex_p.mean() / ex_p.std(ddof=1) * SQRT_ANNUAL)
    sr_ann_b = float((r_b - rf).mean() / (r_b - rf).std(ddof=1) * SQRT_ANNUAL)
    rho_pb = float(np.corrcoef(ex_p, r_b - rf)[0, 1])
    paired_var = 2.0 * (1.0 - rho_pb) + 0.5 * (
        sr_ann_p**2 + sr_ann_b**2 - 2.0 * (rho_pb**2) * sr_ann_p * sr_ann_b
    )
    eta_lo = 1.0 + 2.0 * float(np.corrcoef(ex_p[:-1], ex_p[1:])[0, 1])
    horizons = (
        ("vs_bills_iid", sr_ann_p, 1.0 + 0.5 * sr_ann_p**2),
        ("vs_bills_ac1", sr_ann_p, (1.0 + 0.5 * sr_ann_p**2) * eta_lo),
        ("vs_bench_pre_tax_paired", sr_ann_p - sr_ann_b, paired_var),
        ("vs_bench_post_tax_paired", 0.001257 * SQRT_ANNUAL, paired_var),
    )
    for label, target, var_fac in horizons:
        yrs = round(k_pow * var_fac / (target**2), 2)
        rows.append(dict(
            kind="paper_trading_horizon", test=label, target_sr=round(target, 4),
            rho_port_bench=round(rho_pb, 4), years_80_power=yrs,
        ))  # fmt: skip

    eqs = {
        "port": np.cumprod(1.0 + r_p),
        "bench": np.cumprod(1.0 + r_b),
        "bench_exp": np.cumprod(1.0 + rf + exp_p * (r_b - rf)),
        "dollar": np.cumprod(1.0 + members["crypto-dollar-falling"]),
        "vix": np.cumprod(1.0 + members["crypto-vix-calm"]),
        "pred": np.cumprod(1.0 + r_pred),
    }
    idxs = list(range(0, len(dates), 7))
    if idxs[-1] != len(dates) - 1:
        idxs.append(len(dates) - 1)
    for i in idxs:
        vals = {k: round(float(v[i]), 4) for k, v in eqs.items()}
        rows.append({"kind": "wealth_path", "date": dates[i], **vals})

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    print(f"Wrote {len(rows)} rows to {OUT_PATH}")


if __name__ == "__main__":
    main()
