"""Figures for the retinal biotech relative-value paper (#3799), drawn from its results.

``scripts/paper_figures.py`` registers each figure here so ``tests/test_paper_figures.py``
checks that every SVG matches ``papers/retinal-biotech-relative-value/results.jsonl``.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "retinal-biotech-relative-value"
CYCLE = "8s"
SIZING_ORDER = (
    ("equal_weight_retinal", "Equal-weight 1/4", "fc2"),
    ("inverse_vol_retinal", "Inverse-vol 63d", "fc1"),
    ("kelly_satellite_plus_xbi", "Kelly sat + XBI", "fc3"),
    ("xbi_buy_hold", "XBI buy & hold", "fneutral"),
)


def sizing(lines: list[dict]) -> str:  # long-function: one figure, its text first
    """Figure 1, animated: Sharpe ratio and drawdown across four retinal sizing rules.

    Args:
        lines: The paper's recorded results.

    Returns:
        The SVG markup.
    """
    row = next(r for r in lines if r["experiment"] == "sizing_comparison")
    fig = Figure(
        [
            "Inverse-volatility weighting raised retinal Sharpe to 0.79 and cut drawdown to 54%,",
            "while a 5%-capped Kelly satellite lifted XBI Sharpe from 0.43 to 0.55",
        ],
        ["Daily returns, 2019-01 to 2026-12 (1,999 days). Bars reveal each portfolio in turn."],
        "Horizontal bar chart comparing Sharpe ratios and drawdowns of four retinal sizing rules.",
    )
    panel = Panel(fig, (145, 92, 515, 225), (0.0, 1.0), (0.0, 4.0))
    panel.grid_x([0.0, 0.2, 0.4, 0.6, 0.8])
    panel.x_title("Annualised Sharpe ratio")

    starts = [0.0, 22.0, 44.0, 66.0]
    styles: list[str] = []
    # Reveal each portfolio bar in sequence so readers can compare Sharpe and drawdown.
    for idx, ((key, label, fill), (cls, css)) in enumerate(
        zip(SIZING_ORDER, counter("rs", starts, CYCLE), strict=True)
    ):
        styles.append(css)
        st = row[key]
        y_mid = panel.y(3.5 - idx)
        bar_h = 28.0
        x0 = panel.x(0.0)
        x1 = panel.x(st["sharpe"])
        fig.text(panel.left - 10, y_mid + 4, label, "axis", "end")
        fig.marks.append(f'<g class="{cls}">')
        fig.bar(x0, y_mid - bar_h / 2, x1 - x0, bar_h, fill)
        mdd = abs(st["max_drawdown"]) * 100
        fig.text(x1 + 8, y_mid + 4, f"{st['sharpe']:.2f} (DD {mdd:.0f}%)", "label")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    return fig.render()


def beta_hedge(lines: list[dict]) -> str:  # long-function: one figure, its text first
    """Figure 2: unhedged vs. standard and jump-robust XBI beta-hedged Sharpe ratios.

    Args:
        lines: The paper's recorded results.

    Returns:
        The SVG markup.
    """
    rows = [r for r in lines if r["experiment"] == "beta_hedge"]
    fig = Figure(
        [
            "Jump-robust XBI beta hedging improved KOD Sharpe over OLS (0.70 vs. 0.68),",
            "but clinical drawdowns stayed above 95% on all three small-cap peers",
        ],
        ["126-day rolling XBI beta; jump-robust excludes |r| > 4 sigma days."],
        "Grouped bar chart of unhedged, OLS-hedged, and jump-robust hedged Sharpe ratios.",
    )
    panel = Panel(fig, (80, 92, 580, 225), (0.0, float(len(rows))), (0.0, 1.0))
    panel.grid_y([0.0, 0.25, 0.5, 0.75, 1.0])

    series = (
        ("unhedged", "Unhedged", "fneutral"),
        ("std_hedged", "OLS XBI hedge", "fc2"),
        ("robust_hedged", "Jump-robust hedge", "fc1"),
    )
    bar_w = 28.0
    gap = 6.0
    group_w = len(series) * bar_w + (len(series) - 1) * gap
    y0 = panel.y(0.0)
    # Draw three adjacent bars per ticker so unhedged and hedged Sharpe sit side by side.
    for g_idx, r in enumerate(rows):
        xc = panel.x(g_idx + 0.5)
        left = xc - group_w / 2
        fig.text(xc, y0 + 18, r["ticker"], "axis", "middle")
        for s_idx, (key, _, fill) in enumerate(series):
            val = max(0.0, r[key]["sharpe"])
            bx = left + s_idx * (bar_w + gap)
            by = panel.y(val)
            fig.bar(bx, by, bar_w, y0 - by, fill)
            fig.text(bx + bar_w / 2, by - 5, f"{val:.2f}", "label", "middle")
    fig.legend(362, [(fill, name) for _, name, fill in series], x=80)
    return fig.render()


FIGURES = {
    PAPER / "media" / "sizing.svg": sizing,
    PAPER / "media" / "beta_hedge.svg": beta_hedge,
}
