"""Kenneth French ff3 century replication and Cederburg et al. real-time test (#605).

Runs Moreira and Muir's (2017) spanning regressions and capped variants across sub-periods.
Also runs Cederburg et al.'s (2020) expanding-window real-time mix through 2026.
"""

from __future__ import annotations

import math
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import volspy_model as vm  # noqa: E402

from open_familyoffice.evaluation.stats import metrics  # noqa: E402

FRENCH_WINDOWS = (
    ("1926-2015", (1926, 7), (2015, 12)),
    ("1926-1955", (1926, 7), (1955, 12)),
    ("1956-1985", (1956, 1), (1985, 12)),
    ("1986-2015", (1986, 1), (2015, 12)),
    ("2016-2026", (2016, 1), (2026, 9)),
    ("1926-1939", (1926, 7), (1939, 12)),
    ("1940-2026", (1940, 1), (2026, 9)),
    ("1993-2026", (1993, 2), (2026, 9)),
    ("1926-2026", (1926, 7), (2026, 9)),
)


def _ann_sr(arr: np.ndarray[Any, Any]) -> float:
    """Annualised Sharpe ratio of a monthly excess return array.

    Args:
        arr: Monthly excess returns.

    Returns:
        Annualised Sharpe ratio.
    """
    return float(arr.mean() / arr.std(ddof=1) * math.sqrt(12.0))


def eval_french_slice(months: Sequence[vm.MonthStats], margin_spread: float) -> dict[str, float]:
    """Compute Moreira & Muir full-sample scaled stats on a slice of monthly French data.

    Args:
        months: Monthly French factor statistics in chronological order.
        margin_spread: Annual margin spread charged on borrowed exposure ``max(w - 1, 0)``.

    Returns:
        Dictionary of spanning alpha, beta, Sharpe, weight percentiles and capped variants.
    """
    ex = np.array([m.excess for m in months[1:]], dtype=float)
    inv_v = np.array([1.0 / months[i - 1].rv2 for i in range(1, len(months))], dtype=float)
    # Full-sample variance-matching constant c as in Moreira and Muir (2017).
    c_full = float(ex.std(ddof=1) / (inv_v * ex).std(ddof=1))
    w_unc = c_full * inv_v
    w_cap1, w_cap15 = np.minimum(w_unc, 1.0), np.minimum(w_unc, 1.5)
    f_unc = w_unc * ex - np.maximum(w_unc - 1.0, 0.0) * (margin_spread / 12.0)
    f_cap1 = w_cap1 * ex
    f_cap15 = w_cap15 * ex - np.maximum(w_cap15 - 1.0, 0.0) * (margin_spread / 12.0)
    ols_unc = vm.spanning_ols(f_unc, ex)
    ols_c1, ols_c15 = vm.spanning_ols(f_cap1, ex), vm.spanning_ols(f_cap15, ex)
    return {
        "months": len(ex),
        "mkt_mean_ann": float(ex.mean() * 12.0),
        "mkt_sr": _ann_sr(ex),
        "unc_mean_ann": float(f_unc.mean() * 12.0),
        "unc_sr": _ann_sr(f_unc),
        "unc_alpha_ann": ols_unc["alpha_ann"],
        "unc_alpha_se": ols_unc["alpha_se"],
        "unc_alpha_t": ols_unc["alpha_t"],
        "unc_beta": ols_unc["beta"],
        "unc_appraisal": ols_unc["appraisal"],
        "cap1_mean_ann": float(f_cap1.mean() * 12.0),
        "cap1_sr": _ann_sr(f_cap1),
        "cap1_alpha_ann": ols_c1["alpha_ann"],
        "cap15_mean_ann": float(f_cap15.mean() * 12.0),
        "cap15_sr": _ann_sr(f_cap15),
        "cap15_alpha_ann": ols_c15["alpha_ann"],
        "w_p50": float(np.percentile(w_unc, 50)),
        "w_p90": float(np.percentile(w_unc, 90)),
        "w_p99": float(np.percentile(w_unc, 99)),
        "monthly_turnover": float(np.mean(np.abs(np.diff(w_unc)))),
    }


def _cowy_window(months: Sequence[vm.MonthStats], label: str) -> list[dict[str, Any]]:
    """Run Cederburg et al. (2020) real-time expanding test on one French sample.

    Args:
        months: Monthly French factor statistics up to the window end.
        label: Window label, such as ``1926-2016``.

    Returns:
        Two rows: before margin spread (0 bps) and after IBKR margin spread (150 bps).
    """
    oos_start = vm.COWY_BURN_IN + 1
    mkt_oos, exp5_w, mix5_w = [], [], []
    # Every month uses strictly earlier months to match volatility and solve the mix.
    for i in range(oos_start, len(months)):
        past = months[:i]
        mkt_oos.append(months[i].excess)
        c_t = vm.expanding_scale(past, vm.TARGET_VAR, vm.COWY_BURN_IN)
        exp5_w.append(min(5.0, c_t / past[-1].rv2))
        mix5_w.append(vm.cowy_mix_weight(past, cap=5.0, burn_in=vm.COWY_BURN_IN))
    ex, ew, mw = np.asarray(mkt_oos), np.asarray(exp5_w), np.asarray(mix5_w)
    rows: list[dict[str, Any]] = []
    for spread_bps in (0, 150):
        drag = spread_bps / 10_000.0 / 12.0
        r_exp = ew * ex - np.maximum(ew - 1.0, 0.0) * drag
        r_mix = mw * ex - np.maximum(mw - 1.0, 0.0) * drag
        rows.append(
            {
                "experiment": "french_cowy",
                "window": label,
                "oos_months": len(ex),
                "margin_bps": spread_bps,
                "mkt_sr": float(ex.mean() / ex.std(ddof=1) * math.sqrt(12.0)),
                "mkt_cer": vm.cer_annual(ex),
                "exp5_sr": float(r_exp.mean() / r_exp.std(ddof=1) * math.sqrt(12.0)),
                "exp5_cer": vm.cer_annual(r_exp),
                "exp5_mean_ann": float(r_exp.mean() * 12.0),
                "mix5_sr": float(r_mix.mean() / r_mix.std(ddof=1) * math.sqrt(12.0)),
                "mix5_cer": vm.cer_annual(r_mix),
                "mix5_mean_ann": float(r_mix.mean() * 12.0),
                "mix5_dd": metrics.max_drawdown(r_mix.tolist()),
                "mkt_dd": metrics.max_drawdown(ex.tolist()),
            }
        )
    return rows


def run_french_experiments(
    mkt_records: Sequence[dict[str, Any]], rf_records: Sequence[dict[str, Any]]
) -> list[dict[str, Any]]:
    """Run Moreira and Muir (2017) and Cederburg et al. (2020) replications on French ff3 data.

    Args:
        mkt_records: Stored daily ``ff3.Mkt-RF`` records.
        rf_records: Stored daily ``ff3.RF`` records.

    Returns:
        ``french_subperiod`` and ``french_cowy`` result rows.
    """
    months = vm.french_months(mkt_records, rf_records)
    rows: list[dict[str, Any]] = []
    for label, start_ym, end_ym in FRENCH_WINDOWS:
        sub = [m for m in months if start_ym <= m.ym <= end_ym]
        for spread_bps in (0, 150):
            stats = eval_french_slice(sub, spread_bps / 10_000.0)
            rows.append(
                {
                    "experiment": "french_subperiod",
                    "window": label,
                    "margin_bps": spread_bps,
                    **stats,
                }
            )
    for label, end_ym in (("1926-2016", (2016, 12)), ("1926-2026", (2026, 9))):
        rows += _cowy_window([m for m in months if m.ym <= end_ym], label)
    return rows
