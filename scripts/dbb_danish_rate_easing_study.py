"""Reproducible study for the ``dbb-danish-rate-easing`` unit paper."""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from dbb_danish_rate_easing_helpers import (
    block_bootstrap_sr_diff,
    build_trades_and_spells,
    monthly_aggregate,
    newey_west_t,
    paper_trading_years,
    placebo_monthly,
    series_stats,
)

from open_familyoffice.evaluation.stats import independence, metrics, selection

REPO = Path(__file__).resolve().parent.parent
BACKTESTS = REPO / "backtests"
OUT_PATH = REPO / "papers" / "dbb-danish-rate-easing" / "results.jsonl"

SIBLINGS = [
    "dbb-danish-rate-easing",
    "efa-euro-rate-easing",
    "hyg-uk-rate-easing",
    "hyg-euro-rate-easing",
    "chf-us-rate-easing",
]

CRISIS_WINDOWS = [
    ("2008 GFC", "2008-06-01", "2009-03-31"),
    ("2011 ECB Hikes", "2011-04-01", "2011-12-31"),
    ("2015 Commodity Slump", "2015-05-01", "2016-01-31"),
    ("2020 Covid Krone Defence", "2020-01-02", "2020-09-01"),
    ("2022-2023 ECB Tightening", "2022-04-01", "2024-02-01"),
]


def _load_strategy(slug: str) -> dict[str, object]:
    """Load a committed backtest JSON file by strategy slug.

    Args:
        slug: Strategy identifier matching the JSON filename.
    """
    return json.loads((BACKTESTS / f"{slug}.json").read_text())


def _stepm_records(  # long-function: runs seed, block-lag grid, and leave-one-year-out checks
    dates: list[str],
    ex_s: np.ndarray,
    post: np.ndarray,
) -> list[dict[str, object]]:
    """Run StepM seed, block-lag grid, and leave-one-year-out stability checks.

    Args:
        dates: ISO date strings for each daily bar.
        ex_s: Daily strategy excess returns over bills.
        post: Boolean mask selecting post-2020 bars.
    """
    rows: list[dict[str, object]] = []
    es_post = ex_s[post].tolist()
    zeros_post = [0.0] * len(es_post)
    # Test 10 bootstrap seeds at both 10% and 5% FWER on post-2020 excess returns.
    for alpha in [0.10, 0.05]:
        passes = sum(
            0 in selection.stepm([es_post], zeros_post, alpha=alpha, block=5, lags=5, seed=sd)
            for sd in range(10)
        )
        rows.append(
            {
                "kind": "stepm_seed",
                "window": "post",
                "alpha": alpha,
                "passes": int(passes),
                "total": 10,
            }
        )
    es_full = ex_s.tolist()
    zeros_full = [0.0] * len(es_full)
    for alpha in [0.10, 0.05]:
        passes = sum(
            0 in selection.stepm([es_full], zeros_full, alpha=alpha, block=5, lags=5, seed=sd)
            for sd in range(10)
        )
        rows.append(
            {
                "kind": "stepm_seed",
                "window": "full",
                "alpha": alpha,
                "passes": int(passes),
                "total": 10,
            }
        )
    for blk, lg in [(5, 5), (10, 5), (21, 5), (21, 10), (63, 10), (63, 21)]:
        r10 = selection.stepm([es_post], zeros_post, alpha=0.10, block=blk, lags=lg, seed=0)
        r05 = selection.stepm([es_post], zeros_post, alpha=0.05, block=blk, lags=lg, seed=0)
        rows.append(
            {
                "kind": "stepm_grid",
                "block": blk,
                "lags": lg,
                "pass_10": bool(0 in r10),
                "pass_05": bool(0 in r05),
            }
        )
    post_dates = [dt for dt, flag in zip(dates, post, strict=True) if flag]
    for yr in sorted({dt[:4] for dt in post_dates}):
        sub = [val for val, dt in zip(es_post, post_dates, strict=True) if dt[:4] != yr]
        r10 = selection.stepm([sub], [0.0] * len(sub), alpha=0.10, block=5, lags=5, seed=0)
        sr_sub = metrics.sharpe(sub).value * math.sqrt(252.0)
        rows.append(
            {
                "kind": "stepm_loyo",
                "dropped_year": yr,
                "n": len(sub),
                "sr_naive": float(sr_sub),
                "psr": float(metrics.psr(sub, 0.0)),
                "pass_10": bool(0 in r10),
            }
        )
    return rows


def _sibling_and_dsr_records(  # long-function: loads five sibling units and computes DSR curve
    es_post: list[float],
) -> list[dict[str, object]]:
    """Evaluate the five rate-easing strategies and DSR across trial counts.

    Args:
        es_post: Post-2020 daily excess returns for the primary strategy.
    """
    rows: list[dict[str, object]] = []
    sib_ex_rows: list[list[float]] = []
    # Collect post-2020 daily excess returns across all five rate-easing units.
    for slug in SIBLINGS:
        sd = _load_strategy(slug)
        series = sd["series"]
        bills = sd["bills"]
        s_ex = [
            row[1] - bl
            for row, bl in zip(series, bills, strict=True)
            if row[0][:10] >= "2020-01-01"
        ]
        sib_ex_rows.append(s_ex)
        s_ex_arr = np.array(s_ex, dtype=float)
        sr_post_naive = float(s_ex_arr.mean() / s_ex_arr.std(ddof=1) * math.sqrt(252.0))
        rows.append(
            {
                "kind": "sibling_strategy",
                "slug": slug,
                "verdict": sd["verdict"],
                "periods": int(sd["periods"]),
                "net_sharpe_full": float(sd["strategy, net"]["sharpe"]),
                "bh_sharpe_full": float(sd["buy and hold"]["sharpe"]),
                "oos_sr_naive_ex": sr_post_naive,
                "oos_sr_raw_recorded": float(sd["out of sample"]["after"]["sharpe"]),
                "dsr_recorded": float(sd["metrics"]["dsr"]),
            }
        )
    sib_var = float(independence.sharpe_variance(sib_ex_rows))
    for n_trials in [1, 2, 3, 5, 10, 20, 50]:
        val = (
            float(metrics.psr(es_post, 0.0))
            if n_trials == 1
            else float(metrics.dsr(es_post, n_trials, sib_var))
        )
        rows.append(
            {
                "kind": "dsr_sensitivity",
                "trials": n_trials,
                "sib_var_daily": sib_var,
                "sib_std_ann": float(math.sqrt(sib_var * 252.0)),
                "dsr": val,
                "passes_95": bool(val >= 0.95),
            }
        )
    return rows


def run_study() -> list[dict[str, object]]:  # long-function: orchestrates all study sections
    """Run all empirical checks and return structured JSONL records."""
    data = _load_strategy("dbb-danish-rate-easing")
    series = data["series"]
    bills = np.array(data["bills"], dtype=float)
    trades = data["trades"]
    dates = [row[0][:10] for row in series]
    r_strat = np.array([row[1] for row in series], dtype=float)
    r_bh = np.array([row[2] for row in series], dtype=float)
    ex_s = r_strat - bills
    ex_b = r_bh - bills
    n = len(dates)

    # Mark inclusive in-market days from the recorded trade intervals.
    in_mkt = np.zeros(n, dtype=bool)
    for start, end in trades:
        in_mkt[start : end + 1] = True

    post = np.array([dt >= "2020-01-01" for dt in dates])
    pre = ~post

    w_full = float(data["metrics"]["mean gross exposure"])
    w_post = 0.4321
    vol_ratio_full = float(np.std(r_strat, ddof=1) / np.std(r_bh, ddof=1))

    r_ctrl_full = w_full * r_bh + (1.0 - w_full) * bills
    r_ctrl_post = w_post * r_bh + (1.0 - w_post) * bills
    r_volmatch = vol_ratio_full * r_bh + (1.0 - vol_ratio_full) * bills
    r_inv = np.where(in_mkt, bills, r_bh)

    rows: list[dict[str, object]] = [
        {
            "kind": "summary",
            "strategy": data["strategy"],
            "verdict": data["verdict"],
            "start": dates[0],
            "end": dates[-1],
            "periods": n,
            "pre_periods": int(np.sum(pre)),
            "post_periods": int(np.sum(post)),
            "in_market_days": int(np.sum(in_mkt)),
            "in_market_frac_full": float(np.mean(in_mkt)),
            "in_market_frac_post": float(np.mean(in_mkt[post])),
            "mean_gross_exposure_full": w_full,
            "mean_gross_exposure_post": w_post,
            "vol_ratio_full": vol_ratio_full,
            "num_trades": len(trades),
            "num_trades_post": sum(1 for a, _ in trades if dates[a] >= "2020-01-01"),
            "dsr_recorded": float(data["metrics"]["dsr"]),
            "tax_sharpe_diff_daily": 0.008087,
            "tax_mean_excess_daily": -0.000009,
            "costs_drag_total": float(data["metrics"]["costs"]),
            "turnover_daily": float(data["metrics"]["turnover"]),
            "beta_benchmark": float(data["metrics"]["beta, benchmark"]),
            "beta_market": float(data["metrics"]["beta, market"]),
            "exposure_null_p": float(data["metrics"]["exposure null p-value"]),
            "in_market_psr": float(data["metrics"]["in-market psr"]),
            "competitor_excess_gld": float(data["metrics"]["excess over competitor"]),
            "ff5_alpha": data["factors"]["FF5 + momentum"]["alpha"],
            "oos_raw_recorded": data["out of sample"]["after"],
            "pre_raw_recorded": data["out of sample"]["before"],
        }
    ]

    runs = [
        ("rule", r_strat),
        ("dbb", r_bh),
        ("ctrl_full", r_ctrl_full),
        ("ctrl_post", r_ctrl_post),
        ("volmatch_full", r_volmatch),
        ("inverted", r_inv),
        ("bills", bills),
    ]
    for win_name, mask in [("full", np.ones(n, dtype=bool)), ("pre", pre), ("post", post)]:
        for run_name, arr in runs:
            st = series_stats(arr[mask], bills[mask])
            rows.append({"kind": "performance", "window": win_name, "run": run_name, **st})

    # Compute paired circular block bootstraps and HAC t-stats for daily series.
    for win_name, mask in [("full", np.ones(n, dtype=bool)), ("pre", pre), ("post", post)]:
        diff_ex = r_strat[mask] - r_bh[mask]
        ctrl_arr = r_ctrl_post if win_name == "post" else r_ctrl_full
        diff_ctrl = r_strat[mask] - ctrl_arr[mask]
        for blk in [63, 30]:
            bt = block_bootstrap_sr_diff(ex_s[mask], ex_b[mask], block=blk, draws=5000, seed=0)
            rows.append(
                {
                    "kind": "bootstrap",
                    "window": win_name,
                    "freq": "daily",
                    "block": blk,
                    "hac_t_vs_dbb": newey_west_t(diff_ex, lags=5),
                    "hac_t_vs_ctrl": newey_west_t(diff_ctrl, lags=5),
                    **bt,
                }
            )

    # Aggregate to calendar months and run monthly bootstrap and placebo tests.
    m_data = monthly_aggregate(dates, r_strat, r_bh, bills, in_mkt)
    months = m_data["months"]
    m_strat = m_data["strat"]
    m_bh = m_data["bh"]
    m_bill = m_data["bill"]
    m_in = m_data["in_mkt"]
    m_post = np.array([ym >= "2020-01" for ym in months])
    m_ex_s = m_strat - m_bill
    m_ex_b = m_bh - m_bill

    for win_name, mask in [
        ("full", np.ones(len(months), dtype=bool)),
        ("pre", ~m_post),
        ("post", m_post),
    ]:
        bt_m = block_bootstrap_sr_diff(
            m_ex_s[mask], m_ex_b[mask], block=6, draws=5000, seed=0, ann=12.0
        )
        rows.append(
            {"kind": "bootstrap", "window": win_name, "freq": "monthly", "block": 6, **bt_m}
        )
        pl = placebo_monthly(m_ex_b[mask], m_in[mask], draws=2000, seed=1)
        perm_list = pl.pop("perm_srs_list")
        shift_list = pl.pop("shift_srs_list")
        rows.append({"kind": "monthly_regime", "window": win_name, **pl})
        if win_name in ("full", "post"):
            hist_counts, hist_edges = np.histogram(perm_list, bins=24)
            rows.append(
                {
                    "kind": "placebo_dist",
                    "window": win_name,
                    "obs_sr": pl["obs_sr"],
                    "hist_counts": hist_counts.tolist(),
                    "hist_edges": [float(x) for x in hist_edges],
                    "shift_srs": [float(x) for x in shift_list],
                }
            )

    trade_rows, spell_rows = build_trades_and_spells(dates, r_strat, r_bh, bills, trades)
    rows.extend(trade_rows)
    rows.extend(spell_rows)

    for yr in sorted({dt[:4] for dt in dates}):
        m = np.array([dt[:4] == yr for dt in dates])
        rows.append(
            {
                "kind": "calendar_year",
                "year": yr,
                "days": int(np.sum(m)),
                "in_frac": float(np.mean(in_mkt[m])),
                "rule": float(np.prod(1.0 + r_strat[m]) - 1.0),
                "dbb": float(np.prod(1.0 + r_bh[m]) - 1.0),
                "ctrl_full": float(np.prod(1.0 + r_ctrl_full[m]) - 1.0),
                "bills": float(np.prod(1.0 + bills[m]) - 1.0),
            }
        )

    for label, start_d, end_d in CRISIS_WINDOWS:
        m = np.array([start_d <= dt <= end_d for dt in dates])
        rows.append(
            {
                "kind": "crisis_window",
                "label": label,
                "start": start_d,
                "end": end_d,
                "days": int(np.sum(m)),
                "in_frac": float(np.mean(in_mkt[m])),
                "rule": float(np.prod(1.0 + r_strat[m]) - 1.0),
                "dbb": float(np.prod(1.0 + r_bh[m]) - 1.0),
                "ctrl_full": float(np.prod(1.0 + r_ctrl_full[m]) - 1.0),
                "bills": float(np.prod(1.0 + bills[m]) - 1.0),
            }
        )

    rows.extend(_stepm_records(dates, ex_s, post))
    rows.extend(_sibling_and_dsr_records(ex_s[post].tolist()))

    for win_name, mask in [("full", np.ones(n, dtype=bool)), ("pre", pre), ("post", post)]:
        es_list = ex_s[mask].tolist()
        eb_list = ex_b[mask].tolist()
        rho_s = float(metrics.lag1(es_list))
        rho_b = float(metrics.lag1(eb_list))
        rows.append(
            {
                "kind": "lo_autocorr",
                "window": win_name,
                "rho1_rule": rho_s,
                "rho1_dbb": rho_b,
                "eta_ratio_5_rule": float(metrics.eta(5, rho_s) / math.sqrt(5.0)),
                "eta_ratio_21_rule": float(metrics.eta(21, rho_s) / math.sqrt(21.0)),
                "eta_ratio_252_rule": float(metrics.eta(252, rho_s) / math.sqrt(252.0)),
                "eta_ratio_252_dbb": float(metrics.eta(252, rho_b) / math.sqrt(252.0)),
            }
        )

    # Compute paper-trading length at 80% power (one-sided 5% alpha).
    corr_full = float(np.corrcoef(ex_s, ex_b)[0, 1])
    corr_post = float(np.corrcoef(ex_s[post], ex_b[post])[0, 1])
    sr_full = float(ex_s.mean() / ex_s.std(ddof=1) * math.sqrt(252.0))
    sr_dbb_full = float(ex_b.mean() / ex_b.std(ddof=1) * math.sqrt(252.0))
    sr_post = float(ex_s[post].mean() / ex_s[post].std(ddof=1) * math.sqrt(252.0))
    sr_dbb_post = float(ex_b[post].mean() / ex_b[post].std(ddof=1) * math.sqrt(252.0))
    sr_tax_diff_ann = 0.008087 * math.sqrt(252.0)
    rows.append(
        {
            "kind": "paper_trading",
            "corr_full": corr_full,
            "corr_post": corr_post,
            "years_vs_zero_full": paper_trading_years(sr_full),
            "years_vs_zero_post": paper_trading_years(sr_post),
            "years_vs_dbb_full_pretax": paper_trading_years(
                sr_full - sr_dbb_full, paired_corr=corr_full
            ),
            "years_vs_dbb_post_pretax": paper_trading_years(
                sr_post - sr_dbb_post, paired_corr=corr_post
            ),
            "years_vs_dbb_post_aftertax": paper_trading_years(
                sr_tax_diff_ann, paired_corr=corr_post
            ),
        }
    )

    # Emit monthly wealth and drawdown paths for Figure 1.
    w_rule = 1.0
    w_dbb = 1.0
    w_ctrl = 1.0
    w_inv = 1.0
    pk_rule = 1.0
    pk_dbb = 1.0
    pk_ctrl = 1.0
    m_ctrl = w_full * m_bh + (1.0 - w_full) * m_bill
    m_inv = np.where(m_in, m_bill, m_bh)
    for idx, ym in enumerate(months):
        w_rule *= 1.0 + float(m_strat[idx])
        w_dbb *= 1.0 + float(m_bh[idx])
        w_ctrl *= 1.0 + float(m_ctrl[idx])
        w_inv *= 1.0 + float(m_inv[idx])
        pk_rule = max(pk_rule, w_rule)
        pk_dbb = max(pk_dbb, w_dbb)
        pk_ctrl = max(pk_ctrl, w_ctrl)
        rows.append(
            {
                "kind": "monthly_path",
                "month": ym,
                "in_mkt": bool(m_in[idx]),
                "w_rule": w_rule,
                "w_dbb": w_dbb,
                "w_ctrl": w_ctrl,
                "w_inv": w_inv,
                "dd_rule": w_rule / pk_rule - 1.0,
                "dd_dbb": w_dbb / pk_dbb - 1.0,
                "dd_ctrl": w_ctrl / pk_ctrl - 1.0,
            }
        )
    return rows


def main() -> None:
    """Run the study and write JSONL results to disk."""
    rows = run_study()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUT_PATH.open("w") as fh:
        for row in rows:
            fh.write(json.dumps(row) + "\n")
    print(f"Wrote {len(rows)} rows to {OUT_PATH}")


if __name__ == "__main__":
    main()
