"""Figures for the volatility-managed SPY backtest paper (#605).

``scripts/paper_figures.py`` registers each figure so ``tests/test_paper_figures.py``
verifies that every SVG matches ``papers/volatility-managed-spy/results.jsonl``.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel, columns  # noqa: E402
from inference_figures import whisker as _whisker  # noqa: E402

VOLSPY = Path(__file__).resolve().parents[1] / "papers" / "volatility-managed-spy"
CYCLE = "8s"  # animated hero figure loop duration
WF_ORDER = (
    ("inv-var-cap1", "Var 1x"),
    ("inv-var-cap1.5", "Var 1.5x"),
    ("inv-var-cap2", "Var 2x"),
    ("inv-var-uncapped", "Var 10x"),
    ("inv-vol-cap1.5", "Vol 1.5x"),
    ("expanding-cap5", "Exp 5x"),
    ("cowy-mix", "COWY"),
)
WF_STAGES = (
    ("gross_sr_ex", "c1", "Gross (bill funding only)"),
    ("trade_sr_ex", "c2", "After SPY spread & fee"),
    ("net_sr_ex", "c3", "Net IBKR (150 bps margin)"),
)
CENTURY_WINDOWS = (
    ("1926-1939", "1926–39"),
    ("1926-1955", "1926–55"),
    ("1956-1985", "1956–85"),
    ("1986-2015", "1986–15"),
    ("2016-2026", "2016–26"),
    ("1940-2026", "1940–26"),
)
RISK_ORDER = (
    ("spy-buy-and-hold", "SPY B&H"),
    ("inv-var-cap1", "Var 1x"),
    ("inv-var-cap1.5", "Var 1.5x"),
    ("inv-var-uncapped", "Var 10x"),
    ("expanding-cap1.5", "Exp 1.5x"),
    ("cowy-mix", "COWY"),
)
MARGIN_SERIES = (
    ("inv-var-cap1.5", "c1", "Var 1.5x"),
    ("inv-vol-cap1.5", "c3", "Vol 1.5x"),
    ("inv-var-cap2", "neutral", "Var 2x"),
    ("inv-var-uncapped", "c2", "Var 10x"),
)


WF_TITLE = [
    "IBKR margin financing cuts uncapped SPY scaling below buy-and-hold,",
    "while 1x–1.5x caps hold a +0.07 Sharpe edge inside 1 standalone SE",
]
WF_ALT = (
    "Grouped bar chart, animated across three cost stages. Annualised excess Sharpe ratio "
    "for seven SPY volatility-managed variants from gross to IBKR net with 150 bps margin."
)


def waterfall(lines: list[dict[str, Any]]) -> str:
    """Figure 1, animated: SPY excess Sharpe erosion from gross to IBKR margin financing.

    Args:
        lines: Recorded rows from ``results.jsonl``.

    Returns:
        SVG string.
    """
    wf = {c["name"]: c for c in lines if c["experiment"] == "waterfall"}
    bh = next(c for c in lines if c["experiment"] == "spy_bh")
    bh_sr, bh_se = bh["excess_sharpe_ann"], bh["excess_sharpe_se_ann"]
    sub = [
        "Annualised excess Sharpe ratio over three-month Treasury bills on SPY (1993–2026)",
        f"across three cost stages; dashed line marks SPY buy-and-hold ({bh_sr:.2f} ± {bh_se:.2f})",
    ]
    fig = Figure(WF_TITLE, sub, WF_ALT)
    panel = Panel(fig, (68, fig.body_top + 22, 660, 240), (-0.5, len(WF_ORDER) - 0.5), (0.0, 0.8))
    panel.grid_y([0.0, 0.2, 0.4, 0.6, 0.8], 1)
    panel.horizontal(bh_sr, "dip")
    starts = [0.0, 28.0, 56.0]
    styles = [reveal(f"st{k}", at, CYCLE) for k, at in enumerate(starts)]
    # Reveal gross, after-spread and after-margin bars sequentially across the 8 s cycle.
    for k, (field, cls, _) in enumerate(WF_STAGES):
        fig.marks.append(f'<g class="st{k}">')
        dx = (k - 1.0) * 0.24
        for x, (key, _) in enumerate(WF_ORDER):
            val = wf[key][field]
            fig.bar(panel.x(x + dx) - 9, panel.y(val), 18, panel.y(0.0) - panel.y(val), f"f{cls}")
        fig.marks.append("</g>")
    below = panel.top + panel.height
    for x, (_, label) in enumerate(WF_ORDER):
        fig.text(panel.x(x), below + 16, label, "small", "middle")
    for (cls, css), (_, _, label) in zip(counter("n", starts, CYCLE), WF_STAGES, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left, below + 40, f"stage: {label}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.legend(below + 62, [(f"f{c}", lbl) for _, c, lbl in WF_STAGES])
    fig.bottom += 58
    return fig.render()


def century(lines: list[dict[str, Any]]) -> str:
    """Figure 3: Kenneth French 1926–2026 sub-period Sharpe ratios before and after margin.

    Args:
        lines: Recorded rows from ``results.jsonl``.

    Returns:
        SVG string.
    """
    fr = {(c["window"], c["margin_bps"]): c for c in lines if c["experiment"] == "french_subperiod"}
    fig = Figure(
        [
            "Over 100 years of French data, volatility scaling's net Sharpe edge depends",
            "on 1926–1939 and reverses over 1940–2026 and post-publication 2016–2026",
        ],
        [
            "Annualised Sharpe ratio on Kenneth French ff3.Mkt-RF by sub-period: unscaled market,",
            "Moreira & Muir uncapped (0 bps margin), and uncapped with 150 bps IBKR margin spread",
        ],
        "Grouped bar chart comparing unscaled market Sharpe ratio with uncapped volatility-managed "
        "Sharpe ratios at 0 bps and 150 bps margin across six French 1926–2026 sub-periods.",
    )
    panel = Panel(
        fig, (68, fig.body_top + 22, 660, 240), (-0.5, len(CENTURY_WINDOWS) - 0.5), (0.0, 1.0)
    )
    panel.grid_y([0.0, 0.2, 0.4, 0.6, 0.8, 1.0], 1)
    # Draw three bars per sub-period: unscaled market, 0 bps vol-managed and 150 bps net.
    for x, (win, label) in enumerate(CENTURY_WINDOWS):
        r0, r150 = fr[(win, 0)], fr[(win, 150)]
        vals = ((r0["mkt_sr"], "fneutral"), (r0["unc_sr"], "fc1"), (r150["unc_sr"], "fc2"))
        for k, (val, cls) in enumerate(vals):
            dx = (k - 1.0) * 0.25
            fig.bar(panel.x(x + dx) - 10, panel.y(val), 20, panel.y(0.0) - panel.y(val), cls)
        fig.text(panel.x(x), panel.top + panel.height + 16, label, "small", "middle")
    keys = [
        ("fneutral", "Unscaled market"),
        ("fc1", "Vol-managed (0 bps)"),
        ("fc2", "Vol-managed (150 bps IBKR)"),
    ]
    fig.legend(panel.top + panel.height + 42, keys)
    fig.bottom += 36
    return fig.render()


def _draw_margin_panel(fig: Figure, right: Panel, grid: list[dict[str, Any]], bh_sr: float) -> None:
    """Draw Figure 2 right panel: excess Sharpe decay as margin spread rises from 0 to 500 bps.

    Args:
        fig: Figure canvas.
        right: Right panel bounds.
        grid: Margin-grid rows from ``results.jsonl``.
        bh_sr: SPY buy-and-hold excess Sharpe ratio.
    """
    rpanel = Panel(
        fig, (right.left, right.top, right.width, right.height), (-20, 520), (0.35, 0.72)
    )
    rpanel.grid_y([0.4, 0.5, 0.6, 0.7], 1)
    rpanel.grid_x([0, 150, 300, 500], 0)
    rpanel.horizontal(bh_sr, "dip")
    rpanel.head("Excess Sharpe vs margin spread (bps)")
    for name, cls, _ in MARGIN_SERIES:
        pts = sorted(
            ((r["margin_bps"], r["excess_sharpe_ann"]) for r in grid if r["name"] == name),
            key=lambda p: p[0],
        )
        for a, b in zip(pts, pts[1:], strict=False):
            fig.line(rpanel.x(a[0]), rpanel.y(a[1]), rpanel.x(b[0]), rpanel.y(b[1]), f"line s{cls}")
        for x_val, y_val in pts:
            fig.dot(rpanel.x(x_val), rpanel.y(y_val), 3.0, f"f{cls}")
    rpanel.x_title("annual margin spread (bps)")


def risk_margin(lines: list[dict[str, Any]]) -> str:
    """Figure 2: Drawdowns with 95% CIs (left) and margin-spread decay (right).

    Args:
        lines: Recorded rows from ``results.jsonl``.

    Returns:
        SVG string.
    """
    bh = next(c for c in lines if c["experiment"] == "spy_bh")
    by_name = {c["name"]: c for c in lines if c["experiment"] == "spy_variant"}
    by_name["spy-buy-and-hold"] = bh
    grid = [c for c in lines if c["experiment"] == "margin_grid"]
    fig = Figure(
        [
            "1x–1.5x scaling cuts SPY drawdowns by 14–29 points, while uncapped scaling",
            "hits an 80% drawdown and breaks even at 50 bps margin spread",
        ],
        [
            "Left: max drawdown (%) with bootstrap 95% intervals across six SPY variants.",
            "Right: annualised excess Sharpe ratio as margin spread rises from 0 to 500 bps",
        ],
        "Two-panel chart. Left shows maximum drawdown with 95% confidence intervals for six SPY "
        "variants. Right plots excess Sharpe ratio against annual margin spread from 0 to 500 bps.",
    )
    left, right = columns(
        fig, 2, 68, fig.body_top + 28, 235, (-0.5, len(RISK_ORDER) - 0.5), (0, 100)
    )
    left.grid_y([0, 25, 50, 75, 100], 0)
    left.horizontal(bh["max_dd"] * 100.0, "dip")
    left.head("Maximum drawdown (%, 95% CI)")
    # Plot drawdown magnitude bars with 1.96 * bootstrap SE whiskers for each key variant.
    for x, (key, label) in enumerate(RISK_ORDER):
        row = by_name[key]
        dd, se = row["max_dd"] * 100.0, row["max_dd_se"] * 100.0
        cls = "fneutral" if key == "spy-buy-and-hold" else ("fc2" if dd > 60 else "fc1")
        fig.bar(left.x(x) - 12, left.y(dd), 24, left.y(0) - left.y(dd), cls)
        _whisker(left, left.x(x), max(0.0, dd - 1.96 * se), min(100.0, dd + 1.96 * se))
        fig.text(
            left.x(x), left.top + left.height + (14 if x % 2 == 0 else 26), label, "small", "middle"
        )
    _draw_margin_panel(fig, right, grid, bh["excess_sharpe_ann"])
    fig.legend(left.top + left.height + 50, [(f"f{c}", lbl) for _, c, lbl in MARGIN_SERIES])
    fig.bottom += 42
    return fig.render()
