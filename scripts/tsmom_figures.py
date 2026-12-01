"""Figures for the time-series momentum backtest paper (#652).

``scripts/paper_figures.py`` registers each figure so ``tests/test_paper_figures.py``
verifies that every SVG matches ``papers/time-series-momentum/results.jsonl``.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel, columns  # noqa: E402
from inference_figures import whisker as _whisker  # noqa: E402

TSMOM = Path(__file__).resolve().parents[1] / "papers" / "time-series-momentum"
CYCLE = "8s"  # animated hero figure loop duration
WF_ORDER = (
    ("tsmom-12-full", "12 full"),
    ("tsmom-8-nofut", "8 no-fut"),
    ("tsmom-6-etfs", "6 ETFs"),
    ("tsmom-4-futures", "4 futures"),
    ("tsmom-12-cap1", "12 cap 1x"),
    ("tsmom-12-blend1312", "1/3/12m"),
    ("tsh-12-full", "TSH 12"),
)
WF_STAGES = (
    ("gross_sr_ex", "c1", "Gross (bills only)"),
    ("trade_sr_ex", "c3", "After spreads & rolls"),
    ("net_sr_ex", "c2", "Net IBKR (margin/borrow)"),
    ("seg_sr_ex", "neutral", "Reg T segregated"),
)
CRISIS_ORDER = (
    ("dotcom", "00–02"),
    ("gfc", "07–09"),
    ("euro2011", "2011"),
    ("covid", "2020"),
    ("bear2022", "2022"),
    ("tariff2025", "2025"),
)
POOL_ORDER = (
    ("tsmom-12-full", "12 full"),
    ("tsmom-8-nofut", "8 no-fut"),
    ("tsmom-12-cap1", "Cap 1x"),
    ("tsmom-12-blend1312", "1/3/12m"),
    ("tsh-12-full", "TSH 12"),
)
AQR_ORDER = (
    ("all-12-gross", "All gross"),
    ("all-12-net", "All net"),
    ("all-12-net-pre2010", "94–09"),
    ("all-12-net-post2010", "10–26"),
    ("eq-4-net", "EQ"),
    ("fi-2-net", "FI"),
    ("fx-2-net", "FX"),
    ("cm-4-net", "CM"),
)


WF_TITLE = [
    "Futures roll drag wipes out the four-futures sleeve, while 12-asset and",
    "no-futures TSMOM finish near 0.48 excess Sharpe (below SPY's 0.55)",
]
WF_ALT = (
    "Grouped bar chart, animated across four friction stages. Annualised excess Sharpe "
    "ratio for seven time-series momentum variants from gross to IBKR net and Reg T "
    "segregated collateral, against SPY buy-and-hold."
)


def waterfall(lines: list[dict[str, Any]]) -> str:
    """Figure 1, animated: excess Sharpe erosion across four friction stages.

    Args:
        lines: Recorded rows from ``results.jsonl``.

    Returns:
        SVG string.
    """
    wf = {c["name"]: c for c in lines if c["experiment"] == "waterfall"}
    spy = next(c for c in lines if c["experiment"] == "benchmark" and c["name"] == "spy-bh-full")
    spy_sr, spy_se = spy["excess_sharpe_ann"], spy["excess_sharpe_se_ann"]
    sub = [
        "Annualised excess Sharpe over DTB3 (1994–2026; 2001–2026 for 4 futures) across four",
        f"cost stages; horizontal line marks SPY buy-and-hold ({spy_sr:.2f} ± {spy_se:.2f})",
    ]
    fig = Figure(WF_TITLE, sub, WF_ALT)
    panel = Panel(fig, (68, fig.body_top + 22, 660, 240), (-0.5, len(WF_ORDER) - 0.5), (0.0, 0.8))
    panel.grid_y([0.0, 0.2, 0.4, 0.6, 0.8], 1)
    panel.horizontal(spy_sr, "dip")
    starts = [0.0, 22.0, 44.0, 66.0]
    styles = [reveal(f"st{k}", at, CYCLE) for k, at in enumerate(starts)]
    # Reveal gross, post-trade/roll, IBKR net and Reg T segregated bars sequentially.
    for k, (field, cls, _) in enumerate(WF_STAGES):
        fig.marks.append(f'<g class="st{k}">')
        dx = (k - 1.5) * 0.19
        for x, (key, _) in enumerate(WF_ORDER):
            val = max(wf[key][field], 0.0)
            fig.bar(panel.x(x + dx) - 7, panel.y(val), 14, panel.y(0.0) - panel.y(val), f"f{cls}")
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
    fig.bottom += 60
    return fig.render()


def _signed_bar(
    fig: Figure, panel: Panel, x_px: float, width: float, val: float, style: str
) -> None:
    """Draw a vertical bar above or below zero on ``panel``.

    Args:
        fig: Figure canvas.
        panel: Target coordinate panel.
        x_px: Left x-coordinate in pixels.
        width: Bar width in pixels.
        val: Signed bar height in data units.
        style: SVG fill class name.
    """
    y0 = panel.y(0.0)
    yv = panel.y(val)
    top = min(y0, yv)
    fig.bar(x_px, top, width, abs(yv - y0), style)


def _draw_pool_panel(fig: Figure, right: Panel, ps_spy: dict[str, dict[str, Any]]) -> None:
    """Draw Figure 2 right panel: S2 pool-score achievable-return gains on SPY.

    Args:
        fig: Figure canvas.
        right: Right panel bounds.
        ps_spy: Mapping of candidate slug to S2 pool-score row.
    """
    rpanel = Panel(
        fig,
        (right.left, right.top, right.width, right.height),
        (-0.5, len(POOL_ORDER) - 0.5),
        (-4.5, 4.5),
    )
    rpanel.grid_y([-4, -2, 0, 2, 4], 0)
    rpanel.horizontal(0.0, "dip")
    rpanel.head("S2 pool score ΔA on SPY (%/yr)")
    # Plot point estimate bars and bootstrap 5% lower / +1.645 SE upper bounds.
    for x, (cand, label) in enumerate(POOL_ORDER):
        row = ps_spy[cand]
        val = row["delta_ann"] * 100.0
        lo = row["low_5pct_ann"] * 100.0
        hi = min(4.3, val + 1.645 * row["delta_se_ann"] * 100.0)
        cls = "fc1" if val > 0.0 else "fc2"
        _signed_bar(fig, rpanel, rpanel.x(x) - 10, 20, val, cls)
        _whisker(rpanel, rpanel.x(x), max(-4.3, lo), hi)
        fig.text(
            rpanel.x(x),
            rpanel.top + rpanel.height + (14 if x % 2 == 0 else 26),
            label,
            "small",
            "middle",
        )


def _draw_crisis_panel(fig: Figure, left: Panel, crises: dict[str, dict[str, Any]]) -> None:
    """Draw Figure 2 left panel: cumulative returns across six historical shocks.

    Args:
        fig: Figure canvas.
        left: Left panel bounds.
        crises: Mapping of crisis slug to cumulative return row.
    """
    left.grid_y([-50, -25, 0, 25, 50], 0)
    left.horizontal(0.0, "dip")
    left.head("Crisis cumulative returns (%)")
    series = (
        ("spy_cum", "fneutral"),
        ("tsmom-12-full_cum", "fc1"),
        ("tsmom-8-nofut_cum", "fc3"),
        ("tsh-12-full_cum", "fc2"),
    )
    for x, (slug, label) in enumerate(CRISIS_ORDER):
        row = crises[slug]
        for k, (field, cls) in enumerate(series):
            _signed_bar(fig, left, left.x(x + (k - 1.5) * 0.2) - 4, 8, row[field] * 100.0, cls)
        fig.text(left.x(x), left.top + left.height + 16, label, "small", "middle")


def pool_crises(lines: list[dict[str, Any]]) -> str:
    """Figure 2: Six crisis windows (left) and S2 pool score on SPY (right).

    Args:
        lines: Recorded rows from ``results.jsonl``.

    Returns:
        SVG string.
    """
    crises = {c["crisis"]: c for c in lines if c["experiment"] == "crisis"}
    # Filter S2 pool scores to SPY at the 12% risk target and 4x capital cap.
    ps_spy = {
        c["candidate"]: c
        for c in lines
        if c["experiment"] == "pool_score"
        and c["base_pool"] == "spy"
        and c["ann_risk_target"] == 0.12
    }
    fig = Figure(
        [
            "TSMOM gains +23% to +49% in long bears where TSH loses, yet S2 pool",
            "scores on SPY stay inside stationary-bootstrap uncertainty (0 join)",
        ],
        [
            "Left: cumulative IBKR-net return (%) across six shocks (SPY, 12-full, 8 no-fut, TSH).",
            "Right: S2 pool-score ΔA (%/yr, 5% lower & +1.645 SE upper) on SPY (12% risk, 4x cap)",
        ],
        "Two-panel chart. Left compares cumulative returns across six historical market crises "
        "for SPY, 12-asset TSMOM, 8-asset no-futures TSMOM and TSH. Right plots S2 pool-score "
        "achievable-return gains with bootstrap intervals when joining SPY.",
    )
    left, right = columns(
        fig, 2, 68, fig.body_top + 28, 235, (-0.5, len(CRISIS_ORDER) - 0.5), (-55, 55)
    )
    _draw_crisis_panel(fig, left, crises)
    _draw_pool_panel(fig, right, ps_spy)
    fig.legend(
        left.top + left.height + 46,
        [
            ("fneutral", "SPY B&H"),
            ("fc1", "TSMOM 12 / ΔA > 0"),
            ("fc3", "TSMOM 8 no-fut"),
            ("fc2", "TSH 12 / ΔA < 0"),
        ],
    )
    fig.bottom += 40
    return fig.render()


def _draw_aqr_panel(fig: Figure, left: Panel, aqr_map: dict[str, dict[str, Any]]) -> None:
    """Draw Figure 3 left panel: free TSMOM vs AQR 58-futures monthly Sharpe.

    Args:
        fig: Figure canvas.
        left: Left panel bounds.
        aqr_map: Mapping of comparison label to derived AQR comparison row.
    """
    left.grid_y([0.0, 0.4, 0.8, 1.2], 1)
    left.horizontal(0.0, "dip")
    left.head("Monthly Sharpe: free vs AQR 58-futures")
    for x, (key, label) in enumerate(AQR_ORDER):
        row = aqr_map[key]
        _signed_bar(fig, left, left.x(x - 0.18) - 5, 10, row["free_sr"], "fc1")
        _signed_bar(fig, left, left.x(x + 0.18) - 5, 10, row["aqr_sr"], "fneutral")
        fig.text(
            left.x(x),
            left.top + left.height + (14 if x % 2 == 0 else 26),
            label,
            "small",
            "middle",
        )


def _draw_asset_panel(fig: Figure, right: Panel, assets: list[dict[str, Any]]) -> None:
    """Draw Figure 3 right panel: per-asset standalone TSMOM vs TSH gross Sharpe.

    Args:
        fig: Figure canvas.
        right: Right panel bounds.
        assets: Ordered list of per-instrument ``asset_test`` rows.
    """
    rpanel = Panel(
        fig,
        (right.left, right.top, right.width, right.height),
        (-0.5, len(assets) - 0.5),
        (-0.65, 0.85),
    )
    rpanel.grid_y([-0.6, -0.3, 0.0, 0.3, 0.6], 1)
    rpanel.horizontal(0.0, "dip")
    rpanel.head("Per-asset gross Sharpe: TSMOM vs TSH")
    # Pair standalone 12m TSMOM and expanding-mean TSH gross Sharpe per ticker.
    for x, row in enumerate(assets):
        _signed_bar(fig, rpanel, rpanel.x(x - 0.18) - 4, 8, row["tsm_gross_sr"], "fc1")
        _signed_bar(fig, rpanel, rpanel.x(x + 0.18) - 4, 8, row["tsh_gross_sr"], "fc2")
        fig.text(
            rpanel.x(x),
            rpanel.top + rpanel.height + (14 if x % 2 == 0 else 26),
            row["ticker"],
            "small",
            "middle",
        )


def aqr_assets(lines: list[dict[str, Any]]) -> str:
    """Figure 3: Free TSMOM vs AQR 58-futures (left) and asset-level TSMOM vs TSH (right).

    Args:
        lines: Recorded rows from ``results.jsonl``.

    Returns:
        SVG string.
    """
    aqr_map = {c["label"]: c for c in lines if c["experiment"] == "aqr_compare"}
    # Pair AQR sub-period comparisons on the left with per-asset TSMOM vs TSH on the right.
    assets = [c for c in lines if c["experiment"] == "asset_test"]
    fig = Figure(
        [
            "Post-2010 trend decay cuts AQR's 58-futures Sharpe from 1.27 to 0.40,",
            "and expanding-mean TSH matches or beats TSMOM on 6 of 12 free assets",
        ],
        [
            "Left: monthly Sharpe of free TSMOM vs AQR 58-futures factor "
            "(1994–2026 & asset classes).",
            "Right: standalone gross Sharpe of 12m TSMOM vs expanding-mean TSH per instrument",
        ],
        "Two-panel chart. Left compares monthly Sharpe ratios of free-instrument TSMOM against "
        "AQR's 58-futures TSMOM factor overall, pre/post 2010 and by asset class. Right compares "
        "standalone gross Sharpe ratios of TSMOM and TSH across all 12 individual instruments.",
    )
    left, right = columns(
        fig, 2, 68, fig.body_top + 28, 235, (-0.5, len(AQR_ORDER) - 0.5), (-0.15, 1.40)
    )
    _draw_aqr_panel(fig, left, aqr_map)
    _draw_asset_panel(fig, right, assets)
    fig.legend(
        left.top + left.height + 48,
        [
            ("fc1", "Free TSMOM (12m)"),
            ("fneutral", "AQR 58-futures TSMOM"),
            ("fc2", "Huang et al. TSH"),
        ],
    )
    fig.bottom += 42
    return fig.render()
