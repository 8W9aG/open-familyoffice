"""Empirical study for the crypto-vix-calm unit paper."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

from open_familyoffice.evaluation.stats import selection
from scripts.crypto_vix_calm_helpers import (
    SQRT_YEAR,
    Z_POWER_80,
    build_monthly_and_placebo,
    build_trades_and_spells,
    circular_block_bootstrap_diff,
    dsr_value,
    newey_west_t,
    summarize_series,
)

ROOT = Path(__file__).resolve().parents[1]
BACKTEST = ROOT / "backtests" / "crypto-vix-calm.json"
OUT = ROOT / "papers" / "crypto-vix-calm" / "results.jsonl"

PEERS = [
    "crypto-vix-calm",
    "crypto-credit-calm",
    "crypto-baa-calm",
    "crypto-baa-regime",
    "crypto-baa-turn",
    "crypto-dollar-falling",
    "crypto-dollar-falling-or-trend",
    "crypto-dollar-rising-half",
    "crypto-dollar-rising-year",
    "crypto-nasdaq-trend",
    "crypto-nasdaq-trend-two-votes",
    "crypto-real-yield-falling",
    "crypto-real-yield-shock",
    "crypto-m2-liquidity",
    "crypto-m2-liquidity-3m",
    "crypto-lending-standards",
    "crypto-junk-rally",
    "crypto-quality-flight-exit",
    "crypto-small-caps-lead",
    "crypto-fed-holdings-growth",
]

CRISES = [
    ("2018_volmageddon_bear", "2018-02-01", "2018-12-31"),
    ("2020_covid_crash", "2020-02-19", "2020-04-30"),
    ("2020_2021_post_covid_rally", "2020-05-01", "2021-11-10"),
    ("2022_tightening_ftx", "2022-01-01", "2022-12-31"),
    ("2025_2026_drawdown", "2025-10-01", "2026-12-12"),
]


def load_data() -> tuple[dict[str, Any], list[str], np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Load crypto-vix-calm backtest arrays and inclusive in-market mask."""
    data = json.loads(BACKTEST.read_text())
    dates = [row[0][:10] for row in data["series"]]
    strat = np.array([row[1] for row in data["series"]], dtype=float)
    bench = np.array([row[2] for row in data["series"]], dtype=float)
    bills = np.array(data["bills"], dtype=float)
    in_mkt = np.zeros(len(dates), dtype=bool)
    for start, end in data["trades"]:
        in_mkt[start : end + 1] = True
    return data, dates, strat, bench, bills, in_mkt


def build_window_metrics(  # long-function: evaluates 5 windows x 5 runs + paired comparisons
    dates: list[str],
    strat: np.ndarray,
    bench: np.ndarray,
    bills: np.ndarray,
    in_mkt: np.ndarray,
    mean_exp_full: float,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Build performance and paired comparison rows across five time windows.

    Args:
        dates: Daily ISO date strings.
        strat: Strategy net daily returns.
        bench: Monthly-reset 1/N benchmark daily returns.
        bills: Daily Treasury bill returns.
        in_mkt: Boolean in-market mask.
        mean_exp_full: Backtest mean gross exposure on the full sample.
    """
    # Evaluate full sample, Iyer publication split, and 2020 COVID regime split.
    vol_w = float(np.std(strat - bills, ddof=1) / np.std(bench - bills, ddof=1))
    windows = [
        ("full", np.ones(len(dates), dtype=bool), mean_exp_full),
        ("pre_iyer", np.array([dt <= "2022-01-11" for dt in dates]), None),
        ("post_iyer", np.array([dt > "2022-01-11" for dt in dates]), None),
        ("pre_2020", np.array([dt < "2020-01-01" for dt in dates]), None),
        ("post_2020", np.array([dt >= "2020-01-01" for dt in dates]), None),
    ]
    perf_rows: list[dict[str, Any]] = []
    comp_rows: list[dict[str, Any]] = []
    # Build matched-exposure, matched-volatility, and inverted controls per window.
    for wname, mask, fixed_exp in windows:
        s_w, b_w, f_w, m_w = strat[mask], bench[mask], bills[mask], in_mkt[mask]
        exp_w = fixed_exp if fixed_exp is not None else float(m_w.mean())
        ctrl_exp = exp_w * b_w + (1.0 - exp_w) * f_w
        inv = np.where(m_w, f_w, b_w)
        runs: list[tuple[str, np.ndarray, float]] = [
            ("strategy", s_w, exp_w),
            ("benchmark", b_w, 1.0),
            ("control_exp", ctrl_exp, exp_w),
            ("inverted", inv, float(1.0 - m_w.mean())),
        ]
        if wname == "full":
            runs.insert(3, ("control_vol", vol_w * b_w + (1.0 - vol_w) * f_w, vol_w))
        s_stats = summarize_series(s_w, f_w)
        for rname, arr, exposure in runs:
            row = {"kind": "performance", "window": wname, "run": rname, "exposure": exposure}
            row.update(summarize_series(arr, f_w))
            perf_rows.append(row)
            if rname != "strategy":
                boot = circular_block_bootstrap_diff(
                    s_w - f_w, arr - f_w, block=30, draws=5000, seed=0
                )
                hac_t, hac_p = newey_west_t(s_w - arr, lags=10)
                other_w = float(np.prod(1.0 + arr))
                comp_rows.append(
                    {
                        "kind": "comparison",
                        "window": wname,
                        "against": rname,
                        "sharpe_diff": boot["diff"],
                        "ci_lo": boot["ci_lo"],
                        "ci_hi": boot["ci_hi"],
                        "p_le_zero": boot["p_le_zero"],
                        "wealth_ratio": s_stats["wealth"] / max(1e-12, other_w),
                        "hac_t": hac_t,
                        "hac_p": hac_p,
                    }
                )
    return perf_rows, comp_rows


def build_years_and_loyo(  # long-function: calendar years, leave-one-year-out, and crisis windows
    dates: list[str],
    strat: np.ndarray,
    bench: np.ndarray,
    bills: np.ndarray,
    in_mkt: np.ndarray,
    mean_exp_full: float,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Build calendar-year, leave-one-year-out, and crisis-window rows.

    Args:
        dates: Daily ISO date strings.
        strat: Strategy daily returns.
        bench: Benchmark daily returns.
        bills: Daily Treasury bill returns.
        in_mkt: Boolean in-market mask.
        mean_exp_full: Full-sample mean gross exposure.
    """
    # Compute calendar-year returns, leave-one-year-out drops, and crisis windows.
    ctrl_full = mean_exp_full * bench + (1.0 - mean_exp_full) * bills
    years = sorted({dt[:4] for dt in dates})
    yr_rows: list[dict[str, Any]] = []
    loyo_rows: list[dict[str, Any]] = []
    # Drop each calendar year in turn to measure Sharpe-lead concentration.
    for yr in years:
        idx = np.array([dt[:4] == yr for dt in dates])
        sr = float(np.prod(1.0 + strat[idx]) - 1.0)
        br = float(np.prod(1.0 + bench[idx]) - 1.0)
        fr = float(np.prod(1.0 + bills[idx]) - 1.0)
        cr = float(np.prod(1.0 + ctrl_full[idx]) - 1.0)
        yr_rows.append(
            {
                "kind": "calendar_year",
                "year": yr,
                "days": int(idx.sum()),
                "in_frac": float(in_mkt[idx].mean()),
                "strat_ret": sr,
                "bench_ret": br,
                "bills_ret": fr,
                "ctrl_ret": cr,
                "diff_vs_bench": sr - br,
                "diff_vs_ctrl": sr - cr,
            }
        )
        keep = ~idx
        s_k, b_k, f_k = strat[keep], bench[keep], bills[keep]
        c_k = float(in_mkt[keep].mean()) * b_k + (1.0 - float(in_mkt[keep].mean())) * f_k
        st_s, st_c = summarize_series(s_k, f_k), summarize_series(c_k, f_k)
        es_k = (s_k - f_k).tolist()
        stepm_pass = bool(
            selection.stepm([es_k], [0.0] * len(es_k), alpha=0.10, block=21, lags=10, seed=0)
        )
        loyo_rows.append(
            {
                "kind": "leave_one_year_out",
                "dropped_year": yr,
                "strat_sharpe": st_s["sharpe_naive"],
                "ctrl_sharpe": st_c["sharpe_naive"],
                "sharpe_diff": st_s["sharpe_naive"] - st_c["sharpe_naive"],
                "wealth_ratio": st_s["wealth"] / max(1e-12, st_c["wealth"]),
                "stepm_10_pass": stepm_pass,
            }
        )
    crisis_rows = [
        {
            "kind": "crisis_window",
            "name": cname,
            "start": start,
            "end": end,
            "days": int((idx := np.array([start <= dt <= end for dt in dates])).sum()),
            "in_days": int(in_mkt[idx].sum()),
            "in_frac": float(in_mkt[idx].mean()),
            "strat_ret": float(np.prod(1.0 + strat[idx]) - 1.0),
            "bench_ret": float(np.prod(1.0 + bench[idx]) - 1.0),
            "ctrl_ret": float(np.prod(1.0 + ctrl_full[idx]) - 1.0),
        }
        for cname, start, end in CRISES
    ]
    return yr_rows, loyo_rows, crisis_rows


def build_stepm_peers_and_power(  # long-function: StepM grid, 20 peers, DSR, and paper length
    dates: list[str],
    strat: np.ndarray,
    bench: np.ndarray,
    bills: np.ndarray,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Build StepM stability, 20 crypto-macro peers, DSR sensitivity, and paper-trading length.

    Args:
        dates: Daily ISO date strings.
        strat: Strategy daily returns.
        bench: Benchmark daily returns.
        bills: Daily Treasury bill returns.
    """
    # Test StepM stability, 20 crypto-macro peers, DSR curves, and 80%-power horizons.
    es_full = (strat - bills).tolist()
    post_mask = np.array([dt > "2022-01-11" for dt in dates])
    es_post = (strat[post_mask] - bills[post_mask]).tolist()
    stepm_rows: list[dict[str, Any]] = []
    for wname, series in [("full", es_full), ("post_iyer", es_post)]:
        zeros = [0.0] * len(series)
        for alpha in (0.10, 0.05):
            passes = sum(
                1
                for sd in range(10)
                if selection.stepm([series], zeros, alpha=alpha, block=21, lags=10, seed=sd)
            )
            stepm_rows.append(
                {
                    "kind": "stepm_check",
                    "window": wname,
                    "group": "seeds",
                    "alpha": alpha,
                    "passes": passes,
                    "total": 10,
                }
            )
        for block, lags in [(5, 3), (10, 5), (21, 10), (30, 10), (63, 21), (90, 30)]:
            stepm_rows.append(
                {
                    "kind": "stepm_check",
                    "window": wname,
                    "group": "block_lags",
                    "block": block,
                    "lags": lags,
                    "pass_10": bool(
                        selection.stepm([series], zeros, alpha=0.10, block=block, lags=lags, seed=0)
                    ),
                    "pass_05": bool(
                        selection.stepm([series], zeros, alpha=0.05, block=block, lags=lags, seed=0)
                    ),
                }
            )
    # Collect all 20 crypto-macro peers to anchor cross-sectional DSR variance.
    peer_rows: list[dict[str, Any]] = []
    for pid in PEERS:
        pdata = json.loads((ROOT / "backtests" / f"{pid}.json").read_text())
        pm, ps = pdata["metrics"], pdata["strategy, net"]
        peer_rows.append(
            {
                "kind": "peer",
                "id": pid,
                "verdict": pdata["verdict"],
                "sharpe": ps["sharpe"],
                "cagr": ps["a year"],
                "max_dd": ps["max drawdown"],
                "exposure": pm["mean gross exposure"],
                "dsr": pm["dsr"],
                "null_p": pm.get("exposure null p-value"),
            }
        )
    peer_std_ann = float(np.std([r["sharpe"] for r in peer_rows], ddof=1))
    peer_std_daily = peer_std_ann / SQRT_YEAR
    dsr_rows = [
        {
            "kind": "dsr_sensitivity",
            "window": wname,
            "n_trials": n_t,
            "peer_std_ann": peer_std_ann,
            "dsr": dsr_value(
                st["sharpe_daily"], st["n"], st["skew"], st["kurt"], n_t, peer_std_daily
            ),
        }
        for wname, arr_r, arr_f in [
            ("full", strat, bills),
            ("post_iyer", strat[post_mask], bills[post_mask]),
        ]
        for st in [summarize_series(arr_r, arr_f)]
        for n_t in (1, 2, 3, 5, 10, 20, 50)
    ]
    es_s, es_b = strat - bills, bench - bills
    rho_full = float(np.corrcoef(es_s, es_b)[0, 1])
    rho_post = float(np.corrcoef(es_s[post_mask], es_b[post_mask])[0, 1])
    st_f, st_bf = summarize_series(strat, bills), summarize_series(bench, bills)
    st_p = summarize_series(strat[post_mask], bills[post_mask])
    st_bp = summarize_series(bench[post_mask], bills[post_mask])
    dsr_full = st_f["sharpe_naive"] - st_bf["sharpe_naive"]
    dsr_post = st_p["sharpe_naive"] - st_bp["sharpe_naive"]
    after_tax_ann_diff = 0.004898 * SQRT_YEAR
    power_rows = [
        {
            "kind": "paper_trading",
            "test": "strategy_gt_bills_full",
            "effect_ann": st_f["sharpe_naive"],
            "years_80pct": (Z_POWER_80 / st_f["sharpe_naive"]) ** 2,
        },
        {
            "kind": "paper_trading",
            "test": "strategy_gt_bills_post_iyer",
            "effect_ann": st_p["sharpe_naive"],
            "years_80pct": (Z_POWER_80 / st_p["sharpe_naive"]) ** 2,
        },
        {
            "kind": "paper_trading",
            "test": "paired_sharpe_full_pretax",
            "effect_ann": dsr_full,
            "rho": rho_full,
            "years_80pct": 2.0 * (1.0 - rho_full) * (Z_POWER_80 / dsr_full) ** 2,
        },
        {
            "kind": "paper_trading",
            "test": "paired_sharpe_post_iyer_pretax",
            "effect_ann": dsr_post,
            "rho": rho_post,
            "years_80pct": 2.0 * (1.0 - rho_post) * (Z_POWER_80 / dsr_post) ** 2,
        },
        {
            "kind": "paper_trading",
            "test": "paired_sharpe_full_after_tax",
            "effect_ann": after_tax_ann_diff,
            "rho": rho_full,
            "years_80pct": 2.0 * (1.0 - rho_full) * (Z_POWER_80 / after_tax_ann_diff) ** 2,
        },
    ]
    return stepm_rows, peer_rows, dsr_rows, power_rows


def build_wealth_points(
    dates: list[str],
    strat: np.ndarray,
    bench: np.ndarray,
    bills: np.ndarray,
    in_mkt: np.ndarray,
    mean_exp_full: float,
) -> list[dict[str, Any]]:
    """Sample weekly wealth and drawdown points for Figure 1.

    Args:
        dates: Daily ISO date strings.
        strat: Strategy daily returns.
        bench: Benchmark daily returns.
        bills: Daily Treasury bill returns.
        in_mkt: Boolean in-market mask.
        mean_exp_full: Full-sample mean gross exposure.
    """
    # Sample weekly equity and drawdown curves to keep Figure 1 compact.
    ctrl = mean_exp_full * bench + (1.0 - mean_exp_full) * bills
    eq_s, eq_b, eq_c = np.cumprod(1.0 + strat), np.cumprod(1.0 + bench), np.cumprod(1.0 + ctrl)
    dd_s = eq_s / np.maximum.accumulate(np.concatenate([[1.0], eq_s]))[1:] - 1.0
    dd_b = eq_b / np.maximum.accumulate(np.concatenate([[1.0], eq_b]))[1:] - 1.0
    dd_c = eq_c / np.maximum.accumulate(np.concatenate([[1.0], eq_c]))[1:] - 1.0
    # Keep every seventh day plus the final bar so Figure 1 matches the exact endpoint.
    idxs = list(range(0, len(dates), 7))
    if idxs[-1] != len(dates) - 1:
        idxs.append(len(dates) - 1)
    return [
        {
            "kind": "wealth_point",
            "date": dates[i],
            "in_mkt": bool(in_mkt[i]),
            "strat_w": round(float(eq_s[i]), 4),
            "bench_w": round(float(eq_b[i]), 4),
            "ctrl_w": round(float(eq_c[i]), 4),
            "strat_dd": round(float(dd_s[i]), 4),
            "bench_dd": round(float(dd_b[i]), 4),
            "ctrl_dd": round(float(dd_c[i]), 4),
        }
        for i in idxs
    ]


def main() -> None:  # long-function: orchestrates full study and writes results.jsonl
    """Run the full crypto-vix-calm empirical study and write results.jsonl."""
    # Assemble all structured study outputs into one deterministic JSONL ledger.
    data, dates, strat, bench, bills, in_mkt = load_data()
    mean_exp = float(data["metrics"]["mean gross exposure"])
    # Evaluate full sample, Iyer publication split, and 2020 COVID regime split.
    vol_w = float(np.std(strat - bills, ddof=1) / np.std(bench - bills, ddof=1))
    meta = {
        "kind": "meta",
        "strategy": data["strategy"],
        "start": dates[0],
        "end": dates[-1],
        "periods": len(dates),
        "in_mkt_days": int(in_mkt.sum()),
        "time_in_market": float(in_mkt.mean()),
        "mean_gross_exposure": mean_exp,
        "vol_match_weight": vol_w,
        "n_trades": len(data["trades"]),
        "verdict": data["verdict"],
        "backtest_net": data["strategy, net"],
        "backtest_bh": data["buy and hold"],
        "backtest_1n": data["1/N"],
        "backtest_metrics": data["metrics"],
        "backtest_oos": data["out of sample"],
        "backtest_factors": data["factors"],
        "backtest_in_market": data["in_market"],
    }
    perf_rows, comp_rows = build_window_metrics(dates, strat, bench, bills, in_mkt, mean_exp)
    m_rows, m_summ, placebo_summ, placebo_hist = build_monthly_and_placebo(
        dates, strat, bench, bills, in_mkt
    )
    yr_rows, loyo_rows, crisis_rows = build_years_and_loyo(
        dates, strat, bench, bills, in_mkt, mean_exp
    )
    trade_rows, spell_rows = build_trades_and_spells(dates, strat, bench, bills, data["trades"])
    stepm_rows, peer_rows, dsr_rows, power_rows = build_stepm_peers_and_power(
        dates, strat, bench, bills
    )
    wealth_rows = build_wealth_points(dates, strat, bench, bills, in_mkt, mean_exp)
    all_rows: list[dict[str, Any]] = [
        meta,
        *perf_rows,
        *comp_rows,
        *m_summ,
        placebo_summ,
        *placebo_hist,
        *yr_rows,
        *loyo_rows,
        *crisis_rows,
        *trade_rows,
        *spell_rows,
        *stepm_rows,
        *peer_rows,
        *dsr_rows,
        *power_rows,
        *m_rows,
        *wealth_rows,
    ]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(json.dumps(r) for r in all_rows) + "\n")
    print(f"Wrote {len(all_rows)} rows to {OUT}")


if __name__ == "__main__":
    main()
