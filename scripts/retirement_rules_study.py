"""Head-to-head comparison of strategy retirement rules on the library and synthetic paths.

Compares six retirement rules on the same forward return paths:

- ``DD-1.5x``: flag when forward drawdown reaches 1.5x backtest max drawdown (live abandon review).
- ``DD-3.0x``: flag when forward drawdown reaches 3.0x backtest max drawdown (paper stop).
- ``PSR-break``: monthly check; flag when cumulative forward PSR against S_plan = S_BT/2 <= 0.05.
- ``PSR-zero``: monthly check; flag when cumulative forward PSR against 0 <= 0.05.
- ``SPRT``: monthly check; flag when Wald's plug-in LLR (H_1: S_BT/2 vs H_0: 0) <= -1.5581.
- ``Reset-SPRT``: monthly check; SPRT LLR reflected at 0 so banked gains do not hide a break.

Writes ``papers/strategy-retirement-rules/results.jsonl`` with deterministic seed ``3046``.
"""

from __future__ import annotations

import json
import math
import statistics
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from retirement_rules_core import (  # noqa: E402
    RULES,
    annual_sharpe,
    eval_path,
    max_drawdown,
    wilson,
)

ROOT = Path(__file__).resolve().parents[1]
BACKTESTS = ROOT / "backtests"
OUT = ROOT / "papers" / "strategy-retirement-rules" / "results.jsonl"
SEED = 3046
MIN_BT_SR = 0.30
MIN_BT_DD = 0.005
SIM_REPS = 1000
SIM_BT_YEARS = 5
SIM_FWD_YEARS = 10
SIM_PER_YEAR = 252
SIM_SR_BT = 1.0
SIM_VOL = 0.12


def summarize_cohort(  # long-function: aggregates detection, false-kill, recovery, economics
    records: list[dict[str, Any]], cohort_name: str
) -> list[dict[str, Any]]:
    """Aggregate rule performance metrics across a cohort of evaluated strategies.

    Args:
        records: List of evaluated strategy dictionaries with ``broke``, ``strong``, and ``rules``.
        cohort_name: Identifier written into the ``cohort`` field of each summary row.

    Returns:
        One summary dictionary per retirement rule in :data:`RULES`.
    """
    broke = [r for r in records if r["broke"]]
    surv = [r for r in records if not r["broke"]]
    strong = [r for r in records if r["strong"]]
    hold_srs = [r["sr_fwd"] for r in records]
    hold_mdds = [r["dd_fwd"] for r in records]
    rows: list[dict[str, Any]] = []
    # Step 1: compute per-rule detection, false-kill, post-flag recovery, and economic impact.
    for rule in RULES:
        b_flags = [r["rules"][rule] for r in broke if r["rules"][rule]["flagged"]]
        s_flags = [r["rules"][rule] for r in surv if r["rules"][rule]["flagged"]]
        st_flags = [r["rules"][rule] for r in strong if r["rules"][rule]["flagged"]]
        all_flags = [r["rules"][rule] for r in records if r["rules"][rule]["flagged"]]
        post_ok = [x for x in all_flags if x["post_sufficient"]]
        hwm_rec = sum(1 for x in all_flags if x["recovered_hwm"])
        pos_rec = sum(1 for x in post_ok if x["recovered_pos_sr"])
        b_times = [x["years"] for x in b_flags if x["years"] is not None]
        stop_srs = [
            r["rules"][rule]["stopped_sr"]
            for r in records
            if r["rules"][rule]["stopped_sr"] is not None
        ]
        stop_mdds = [r["rules"][rule]["stopped_mdd"] for r in records]
        rows.append(
            {
                "kind": "cohort_summary",
                "cohort": cohort_name,
                "rule": rule,
                "n_total": len(records),
                "n_broke": len(broke),
                "n_surv": len(surv),
                "n_strong": len(strong),
                "detect_rate": round(len(b_flags) / len(broke), 4) if broke else 0.0,
                "detect_ci": wilson(len(b_flags), len(broke)),
                "detect_median_years": round(statistics.median(b_times), 3) if b_times else None,
                "detect_p90_years": (
                    round(float(np.percentile(b_times, 90)), 3) if b_times else None
                ),
                "false_kill_surv_rate": round(len(s_flags) / len(surv), 4) if surv else 0.0,
                "false_kill_surv_ci": wilson(len(s_flags), len(surv)),
                "false_kill_strong_rate": (
                    round(len(st_flags) / len(strong), 4) if strong else 0.0
                ),
                "n_flagged": len(all_flags),
                "recover_hwm_rate": (round(hwm_rec / len(all_flags), 4) if all_flags else 0.0),
                "recover_hwm_ci": wilson(hwm_rec, len(all_flags)),
                "n_flagged_post_1y": len(post_ok),
                "recover_pos_sr_rate": round(pos_rec / len(post_ok), 4) if post_ok else 0.0,
                "mean_stopped_sr": round(statistics.fmean(stop_srs), 4) if stop_srs else None,
                "mean_hold_sr": round(statistics.fmean(hold_srs), 4) if hold_srs else None,
                "mean_stopped_mdd": round(statistics.fmean(stop_mdds), 4) if stop_mdds else None,
                "mean_hold_mdd": round(statistics.fmean(hold_mdds), 4) if hold_mdds else None,
            }
        )
    return rows


def load_library() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:  # long-function: JSON I/O
    """Load 50/50-split and source-date-OOS-split strategy records from ``backtests/``.

    Returns:
        Tuple ``(half_records, oos_records)`` of evaluated library cohorts.
    """
    half_records: list[dict[str, Any]] = []
    oos_records: list[dict[str, Any]] = []
    for path in sorted(BACKTESTS.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        series = data.get("series") or []
        bills = data.get("bills") or []
        if len(series) != len(bills) or len(series) < 60:
            continue
        ts = [datetime.fromisoformat(row[0]) for row in series]
        rets = [float(row[1]) for row in series]
        rfs = [float(x) for x in bills]
        excess = [r - rf for r, rf in zip(rets, rfs, strict=True)]
        yrs = (ts[-1] - ts[0]).total_seconds() / (365.25 * 86400.0)
        if yrs <= 0.0:
            continue
        per_year = len(series) / yrs
        # Step 1: 50/50 calendar midpoint split for strategies with >= 10 years.
        mid_t = ts[0] + (ts[-1] - ts[0]) / 2
        mid_i = next((i for i, t in enumerate(ts) if t >= mid_t), len(ts) // 2)
        if yrs >= 10.0 and mid_i >= 40 and (len(series) - mid_i) >= 40:
            sr_bt = annual_sharpe(excess[:mid_i], per_year)
            sr_fwd = annual_sharpe(excess[mid_i:], per_year)
            dd_bt = max_drawdown(rets[:mid_i])
            dd_fwd = max_drawdown(rets[mid_i:])
            if (
                sr_bt is not None
                and sr_fwd is not None
                and sr_bt >= MIN_BT_SR
                and dd_bt > MIN_BT_DD
            ):
                half_records.append(
                    {
                        "strategy": data["strategy"],
                        "verdict": data.get("verdict"),
                        "sr_bt": sr_bt,
                        "sr_fwd": sr_fwd,
                        "dd_bt": dd_bt,
                        "dd_fwd": dd_fwd,
                        "bt_years": (ts[mid_i - 1] - ts[0]).total_seconds() / (365.25 * 86400.0),
                        "fwd_years": (ts[-1] - ts[mid_i]).total_seconds() / (365.25 * 86400.0),
                        "broke": sr_fwd <= 0.0,
                        "strong": sr_fwd >= 0.5 * sr_bt,
                        "rules": eval_path(rets[mid_i:], rfs[mid_i:], per_year, dd_bt, sr_bt),
                    }
                )
        # Step 2: publication-date out-of-sample split (>= 3y each side).
        oos = data.get("out of sample")
        if isinstance(oos, dict) and oos.get("split") and not oos.get("too short"):
            try:
                split_at = datetime.fromisoformat(oos["split"])
                if split_at.tzinfo is None:
                    split_at = split_at.replace(tzinfo=UTC)
            except ValueError:
                continue
            si = next((i for i, t in enumerate(ts) if t >= split_at), None)
            if si is None or si < 40 or (len(series) - si) < 40:
                continue
            bt_yrs = (ts[si - 1] - ts[0]).total_seconds() / (365.25 * 86400.0)
            fwd_yrs = (ts[-1] - ts[si]).total_seconds() / (365.25 * 86400.0)
            if bt_yrs >= 3.0 and fwd_yrs >= 3.0:
                sr_bt = annual_sharpe(excess[:si], per_year)
                sr_fwd = annual_sharpe(excess[si:], per_year)
                dd_bt = max_drawdown(rets[:si])
                dd_fwd = max_drawdown(rets[si:])
                if (
                    sr_bt is not None
                    and sr_fwd is not None
                    and sr_bt >= MIN_BT_SR
                    and dd_bt > MIN_BT_DD
                ):
                    oos_records.append(
                        {
                            "strategy": data["strategy"],
                            "verdict": data.get("verdict"),
                            "sr_bt": sr_bt,
                            "sr_fwd": sr_fwd,
                            "dd_bt": dd_bt,
                            "dd_fwd": dd_fwd,
                            "bt_years": bt_yrs,
                            "fwd_years": fwd_yrs,
                            "broke": sr_fwd <= 0.0,
                            "strong": sr_fwd >= 0.5 * sr_bt,
                            "rules": eval_path(rets[si:], rfs[si:], per_year, dd_bt, sr_bt),
                        }
                    )
    return half_records, oos_records


def _sim_shocks(rng: np.random.Generator, n: int, *, fat: bool = False) -> np.ndarray:
    """Draw unit-variance shocks (normal or Student-t with 4 df).

    Args:
        rng: NumPy random generator.
        n: Number of shocks to draw.
        fat: When ``True``, draw unit-variance Student-t(4) shocks.

    Returns:
        One-dimensional NumPy array of length ``n``.
    """
    if not fat:
        return rng.standard_normal(n)
    return rng.standard_t(4, n) * math.sqrt(0.5)


def run_simulation() -> list[dict[str, Any]]:  # long-function: runs 6 ground-truth MC scenarios
    """Simulate 1,000 paths across six ground-truth edge and break scenarios.

    Returns:
        Summary rows for each ``(scenario, rule)`` pair.
    """
    rng = np.random.default_rng(SEED)
    n_bt = SIM_BT_YEARS * SIM_PER_YEAR
    n_fwd = SIM_FWD_YEARS * SIM_PER_YEAR
    sd_bar = SIM_VOL / math.sqrt(SIM_PER_YEAR)
    zeros = [0.0] * n_fwd
    scenarios = [
        ("intact_full", 1.0, 1.0, 0, 1.0, False),
        ("intact_half", 0.5, 0.5, 0, 1.0, False),
        ("break_t0_zero", 0.0, 0.0, 0, 1.0, False),
        ("break_t0_neg", -0.5, -0.5, 0, 1.0, False),
        ("break_yr2_neg", 1.0, -0.5, 2 * SIM_PER_YEAR, 1.0, False),
        ("vol_spike_intact", 1.0, 1.0, 0, 1.5, True),
    ]
    rows: list[dict[str, Any]] = []
    # Step 1: for each scenario, simulate backtest + forward pairs and apply all six rules.
    inv_sqrt_yr = 1.0 / math.sqrt(SIM_PER_YEAR)
    for name, sr_pre, sr_post, break_bar, vol_mult, fat in scenarios:
        flagged = {r: 0 for r in RULES}
        times: dict[str, list[float]] = {r: [] for r in RULES}
        hwm_rec = {r: 0 for r in RULES}
        for _ in range(SIM_REPS):
            bt_shocks = _sim_shocks(rng, n_bt, fat=False)
            bt_mean = SIM_SR_BT * inv_sqrt_yr * sd_bar
            bt_rets = (bt_mean + sd_bar * bt_shocks).tolist()
            dd_bt = max(max_drawdown(bt_rets), MIN_BT_DD)
            fwd_shocks = _sim_shocks(rng, n_fwd, fat=fat)
            fwd_sd = sd_bar * vol_mult
            means = np.full(n_fwd, sr_post * inv_sqrt_yr * fwd_sd)
            if break_bar > 0:
                means[:break_bar] = sr_pre * inv_sqrt_yr * fwd_sd
            fwd_rets = (means + fwd_sd * fwd_shocks).tolist()
            res = eval_path(fwd_rets, zeros, float(SIM_PER_YEAR), dd_bt, SIM_SR_BT)
            for r in RULES:
                if not res[r]["flagged"]:
                    continue
                flagged[r] += 1
                t_yr = res[r]["years"]
                delay = None if t_yr is None else t_yr - (break_bar / SIM_PER_YEAR)
                if delay is not None and (break_bar == 0 or delay >= 0.0):
                    times[r].append(delay)
                if res[r]["recovered_hwm"]:
                    hwm_rec[r] += 1
        # Step 2: emit summary row per rule for this scenario.
        for r in RULES:
            rows.append(
                {
                    "kind": "sim_summary",
                    "scenario": name,
                    "rule": r,
                    "reps": SIM_REPS,
                    "flag_rate": round(flagged[r] / SIM_REPS, 4),
                    "flag_ci": wilson(flagged[r], SIM_REPS),
                    "median_delay_years": (
                        round(statistics.median(times[r]), 3) if times[r] else None
                    ),
                    "p90_delay_years": (
                        round(float(np.percentile(times[r], 90)), 3) if times[r] else None
                    ),
                    "recover_hwm_rate": (round(hwm_rec[r] / flagged[r], 4) if flagged[r] else 0.0),
                }
            )
    return rows


def main() -> None:  # long-function: runs library and simulation cohorts and writes JSONL
    """Run all experiments and write ``papers/strategy-retirement-rules/results.jsonl``."""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    # Step 1: load and evaluate the real strategy library under 50/50 and OOS splits.
    half, oos = load_library()
    rows: list[dict[str, Any]] = []
    cohorts = [
        (half, "library_50_50_all"),
        ([r for r in half if r["dd_bt"] < (1.0 / 3.0)], "library_50_50_dd_lt_33"),
        ([r for r in half if r["dd_bt"] < 0.20], "library_50_50_dd_lt_20"),
        ([r for r in half if r["dd_bt"] >= (1.0 / 3.0)], "library_50_50_dd_ge_33"),
        (oos, "library_oos_source"),
    ]
    for cohort_recs, name in cohorts:
        rows.extend(summarize_cohort(cohort_recs, name))
    # Step 2: run the controlled Monte Carlo regime-break simulation and record metadata.
    rows.extend(run_simulation())
    rows.append(
        {
            "kind": "metadata",
            "seed": SEED,
            "n_50_50": len(half),
            "n_50_50_broke": sum(1 for r in half if r["broke"]),
            "n_50_50_surv": sum(1 for r in half if not r["broke"]),
            "n_50_50_dd_ge_33": sum(1 for r in half if r["dd_bt"] >= (1.0 / 3.0)),
            "n_50_50_dd_ge_67": sum(1 for r in half if r["dd_bt"] >= (2.0 / 3.0)),
            "n_oos": len(oos),
            "n_oos_broke": sum(1 for r in oos if r["broke"]),
            "n_oos_surv": sum(1 for r in oos if not r["broke"]),
        }
    )
    with OUT.open("w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row) + "\n")
    print(f"Wrote {len(rows)} rows to {OUT}")


if __name__ == "__main__":
    main()
