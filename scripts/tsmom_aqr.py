"""Asset-by-asset predictability, pool score (S2) and AQR 58-futures benchmark (#652).

Implements Huang et al.'s (2020) individual Newey-West regressions and pooled
pairs bootstrap. Also computes the S2 pool score and derived AQR comparisons.
"""

from __future__ import annotations

import math
import statistics
import sys
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import tsmom_model as tm  # noqa: E402

from open_familyoffice.data.markets import aqr  # noqa: E402
from open_familyoffice.evaluation import pool_score
from open_familyoffice.evaluation.harness import Market, Run  # noqa: E402

ANN_DAYS = 252.0
EXCEL_EPOCH = datetime(1899, 12, 30)  # Excel serial date epoch for AQR workbooks
BOOT_REPS = 1000  # pairs bootstrap replicates for Huang et al. (2020) pooled test


def _monthly_excess_by_ticker(
    m: Market, tickers: Sequence[str], rf_by_day: Mapping[str, float]
) -> dict[str, dict[tuple[int, int], tuple[float, float]]]:
    """Compute monthly excess return and month-end EWMA volatility per ticker.

    Args:
        m: Full 12-ticker Market.
        tickers: Ordered instrument ids.
        rf_by_day: Daily decimal Treasury bill rates by ISO date.

    Returns:
        Mapping ``ticker -> {(year, month): (monthly_excess, end_of_month_vol)}``.
    """
    out: dict[str, dict[tuple[int, int], tuple[float, float]]] = {}
    for t in tickers:
        days = sorted(m.closes[t])
        dates = [d.strftime("%Y-%m-%d") for d in days]
        closes = [m.closes[t][d] for d in days]
        divs = [m.dividends[t].get(d, 0.0) for d in days]
        daily_r = np.array(
            [(closes[i] + divs[i]) / closes[i - 1] - 1.0 for i in range(1, len(days))],
            dtype=float,
        )
        d_dates = dates[1:]
        ex = (
            daily_r
            if t in tm.UNFUNDED
            else daily_r - np.array([rf_by_day.get(d, 0.0) for d in d_dates])
        )
        # Group daily returns into completed calendar months.
        buckets: dict[tuple[int, int], list[int]] = {}
        for idx, ds in enumerate(d_dates):
            buckets.setdefault((int(ds[:4]), int(ds[5:7])), []).append(idx)
        monthly: dict[tuple[int, int], tuple[float, float]] = {}
        for ym, idxs in sorted(buckets.items()):
            if len(idxs) < 10:
                continue
            m_ret = float(np.prod(1.0 + ex[idxs]) - 1.0)
            vol = tm.ewma_vol(daily_r[: idxs[-1] + 1])
            monthly[ym] = (m_ret, vol)
        out[t] = monthly
    return out


def _newey_west_tstat(x: np.ndarray, y: np.ndarray, lags: int = 3) -> tuple[float, float]:
    """OLS slope and Newey-West HAC t-statistic for ``y = a + b * x + e``.

    Args:
        x: Predictor vector.
        y: Response vector.
        lags: Bartlett kernel lag truncation.

    Returns:
        Tuple of ``(slope, nw_tstat)``.
    """
    n = len(y)
    xd = x - x.mean()
    sxx = float(np.dot(xd, xd))
    if n < 24 or sxx <= 0.0:
        return 0.0, 0.0
    slope = float(np.dot(xd, y - y.mean())) / sxx
    intercept = float(y.mean() - slope * x.mean())
    resid = y - (intercept + slope * x)
    # Bartlett-weighted score variance for the slope coefficient.
    u = xd * resid
    omega = float(np.dot(u, u))
    for lag in range(1, min(lags, n - 1) + 1):
        w = 1.0 - lag / (lags + 1.0)
        omega += 2.0 * w * float(np.dot(u[lag:], u[:-lag]))
    se = math.sqrt(max(omega, 0.0)) / sxx
    return slope, (slope / se if se > 0.0 else 0.0)


def _pooled_clustered_t(
    months: Sequence[tuple[int, int]],
    panel: Mapping[tuple[int, int], list[tuple[float, float]]],
) -> tuple[float, float, float]:
    """Pooled MOP regression slope, month-clustered SE and t-statistic.

    Args:
        months: Ordered calendar-month keys.
        panel: Per-month ``(signal, return)`` observation lists.
    """
    xs = [x for ym in months for x, _ in panel[ym]]
    ys = [y for ym in months for _, y in panel[ym]]
    xa = np.asarray(xs, dtype=float)
    ya = np.asarray(ys, dtype=float)
    xd = xa - xa.mean()
    sxx = float(np.dot(xd, xd))
    if sxx <= 0.0:
        return 0.0, 0.0, 0.0
    slope = float(np.dot(xd, ya - ya.mean())) / sxx
    intercept = float(ya.mean() - slope * xa.mean())
    # Cluster score sums by calendar month to match Moskowitz et al. (2012).
    scores = []
    for ym in months:
        s = sum((x - xa.mean()) * (y - intercept - slope * x) for x, y in panel[ym])
        scores.append(s)
    se = math.sqrt(sum(s * s for s in scores)) / sxx
    return slope, se, (slope / se if se > 0.0 else 0.0)


def _asset_row(
    ticker: str,
    monthly: Mapping[tuple[int, int], tuple[float, float]],
    panel_scaled: dict[tuple[int, int], list[tuple[float, float]]],
    panel_unscaled: dict[tuple[int, int], list[tuple[float, float]]],
) -> dict[str, Any]:
    """Compute one instrument's TSMOM vs TSH row and append its monthly panel entries.

    Args:
        ticker: Instrument identifier.
        monthly: Monthly excess return and EWMA volatility map.
        panel_scaled: Accumulator for volatility-scaled pooled regression pairs.
        panel_unscaled: Accumulator for unscaled pooled regression pairs.
    """
    yms = sorted(monthly)
    xs, ys_raw, ys_sc, tsm_r, tsh_r, longs, shorts = [], [], [], [], [], [], []
    # Step through each test month after the 12-month lookback burn-in.
    for idx in range(12, len(yms)):
        past12 = [monthly[yms[k]][0] for k in range(idx - 12, idx)]
        sig12 = 1.0 if (math.prod(1.0 + r for r in past12) - 1.0) >= 0.0 else -1.0
        sig_tsh = 1.0 if statistics.fmean(monthly[yms[k]][0] for k in range(idx)) >= 0.0 else -1.0
        vol_prev, r_next = monthly[yms[idx - 1]][1], monthly[yms[idx]][0]
        if not math.isfinite(vol_prev) or vol_prev <= 0.0:
            continue
        scale = tm.TARGET_VOL / vol_prev
        xs.append(sig12)
        ys_raw.append(r_next)
        ys_sc.append(r_next * scale)
        tsm_r.append(sig12 * scale * r_next)
        tsh_r.append(sig_tsh * scale * r_next)
        (longs if sig12 > 0 else shorts).append(sig12 * r_next * scale)
        panel_scaled.setdefault(yms[idx], []).append((sig12, r_next * scale))
        panel_unscaled.setdefault(yms[idx], []).append((sig12, r_next))
    slope_raw, t_raw = _newey_west_tstat(np.asarray(xs), np.asarray(ys_raw))
    slope_sc, t_sc = _newey_west_tstat(np.asarray(xs), np.asarray(ys_sc))
    return {
        "experiment": "asset_test",
        "ticker": ticker,
        "asset_class": next(k for k, v in tm.ASSET_CLASSES.items() if ticker in v),
        "months": len(tsm_r),
        "start_ym": f"{yms[12][0]:04d}-{yms[12][1]:02d}",
        "tsm_gross_sr": (statistics.fmean(tsm_r) / statistics.stdev(tsm_r)) * math.sqrt(12.0),
        "tsh_gross_sr": (statistics.fmean(tsh_r) / statistics.stdev(tsh_r)) * math.sqrt(12.0),
        "slope_raw": slope_raw,
        "nw_t_raw": t_raw,
        "slope_scaled": slope_sc,
        "nw_t_scaled": t_sc,
        "long_months": len(longs),
        "long_mean_mo": statistics.fmean(longs) if longs else 0.0,
        "short_months": len(shorts),
        "short_mean_mo": statistics.fmean(shorts) if shorts else 0.0,
    }


def run_asset_predictability(m: Market, rf_by_day: Mapping[str, float]) -> list[dict[str, Any]]:
    """Asset-by-asset TSMOM vs TSH regressions and Huang et al. pairs bootstrap.

    Args:
        m: Full 12-ticker Market.
        rf_by_day: Daily decimal Treasury bill rates.

    Returns:
        Per-asset ``asset_test`` rows plus one ``pooled_bootstrap`` summary row.
    """
    monthly = _monthly_excess_by_ticker(m, tm.ALL_TICKERS, rf_by_day)
    panel_scaled: dict[tuple[int, int], list[tuple[float, float]]] = {}
    panel_unscaled: dict[tuple[int, int], list[tuple[float, float]]] = {}
    rows = [_asset_row(t, monthly[t], panel_scaled, panel_unscaled) for t in tm.ALL_TICKERS]
    rows.append(_pairs_bootstrap_summary(panel_scaled, panel_unscaled))
    return rows


def _pairs_bootstrap_summary(
    panel_scaled: Mapping[tuple[int, int], list[tuple[float, float]]],
    panel_unscaled: Mapping[tuple[int, int], list[tuple[float, float]]],
) -> dict[str, Any]:
    """Huang et al. (2020) month-block pairs bootstrap for pooled MOP t-statistics.

    Args:
        panel_scaled: Volatility-scaled monthly panel observations.
        panel_unscaled: Unscaled monthly panel observations.
    """
    months = sorted(panel_scaled)
    slope_sc, _, t_sc = _pooled_clustered_t(months, panel_scaled)
    slope_un, _, t_un = _pooled_clustered_t(months, panel_unscaled)
    rng = np.random.default_rng(0)
    n_m = len(months)
    # Resample calendar months with replacement to preserve cross-asset correlation.
    boot_sc: list[float] = []
    boot_un: list[float] = []
    for _ in range(BOOT_REPS):
        draw = [months[int(i)] for i in rng.integers(0, n_m, size=n_m)]
        b_s, b_se, _ = _pooled_clustered_t(draw, panel_scaled)
        boot_sc.append(abs((b_s - slope_sc) / b_se) if b_se > 0.0 else 0.0)
        b_su, b_seu, _ = _pooled_clustered_t(draw, panel_unscaled)
        boot_un.append(abs((b_su - slope_un) / b_seu) if b_seu > 0.0 else 0.0)
    return {
        "experiment": "pooled_bootstrap",
        "months": n_m,
        "obs": sum(len(v) for v in panel_scaled.values()),
        "reps": BOOT_REPS,
        "scaled_slope": slope_sc,
        "scaled_t": t_sc,
        "scaled_boot_crit_5pct": float(np.quantile(boot_sc, 0.95)),
        "scaled_boot_p": float(np.mean(np.asarray(boot_sc) >= abs(t_sc))),
        "unscaled_slope": slope_un,
        "unscaled_t": t_un,
        "unscaled_boot_crit_5pct": float(np.quantile(boot_un, 0.95)),
        "unscaled_boot_p": float(np.mean(np.asarray(boot_un) >= abs(t_un))),
    }


def _align_members(runs: Mapping[str, Run]) -> dict[str, pool_score.Member]:
    """Align multiple Runs onto their shared daily timestamps as pool Members.

    Args:
        runs: Mapping of member name to daily Run.
    """
    shared = sorted(set.intersection(*(set(r.times) for r in runs.values())))
    aligned: dict[str, pool_score.Member] = {}
    for name, run in runs.items():
        idx = {t: i for i, t in enumerate(run.times)}
        sel = [idx[t] for t in shared]
        bills = run.bills or (0.0,) * len(run.returns)
        ex = tuple(run.returns[i] - bills[i] for i in sel)
        use = tuple(sum(abs(w) for w in run.held[i].values()) for i in sel)
        aligned[name] = pool_score.Member(ex, use)
    return aligned


def _monthly_member(run: Run, months: Sequence[tuple[int, int]]) -> pool_score.Member:
    """Aggregate a daily Run onto shared calendar months for fast S2 bootstrap.

    Args:
        run: Daily strategy or benchmark Run.
        months: Ordered shared ``(year, month)`` keys.
    """
    buckets: dict[tuple[int, int], list[tuple[float, float, float]]] = {}
    bills = run.bills or (0.0,) * len(run.returns)
    for t, r, b, h in zip(run.times, run.returns, bills, run.held, strict=True):
        buckets.setdefault((int(t[:4]), int(t[5:7])), []).append(
            (r, b, sum(abs(w) for w in h.values()))
        )
    ex = tuple(
        math.prod(1.0 + r for r, _, _ in buckets[ym])
        - math.prod(1.0 + b for _, b, _ in buckets[ym])
        for ym in months
    )
    use = tuple(max(g for _, _, g in buckets[ym]) for ym in months)
    return pool_score.Member(ex, use)


def _pool_config_rows(
    pool_name: str,
    base_run: Run,
    runs: Mapping[str, Run],
    candidates: Sequence[str],
    ann_risk: float,
    cap: float,
) -> list[dict[str, Any]]:
    """Evaluate all candidate additions to one ``(pool, risk, cap)`` configuration.

    Args:
        pool_name: Base pool identifier (``spy`` or ``60-40``).
        base_run: Base pool daily Run.
        runs: Candidate name to daily Run map.
        candidates: Candidate slugs to evaluate.
        ann_risk: Annualised volatility target.
        cap: Maximum gross capital cap.
    """
    daily_risk, monthly_risk = ann_risk / math.sqrt(ANN_DAYS), ann_risk / math.sqrt(12.0)
    daily_members = _align_members({"base": base_run, **{c: runs[c] for c in candidates}})
    all_runs = [base_run, *(runs[c] for c in candidates)]
    shared_m = sorted(
        set.intersection(*({(int(t[:4]), int(t[5:7])) for t in r.times} for r in all_runs))
    )
    m_members = {
        "base": _monthly_member(base_run, shared_m),
        **{c: _monthly_member(runs[c], shared_m) for c in candidates},
    }
    base_a = pool_score.achievable([m_members["base"]], monthly_risk, cap) * 12.0
    rows: list[dict[str, Any]] = []
    # Run one-step stationary bootstrap per candidate against the base pool.
    for cand in candidates:
        pair = {"base": m_members["base"], cand: m_members[cand]}
        first = pool_score.select(pair, ("base",), monthly_risk, cap, reps=500, seed=0)[0]
        est, low = first.scores[cand], first.low[cand]
        daily_d = pool_score.score(cand, ("base",), daily_members, daily_risk, cap) * ANN_DAYS
        rows.append(
            {
                "experiment": "pool_score",
                "base_pool": pool_name,
                "ann_risk_target": ann_risk,
                "capital_cap": cap,
                "candidate": cand,
                "months": len(shared_m),
                "base_achievable_ann": base_a,
                "delta_ann": est.value * 12.0,
                "delta_se_ann": (est.se or 0.0) * 12.0,
                "low_5pct_ann": (low * 12.0) if low is not None else None,
                "daily_delta_ann": daily_d,
                "joins_pool": (low is not None and low > 0.0),
            }
        )
    return rows


def run_pool_scores(runs: Mapping[str, Run], spy_run: Run, p6040_run: Run) -> list[dict[str, Any]]:
    """Compute repository S2 pool scores adding TSMOM to SPY and 60/40 pools (#652).

    Args:
        runs: Mapping from variant name to IBKR net Run.
        spy_run: Buy-and-hold SPY Run.
        p6040_run: Monthly 60/40 SPY/TLT Run.

    Returns:
        List of ``pool_score`` rows across base pools and (risk, cap) grids.
    """
    candidates = (
        "tsmom-12-full",
        "tsmom-8-nofut",
        "tsmom-12-cap1",
        "tsmom-12-blend1312",
        "tsh-12-full",
    )
    configs = (
        ("spy", spy_run, 0.10, 2.0),
        ("spy", spy_run, 0.12, 4.0),
        ("60-40", p6040_run, 0.10, 2.0),
        ("60-40", p6040_run, 0.12, 4.0),
    )
    return [
        row
        for pool_name, base_run, ann_risk, cap in configs
        for row in _pool_config_rows(pool_name, base_run, runs, candidates, ann_risk, cap)
    ]


def _run_monthly_excess(run: Run) -> dict[tuple[int, int], float]:
    """Compound daily returns and bills into monthly excess returns.

    Args:
        run: Daily Run with returns and Treasury bill series.
    """
    buckets: dict[tuple[int, int], list[tuple[float, float]]] = {}
    bills = run.bills or (0.0,) * len(run.returns)
    for t, r, b in zip(run.times, run.returns, bills, strict=True):
        buckets.setdefault((int(t[:4]), int(t[5:7])), []).append((r, b))
    return {
        ym: (math.prod(1.0 + r for r, _ in vals) - math.prod(1.0 + b for _, b in vals))
        for ym, vals in buckets.items()
        if len(vals) >= 10
    }


def _load_aqr_tsmom(xlsx_path: Path) -> dict[str, dict[tuple[int, int], float]]:
    """Read AQR TSMOM monthly excess factors from a local scratch workbook.

    Raw returns stay strictly in memory and are never written to the repo
    (AQR Capital Management, LLC terms of use).

    Args:
        xlsx_path: Path to ``aqr-tsmom.xlsx`` in the scratch store.

    Returns:
        Mapping ``factor_name -> {(year, month): monthly_excess_return}``.
    """
    rows = aqr.cells(xlsx_path.read_bytes(), "TSMOM Factors")
    header = next(i for i, r in enumerate(rows) if r.get("B") == "TSMOM")
    cols = {name: col for col, name in rows[header].items() if col != "A"}
    out: dict[str, dict[tuple[int, int], float]] = {name: {} for name in cols}
    for row in rows[header + 1 :]:
        if not (serial := row.get("A")):
            continue
        try:
            dt = EXCEL_EPOCH + timedelta(days=int(float(serial)))
        except ValueError:
            continue
        for name, col in cols.items():
            if text := row.get(col):
                out[name][(dt.year, dt.month)] = float(text)
    return out


def _aqr_pair_row(
    label: str,
    run: Run,
    aqr_col: str,
    a_mo: Mapping[tuple[int, int], float],
    ym_lo: tuple[int, int],
    ym_hi: tuple[int, int],
) -> dict[str, Any] | None:
    """Compute derived correlation and Sharpe gap for one free-vs-AQR pair.

    Args:
        label: Comparison slug.
        run: Free-instrument Run.
        aqr_col: AQR factor column name.
        a_mo: AQR monthly excess return series.
        ym_lo: Inclusive starting ``(year, month)``.
        ym_hi: Inclusive ending ``(year, month)``.
    """
    f_mo = _run_monthly_excess(run)
    # Align monthly excess returns strictly by shared calendar month.
    yms = sorted(ym for ym in (set(f_mo) & set(a_mo)) if ym_lo <= ym <= ym_hi)
    if len(yms) < 24:
        return None
    fv = np.array([f_mo[ym] for ym in yms], dtype=float)
    av = np.array([a_mo[ym] for ym in yms], dtype=float)
    f_sr = float(fv.mean() / fv.std(ddof=1) * math.sqrt(12.0))
    a_sr = float(av.mean() / av.std(ddof=1) * math.sqrt(12.0))
    return {
        "experiment": "aqr_compare",
        "label": label,
        "aqr_factor": aqr_col,
        "months": len(yms),
        "start_ym": f"{yms[0][0]:04d}-{yms[0][1]:02d}",
        "end_ym": f"{yms[-1][0]:04d}-{yms[-1][1]:02d}",
        "free_ann_ex": float(fv.mean() * 12.0),
        "free_ann_vol": float(fv.std(ddof=1) * math.sqrt(12.0)),
        "free_sr": f_sr,
        "aqr_ann_ex": float(av.mean() * 12.0),
        "aqr_ann_vol": float(av.std(ddof=1) * math.sqrt(12.0)),
        "aqr_sr": a_sr,
        "corr": float(np.corrcoef(fv, av)[0, 1]),
        "sr_gap": f_sr - a_sr,
    }


def run_aqr_comparison(
    xlsx_path: Path,
    free_runs: Mapping[str, Run],
    gross_12: Run,
) -> list[dict[str, Any]]:
    """Compare free-instrument TSMOM against AQR's 58-futures TSMOM factors.

    Args:
        xlsx_path: Local path to AQR's ``Time-Series-Momentum-Factors-Monthly.xlsx``.
        free_runs: Mapping of variant/class slugs to IBKR net Runs.
        gross_12: Gross (zero-friction) 12-instrument TSMOM Run.

    Returns:
        Derived aggregate ``aqr_compare`` rows (no raw AQR values).
    """
    if not xlsx_path.exists():
        return []
    # Load AQR monthly factors in memory and emit derived aggregate metrics only.
    factors = _load_aqr_tsmom(xlsx_path)
    pairs = (
        ("all-12-gross", gross_12, "TSMOM", (1994, 2), (2026, 12)),
        ("all-12-net", free_runs["tsmom-12-full"], "TSMOM", (1994, 2), (2026, 12)),
        ("all-12-net-pre2010", free_runs["tsmom-12-full"], "TSMOM", (1994, 2), (2009, 12)),
        ("all-12-net-post2010", free_runs["tsmom-12-full"], "TSMOM", (2010, 1), (2026, 12)),
        ("all-12-balanced-net", free_runs["tsmom-12-balanced"], "TSMOM", (2008, 5), (2026, 12)),
        ("nofut-8-net", free_runs["tsmom-8-nofut"], "TSMOM", (1994, 2), (2026, 12)),
        ("eq-4-net", free_runs["class-EQ"], "TSMOM^EQ", (1994, 2), (2026, 12)),
        ("fi-2-net", free_runs["class-FI"], "TSMOM^FI", (2003, 8), (2026, 12)),
        ("fx-2-net", free_runs["class-FX"], "TSMOM^FX", (1997, 11), (2026, 12)),
        ("cm-4-net", free_runs["tsmom-4-futures"], "TSMOM^CM", (2001, 9), (2026, 12)),
    )
    return [
        row
        for label, run, col, lo, hi in pairs
        if (row := _aqr_pair_row(label, run, col, factors[col], lo, hi)) is not None
    ]
