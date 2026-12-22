"""Figures for the strategy-retirement-rules paper, drawn from its recorded results.

``scripts/paper_figures_extra.py`` registers each figure here so ``tests/test_paper_figures.py``
verifies that every SVG matches ``papers/strategy-retirement-rules/results.jsonl``.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "strategy-retirement-rules"
CYCLE = "9s"
RULE_STYLE = {
    "DD-1.5x": ("fc2", "DD 1.5x"),
    "DD-3.0x": ("fneutral", "DD 3.0x"),
    "PSR-break": ("fc3", "PSR-break"),
    "PSR-zero": ("fneutral", "PSR-zero"),
    "SPRT": ("fc1", "SPRT"),
    "Reset-SPRT": ("fc1", "Reset-SPRT"),
}
RULE_ORDER = ("DD-1.5x", "DD-3.0x", "PSR-zero", "PSR-break", "SPRT", "Reset-SPRT")


def library_tradeoff(lines: list[dict]) -> str:  # long-function: animated scatter trade-off
    """Figure 1, animated: detection vs. false-kill trade-off on the 249-strategy library.

    Args:
        lines: Recorded JSONL rows from ``results.jsonl``.

    Returns:
        SVG markup string.
    """
    rows = {
        r["rule"]: r
        for r in lines
        if r.get("kind") == "cohort_summary" and r.get("cohort") == "library_50_50_all"
    }
    fig = Figure(
        [
            "SPRT beat 1.5x drawdown on detection at one-fourth the false-kill rate,",
            "while 3.0x drawdown missed 88% of breaks on the 249-strategy library",
        ],
        ["50/50 split (83 broken, 166 surviving). Upper-left is better; HWM recovery in ()."],
        "Scatter chart of broken-strategy detection versus surviving-strategy false-kill rate.",
    )
    panel = Panel(fig, (80, 96, 560, 232), (0.0, 30.0), (0.0, 90.0))
    panel.grid_x([0.0, 5.0, 10.0, 15.0, 20.0, 25.0, 30.0])
    panel.grid_y([0.0, 20.0, 40.0, 60.0, 80.0])
    panel.x_title("False-kill rate on surviving strategies (%)")
    fig.text(panel.left, panel.top - 10, "Detection rate on broken strategies (%)", "axis")

    # Step 1: place each rule with explicit label offsets so no labels collide.
    offsets = {
        "DD-1.5x": (8, 14, "start"),
        "DD-3.0x": (8, 4, "start"),
        "PSR-zero": (8, 4, "start"),
        "PSR-break": (-8, -8, "end"),
        "SPRT": (8, 4, "start"),
        "Reset-SPRT": (8, -6, "start"),
    }
    starts = [idx * 13.0 for idx in range(len(RULE_ORDER))]
    styles: list[str] = []
    # Step 2: reveal each rule in order over 78% of the cycle, holding the final frame for 22%.
    for rule, (cls, css) in zip(RULE_ORDER, counter("rr", starts, CYCLE), strict=True):
        r = rows[rule]
        fill, label = RULE_STYLE[rule]
        styles.append(css)
        px = panel.x(r["false_kill_surv_rate"] * 100.0)
        py = panel.y(r["detect_rate"] * 100.0)
        dx, dy, anchor = offsets[rule]
        rec = r["recover_hwm_rate"] * 100.0
        fig.marks.append(f'<g class="{cls}">')
        fig.dot(px, py, 6.0, fill)
        fig.text(px + dx, py + dy, f"{label} ({rec:.0f}% rec.)", "label", anchor)
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    return fig.render()


def drawdown_strata(lines: list[dict]) -> str:  # long-function: two-stratum grouped bar chart
    """Figure 2: detection and false-kill rates for low-DD (<20%) vs. high-DD (>=33%) strata.

    Args:
        lines: Recorded JSONL rows from ``results.jsonl``.

    Returns:
        SVG markup string.
    """
    low = {
        r["rule"]: r
        for r in lines
        if r.get("kind") == "cohort_summary" and r.get("cohort") == "library_50_50_dd_lt_20"
    }
    high = {
        r["rule"]: r
        for r in lines
        if r.get("kind") == "cohort_summary" and r.get("cohort") == "library_50_50_dd_ge_33"
    }
    shown = ("DD-1.5x", "DD-3.0x", "PSR-break", "SPRT", "Reset-SPRT")
    fig = Figure(
        [
            "Drawdown multiples broke down at both ends: 50% false kills below 20% backtest DD,",
            "and 0% to 5% detection when backtest DD reached 33% or more",
        ],
        ["Library 50/50 split stratified by backtest max drawdown (<20%, n=103; >=33%, n=111)."],
        "Grouped bar chart comparing low-drawdown false kills and high-drawdown detection.",
    )
    panel = Panel(fig, (80, 96, 580, 224), (0.0, float(len(shown))), (0.0, 100.0))
    panel.grid_y([0.0, 25.0, 50.0, 75.0, 100.0])
    fig.text(panel.left, panel.top - 10, "Rate (%)", "axis")

    series = (
        ("low_fk", "False kill (DD < 20%)", "fc2"),
        ("high_det", "Detection (DD >= 33%)", "fc1"),
    )
    bar_w, gap = 30.0, 8.0
    group_w = 2 * bar_w + gap
    y0 = panel.y(0.0)
    # Step 1: draw paired bars for low-DD false kills and high-DD detection per rule.
    for g_idx, rule in enumerate(shown):
        xc = panel.x(g_idx + 0.5)
        left = xc - group_w / 2.0
        fig.text(xc, y0 + 18, RULE_STYLE[rule][1], "axis", "middle")
        vals = (
            low[rule]["false_kill_surv_rate"] * 100.0,
            high[rule]["detect_rate"] * 100.0,
        )
        for s_idx, (val, (_, _, fill)) in enumerate(zip(vals, series, strict=True)):
            bx = left + s_idx * (bar_w + gap)
            by = panel.y(val)
            fig.bar(bx, by, bar_w, max(1.0, y0 - by), fill)
            fig.text(bx + bar_w / 2.0, by - 5, f"{val:.0f}%", "label", "middle")
    fig.legend(364, [(fill, name) for _, name, fill in series], x=80)
    return fig.render()


def sim_regimes(lines: list[dict]) -> str:  # long-function: Monte Carlo stress comparison
    """Figure 3: volatility-spike false kills vs. year-2 break detection in Monte Carlo.

    Args:
        lines: Recorded JSONL rows from ``results.jsonl``.

    Returns:
        SVG markup string.
    """
    vol = {
        r["rule"]: r
        for r in lines
        if r.get("kind") == "sim_summary" and r.get("scenario") == "vol_spike_intact"
    }
    yr2 = {
        r["rule"]: r
        for r in lines
        if r.get("kind") == "sim_summary" and r.get("scenario") == "break_yr2_neg"
    }
    shown = ("DD-1.5x", "DD-3.0x", "PSR-break", "SPRT", "Reset-SPRT")
    fig = Figure(
        [
            "Reset-SPRT cut mid-life break detection to 98% (2.8 yr) while keeping",
            "volatility-spike false kills at 6%, versus 63% for 1.5x drawdown",
        ],
        ["1,000 synthetic 10-year daily paths per scenario (backtest SR = 1.0, 5 years)."],
        "Grouped bar chart of volatility-spike false kills and year-2 break detection rates.",
    )
    panel = Panel(fig, (80, 96, 580, 224), (0.0, float(len(shown))), (0.0, 100.0))
    panel.grid_y([0.0, 25.0, 50.0, 75.0, 100.0])
    fig.text(panel.left, panel.top - 10, "Flag rate (%)", "axis")

    series = (
        ("vol", "Vol-spike false kill (lower is better)", "fc2"),
        ("yr2", "Year-2 break detected (higher is better)", "fc1"),
    )
    bar_w, gap = 30.0, 8.0
    group_w = 2 * bar_w + gap
    y0 = panel.y(0.0)
    # Step 1: plot vol-spike false kills beside year-2 break detection for each rule.
    for g_idx, rule in enumerate(shown):
        xc = panel.x(g_idx + 0.5)
        left = xc - group_w / 2.0
        fig.text(xc, y0 + 18, RULE_STYLE[rule][1], "axis", "middle")
        vals = (
            vol[rule]["flag_rate"] * 100.0,
            yr2[rule]["flag_rate"] * 100.0,
        )
        for s_idx, (val, (_, _, fill)) in enumerate(zip(vals, series, strict=True)):
            bx = left + s_idx * (bar_w + gap)
            by = panel.y(val)
            fig.bar(bx, by, bar_w, max(1.0, y0 - by), fill)
            fig.text(bx + bar_w / 2.0, by - 5, f"{val:.0f}%", "label", "middle")
    fig.legend(364, [(fill, name) for _, name, fill in series], x=80)
    return fig.render()


FIGURES = {
    PAPER / "media" / "library_tradeoff.svg": library_tradeoff,
    PAPER / "media" / "drawdown_strata.svg": drawdown_strata,
    PAPER / "media" / "sim_regimes.svg": sim_regimes,
}
