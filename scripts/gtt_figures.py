"""Figures for the Growth-Trend Timing audit paper, drawn from its results.jsonl.

Registered in ``scripts/paper_figures.py`` so ``tests/test_paper_figures.py`` checks that
every SVG matches the recorded numbers.
"""

from __future__ import annotations

import math
import sys
from itertools import pairwise
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "growth-trend-timing"
CYCLE = "8s"
HOLD = 75.0


def _of(lines: list[dict[str, Any]], kind: str) -> list[dict[str, Any]]:
    """Filter result rows by kind.

    Args:
        lines: Recorded rows from results.jsonl.
        kind: Row kind string to keep.
    """
    return [row for row in lines if row["kind"] == kind]


def dsr_decay(lines: list[dict[str, Any]]) -> str:  # long-function: one figure, its text first
    """Figure 1 (animated): DSR across trial counts N = 2 to 10,000.

    Args:
        lines: Recorded rows from results.jsonl.
    """
    curves = _of(lines, "dsr_curve")
    series_meta = [
        ("gtt_alpha_lib_var", "fc1", "sc1", "Alpha (lib V=0.64)"),
        ("gtt_excess_lib_var", "fc2", "sc2", "Excess (lib V=0.64)"),
        ("gtt_alpha_grid_var", "fc3", "sc3", "Alpha (grid V=0.02)"),
        ("gtt_excess_grid_var", "fneutral", "sneutral", "Excess (grid V=0.01)"),
    ]
    fig = Figure(
        [
            "Deflated Sharpe ratio fails the 0.95 bar once trial counts grow,",
            "and broad-library variance collapses it by N = 10",
        ],
        [
            "Deflated Sharpe ratio (Bailey & Lopez de Prado 2014, lag-1 autocorrelation),",
            "1995-2026 monthly excess returns and CAPM alpha over SPY; x-axis is log10(N)",
        ],
        "Four curves showing Deflated Sharpe Ratio from N = 2 to N = 10,000 on a log scale. "
        "Under the 817-strategy library variance, both GTT excess and CAPM alpha drop below "
        "0.02 by N = 10 and reach 0.000 by N = 76. Under the narrow 72-variant grid variance, "
        "GTT alpha falls below the 0.95 threshold at N = 76 (0.944) and drops to 0.705 at "
        "N = 10,000, while total excess stays near 1.000 due to shared SPY equity beta.",
    )
    top = fig.body_top + 18
    panel = Panel(fig, (88, top, 630, 290), (math.log10(2), math.log10(10000)), (0.0, 1.05))
    x_ticks = [2, 10, 76, 250, 1000, 5000, 10000]
    for xt in x_ticks:
        px = panel.x(math.log10(xt))
        fig.line(px, panel.top, px, panel.top + panel.height, "grid")
        fig.text(px, panel.top + panel.height + 16, f"{xt:,}", "small", "middle")
    panel.grid_y([0.0, 0.25, 0.50, 0.75, 0.95, 1.0], 2)
    # 0.95 candidate threshold
    y95 = panel.y(0.95)
    fig.line(panel.left, y95, panel.left + panel.width, y95, "dash sneutral")
    fig.text(panel.left + panel.width - 4, y95 - 5, "0.95 candidate threshold", "small", "end")

    # Animate curves revealing one by one
    starts = [HOLD * i / len(series_meta) for i in range(len(series_meta))]
    fig.motion = "".join(reveal(f"c{i}", at, CYCLE) for i, at in enumerate(starts))

    for i, (key, fcls, scls, _label) in enumerate(series_meta):
        pts = sorted([r for r in curves if r["series"] == key], key=lambda r: r["n_trials"])
        fig.marks.append(f'<g class="c{i}">')
        coords = [(panel.x(math.log10(r["n_trials"])), panel.y(r["dsr"])) for r in pts]
        for (x1, y1), (x2, y2) in pairwise(coords):
            fig.line(x1, y1, x2, y2, f"line {scls}")
        for r, (px, py) in zip(pts, coords, strict=True):
            if r["n_trials"] in (2, 10, 76, 250, 1000, 5000, 10000):
                fig.dot(px, py, 3.6, fcls)
        fig.marks.append("</g>")

    panel.x_title("Number of trials N (log scale)")
    legend_y = panel.top + panel.height + 54
    fig.legend(
        legend_y,
        [(fcls, label) for _key, fcls, _scls, label in series_meta],
    )
    fig.bottom = legend_y + 18
    return fig.render()


def stepm_scaling(lines: list[dict[str, Any]]) -> str:  # long-function: one figure, its text first
    """Figure 2: Romano-Wolf StepM adjusted p-value for GTT alpha as N grows.

    Args:
        lines: Recorded rows from results.jsonl.
    """
    rows = sorted(_of(lines, "stepm_scaling"), key=lambda r: r["target_n"])
    mt = _of(lines, "multiple_testing")[0]
    oos_p = mt["oos_alpha_stepm"]["p_stepm_adj"]
    oos_m = mt["oos_alpha_stepm"]["m"]

    fig = Figure(
        [
            "StepM rejects GTT alpha inside a 72-variant family,",
            "then fails at N = 500 and in the 2019-2026 out-of-sample window",
        ],
        [
            "Romano-Wolf studentized StepM adjusted one-sided p-value on CAPM alpha over SPY",
            "(circular block bootstrap, block = 5 months, Newey-West lags = 5, seed = 42)",
        ],
        "StepM adjusted p-value climbs from 0.004 at N = 76 to 0.052 at N = 250, 0.156 at "
        "N = 500, 0.420 at N = 1,000, 0.657 at N = 2,000, and 0.855 at N = 5,000. The 2019-"
        "2026 out-of-sample marker sits at p = 0.552 even within the 69 active grid variants.",
    )
    top = fig.body_top + 18
    panel = Panel(fig, (88, top, 630, 275), (math.log10(50), math.log10(6500)), (0.0, 1.0))
    for xt in (76, 250, 500, 1000, 2000, 5000):
        px = panel.x(math.log10(xt))
        fig.line(px, panel.top, px, panel.top + panel.height, "grid")
        fig.text(px, panel.top + panel.height + 16, f"{xt:,}", "small", "middle")
    panel.grid_y([0.0, 0.10, 0.25, 0.50, 0.75, 1.0], 2)

    # 10% and 5% FWER lines
    for alpha, lbl in ((0.10, "10% FWER"), (0.05, "5% FWER")):
        ya = panel.y(alpha)
        fig.line(panel.left, ya, panel.left + panel.width, ya, "dash sneutral")
        fig.text(panel.left + panel.width - 4, ya - 4, lbl, "small", "end")

    coords = [(panel.x(math.log10(r["target_n"])), panel.y(r["p_stepm_adj"])) for r in rows]
    for (x1, y1), (x2, y2) in pairwise(coords):
        fig.line(x1, y1, x2, y2, "line sc1")
    for r, (px, py) in zip(rows, coords, strict=True):
        fig.dot(px, py, 4.5, "fc1")
        fig.text(px, py - 10, f"{r['p_stepm_adj']:.3f}", "small", "middle")

    # OOS marker
    ox, oy = panel.x(math.log10(oos_m)), panel.y(oos_p)
    fig.dot(ox, oy, 5.0, "fc2")
    fig.text(ox + 8, oy + 4, f"OOS 2019-2026 (M = {oos_m}, p = {oos_p:.3f})", "small", "start")

    panel.x_title("Trial pool size N (log scale)")
    legend_y = panel.top + panel.height + 52
    fig.legend(
        legend_y,
        [
            ("fc1", "Full sample 1995-2026 (t = 3.78)"),
            ("fc2", "Out-of-sample 2019-2026 (t = 2.09)"),
        ],
    )
    fig.bottom = legend_y + 10
    return fig.render()


def regimes_and_shifts(  # long-function: one figure, its text first
    lines: list[dict[str, Any]],
) -> str:
    """Figure 3: Regime Sharpe comparison (including Ex-Crises) and 359 random shifts.

    Args:
        lines: Recorded rows from results.jsonl.
    """
    reps = {
        (r["name"], r["window"]): r["monthly"]["excess_sharpe"] for r in _of(lines, "replication")
    }
    ex_cr = _of(lines, "ex_crises")[0]
    sh = _of(lines, "random_shifts")[0]

    # Compare ALFRED PIT against SPY, revised GTT, and the 359 shifted cash paths.
    items = [
        (
            "Full sample (1995-2026)",
            reps[("gtt_pit_tbills", "full")],
            reps[("spy_bh", "full")],
            reps[("gtt_revised_tbills", "full")],
        ),
        (
            "In-sample (1995-2018)",
            reps[("gtt_pit_tbills", "is")],
            reps[("spy_bh", "is")],
            reps[("gtt_revised_tbills", "is")],
        ),
        (
            "Out-of-sample (2019-2026)",
            reps[("gtt_pit_tbills", "oos")],
            reps[("spy_bh", "oos")],
            reps[("gtt_revised_tbills", "oos")],
        ),
        ("Ex-2001-02 & 2008-09 (335 mo)", ex_cr["gtt_sharpe_ann"], ex_cr["spy_sharpe_ann"], None),
        ("Random shifts (359 spells)", sh["gtt_sharpe_ann"], sh["shift_p50_sr"], None),
    ]

    fig = Figure(
        [
            "GTT beats all 359 shifted cash paths, yet its Sharpe lead",
            "vanishes outside 2001-2002 and 2008-2009 (p = 0.703)",
        ],
        [
            "Annualised monthly excess Sharpe ratio over three-month T-bills (DTB3), 1995-2026.",
            "Bottom bar: 5th to 95th percentile of 359 circular shifts of GTT's cash spells",
        ],
        "Five rows comparing GTT point-in-time (ALFRED) against SPY buy-and-hold and revised "
        "GTT. Excluding 2001-2002 and 2008-2009 leaves GTT at 0.94 vs SPY at 0.91. In OOS "
        "2019-2026, revised GTT is 0.67 while ALFRED PIT jumps to 0.96 from five boundary flips.",
    )
    row_h = 46.0
    top = fig.body_top + 20
    panel = Panel(fig, (235, top, 480, row_h * len(items)), (0.35, 1.05), (0, len(items)))
    panel.grid_x([0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0], 1)

    for i, (label, gtt_sr, spy_sr, rev_sr) in enumerate(items):
        y = panel.top + (i + 0.5) * row_h
        fig.text(panel.left - 10, y + 4, label, "small", "end")
        if i == len(items) - 1:
            fig.line(
                panel.x(sh["shift_p05_sr"]), y, panel.x(sh["shift_p95_sr"]), y, "line sneutral"
            )
            fig.line(
                panel.x(sh["shift_p50_sr"]),
                y - 6,
                panel.x(sh["shift_p50_sr"]),
                y + 6,
                "line sneutral",
            )
            fig.dot(panel.x(gtt_sr), y, 4.8, "fc1")
        else:
            fig.dot(panel.x(spy_sr), y, 4.2, "open sc2")
            if rev_sr is not None:
                fig.dot(panel.x(rev_sr), y, 4.2, "open sc3")
            fig.dot(panel.x(gtt_sr), y, 4.8, "fc1")

    panel.x_title("Annualised monthly excess Sharpe ratio over T-bills")
    legend_y = panel.top + panel.height + 52
    fig.legend(
        legend_y,
        [
            ("fc1", "GTT (ALFRED PIT, T-bills)"),
            ("fc3", "GTT (revised FRED)"),
            ("fc2", "SPY buy-and-hold"),
            ("fneutral", "359 random shifts (5-95%)"),
        ],
    )
    fig.bottom = legend_y + 10
    return fig.render()


FIGURES = {
    PAPER / "media" / "dsr_decay.svg": dsr_decay,
    PAPER / "media" / "stepm_scaling.svg": stepm_scaling,
    PAPER / "media" / "regimes_and_shifts.svg": regimes_and_shifts,
}
