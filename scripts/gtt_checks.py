"""Vintage audit, StepM bootstrap, circular-shift placebo, and harness summary helpers."""

from __future__ import annotations

import json
import math
import random
from pathlib import Path
from typing import Any

import numpy as np

from open_familyoffice.evaluation.stats import metrics, selection
from open_familyoffice.evaluation.stats.bootstrap import circular_batch

ROOT = Path(__file__).resolve().parents[1]
COST_BPS = 10.0
SEED = 42


def stepm_stats(  # long-function: chunked studentized circular block bootstrap
    rows: list[list[float]],
    benchmark: list[float],
    target_idx: int,
    *,
    block: int = 5,
    lags: int = 5,
    reps: int = 2000,
    seed: int = SEED,
) -> dict[str, Any]:
    """Compute StepM adjusted p-value and standalone NW t-stat for ``target_idx``.

    Args:
        rows: Trial return series, one row per trial.
        benchmark: Benchmark return series of matching length.
        target_idx: Index of the focal trial inside rows.
        block: Circular block bootstrap length.
        lags: Newey-West Bartlett lags.
        reps: Number of bootstrap replicates.
        seed: Random seed.
    """
    d = np.asarray(rows, dtype=float) - np.asarray(benchmark, dtype=float)
    # Chunk bootstrap replicates to bound peak memory when scaling StepM up to 5,000 trials.
    m, n = d.shape
    means = d.mean(axis=1)
    centered = d - means[:, None]
    lrv = np.sum(centered * centered, axis=1) / n
    for lag in range(1, lags + 1):
        w = 1.0 - lag / (lags + 1)
        lrv += (2.0 * w / n) * np.sum(centered[:, lag:] * centered[:, :-lag], axis=1)
    z = means / np.sqrt(np.maximum(lrv, 1e-300))

    rng = random.Random(seed)
    chunk = max(1, min(reps, 1_000_000 // max(1, m * n)))
    dev = np.empty((reps, m))
    for start in range(0, reps, chunk):
        end = min(reps, start + chunk)
        sample = centered[:, circular_batch(n, block, end - start, rng)]
        s_dev = sample.mean(axis=2)
        sample -= s_dev[:, :, None]
        s_lrv = np.sum(sample * sample, axis=2) / n
        for lag in range(1, lags + 1):
            w = 1.0 - lag / (lags + 1)
            s_lrv += (2.0 * w / n) * np.sum(sample[:, :, lag:] * sample[:, :, :-lag], axis=2)
        dev[start:end] = (s_dev / np.sqrt(np.maximum(s_lrv, 1e-300))).T

    rej10 = selection._step_down(z, dev, 0.10)
    rej05 = selection._step_down(z, dev, 0.05)
    return {
        "m": m,
        "n": n,
        "target_t": float(z[target_idx] * math.sqrt(n)),
        "target_z": float(z[target_idx]),
        "p_single": float((1 + np.sum(dev[:, target_idx] >= z[target_idx])) / (1 + reps)),
        "p_stepm_adj": float((1 + np.sum(dev.max(axis=1) >= z[target_idx])) / (1 + reps)),
        "rejected_10": target_idx in rej10,
        "rejected_05": target_idx in rej05,
        "total_rejected_10": len(rej10),
        "total_rejected_05": len(rej05),
    }


def vintage_audit_row(
    rev_decs: list[dict[str, Any]], pit_decs: list[dict[str, Any]]
) -> dict[str, Any]:
    """Compare revised versus ALFRED point-in-time monthly decisions.

    Args:
        rev_decs: Revised-data monthly decision records.
        pit_decs: Point-in-time ALFRED monthly decision records.
    """
    rec_flips, pos_flips = [], []
    # Record every month where ALFRED revisions flipped the recession flag or weight.
    for rd, pd in zip(rev_decs, pit_decs, strict=True):
        if rd["recession"] != pd["recession"]:
            rec_flips.append(rd["ym"])
        if rd["weight"] != pd["weight"]:
            pos_flips.append(
                {
                    "ym": rd["ym"],
                    "rev_w": rd["weight"],
                    "pit_w": pd["weight"],
                    "rev_rrsfs": rd["rrsfs_g"],
                    "pit_rrsfs": pd["rrsfs_g"],
                    "rev_indpro": rd["indpro_g"],
                    "pit_indpro": pd["indpro_g"],
                }
            )
    return {
        "kind": "vintage_audit",
        "total_months": len(rev_decs),
        "recession_flag_flips": len(rec_flips),
        "position_flips": len(pos_flips),
        "position_flip_months": pos_flips,
    }


def random_shifts_row(gtt: dict[str, Any], gtt_m_ex: list[float]) -> dict[str, Any]:
    """Evaluate all non-trivial circular shifts of GTT's monthly weight path.

    Args:
        gtt: Simulated ALFRED PIT GTT output dictionary.
        gtt_m_ex: Monthly excess returns of GTT over T-bills.
    """
    w_path, n_m = gtt["m_weights"], len(gtt["m_weights"])
    # Rotate the monthly weight path by at least 12 months so spell lengths and exposure stay fixed.
    shifts_sr, shifts_dd = [], []
    real_sr = metrics.sharpe(gtt_m_ex).value * math.sqrt(12)
    real_dd = metrics.max_drawdown(gtt["m_ret"])
    for k in range(12, n_m - 12):
        sw = w_path[k:] + w_path[:k]
        s_ret, s_ex, prev = [], [], sw[0]
        for i in range(n_m):
            c = abs(sw[i] - prev) * (COST_BPS / 10_000.0) if i > 0 else 0.0
            prev = sw[i]
            rm = (1.0 - c) * (1.0 + sw[i] * gtt["m_spy"][i] + (1.0 - sw[i]) * gtt["m_rf"][i]) - 1.0
            s_ret.append(rm)
            s_ex.append(rm - gtt["m_rf"][i])
        shifts_sr.append(metrics.sharpe(s_ex).value * math.sqrt(12))
        shifts_dd.append(metrics.max_drawdown(s_ret))
    n_s = len(shifts_sr)
    return {
        "kind": "random_shifts",
        "n_shifts": n_s,
        "gtt_sharpe_ann": real_sr,
        "shift_p05_sr": float(np.percentile(shifts_sr, 5)),
        "shift_p50_sr": float(np.percentile(shifts_sr, 50)),
        "shift_p95_sr": float(np.percentile(shifts_sr, 95)),
        "p_value_sr": (1 + sum(s >= real_sr for s in shifts_sr)) / (1 + n_s),
        "gtt_mdd": real_dd,
        "shift_p05_mdd": float(np.percentile(shifts_dd, 5)),
        "shift_p50_mdd": float(np.percentile(shifts_dd, 50)),
        "shift_p95_mdd": float(np.percentile(shifts_dd, 95)),
        "p_value_mdd": (1 + sum(m <= real_dd for m in shifts_dd)) / (1 + n_s),
    }


def harness_row() -> dict[str, Any] | None:
    """Read the official harness backtest summary if present."""
    bt_path = ROOT / "backtests" / "spy-growth-trend-timing.json"
    # Extract the official harness summary so results.jsonl keeps the after-tax verdict.
    if not bt_path.is_file():
        return None
    bt = json.loads(bt_path.read_text(encoding="utf-8"))
    sn, bh = bt["strategy, net"], bt["buy and hold"]
    return {
        "kind": "harness",
        "strategy": bt["strategy"],
        "start": bt["start"][:10],
        "end": bt["end"][:10],
        "periods": bt["periods"],
        "verdict": bt["verdict"],
        "net_cagr": sn["a year"],
        "net_vol": sn["volatility"],
        "net_sharpe": sn["sharpe"],
        "net_sortino": sn["sortino"],
        "net_mdd": abs(sn["max drawdown"]),
        "bh_cagr": bh["a year"],
        "bh_vol": bh["volatility"],
        "bh_sharpe": bh["sharpe"],
        "bh_mdd": abs(bh["max drawdown"]),
        "checks": {c["name"]: {"passed": c["passed"], "reason": c["reason"]} for c in bt["checks"]},
    }
