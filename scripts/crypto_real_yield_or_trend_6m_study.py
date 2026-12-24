"""Empirical study for the crypto-real-yield-or-trend-6m unit paper."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

from open_familyoffice.evaluation.stats import selection
from scripts.crypto_real_yield_or_trend_6m_helpers import (
    COMMON_DATE,
    build_monthly_placebo,
    build_sibling_and_years,
)
from scripts.crypto_vix_calm_helpers import (
    SQRT_YEAR,
    Z_POWER_80,
    build_trades_and_spells,
    circular_block_bootstrap_diff,
    dsr_value,
    newey_west_t,
    summarize_series,
)

ROOT = Path(__file__).resolve().parents[1]
BACKTEST = ROOT / "backtests" / "crypto-real-yield-or-trend-6m.json"
OUT = ROOT / "papers" / "crypto-real-yield-or-trend-6m" / "results.jsonl"
KARAU_DATE = "2021-11-19"

FAMILY = [
    "crypto-real-yield-falling",
    "crypto-real-yield-shock",
    "crypto-real-yield-or-trend",
    "crypto-real-yield-or-trend-6m",
]

PEERS = [
    "crypto-real-yield-or-trend-6m",
    "crypto-real-yield-or-trend",
    "crypto-real-yield-shock",
    "crypto-real-yield-falling",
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
    "crypto-m2-liquidity",
    "crypto-m2-liquidity-3m",
    "crypto-lending-standards",
    "crypto-junk-rally",
    "crypto-quality-flight-exit",
    "crypto-small-caps-lead",
    "crypto-fed-holdings-growth",
]


def load_data() -> tuple[dict[str, Any], list[str], np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Load crypto-real-yield-or-trend-6m backtest arrays and in-market mask."""
    data = json.loads(BACKTEST.read_text())
    dates = [row[0][:10] for row in data["series"]]
    strat = np.array([row[1] for row in data["series"]], dtype=float)
    bench = np.array([row[2] for row in data["series"]], dtype=float)
    bills = np.array(data["bills"], dtype=float)
    in_mkt = np.zeros(len(dates), dtype=bool)
    for start, end in data["trades"]:
        in_mkt[start : end + 1] = True
    return data, dates, strat, bench, bills, in_mkt


def build_window_metrics(  # long-function: evaluates 6 windows x 4-5 runs + paired comparisons
    dates: list[str],
    strat: np.ndarray,
    bench: np.ndarray,
    bills: np.ndarray,
    in_mkt: np.ndarray,
    mean_exp_full: float,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Build performance and paired comparison rows across six time windows.

    Args:
        dates: Daily ISO date strings.
        strat: Strategy net daily returns.
        bench: Monthly-reset 1/N benchmark daily returns.
        bills: Daily Treasury bill returns.
        in_mkt: Boolean in-market mask.
        mean_exp_full: Backtest mean gross exposure on the full sample.
    """
    vol_w = float(np.std(strat - bills, ddof=1) / np.std(bench - bills, ddof=1))
    windows = [
        ("full", np.ones(len(dates), dtype=bool)),
        ("common_17_04", np.array([dt >= COMMON_DATE for dt in dates])),
        ("pre_2020", np.array([dt < "2020-01-01" for dt in dates])),
        ("post_2020", np.array([dt >= "2020-01-01" for dt in dates])),
        ("pre_karau", np.array([dt <= KARAU_DATE for dt in dates])),
        ("post_karau", np.array([dt > KARAU_DATE for dt in dates])),
    ]
    perf_rows: list[dict[str, Any]] = []
    comp_rows: list[dict[str, Any]] = []
    # Evaluate strategy against benchmark, matched-exposure, matched-vol, and inverted controls.
    for wname, mask in windows:
        s_w, b_w, f_w, m_w = strat[mask], bench[mask], bills[mask], in_mkt[mask]
        ctrl_exp = mean_exp_full * b_w + (1.0 - mean_exp_full) * f_w
        inv = np.where(m_w, f_w, b_w)
        runs: list[tuple[str, np.ndarray, float]] = [
            ("strategy", s_w, mean_exp_full if wname == "full" else float(m_w.mean())),
            ("benchmark", b_w, 1.0),
            ("control_exp", ctrl_exp, mean_exp_full),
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
                t_hac, p_hac = newey_west_t(s_w - arr, lags=10)
                comp_rows.append(
                    {
                        "kind": "comparison",
                        "window": wname,
                        "vs": rname,
                        "wealth_ratio": s_stats["wealth"] / float(np.prod(1.0 + arr)),
                        "cagr_diff": s_stats["cagr"] - float(row["cagr"]),
                        "dd_diff": s_stats["max_dd"] - float(row["max_dd"]),
                        "mean_excess_daily": float(np.mean(s_w - arr)),
                        "hac_t": t_hac,
                        "hac_p": p_hac,
                        **boot,
                    }
                )
    return perf_rows, comp_rows


def build_stepm_dsr_power(  # long-function: StepM grid + peer DSR + 80%-power lengths
    dates: list[str],
    strat: np.ndarray,
    bench: np.ndarray,
    bills: np.ndarray,
    mean_exp_full: float,
    comp_full_ctrl: dict[str, Any],
    sibling_cmp: dict[str, Any],
) -> tuple[
    list[dict[str, Any]],
    list[dict[str, Any]],
    list[dict[str, Any]],
    list[dict[str, Any]],
    list[dict[str, Any]],
]:
    """Run StepM stability, peer DSR sensitivity, and paper-trading horizons.

    Args:
        dates: Daily ISO date strings.
        strat: Strategy net daily returns.
        bench: Benchmark daily returns.
        bills: Daily Treasury bill returns.
        mean_exp_full: Backtest mean gross exposure on the full sample.
        comp_full_ctrl: Full-sample comparison row against control_exp.
        sibling_cmp: Common-sample comparison row against 10m sibling.
    """
    stepm_rows: list[dict[str, Any]] = []
    win_masks = [
        ("full", np.ones(len(dates), dtype=bool)),
        ("common_17_04", np.array([dt >= COMMON_DATE for dt in dates])),
        ("post_karau", np.array([dt > KARAU_DATE for dt in dates])),
    ]
    # Check StepM seed stability and block/lag sensitivity across windows at 10% and 5% FWER.
    for wname, mask in win_masks:
        s_ex = (strat[mask] - bills[mask]).tolist()
        zeros = [0.0] * len(s_ex)
        for alpha in (0.10, 0.05):
            seed_passes = sum(
                1
                for sd in range(10)
                if selection.stepm([s_ex], zeros, alpha=alpha, block=21, lags=10, seed=sd)
            )
            stepm_rows.append(
                {
                    "kind": "stepm_check",
                    "window": wname,
                    "group": "seeds",
                    "alpha": alpha,
                    "passes": seed_passes,
                    "total": 10,
                }
            )
            blk_pairs = [(10, 5), (21, 5), (21, 10), (30, 10), (30, 15), (42, 15)]
            blk_passes = sum(
                1
                for blk, lg in blk_pairs
                if selection.stepm([s_ex], zeros, alpha=alpha, block=blk, lags=lg, seed=0)
            )
            stepm_rows.append(
                {
                    "kind": "stepm_check",
                    "window": wname,
                    "group": "blocks",
                    "alpha": alpha,
                    "passes": blk_passes,
                    "total": len(blk_pairs),
                }
            )
    peer_rows: list[dict[str, Any]] = []
    for pid in PEERS:
        p = ROOT / "backtests" / f"{pid}.json"
        if not p.exists():
            continue
        pd = json.loads(p.read_text())
        peer_rows.append(
            {
                "kind": "peer",
                "id": pid,
                "in_family": pid in FAMILY,
                "verdict": pd["verdict"],
                "sharpe": float(pd["strategy, net"]["sharpe"]),
                "cagr": float(pd["strategy, net"]["a year"]),
                "max_dd": float(pd["strategy, net"]["max drawdown"]),
                "exposure": float(pd["metrics"]["mean gross exposure"]),
                "time_in_market": float(pd["metrics"]["time in market"]),
                "dsr": float(pd["metrics"]["dsr"]),
                "null_p": float(pd["metrics"].get("exposure null p-value", 1.0)),
            }
        )
    peer_sr_std = float(np.std([r["sharpe"] for r in peer_rows], ddof=1)) / SQRT_YEAR
    fam_sr_std = (
        float(np.std([r["sharpe"] for r in peer_rows if r["in_family"]], ddof=1)) / SQRT_YEAR
    )
    dsr_rows: list[dict[str, Any]] = []
    # Compute DSR across trial counts for full, common, and post-Karau windows.
    for wname, mask in win_masks:
        st = summarize_series(strat[mask], bills[mask])
        for pool_name, sr_sd in [("peers_22", peer_sr_std), ("family_4", fam_sr_std)]:
            for n_tr in [1, 2, 4, 8, 12, 22, 30, 50]:
                dsr_rows.append(
                    {
                        "kind": "dsr_curve",
                        "window": wname,
                        "pool": pool_name,
                        "n_trials": n_tr,
                        "sr_std_ann": sr_sd * SQRT_YEAR,
                        "dsr": dsr_value(
                            st["sharpe_daily"], int(mask.sum()), st["skew"], st["kurt"], n_tr, sr_sd
                        ),
                    }
                )
    s_full = summarize_series(strat, bills)
    ctrl_full = mean_exp_full * bench + (1.0 - mean_exp_full) * bills
    rho_ctrl = float(np.corrcoef(strat - bills, ctrl_full - bills)[0, 1])
    var_factor = (
        1.0
        - s_full["skew"] * s_full["sharpe_daily"]
        + ((s_full["kurt"] - 1.0) / 4.0) * s_full["sharpe_daily"] ** 2
    )
    yrs_vs_bills_naive = (Z_POWER_80 / s_full["sharpe_naive"]) ** 2 * var_factor
    yrs_vs_bills_lo = (Z_POWER_80 / s_full["sharpe_lo"]) ** 2 * var_factor
    dsr_ctrl = float(comp_full_ctrl["diff"])
    yrs_vs_ctrl = 2.0 * (1.0 - rho_ctrl) * (Z_POWER_80 / max(dsr_ctrl, 1e-6)) ** 2
    yrs_vs_ctrl_tax = 2.0 * (1.0 - rho_ctrl) * (Z_POWER_80 / (0.007493 * SQRT_YEAR)) ** 2
    dsr_sib = float(sibling_cmp["diff"])
    rho_sib = float(sibling_cmp["rho"])
    yrs_vs_sib = 2.0 * (1.0 - rho_sib) * (Z_POWER_80 / max(dsr_sib, 1e-6)) ** 2
    power_rows = [
        {
            "kind": "paper_length",
            "test": "strategy_vs_bills_naive",
            "effect_ann": s_full["sharpe_naive"],
            "years_80pct": yrs_vs_bills_naive,
        },
        {
            "kind": "paper_length",
            "test": "strategy_vs_bills_lo",
            "effect_ann": s_full["sharpe_lo"],
            "years_80pct": yrs_vs_bills_lo,
        },
        {
            "kind": "paper_length",
            "test": "paired_vs_control_pretax",
            "effect_ann": dsr_ctrl,
            "rho": rho_ctrl,
            "years_80pct": yrs_vs_ctrl,
        },
        {
            "kind": "paper_length",
            "test": "paired_vs_bench_aftertax",
            "effect_ann": 0.007493 * SQRT_YEAR,
            "rho": rho_ctrl,
            "years_80pct": yrs_vs_ctrl_tax,
        },
        {
            "kind": "paper_length",
            "test": "paired_vs_10m_common",
            "effect_ann": dsr_sib,
            "rho": rho_sib,
            "years_80pct": yrs_vs_sib,
        },
    ]
    vol_w = float(np.std(strat - bills, ddof=1) / np.std(bench - bills, ddof=1))
    return (
        stepm_rows,
        peer_rows,
        dsr_rows,
        power_rows,
        [{"kind": "vol_weight", "vol_weight": vol_w}],
    )


def build_weekly_curve(
    dates: list[str], strat: np.ndarray, bench: np.ndarray, bills: np.ndarray, mean_exp_full: float
) -> list[dict[str, Any]]:
    """Build weekly wealth and drawdown curve rows for plotting.

    Args:
        dates: Daily ISO date strings.
        strat: Strategy net daily returns.
        bench: Benchmark daily returns.
        bills: Daily Treasury bill returns.
        mean_exp_full: Backtest mean gross exposure on the full sample.
    """
    ctrl = mean_exp_full * bench + (1.0 - mean_exp_full) * bills
    eq_s, eq_b, eq_c = np.cumprod(1.0 + strat), np.cumprod(1.0 + bench), np.cumprod(1.0 + ctrl)
    dd_s = eq_s / np.maximum.accumulate(eq_s) - 1.0
    dd_b = eq_b / np.maximum.accumulate(eq_b) - 1.0
    dd_c = eq_c / np.maximum.accumulate(eq_c) - 1.0
    # Sample every 7th calendar day plus the terminal bar so SVG curves stay compact.
    idxs = list(range(0, len(dates), 7))
    if idxs[-1] != len(dates) - 1:
        idxs.append(len(dates) - 1)
    return [
        {
            "kind": "curve",
            "date": dates[i],
            "strat_w": round(float(eq_s[i]), 4),
            "bench_w": round(float(eq_b[i]), 4),
            "ctrl_w": round(float(eq_c[i]), 4),
            "strat_dd": round(float(dd_s[i]), 4),
            "bench_dd": round(float(dd_b[i]), 4),
            "ctrl_dd": round(float(dd_c[i]), 4),
        }
        for i in idxs
    ]


def main() -> None:  # long-function: orchestrates study stages and writes results.jsonl
    """Run the crypto-real-yield-or-trend-6m study and write results.jsonl."""
    data, dates, strat, bench, bills, in_mkt = load_data()
    mean_exp = float(data["metrics"]["mean gross exposure"])
    perf_rows, comp_rows = build_window_metrics(dates, strat, bench, bills, in_mkt, mean_exp)
    m_rows, m_summ, placebo_summ, hist_rows = build_monthly_placebo(
        dates, strat, bench, bills, in_mkt
    )
    sib_cmp, year_rows, loyo_rows, crisis_rows = build_sibling_and_years(
        dates, strat, bench, bills, in_mkt, mean_exp
    )
    trade_rows, spell_rows = build_trades_and_spells(dates, strat, bench, bills, data["trades"])
    # Combine StepM stability, DSR sensitivity, paper-trading power, and weekly curve rows.
    comp_full_ctrl = next(
        r for r in comp_rows if r["window"] == "full" and r["vs"] == "control_exp"
    )
    stepm_rows, peer_rows, dsr_rows, power_rows, extra_rows = build_stepm_dsr_power(
        dates, strat, bench, bills, mean_exp, comp_full_ctrl, sib_cmp
    )
    curve_rows = build_weekly_curve(dates, strat, bench, bills, mean_exp)
    meta = {
        "kind": "meta",
        "strategy": data["strategy"],
        "family": data["family"],
        "start": dates[0],
        "end": dates[-1],
        "periods": len(dates),
        "verdict": data["verdict"],
        "mean_gross_exposure": mean_exp,
        "time_in_market": float(data["metrics"]["time in market"]),
        "in_market_periods": int(data["in_market"]["periods"]),
        "trades_count": len(data["trades"]),
        "backtest_sharpe": float(data["strategy, net"]["sharpe"]),
        "backtest_bh_sharpe": float(data["buy and hold"]["sharpe"]),
        "backtest_1n_sharpe": float(data["1/N"]["sharpe"]),
        "backtest_dsr": float(data["metrics"]["dsr"]),
        "exposure_null_p": float(data["metrics"]["exposure null p-value"]),
        "exposure_null_pct": float(data["metrics"]["exposure null percentile"]),
        "after_tax_sharpe_diff_period": 0.007493,
        "after_tax_mean_excess_period": -0.000088,
        "ff5_alpha": data["factors"]["FF5 + momentum"]["alpha"],
        "ff5_mkt": data["factors"]["FF5 + momentum"]["loadings"]["Mkt-RF"],
        "ff5_mom": data["factors"]["FF5 + momentum"]["loadings"]["Mom"],
        "ff5_r2": data["factors"]["FF5 + momentum"]["r2"],
    }
    rows: list[dict[str, Any]] = [
        meta,
        *extra_rows,
        *perf_rows,
        *comp_rows,
        sib_cmp,
        *m_summ,
        placebo_summ,
        *hist_rows,
        *year_rows,
        *loyo_rows,
        *crisis_rows,
        *trade_rows,
        *spell_rows,
        *stepm_rows,
        *peer_rows,
        *dsr_rows,
        *power_rows,
        *m_rows,
        *curve_rows,
    ]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    print(f"Wrote {len(rows)} rows to {OUT}")


if __name__ == "__main__":
    main()
