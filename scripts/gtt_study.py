"""Independent audit of Growth-Trend Timing: ALFRED vintages, DSR, StepM, PBO, and placebos.

Writes all measured results to ``papers/growth-trend-timing/results.jsonl``.

Usage:
    uv run python scripts/gtt_study.py
"""

from __future__ import annotations

import json
import math
import random
import statistics
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import gtt_checks as checks  # noqa: E402
import gtt_sim as sim  # noqa: E402

from open_familyoffice.evaluation.stats import (  # noqa: E402
    independence,
    metrics,
    overfitting,
    selection,
    sharpe_test,
)
from open_familyoffice.evaluation.stats.bootstrap import circular_batch  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
STAGING = Path.home() / ".cache" / "open-familyoffice" / "volume-staging" / "gtt-study"
OUT = ROOT / "papers" / "growth-trend-timing" / "results.jsonl"
OOS_START = "2019-01-01"
SEED = 42
DSR_TRIALS = (2, 5, 10, 20, 50, 76, 100, 250, 500, 1000, 2000, 5000, 10000)


def _build_grid(  # long-function: 72-variant macro-trend family construction
    grid: dict[str, Any],
    rrsfs_rev: dict[str, float],
    rrsfs_snaps: list[dict[str, float]],
    indpro_rev: dict[str, float],
    indpro_snaps: list[dict[str, float]],
    spy_m_ex: list[float],
) -> tuple[list[str], list[list[float]], list[list[float]], int]:
    """Build the 72-variant macro-trend grid on ALFRED point-in-time data.

    Args:
        grid: Precomputed daily and month-end market grid.
        rrsfs_rev: Revised RRSFS series.
        rrsfs_snaps: Point-in-time RRSFS snapshots.
        indpro_rev: Revised INDPRO series.
        indpro_snaps: Point-in-time INDPRO snapshots.
        spy_m_ex: Monthly SPY excess returns over T-bills.
    """
    names, rows_ex, rows_alpha = [], [], []
    # Build the 72-variant macro-trend grid on strict ALFRED point-in-time data and T-bill cash.
    gtt_idx = -1
    for mm in ("or", "and", "rrsfs", "indpro"):
        for lb in (6, 12):
            for sma in (6, 8, 10, 12):
                for xl in (0, 1):
                    lbl = f"{mm}_lb{lb}_sma{sma}_lag{xl}"
                    res = sim.simulate_strategy(
                        grid,
                        rrsfs_rev,
                        rrsfs_snaps,
                        indpro_rev,
                        indpro_snaps,
                        macro_mode=mm,
                        lookback_months=lb,
                        sma_months=sma,
                        extra_lag=xl,
                    )
                    ex = [r - f for r, f in zip(res["m_ret"], res["m_rf"], strict=True)]
                    if lbl == "or_lb12_sma10_lag0":
                        gtt_idx = len(names)
                    names.append(lbl)
                    rows_ex.append(ex)
                    rows_alpha.append(sim.beta_alpha_series(ex, spy_m_ex))
    for sma in (6, 8, 10, 12):
        res = sim.simulate_strategy(
            grid,
            rrsfs_rev,
            rrsfs_snaps,
            indpro_rev,
            indpro_snaps,
            macro_mode="none",
            sma_months=sma,
        )
        ex = [r - f for r, f in zip(res["m_ret"], res["m_rf"], strict=True)]
        names.append(f"pure_sma{sma}")
        rows_ex.append(ex)
        rows_alpha.append(sim.beta_alpha_series(ex, spy_m_ex))
    for lb in (6, 12):
        for xl in (0, 1):
            res = sim.simulate_strategy(
                grid,
                rrsfs_rev,
                rrsfs_snaps,
                indpro_rev,
                indpro_snaps,
                macro_mode="macro_only",
                lookback_months=lb,
                extra_lag=xl,
            )
            ex = [r - f for r, f in zip(res["m_ret"], res["m_rf"], strict=True)]
            names.append(f"macro_only_lb{lb}_lag{xl}")
            rows_ex.append(ex)
            rows_alpha.append(sim.beta_alpha_series(ex, spy_m_ex))
    return names, rows_ex, rows_alpha, gtt_idx


def main() -> None:  # long-function: orchestrates all four experiments and writes results.jsonl
    """Run all Growth-Trend Timing experiments and write results.jsonl."""
    store = Store(STAGING)
    # Load staged ALFRED/FRED and Yahoo Finance series once, then run all four audit experiments.
    days, closes = sim.load_spy_daily(store)
    dtb3 = sim.load_dtb3_daily(store)
    rrsfs_rev, rrsfs_pit, rrsfs_first = sim.load_fred_vintages(store, "RRSFS")
    indpro_rev, indpro_pit, indpro_first = sim.load_fred_vintages(store, "INDPRO")
    grid = sim.build_monthly_grid(days, closes, dtb3)
    rrsfs_snaps = sim.precompute_pit_snapshots(grid["me_dates"], rrsfs_pit)
    indpro_snaps = sim.precompute_pit_snapshots(grid["me_dates"], indpro_pit)

    rows_out: list[dict[str, Any]] = [
        {
            "kind": "meta",
            "spy_start": days[0],
            "spy_end": days[-1],
            "study_start": sim.START_DATE,
            "oos_start": OOS_START,
            "rrsfs_first_vintage": rrsfs_first,
            "indpro_first_vintage": indpro_first,
            "cost_bps": sim.COST_BPS,
            "seed": SEED,
        }
    ]
    configs = [
        (
            "gtt_revised_zero_cash",
            {"macro_mode": "or", "revised_mode": True, "cash_earns_bills": False},
        ),
        (
            "gtt_pit_zero_cash",
            {"macro_mode": "or", "revised_mode": False, "cash_earns_bills": False},
        ),
        (
            "gtt_revised_tbills",
            {"macro_mode": "or", "revised_mode": True, "cash_earns_bills": True},
        ),
        ("gtt_pit_tbills", {"macro_mode": "or", "revised_mode": False, "cash_earns_bills": True}),
        ("faber_10m_sma", {"macro_mode": "none", "revised_mode": False, "cash_earns_bills": True}),
        (
            "macro_only_pit",
            {"macro_mode": "macro_only", "revised_mode": False, "cash_earns_bills": True},
        ),
    ]
    sims: dict[str, dict[str, Any]] = {}
    windows = (("full", None, None), ("is", None, OOS_START), ("oos", OOS_START, None))
    for name, kw in configs:
        res = sim.simulate_strategy(grid, rrsfs_rev, rrsfs_snaps, indpro_rev, indpro_snaps, **kw)
        sims[name] = res
        for win, s_d, e_d in windows:
            rows_out.append(
                {
                    "kind": "replication",
                    "name": name,
                    "window": win,
                    "switches": res["switches"],
                    "daily": sim.summary_stats(
                        res["d_dates"],
                        res["d_ret"],
                        res["d_rf"],
                        res["d_spy"],
                        res["d_weights"],
                        periods_per_year=252,
                        start=s_d,
                        end=e_d,
                    ),
                    "monthly": sim.summary_stats(
                        res["m_dates"],
                        res["m_ret"],
                        res["m_rf"],
                        res["m_spy"],
                        res["m_weights"],
                        periods_per_year=12,
                        start=s_d,
                        end=e_d,
                    ),
                }
            )

    gtt = sims["gtt_pit_tbills"]
    gtt_exp = statistics.fmean(gtt["m_weights"])
    for b_name, w_c in (("spy_bh", 1.0), ("spy_matched", gtt_exp)):
        dr = [w_c * s + (1.0 - w_c) * f for s, f in zip(gtt["d_spy"], gtt["d_rf"], strict=True)]
        mr = [w_c * s + (1.0 - w_c) * f for s, f in zip(gtt["m_spy"], gtt["m_rf"], strict=True)]
        for win, s_d, e_d in windows:
            rows_out.append(
                {
                    "kind": "replication",
                    "name": b_name,
                    "window": win,
                    "switches": 0,
                    "daily": sim.summary_stats(
                        gtt["d_dates"],
                        dr,
                        gtt["d_rf"],
                        gtt["d_spy"],
                        [w_c] * len(dr),
                        periods_per_year=252,
                        start=s_d,
                        end=e_d,
                    ),
                    "monthly": sim.summary_stats(
                        gtt["m_dates"],
                        mr,
                        gtt["m_rf"],
                        gtt["m_spy"],
                        [w_c] * len(mr),
                        periods_per_year=12,
                        start=s_d,
                        end=e_d,
                    ),
                }
            )

    rows_out.append(
        checks.vintage_audit_row(sims["gtt_revised_tbills"]["decisions"], gtt["decisions"])
    )
    gtt_m_ex = [r - f for r, f in zip(gtt["m_ret"], gtt["m_rf"], strict=True)]
    spy_m_ex = [s - f for s, f in zip(gtt["m_spy"], gtt["m_rf"], strict=True)]
    faber = sims["faber_10m_sma"]
    faber_m_ex = [r - f for r, f in zip(faber["m_ret"], faber["m_rf"], strict=True)]
    for cmp_name, cmp_s in (
        ("vs_spy", spy_m_ex),
        ("vs_faber_10m", faber_m_ex),
        ("vs_spy_matched", [gtt_exp * s for s in spy_m_ex]),
    ):
        for win, s_d, e_d in windows:
            idx = [
                i
                for i, d in enumerate(gtt["m_dates"])
                if (s_d is None or d >= s_d) and (e_d is None or d < e_d)
            ]
            lw = sharpe_test.bootstrap_test(
                [gtt_m_ex[i] for i in idx], [cmp_s[i] for i in idx], block=5, reps=2000, seed=SEED
            )
            rows_out.append(
                {
                    "kind": "ledoit_wolf",
                    "comparison": cmp_name,
                    "window": win,
                    "delta_ann": lw.delta * math.sqrt(12),
                    "se_ann": lw.se * math.sqrt(12),
                    "p_value": lw.p_value,
                }
            )

    episodes = [
        ("dotcom_2000_2002", "2000-01-01", "2003-01-01"),
        ("gfc_2008_2009", "2008-01-01", "2010-01-01"),
        ("slowdown_2015_2018", "2015-01-01", "2019-01-01"),
        ("covid_2020", "2020-01-01", "2021-01-01"),
        ("inflation_2022_2023", "2022-01-01", "2024-01-01"),
        ("expansion_2024_2026", "2024-01-01", "2027-01-01"),
    ]
    for ep_name, ep_s, ep_e in episodes:
        g_ep = sim.summary_stats(
            gtt["d_dates"],
            gtt["d_ret"],
            gtt["d_rf"],
            gtt["d_spy"],
            gtt["d_weights"],
            start=ep_s,
            end=ep_e,
        )
        s_ep = sim.summary_stats(
            gtt["d_dates"],
            gtt["d_spy"],
            gtt["d_rf"],
            gtt["d_spy"],
            [1.0] * len(gtt["d_spy"]),
            start=ep_s,
            end=ep_e,
        )
        f_ep = sim.summary_stats(
            faber["d_dates"],
            faber["d_ret"],
            faber["d_rf"],
            faber["d_spy"],
            faber["d_weights"],
            start=ep_s,
            end=ep_e,
        )
        rows_out.append(
            {
                "kind": "episode",
                "episode": ep_name,
                "gtt_cagr": g_ep["cagr"],
                "gtt_mdd": g_ep["max_drawdown"],
                "gtt_exp": g_ep["exposure"],
                "spy_cagr": s_ep["cagr"],
                "spy_mdd": s_ep["max_drawdown"],
                "faber_cagr": f_ep["cagr"],
                "faber_mdd": f_ep["max_drawdown"],
            }
        )

    keep = [
        i
        for i, d in enumerate(gtt["m_dates"])
        if not ("2001-01-01" <= d < "2003-01-01" or "2008-01-01" <= d < "2010-01-01")
    ]
    g_cr, s_cr = [gtt_m_ex[i] for i in keep], [spy_m_ex[i] for i in keep]
    lw_cr = sharpe_test.bootstrap_test(g_cr, s_cr, block=5, reps=2000, seed=SEED)
    rows_out.append(
        {
            "kind": "ex_crises",
            "months": len(keep),
            "gtt_sharpe_ann": metrics.sharpe(g_cr).value * math.sqrt(12),
            "spy_sharpe_ann": metrics.sharpe(s_cr).value * math.sqrt(12),
            "delta_ann": lw_cr.delta * math.sqrt(12),
            "p_value": lw_cr.p_value,
        }
    )

    names, rows_ex, rows_alpha, gtt_idx = _build_grid(
        grid, rrsfs_rev, rrsfs_snaps, indpro_rev, indpro_snaps, spy_m_ex
    )
    sr_ex = [metrics.sharpe(r).value for r in rows_ex]
    sr_al = [metrics.sharpe(r).value for r in rows_alpha]
    var_ex, var_al = statistics.variance(sr_ex), statistics.variance(sr_al)
    lib_var = sim.library_sharpe_variance()
    rows_out.append(
        {
            "kind": "grid_summary",
            "m_grid": len(names),
            "gtt_idx": gtt_idx,
            "gtt_rank_ex": 1 + sum(s > sr_ex[gtt_idx] for s in sr_ex),
            "gtt_rank_alpha": 1 + sum(s > sr_al[gtt_idx] for s in sr_al),
            "gtt_sr_ex_ann": sr_ex[gtt_idx] * math.sqrt(12),
            "best_grid_sr_ex_ann": max(sr_ex) * math.sqrt(12),
            "best_grid_name_ex": names[int(np.argmax(sr_ex))],
            "gtt_sr_alpha_ann": sr_al[gtt_idx] * math.sqrt(12),
            "best_grid_sr_alpha_ann": max(sr_al) * math.sqrt(12),
            "best_grid_name_alpha": names[int(np.argmax(sr_al))],
            "var_grid_ex_monthly": var_ex,
            "var_grid_alpha_monthly": var_al,
            "neff_interp_ex": independence.interpolated(rows_ex),
            "neff_interp_alpha": independence.interpolated(rows_alpha),
            "library_variance": lib_var,
        }
    )

    oos_idx = [i for i, d in enumerate(gtt["m_dates"]) if d >= OOS_START]
    gtt_oos_ex = [gtt_m_ex[i] for i in oos_idx]
    for s_name, vals, var_m in (
        ("gtt_excess_lib_var", gtt_m_ex, lib_var["var_monthly_sharpe"]),
        ("gtt_excess_grid_var", gtt_m_ex, var_ex),
        ("gtt_alpha_lib_var", rows_alpha[gtt_idx], lib_var["var_monthly_sharpe"]),
        ("gtt_alpha_grid_var", rows_alpha[gtt_idx], var_al),
        ("gtt_oos_excess_lib_var", gtt_oos_ex, lib_var["var_monthly_sharpe"]),
    ):
        sr_m = metrics.sharpe(vals).value
        sk, ku = metrics.moments(vals)
        rho = metrics.lag1(vals)
        mintrl = metrics.min_track_record(sr_m, sk, ku, 0.0, 0.95, rho) if sr_m > 0 else math.inf
        for n_t in DSR_TRIALS:
            rows_out.append(
                {
                    "kind": "dsr_curve",
                    "series": s_name,
                    "n_trials": n_t,
                    "sr_ann": sr_m * math.sqrt(12),
                    "sr0_ann": metrics.expected_max(n_t, var_m) * math.sqrt(12),
                    "dsr": metrics.dsr(vals, n_t, var_m),
                    "mintrl_years_vs_0": mintrl / 12.0 if math.isfinite(mintrl) else None,
                }
            )

    zeros = [0.0] * len(gtt_m_ex)
    oos_ex = [[r[i] for i in oos_idx] for r in rows_ex]
    oos_al_all = [sim.beta_alpha_series(r, [spy_m_ex[i] for i in oos_idx]) for r in oos_ex]
    act = [i for i, row in enumerate(oos_al_all) if statistics.pvariance(row) > 1e-18]
    spa_ex = selection.spa(rows_ex, zeros, q=0.2, reps=2000, seed=SEED)
    spa_al = selection.spa(rows_alpha, zeros, q=0.2, reps=2000, seed=SEED)
    pbo_ex, pbo_al = overfitting.pbo(rows_ex, 16), overfitting.pbo(rows_alpha, 16)
    rows_out.append(
        {
            "kind": "multiple_testing",
            "full_excess_stepm": checks.stepm_stats(rows_ex, zeros, gtt_idx),
            "full_alpha_stepm": checks.stepm_stats(rows_alpha, zeros, gtt_idx),
            "full_excess_spa": {"stat": spa_ex.statistic, "p": spa_ex.p_value},
            "full_alpha_spa": {"stat": spa_al.statistic, "p": spa_al.p_value},
            "full_excess_pbo": {
                "pbo": pbo_ex.pbo,
                "median_logit": statistics.median(pbo_ex.logits),
            },
            "full_alpha_pbo": {"pbo": pbo_al.pbo, "median_logit": statistics.median(pbo_al.logits)},
            "oos_excess_stepm": checks.stepm_stats(oos_ex, [0.0] * len(oos_idx), gtt_idx),
            "oos_alpha_stepm": checks.stepm_stats(
                [oos_al_all[i] for i in act], [0.0] * len(oos_idx), act.index(gtt_idx)
            ),
        }
    )

    rng_np = np.random.default_rng(SEED)
    base_a = np.asarray(rows_alpha, dtype=float)
    base_c = base_a - base_a.mean(axis=1, keepdims=True)
    for target_n in (76, 250, 500, 1000, 2000, 5000):
        extra = target_n - len(names)
        if extra <= 0:
            aug = rows_alpha
        else:
            src_i = rng_np.integers(0, len(names), size=extra)
            b_idx = circular_batch(base_a.shape[1], 5, extra, random.Random(SEED + target_n))
            nulls = base_c[src_i[:, None], b_idx]
            nulls = nulls - nulls.mean(axis=1, keepdims=True)
            aug = rows_alpha + nulls.tolist()
        rows_out.append(
            {
                "kind": "stepm_scaling",
                "target_n": target_n,
                **checks.stepm_stats(aug, zeros, gtt_idx, reps=1000),
            }
        )

    rows_out.append(checks.random_shifts_row(gtt, gtt_m_ex))
    if (h_row := checks.harness_row()) is not None:
        rows_out.append(h_row)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8") as fh:
        for row in rows_out:
            fh.write(json.dumps(row) + "\n")
    print(f"Wrote {len(rows_out)} result rows to {OUT}")


if __name__ == "__main__":
    main()
