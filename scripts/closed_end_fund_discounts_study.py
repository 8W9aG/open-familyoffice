"""Empirical study for the paper on ``closed-end-fund-discounts-within-type`` (#4713).

Reads the committed backtest record, the closed-end-fund basket, and the 220 ticker files.
Writes ``papers/closed-end-fund-discounts-within-type/results.jsonl`` without rerunning simulations.
"""

from __future__ import annotations

import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import closed_end_fund_discounts_stats as _st  # noqa: E402

from open_familyoffice.evaluation.stats.metrics import dsr, expected_max, psr  # noqa: E402

_block_bootstrap_monthly_sr = _st.block_bootstrap_monthly_sr
_lo_eta = _st.lo_eta
_simulate_sprt = _st.simulate_sprt
_unpaired_sharpe_diff_test = _st.unpaired_sharpe_diff_test

RECORD = ROOT / "backtests" / "closed-end-fund-discounts-within-type.json"
BASKET = ROOT / "registry" / "baskets" / "closed-end-funds.yaml"
TICKERS = ROOT / "registry" / "tickers"
OUT = ROOT / "papers" / "closed-end-fund-discounts-within-type" / "results.jsonl"

BAD_TICK_RE = re.compile(r": ([A-Z0-9.-]+) bar (\d{4}-\d{2}-\d{2})")
DQ_BARS_RE = re.compile(r": ([A-Z0-9.-]+), (\d+) bars:")
STUDY_C_SHARPES_ANNUAL = [1.03, 0.77, 0.47, 1.31, 1.47]


def _cost_audit_row() -> dict[str, Any]:  # long-function: aggregates 220 ticker YAMLs
    """Summarise Rule 605 spreads and IBKR borrow fees across all 220 CEF tickers."""
    syms = yaml.safe_load(BASKET.read_text(encoding="utf-8"))["members"]
    spreads, borrows, imputed = [], [], []
    # Read every registered CEF ticker to capture Rule 605 spreads and single-day borrow fees.
    for sym in syms:
        t = yaml.safe_load((TICKERS / f"{sym}.yaml").read_text(encoding="utf-8"))
        sp, bf = float(t["spread"]["bps"]), float(t["borrow"]["percent"])
        spreads.append((sym, sp))
        borrows.append((sym, bf))
        if abs(bf - 3.63) < 1e-6:
            imputed.append(sym)
    sa, ba = np.array([x[1] for x in spreads]), np.array([x[1] for x in borrows])
    p_s, p_b = np.percentile(sa, [25, 50, 75, 90]), np.percentile(ba, [25, 50, 75, 90])
    return {
        "kind": "cost_audit",
        "funds": len(syms),
        "spread_min_bp": round(float(sa.min()), 1),
        "spread_p25_bp": round(float(p_s[0]), 1),
        "spread_median_bp": round(float(p_s[1]), 1),
        "spread_mean_bp": round(float(sa.mean()), 1),
        "spread_p75_bp": round(float(p_s[2]), 1),
        "spread_p90_bp": round(float(p_s[3]), 1),
        "spread_max_bp": round(float(sa.max()), 1),
        "spread_top5": [[s, round(v, 1)] for s, v in sorted(spreads, key=lambda x: -x[1])[:5]],
        "borrow_min_pct": round(float(ba.min()), 2),
        "borrow_p25_pct": round(float(p_b[0]), 2),
        "borrow_median_pct": round(float(p_b[1]), 2),
        "borrow_mean_pct": round(float(ba.mean()), 2),
        "borrow_p75_pct": round(float(p_b[2]), 2),
        "borrow_p90_pct": round(float(p_b[3]), 2),
        "borrow_max_pct": round(float(ba.max()), 2),
        "borrow_ge_5_count": int(np.sum(ba >= 5.0)),
        "borrow_ge_10_count": int(np.sum(ba >= 10.0)),
        "borrow_ge_20_count": int(np.sum(ba >= 20.0)),
        "borrow_top5": [[s, round(v, 2)] for s, v in sorted(borrows, key=lambda x: -x[1])[:5]],
        "imputed_funds": sorted(imputed),
        "imputed_rate_pct": 3.63,
    }


def _dsr_rows(ed04: list[float], em04: list[float], em18: list[float]) -> list[dict[str, Any]]:
    """Compute DSR sensitivity across N = 1..100 under family and wider variances.

    Args:
        ed04: Daily excess returns from March 2004.
        em04: Monthly excess returns from March 2004.
        em18: Monthly excess returns from January 2018.
    """
    var_c_m = float(np.var([s / math.sqrt(12) for s in STUDY_C_SHARPES_ANNUAL], ddof=1))
    var_c_d = float(np.var([s / math.sqrt(252) for s in STUDY_C_SHARPES_ANNUAL], ddof=1))
    # Evaluate DSR across N trials under both C1-C5 family variance and a wider search variance.
    out: list[dict[str, Any]] = []
    for n_trials in [1, 5, 10, 30, 50, 100]:
        for freq, vals, v_fam, v_wide, q in [
            ("monthly_2004_2026", em04, var_c_m, 0.25 / 12.0, 12),
            ("monthly_2018_2026", em18, var_c_m, 0.25 / 12.0, 12),
            ("daily_2004_2026", ed04, var_c_d, 0.25 / 252.0, 252),
        ]:
            if n_trials == 1:
                sr0_fam, sr0_wide = 0.0, 0.0
                d_fam = d_wide = psr(vals, 0.0)
            else:
                sr0_fam = expected_max(n_trials, v_fam) * math.sqrt(q)
                sr0_wide = expected_max(n_trials, v_wide) * math.sqrt(q)
                d_fam, d_wide = dsr(vals, n_trials, v_fam), dsr(vals, n_trials, v_wide)
            out.append(
                {
                    "kind": "dsr_sensitivity",
                    "series": freq,
                    "trials": n_trials,
                    "sr0_family_ann": round(sr0_fam, 3),
                    "dsr_family": round(d_fam, 4),
                    "sr0_wide_ann": round(sr0_wide, 3),
                    "dsr_wide": round(d_wide, 4),
                }
            )
    return out


def _paper_trading_rows() -> list[dict[str, Any]]:
    """Compute fixed-horizon and Wald SPRT decision times for five live-Sharpe targets."""
    scenarios = [
        ("post_2018_full", 1.27),
        ("since_2004_full", 0.87),
        ("post_2018_halved", 0.635),
        ("since_2023_full", 0.52),
        ("since_2004_halved", 0.435),
    ]
    # Compare fixed 80%-power calendar lengths with simulated weekly-return Wald SPRT horizons.
    out: list[dict[str, Any]] = []
    for label, planned_sr in scenarios:
        sprt_edge = _simulate_sprt(planned_sr, true_sr=planned_sr, seed=42)
        sprt_null = _simulate_sprt(planned_sr, true_sr=0.0, seed=43)
        sprt_half = _simulate_sprt(planned_sr, true_sr=0.5 * planned_sr, seed=44)
        out.append(
            {
                "kind": "paper_trading",
                "scenario": label,
                "planned_sr": planned_sr,
                "fixed_years": round(6.182557 / (planned_sr**2), 2),
                "sprt_edge_median_yr": sprt_edge["median_years"],
                "sprt_edge_p90_yr": sprt_edge["p90_years"],
                "sprt_edge_power": sprt_edge["confirm_rate"],
                "sprt_null_median_yr": sprt_null["median_years"],
                "sprt_null_false_pos": sprt_null["confirm_rate"],
                "sprt_half_power": sprt_half["confirm_rate"],
            }
        )
    return out


def run() -> list[dict[str, Any]]:  # long-function: builds all study tables from one JSON load
    """Compute all study rows from the committed backtest record and ticker YAMLs."""
    # Load the committed backtest record once and derive every study table without rerunning.
    rec = json.loads(RECORD.read_text(encoding="utf-8"))
    dates = [row[0][:10] for row in rec["series"]]
    strat = np.array([row[1] for row in rec["series"]], dtype=float)
    bills = np.array(rec["bills"], dtype=float)
    expos = np.array(rec["exposures"], dtype=float)
    excess = strat - bills

    months_idx: dict[str, list[int]] = defaultdict(list)
    for i, dt in enumerate(dates):
        months_idx[dt[:7]].append(i)
    m_keys = sorted(months_idx.keys())
    m_strat = np.array([np.prod(1.0 + strat[months_idx[ym]]) - 1.0 for ym in m_keys])
    m_bills = np.array([np.prod(1.0 + bills[months_idx[ym]]) - 1.0 for ym in m_keys])
    m_exc = m_strat - m_bills

    bad_by_date: Counter[str] = Counter()
    fund_bars: dict[str, int] = {}
    dq_passed, dq_total = 0, 0
    for c in rec["checks"]:
        if c["name"] == "bad tick" and not c["passed"]:
            if m := BAD_TICK_RE.search(c["reason"]):
                bad_by_date[m.group(2)] += 1
        elif c["name"] == "data quality":
            dq_total += 1
            dq_passed += int(bool(c["passed"]))
            if m := DQ_BARS_RE.search(c["reason"]):
                fund_bars[m.group(1)] = int(m.group(2))

    ff5 = rec["factors"]["FF5 + momentum"]
    rows: list[dict[str, Any]] = [
        {
            "kind": "record_summary",
            "strategy": rec["strategy"],
            "start": rec["start"][:10],
            "end": rec["end"][:10],
            "periods": rec["periods"],
            "active_start": dates[4976],
            "active_periods": int(np.sum(expos > 0)),
            "verdict": rec["verdict"],
            "cagr_net_pct": round(rec["strategy, net"]["a year"] * 100, 2),
            "cagr_bills_pct": round(rec["buy and hold"]["a year"] * 100, 2),
            "vol_net_pct": round(rec["strategy, net"]["volatility"] * 100, 2),
            "vol_bills_pct": round(rec["buy and hold"]["volatility"] * 100, 2),
            "sharpe_record": round(rec["strategy, net"]["sharpe"], 3),
            "sortino_record": round(rec["strategy, net"]["sortino"], 3),
            "max_dd_pct": round(rec["strategy, net"]["max drawdown"] * 100, 2),
            "mean_gross_exposure_pct": round(rec["metrics"]["mean gross exposure"] * 100, 2),
            "time_in_market_pct": round(rec["metrics"]["time in market"] * 100, 2),
            "daily_turnover_pct": round(rec["metrics"]["turnover"] * 100, 2),
            "dsr_record": round(rec["metrics"]["dsr"], 4),
            "autocorr_lag1": round(rec["metrics"]["autocorrelation"], 4),
            "ljung_box_p": rec["metrics"]["ljung-box p"],
            "beta_market": round(rec["metrics"]["beta, market"], 4),
            "beta_market_down": round(rec["metrics"]["beta, market down"], 4),
            "beta_market_up": round(rec["metrics"]["beta, market up"], 4),
            "ff5_alpha_pct": round(ff5["alpha"][0] * 100, 2),
            "ff5_alpha_se_pct": round(ff5["alpha"][1] * 100, 2),
            "ff5_r2": round(ff5["r2"], 4),
            "ff5_mkt": round(ff5["loadings"]["Mkt-RF"][0], 4),
            "ff5_hml": round(ff5["loadings"]["HML"][0], 4),
            "ff5_mom": round(ff5["loadings"]["Mom"][0], 4),
            "dq_total": dq_total,
            "dq_passed": dq_passed,
            "bad_tick_warnings": sum(bad_by_date.values()),
            "bad_tick_unique_dates": len(bad_by_date),
            "lower_tail_exponent": 2.07,
            "lower_tail_se": 0.09,
            "cut_fills_bhv": 244,
            "cut_fills_nmt": 123,
        }
    ]

    windows = [
        ("full_1980_2026", "1980-03 to 2026-12 (full record)", "1980-03", "2026-12"),
        ("active_1999_2026", "1999-12 to 2026-12 (active span)", "1999-12", "2026-12"),
        ("since_2004", "2004-03 to 2026-12 (study span)", "2004-03", "2026-12"),
        ("pre_pub_2004_2017", "2004-03 to 2017-12 (pre-publication)", "2004-03", "2017-12"),
        ("post_pub_2018_2026", "2018-01 to 2026-12 (post-publication)", "2018-01", "2026-12"),
        ("since_2021_07", "2021-07 to 2026-12 (recent 5.5 yr)", "2021-07", "2026-12"),
        ("since_2023", "2023-01 to 2026-12 (recent 4 yr)", "2023-01", "2026-12"),
        ("pre_2023", "2004-03 to 2022-12 (before 2023)", "2004-03", "2022-12"),
    ]
    m_slices: dict[str, np.ndarray] = {}
    for slug, label, s_ym, e_ym in windows:
        mi = [i for i, ym in enumerate(m_keys) if s_ym <= ym <= e_ym]
        di = [i for i, dt in enumerate(dates) if s_ym <= dt[:7] <= e_ym]
        em, ed = m_exc[mi], excess[di]
        m_slices[slug] = em
        ci_lo, ci_hi = _block_bootstrap_monthly_sr(em, block=6, reps=5000, seed=0)
        rho1_d = float(np.corrcoef(ed[:-1], ed[1:])[0, 1]) if len(ed) > 2 else 0.0
        eq_s, eq_e = np.cumprod(1.0 + strat[di]), np.cumprod(1.0 + ed)
        rows.append(
            {
                "kind": "subperiod",
                "slug": slug,
                "label": label,
                "months": len(em),
                "days": len(di),
                "monthly_sharpe": round(float((em.mean() / em.std(ddof=1)) * math.sqrt(12)), 3),
                "monthly_t": round(float(em.mean() / (em.std(ddof=1) / math.sqrt(len(em)))), 2),
                "monthly_sr_ci_lo": round(ci_lo, 3),
                "monthly_sr_ci_hi": round(ci_hi, 3),
                "daily_sharpe_naive": round(
                    float((ed.mean() / ed.std(ddof=1)) * math.sqrt(252)), 3
                ),
                "daily_sharpe_lo": round(
                    float((ed.mean() / ed.std(ddof=1)) * _lo_eta(252, rho1_d)), 3
                ),
                "ann_excess_pct": round(float(em.mean() * 12 * 100), 2),
                "comp_excess_pct": round(float((np.prod(1.0 + em) - 1.0) * 100), 2),
                "sum_excess_pts": round(float(ed.sum() * 100), 2),
                "ann_vol_pct": round(float(em.std(ddof=1) * math.sqrt(12) * 100), 2),
                "max_dd_pct": round(
                    float(np.min(eq_s / np.maximum.accumulate(eq_s) - 1.0)) * 100, 2
                ),
                "max_dd_excess_pct": round(
                    float(np.min(eq_e / np.maximum.accumulate(eq_e) - 1.0)) * 100, 2
                ),
                "pos_months": int(np.sum(em > 0)),
                "mean_exposure_pct": round(float(expos[di].mean() * 100), 1),
            }
        )

    for name, s1, s2 in [
        ("pre_vs_post_pub", "pre_pub_2004_2017", "post_pub_2018_2026"),
        ("pre_vs_post_2023", "pre_2023", "since_2023"),
    ]:
        diff_res = _unpaired_sharpe_diff_test(m_slices[s1], m_slices[s2], q=12, reps=5000, seed=1)
        rows.append({"kind": "subperiod_diff", "comparison": name, **diff_res})

    years_idx: dict[int, list[int]] = defaultdict(list)
    for i, dt in enumerate(dates):
        if int(dt[:4]) >= 2000:
            years_idx[int(dt[:4])].append(i)
    for y in sorted(years_idx):
        idx = years_idx[y]
        flg = [i for i in idx if dates[i] in bad_by_date]
        rows.append(
            {
                "kind": "annual",
                "year": y,
                "strat_pct": round(float((np.prod(1.0 + strat[idx]) - 1.0) * 100), 2),
                "bills_pct": round(float((np.prod(1.0 + bills[idx]) - 1.0) * 100), 2),
                "comp_excess_pct": round(float((np.prod(1.0 + excess[idx]) - 1.0) * 100), 2),
                "sum_excess_pts": round(float(excess[idx].sum() * 100), 2),
                "mean_exposure_pct": round(float(expos[idx].mean() * 100), 1),
                "total_days": len(idx),
                "flagged_days": len(flg),
                "flagged_excess_pts": round(float(excess[flg].sum() * 100), 2) if flg else 0.0,
            }
        )

    active_m_idx = [i for i, ym in enumerate(m_keys) if ym >= "2000-01"]
    eq_exc, peak_exc = 1.0, 1.0
    for pos, mi in enumerate(active_m_idx):
        eq_exc *= 1.0 + float(m_exc[mi])
        peak_exc = max(peak_exc, eq_exc)
        roll_sr = None
        if pos >= 35:
            win = m_exc[active_m_idx[pos - 35 : pos + 1]]
            sd = win.std(ddof=1)
            roll_sr = round(float((win.mean() / sd) * math.sqrt(12)), 3) if sd > 0 else 0.0
        rows.append(
            {
                "kind": "monthly_path",
                "month": m_keys[mi],
                "excess_wealth": round(eq_exc, 5),
                "excess_dd_pct": round((eq_exc / peak_exc - 1.0) * 100.0, 3),
                "rolling_36m_sr": roll_sr,
            }
        )

    idx04 = [i for i, dt in enumerate(dates) if dt >= "2004-03-01"]
    mi04 = [i for i, ym in enumerate(m_keys) if ym >= "2004-03"]
    total_pts_04 = float(excess[idx04].sum() * 100)

    def _ablation(slug: str, label: str, d_idx: list[int], m_idx: list[int] | None = None) -> dict:
        """Build one stress-ablation summary row.

        Args:
            slug: Machine-readable row identifier.
            label: Human-readable subset label.
            d_idx: Daily bar indices included in the subset.
            m_idx: Optional monthly indices for monthly Sharpe calculation.
        """
        ed = excess[d_idx]
        # Summarise excess return share and Sharpe ratio on one filtered subset of post-2004 days.
        pts = float(ed.sum() * 100)
        sr_m = t_m = None
        if m_idx is not None:
            em = m_exc[m_idx]
            sr_m = round(float((em.mean() / em.std(ddof=1)) * math.sqrt(12)), 3)
            t_m = round(float(em.mean() / (em.std(ddof=1) / math.sqrt(len(em)))), 2)
        return {
            "kind": "stress_ablation",
            "slug": slug,
            "label": label,
            "days": len(d_idx),
            "share_days_pct": round(len(d_idx) / len(idx04) * 100, 1),
            "sum_excess_pts": round(pts, 2),
            "share_excess_pct": round(pts / total_pts_04 * 100, 1),
            "comp_excess_pct": round(float((np.prod(1.0 + ed) - 1.0) * 100), 2),
            "mean_bp_day": round(float(ed.mean() * 1e4), 2),
            "daily_sharpe": round(float((ed.mean() / ed.std(ddof=1)) * math.sqrt(252)), 3),
            "monthly_sharpe": sr_m,
            "monthly_t": t_m,
        }

    rows.append(_ablation("baseline_2004", "All days from March 2004", idx04, mi04))
    for excl, slug, lbl in [
        ({2008}, "ex_2008", "Excluding 2008"),
        ({2009}, "ex_2009", "Excluding 2009"),
        ({2022}, "ex_2022", "Excluding 2022"),
        ({2008, 2009, 2022}, "ex_2008_2009_2022", "Excluding 2008, 2009 and 2022"),
    ]:
        rows.append(
            _ablation(
                slug,
                lbl,
                [i for i in idx04 if int(dates[i][:4]) not in excl],
                [i for i in mi04 if int(m_keys[i][:4]) not in excl],
            )
        )
    order04 = np.argsort(excess[idx04])
    rows.append(
        _ablation(
            "trim_20_20",
            "Excluding 20 best and 20 worst days",
            [idx04[j] for j in sorted(order04[20:-20])],
        )
    )
    rows.append(
        _ablation(
            "trim_top_10", "Excluding 10 best days only", [idx04[j] for j in sorted(order04[:-10])]
        )
    )
    for slug, lbl, pred in [
        ("clean_days", "Clean days (0 funds flagged > 4\u03c3)", lambda c: c == 0),
        ("flagged_all", "All flagged days (\u22651 fund > 4\u03c3)", lambda c: c >= 1),
        ("flagged_1", "Flagged days: 1 fund > 4\u03c3", lambda c: c == 1),
        ("flagged_2_4", "Flagged days: 2 to 4 funds > 4\u03c3", lambda c: 2 <= c <= 4),
        ("flagged_5plus", "Flagged days: 5+ funds > 4\u03c3 (broad stress)", lambda c: c >= 5),
    ]:
        rows.append(_ablation(slug, lbl, [i for i in idx04 if pred(bad_by_date.get(dates[i], 0))]))

    mi18 = [i for i, ym in enumerate(m_keys) if ym >= "2018-01"]
    rows.extend(_dsr_rows(excess[idx04].tolist(), m_exc[mi04].tolist(), m_exc[mi18].tolist()))
    for year in [1985, 1990, 1995, 1999, 2004, 2008, 2012, 2016, 2020, 2026]:
        needed = max(1, int((2026 - year) * 252))
        n_surv = sum(1 for b in fund_bars.values() if b >= needed)
        rows.append({"kind": "survivorship_cohort", "year": year, "surviving_funds": n_surv})
    rows.append(_cost_audit_row())
    rows.extend(_paper_trading_rows())
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    return rows


if __name__ == "__main__":
    print(f"Wrote {len(run())} rows to {OUT}")
