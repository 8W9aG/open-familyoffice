"""Monthly placebo, sibling, yearly, LOYO, and crisis helpers for crypto-real-yield-or-trend-6m."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np

from scripts.crypto_vix_calm_helpers import (
    circular_block_bootstrap_diff,
    newey_west_t,
    summarize_series,
)

ROOT = Path(__file__).resolve().parents[1]
COMMON_DATE = "2017-04-01"

CRISES = [
    ("2018_crypto_winter", "2018-02-01", "2018-12-31"),
    ("2020_covid_crash", "2020-02-19", "2020-04-30"),
    ("2020_2021_rally", "2020-05-01", "2021-11-10"),
    ("2022_tightening", "2022-01-01", "2022-12-31"),
    ("2023_recovery", "2023-01-01", "2023-12-31"),
    ("2025_2026_drawdown", "2025-08-13", "2026-12-12"),
]


def build_monthly_placebo(  # long-function: 131 monthly states + 2,000-draw placebos
    dates: list[str],
    strat: np.ndarray,
    bench: np.ndarray,
    bills: np.ndarray,
    in_mkt: np.ndarray,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any], list[dict[str, Any]]]:
    """Build monthly state rows, regime summaries, and permutation/shift placebos.

    Args:
        dates: Daily ISO date strings.
        strat: Strategy net daily returns.
        bench: Benchmark daily returns.
        bills: Daily Treasury bill returns.
        in_mkt: Boolean in-market mask.
    """
    months = sorted({dt[:7] for dt in dates})
    m_rows: list[dict[str, Any]] = []
    for ym in months:
        idx = [i for i, dt in enumerate(dates) if dt[:7] == ym]
        s_r = float(np.prod(1.0 + strat[idx]) - 1.0)
        b_r = float(np.prod(1.0 + bench[idx]) - 1.0)
        f_r = float(np.prod(1.0 + bills[idx]) - 1.0)
        frac = float(np.mean(in_mkt[idx]))
        m_rows.append(
            {
                "kind": "month",
                "month": ym,
                "days": len(idx),
                "in_frac": frac,
                "state": "in" if frac >= 0.5 else "out",
                "strat_ret": s_r,
                "bench_ret": b_r,
                "bills_ret": f_r,
                "bench_excess": b_r - f_r,
            }
        )
    summaries: list[dict[str, Any]] = []
    rng = np.random.default_rng(1)
    # Summarize benchmark excess returns during active vs all-bills months across subwindows.
    for wname, pred in [
        ("full", lambda _ym: True),
        ("common_17_04", lambda ym: ym >= "2017-04"),
        ("pre_2020", lambda ym: ym < "2020-01"),
        ("post_2020", lambda ym: ym >= "2020-01"),
        ("pre_karau", lambda ym: ym <= "2021-11"),
        ("post_karau", lambda ym: ym > "2021-11"),
    ]:
        sub = [r for r in m_rows if pred(r["month"])]
        ex = np.array([r["bench_excess"] for r in sub], dtype=float)
        st = np.array([r["state"] == "in" for r in sub], dtype=bool)
        b_in, b_out = ex[st], ex[~st]
        gap = float(b_in.mean() - b_out.mean())
        welch = gap / math.sqrt(b_in.var(ddof=1) / len(b_in) + b_out.var(ddof=1) / len(b_out))
        n_in = int(st.sum())
        perm_ge = sum(
            1
            for _ in range(2000)
            if float(ex[(p := rng.permutation(len(ex)))[:n_in]].mean() - ex[p[n_in:]].mean()) >= gap
        )
        shift_ge = 1 + sum(
            1
            for sh in range(1, len(ex))
            if float(ex[(s := np.roll(st, sh))].mean() - ex[~s].mean()) >= gap
        )
        summaries.append(
            {
                "kind": "monthly_summary",
                "window": wname,
                "months": len(sub),
                "in_months": n_in,
                "out_months": len(sub) - n_in,
                "in_mean": float(b_in.mean()),
                "in_median": float(np.median(b_in)),
                "out_mean": float(b_out.mean()),
                "out_median": float(np.median(b_out)),
                "gap": gap,
                "welch_t": welch,
                "perm_p": perm_ge / 2000.0,
                "shift_p": shift_ge / len(ex),
            }
        )
    # Run 2,000 random monthly permutations and 130 circular shifts against the observed gate.
    b_arr = np.array([r["bench_ret"] for r in m_rows], dtype=float)
    f_arr = np.array([r["bills_ret"] for r in m_rows], dtype=float)
    st_all = np.array([r["state"] == "in" for r in m_rows], dtype=bool)
    n_m, n_in_all = len(m_rows), int(st_all.sum())
    obs_m = np.where(st_all, b_arr, f_arr) - f_arr
    obs_sr = float(obs_m.mean() / obs_m.std(ddof=1) * math.sqrt(12.0))
    ctrl_m = (n_in_all / n_m) * b_arr + (1.0 - n_in_all / n_m) * f_arr
    ctrl_w = float(np.prod(1.0 + ctrl_m))
    obs_w_ratio = float(np.prod(1.0 + np.where(st_all, b_arr, f_arr)) / ctrl_w)
    rng_p = np.random.default_rng(1)
    rand_srs, rand_wr = np.empty(2000, dtype=float), np.empty(2000, dtype=float)
    for i in range(2000):
        mask = np.zeros(n_m, dtype=bool)
        mask[rng_p.choice(n_m, size=n_in_all, replace=False)] = True
        r_m = np.where(mask, b_arr, f_arr)
        ex_m = r_m - f_arr
        rand_srs[i] = float(ex_m.mean() / ex_m.std(ddof=1) * math.sqrt(12.0))
        rand_wr[i] = float(np.prod(1.0 + r_m) / ctrl_w)
    shift_srs = [
        float(
            (ex_s := np.where(np.roll(st_all, sh), b_arr, f_arr) - f_arr).mean()
            / ex_s.std(ddof=1)
            * math.sqrt(12.0)
        )
        for sh in range(1, n_m)
    ]
    shift_ge_obs = sum(1 for v in shift_srs if v >= obs_sr)
    placebo_summary = {
        "kind": "placebo_summary",
        "months": n_m,
        "in_months": n_in_all,
        "obs_monthly_sharpe": obs_sr,
        "obs_wealth_ratio": obs_w_ratio,
        "rand_median": float(np.median(rand_srs)),
        "rand_p5": float(np.percentile(rand_srs, 5)),
        "rand_p95": float(np.percentile(rand_srs, 95)),
        "rand_p_ge_obs": float(np.mean(rand_srs >= obs_sr)),
        "rand_wr_p_ge_obs": float(np.mean(rand_wr >= obs_w_ratio)),
        "shift_count": n_m - 1,
        "shift_ge_obs": shift_ge_obs,
        "shift_p": (shift_ge_obs + 1) / n_m,
        "shift_max": float(max(shift_srs)),
        "shift_values": [round(v, 4) for v in shift_srs],
    }
    counts, edges = np.histogram(rand_srs, bins=24, range=(0.5, 1.8))
    hist_rows = [
        {
            "kind": "placebo_hist",
            "x0": float(edges[i]),
            "x1": float(edges[i + 1]),
            "count": int(counts[i]),
        }
        for i in range(len(counts))
    ]
    return m_rows, summaries, placebo_summary, hist_rows


def build_sibling_and_years(  # long-function: 6m vs 10m + years + LOYO + crises
    dates: list[str],
    strat: np.ndarray,
    bench: np.ndarray,
    bills: np.ndarray,
    in_mkt: np.ndarray,
    mean_exp_full: float,
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Build sibling 10m head-to-head comparison, yearly, LOYO, and crisis rows.

    Args:
        dates: Daily ISO date strings.
        strat: Strategy net daily returns.
        bench: Benchmark daily returns.
        bills: Daily Treasury bill returns.
        in_mkt: Boolean in-market mask.
        mean_exp_full: Backtest mean gross exposure on the full sample.
    """
    sib10 = json.loads((ROOT / "backtests" / "crypto-real-yield-or-trend.json").read_text())
    s10_map = {row[0][:10]: float(row[1]) for row in sib10["series"]}
    c_idx = [i for i, dt in enumerate(dates) if dt >= COMMON_DATE and dt in s10_map]
    r6_c = np.array([strat[i] for i in c_idx], dtype=float)
    r10_c = np.array([s10_map[dates[i]] for i in c_idx], dtype=float)
    rf_c = np.array([bills[i] for i in c_idx], dtype=float)
    s6_c = summarize_series(r6_c, rf_c)
    s10_c = summarize_series(r10_c, rf_c)
    boot_sib = circular_block_bootstrap_diff(
        r6_c - rf_c, r10_c - rf_c, block=30, draws=5000, seed=0
    )
    t_sib, p_sib = newey_west_t(r6_c - r10_c, lags=10)
    rho_sib = float(np.corrcoef(r6_c - rf_c, r10_c - rf_c)[0, 1])
    sibling_cmp = {
        "kind": "sibling_compare",
        "start": dates[c_idx[0]],
        "end": dates[c_idx[-1]],
        "days": len(c_idx),
        "six_m_wealth": s6_c["wealth"],
        "six_m_cagr": s6_c["cagr"],
        "six_m_sharpe": s6_c["sharpe_naive"],
        "six_m_max_dd": s6_c["max_dd"],
        "ten_m_wealth": s10_c["wealth"],
        "ten_m_cagr": s10_c["cagr"],
        "ten_m_sharpe": s10_c["sharpe_naive"],
        "ten_m_max_dd": s10_c["max_dd"],
        "wealth_ratio": s6_c["wealth"] / s10_c["wealth"],
        "rho": rho_sib,
        "hac_t": t_sib,
        "hac_p": p_sib,
        **boot_sib,
    }
    ctrl_full = mean_exp_full * bench + (1.0 - mean_exp_full) * bills
    year_rows: list[dict[str, Any]] = []
    loyo_rows: list[dict[str, Any]] = []
    # Compute yearly returns and leave-one-year-out paired Sharpe differences.
    for yr in sorted({dt[:4] for dt in dates}):
        idx = [i for i, dt in enumerate(dates) if dt[:4] == yr]
        s_y, b_y, f_y, c_y = strat[idx], bench[idx], bills[idx], ctrl_full[idx]
        s10_idx = [i for i in idx if dates[i] in s10_map]
        s10_ret = (
            float(np.prod([1.0 + s10_map[dates[i]] for i in s10_idx]) - 1.0) if s10_idx else None
        )
        s_ret = float(np.prod(1.0 + s_y) - 1.0)
        b_ret = float(np.prod(1.0 + b_y) - 1.0)
        c_ret = float(np.prod(1.0 + c_y) - 1.0)
        year_rows.append(
            {
                "kind": "year",
                "year": int(yr),
                "days": len(idx),
                "in_frac": float(np.mean(in_mkt[idx])),
                "strat_ret": s_ret,
                "ten_m_ret": s10_ret,
                "bench_ret": b_ret,
                "ctrl_ret": c_ret,
                "diff_vs_ctrl": s_ret - c_ret,
                "strat_sharpe": summarize_series(s_y, f_y)["sharpe_naive"],
                "ctrl_sharpe": summarize_series(c_y, f_y)["sharpe_naive"],
            }
        )
        keep = np.array([dt[:4] != yr for dt in dates])
        sk = summarize_series(strat[keep], bills[keep])
        ck = summarize_series(ctrl_full[keep], bills[keep])
        loyo_rows.append(
            {
                "kind": "loyo",
                "dropped_year": int(yr),
                "strat_sharpe": sk["sharpe_naive"],
                "ctrl_sharpe": ck["sharpe_naive"],
                "sharpe_diff": sk["sharpe_naive"] - ck["sharpe_naive"],
                "wealth_ratio": sk["wealth"] / ck["wealth"],
            }
        )
    crisis_rows: list[dict[str, Any]] = []
    for cname, start, end in CRISES:
        idx = [i for i, dt in enumerate(dates) if start <= dt <= end]
        s_c, b_c, f_c = strat[idx], bench[idx], bills[idx]
        c_c = mean_exp_full * b_c + (1.0 - mean_exp_full) * f_c
        s_st = summarize_series(s_c, f_c)
        b_st = summarize_series(b_c, f_c)
        c_st = summarize_series(c_c, f_c)
        crisis_rows.append(
            {
                "kind": "crisis",
                "window": cname,
                "start": dates[idx[0]],
                "end": dates[idx[-1]],
                "days": len(idx),
                "in_frac": float(np.mean(in_mkt[idx])),
                "strat_ret": s_st["wealth"] - 1.0,
                "bench_ret": b_st["wealth"] - 1.0,
                "ctrl_ret": c_st["wealth"] - 1.0,
                "strat_dd": s_st["max_dd"],
                "bench_dd": b_st["max_dd"],
                "ctrl_dd": c_st["max_dd"],
            }
        )
    return sibling_cmp, year_rows, loyo_rows, crisis_rows
