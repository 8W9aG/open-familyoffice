"""Figures for the Betting Against Beta backtest paper (#588).

``scripts/paper_figures.py`` registers each figure so ``tests/test_paper_figures.py``
verifies that every SVG matches ``papers/betting-against-beta/results.jsonl``.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel, columns  # noqa: E402

BAB = Path(__file__).resolve().parents[1] / "papers" / "betting-against-beta"
CYCLE = "8s"  # animated figure loop duration (4 to 15 seconds)
UNIVERSES = (
    ("countries", "Countries"),
    ("sectors", "Sectors"),
    ("treasuries", "Treasuries"),
    ("bonds_all", "Bonds+Credit"),
    ("sp100", "S&P 100*"),
)
STAGES = (
    ("gross", "c1", "Gross"),
    ("after_spreads", "c2", "After spreads"),
    ("net_ibkr", "c3", "Net IBKR"),
    ("seg_zero_rebate", "neutral", "Segregated (0% rebate)"),
)
TRIAL_ORDER = (
    ("fp-baseline", "FP 1y"),
    ("fp-2014-shrink", "FP .4"),
    ("fp-1y-unshrunk", "1y 0sh"),
    ("fp-3y", "FP 3y"),
    ("fp-5y", "FP 5y"),
    ("ols-1y", "OLS 1y"),
    ("ols-5y-unshrunk", "OLS 5y"),
    ("equal-weight-bab", "Equal"),
    ("unlevered-1x", "1x grs"),
    ("nmv-plain", "NMV"),
)


def waterfall(lines: list[dict[str, Any]]) -> str:
    """Figure 1, animated: step-by-step cost erosion across all five universes.

    Args:
        lines: Recorded rows from ``results.jsonl``.

    Returns:
        SVG string.
    """
    base = {c["universe"]: c for c in lines if c["experiment"] == "baseline"}
    fig = Figure(
        ["Costs and financing erode BAB across every universe: none beats cash net of IBKR",
         "charges, and retail segregated financing cuts another 1.5 to 2.1 points a year"],
        ["Annualised excess return over three-month Treasury bills (%) for the pre-registered",
         "Frazzini-Pedersen baseline, adding spreads, IBKR carry and segregated short collateral"],
        "Grouped bar chart. Annualised excess return over cash for five universes across four "
        "cost layers from gross to segregated retail financing.",
    )  # fmt: skip
    panel = Panel(fig, (72, fig.body_top + 22, 656, 250), (-0.5, len(UNIVERSES) - 0.5), (-7.5, 1.5))
    panel.grid_y([-6, -4, -2, 0], 0)
    panel.horizontal(0, "dip")
    starts = [0.0, 20.0, 40.0, 60.0]
    styles = [reveal(f"st{k}", at, CYCLE) for k, at in enumerate(starts)]
    # Draw each cost stage as an animated layer so the reader watches costs compound.
    for k, (field, cls, _) in enumerate(STAGES):
        fig.marks.append(f'<g class="st{k}">')
        dx = (k - 1.5) * 0.19
        for x, (uid, _) in enumerate(UNIVERSES):
            val = base[uid][field]["excess_ann"] * 100.0
            top = panel.y(max(val, 0.0))
            height = abs(panel.y(0.0) - panel.y(val))
            fig.bar(panel.x(x + dx) - 10, top, 20, height, f"f{cls}")
        fig.marks.append("</g>")
    for x, (_, label) in enumerate(UNIVERSES):
        fig.text(panel.x(x), panel.top + panel.height + 16, label, "small", "middle")
    below = panel.top + panel.height
    for (cls, css), (_, _, label) in zip(counter("n", starts, CYCLE), STAGES, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left, below + 42, f"stage: {label}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.legend(below + 64, [(f"f{c}", lbl) for _, c, lbl in STAGES])
    fig.bottom += 60
    return fig.render()


def _draw_psr_dsr(
    fig: Figure,
    right: Panel,
    rows: list[dict[str, Any]],
    series: tuple[tuple[str, str, str], ...],
) -> None:
    """Draw Figure 2 right panel: single-trial PSR vs 10-trial deflated DSR.

    Args:
        fig: Figure canvas.
        right: Right panel bounds.
        rows: Experiment 3 trial rows.
        series: Universe specs.
    """
    rpanel = Panel(
        fig, (right.left, right.top, right.width, right.height), (-0.5, 3.5), (0.0, 1.05)
    )
    rpanel.grid_y([0.0, 0.25, 0.5, 0.75, 1.0], 2)
    rpanel.horizontal(0.95, "dip")
    rpanel.head("Best trial: single PSR vs 10-trial DSR")
    for x, (uid, _, label) in enumerate(series):
        best = max((c for c in rows if c["universe"] == uid), key=lambda c: c["net_sharpe"])
        for dx, val, cls in (
            (-0.16, best["verdict_single"]["psr"], "fc1"),
            (0.16, best["verdict_deflated"]["dsr"], "fc2"),
        ):
            fig.bar(rpanel.x(x + dx) - 10, rpanel.y(val), 20, rpanel.y(0) - rpanel.y(val), cls)
        fig.text(rpanel.x(x), rpanel.top + rpanel.height + 16, label, "small", "middle")


def trials(lines: list[dict[str, Any]]) -> str:
    """Figure 2: net excess Sharpe across 10 construction variants and deflated DSR.

    Args:
        lines: Recorded rows from ``results.jsonl``.

    Returns:
        SVG string.
    """
    rows = [c for c in lines if c["experiment"] == "trial"]
    by_ut = {(c["universe"], c["trial"]): c for c in rows}
    fig = Figure(
        ["Zero of 50 construction trials survive deflation; unshrunk Treasuries collapse to",
         "−0.80 Sharpe under IBKR margin spread, and the lone S&P 100 hit fails at 0.37 DSR"],
        ["Left: annualised net excess Sharpe ratio by construction variant (IBKR costs).",
         "Right: best trial's single-trial PSR vs 10-trial deflated DSR against the 0.95 gate"],
        "Two-panel chart. Left shows net Sharpe ratios of ten BAB variants across four universes. "
        "Right compares single-trial PSR with 10-trial deflated DSR against 0.95.",
    )  # fmt: skip
    left, right = columns(fig, 2, 68, fig.body_top + 28, 250, (-0.5, 9.5), (-0.95, 0.45))
    left.grid_y([-0.8, -0.4, 0.0, 0.4], 1)
    left.horizontal(0.0, "dip")
    left.head("Net excess Sharpe by variant")
    series = (("countries", "c1", "Countries"), ("sectors", "c2", "Sectors"),
              ("treasuries", "c3", "Treasuries"), ("sp100", "neutral", "S&P 100*"))  # fmt: skip
    for idx, (uid, cls, _) in enumerate(series):
        off = (idx - 1.5) * 0.14
        for x, (tkey, _) in enumerate(TRIAL_ORDER):
            fig.dot(left.x(x + off), left.y(by_ut[(uid, tkey)]["net_sharpe"]), 3.2, f"f{cls}")
    for x, (_, short) in enumerate(TRIAL_ORDER):
        fig.text(
            left.x(x), left.top + left.height + (14 if x % 2 == 0 else 26), short, "small", "middle"
        )
    _draw_psr_dsr(fig, right, rows, series)
    fig.legend(left.top + left.height + 48, [(f"f{c}", lbl) for _, c, lbl in series])
    fig.bottom += 40
    return fig.render()


def _draw_aqr(fig: Figure, right: Panel, aqr_map: dict[str, dict[str, Any]]) -> None:
    """Draw Figure 3 right panel: AQR all-CRSP vs Yahoo S&P 100 monthly excess.

    Args:
        fig: Figure canvas.
        right: Right panel bounds.
        aqr_map: Experiment 5 rows keyed by period label.
    """
    rpanel = Panel(
        fig, (right.left, right.top, right.width, right.height), (-0.5, 3.5), (-0.7, 0.85)
    )
    rpanel.grid_y([-0.6, -0.3, 0.0, 0.3, 0.6], 1)
    rpanel.horizontal(0, "dip")
    rpanel.head("Monthly excess return: AQR vs S&P 100 (%)")
    bars = (("AQR 31–09", aqr_map["full_aqr_1931_2009"]["aqr_mean_monthly"] * 100, "fc1"),
            ("AQR 10–26", aqr_map["post_pub_aqr_2010_2026"]["aqr_mean_monthly"] * 100, "fc1"),
            ("S&P gross", aqr_map["overlap_all"]["sp100_gross_mean_monthly"] * 100, "fc2"),
            ("S&P net", aqr_map["overlap_all"]["sp100_net_mean_monthly"] * 100, "fc3"))  # fmt: skip
    for x, (lbl, val, cls) in enumerate(bars):
        fig.bar(
            rpanel.x(x) - 18, rpanel.y(max(val, 0.0)), 36, abs(rpanel.y(0) - rpanel.y(val)), cls
        )
        fig.text(rpanel.x(x), rpanel.top + rpanel.height + 16, lbl, "small", "middle")


def regimes(lines: list[dict[str, Any]]) -> str:
    """Figure 3: high-VIX funding stress and AQR all-CRSP vs S&P 100 BAB gap.

    Args:
        lines: Recorded rows from ``results.jsonl``.

    Returns:
        SVG string.
    """
    vix_map = {(c["universe"], c["regime"]): c for c in lines if c["experiment"] == "regime_vix"}
    aqr_map = {c["period"]: c for c in lines if c["experiment"] == "aqr_check"}
    fig = Figure(
        ["BAB loses up to 10.8% a year in high-VIX stress and trails AQR's all-CRSP factor",
         "by 0.91% a month over the same 1997–2026 overlap"],
        ["Left: annualised net excess return (%) by lagged VIX tercile.",
         "Right: mean monthly excess return (%), AQR all-CRSP vs Yahoo S&P 100 BAB (354 months)"],
        "Two-panel bar chart. Left shows net BAB returns across low, mid and high VIX terciles. "
        "Right compares monthly mean returns of AQR all-CRSP BAB and Yahoo S&P 100 BAB.",
    )  # fmt: skip
    left, right = columns(fig, 2, 68, fig.body_top + 28, 240, (-0.5, 3.5), (-12.5, 5.0))
    left.grid_y([-10, -5, 0, 5], 0)
    left.horizontal(0, "dip")
    left.head("Net excess return by VIX tercile (%)")
    u4 = (("countries", "Countries"), ("sectors", "Sectors"),
          ("treasuries", "Treasuries"), ("sp100", "S&P 100*"))  # fmt: skip
    for k, (reg_k, cls) in enumerate((("low_vix", "c1"), ("mid_vix", "c2"), ("high_vix", "c3"))):
        for x, (uid, _) in enumerate(u4):
            val = vix_map[(uid, reg_k)]["excess_ann"] * 100.0
            fig.bar(left.x(x + (k - 1) * 0.24) - 8, left.y(max(val, 0.0)), 16,
                    abs(left.y(0) - left.y(val)), f"f{cls}")  # fmt: skip
    for x, (_, lbl) in enumerate(u4):
        fig.text(left.x(x), left.top + left.height + 16, lbl, "small", "middle")
    _draw_aqr(fig, right, aqr_map)
    fig.legend(left.top + left.height + 44, [("fc1", "Low VIX / AQR"),
               ("fc2", "Mid VIX / S&P gross"), ("fc3", "High VIX / S&P net")])  # fmt: skip
    fig.bottom += 36
    return fig.render()
