"""Figures for the paper on ``dbb-danish-rate-easing`` (#2966 / OFO-1428)."""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parent.parent / "papers" / "dbb-danish-rate-easing"
CYCLE = "10s"

WEALTH_LINES = (
    ("w_rule", "line sc1", "fc1", "rule net (55.4% avg exp., +7.0%/yr)"),
    ("w_ctrl", "line sc3 dash", "fc3", "control 55.4% DBB (+1.9%/yr)"),
    ("w_dbb", "line sc2", "fc2", "DBB buy & hold (+1.0%/yr)"),
)
ERA_BOUNDS = (2007.0, 2012.0, 2020.0, 2027.2)
ERA_NAMES = (
    "2007-2011 (GFC & ECB hikes)",
    "2012-2019 (commodity slump & low rates)",
    "2020-2026 (OOS: Covid & 2022 rate shock)",
)
SIBLING_LABELS = {
    "dbb-danish-rate-easing": "DBB / Danish 3m",
    "chf-us-rate-easing": "CHF / US 3m",
    "hyg-uk-rate-easing": "HYG / UK 3m",
    "hyg-euro-rate-easing": "HYG / Euro 3m",
    "efa-euro-rate-easing": "EFA / Euro 3m",
}


def _month_year(ym: str) -> float:
    """Convert a YYYY-MM string to a decimal year.

    Args:
        ym: Calendar month string in YYYY-MM format.
    """
    return int(ym[:4]) + (int(ym[5:7]) - 0.5) / 12.0


def wealth(lines: list[dict[str, Any]]) -> str:  # long-function: two-panel animated wealth chart
    """Draw Figure 1 (animated): cumulative wealth and drawdown, 2007 to 2026.

    Args:
        lines: Recorded rows from results.jsonl.
    """
    pts = [r for r in lines if r["kind"] == "monthly_path"]
    xs = [_month_year(p["month"]) for p in pts]
    end = pts[-1]
    fig = Figure(
        [
            f"Danish rate gate compounds 1 to {end['w_rule']:.2f}x vs DBB's "
            f"{end['w_dbb']:.2f}x and halves drawdown",
            f"while the 55.4% constant-exposure control reaches {end['w_ctrl']:.2f}x",
        ],
        [
            "Monthly growth of 1 on a log10 scale (top) and drawdown in % (bottom),",
            "net of costs before tax, 2007-2026. Vertical line marks the 2020-01 graph split.",
        ],
        f"Two stacked charts from 2007 to 2026. Wealth ends at {end['w_rule']:.2f}x for the rule, "
        f"{end['w_ctrl']:.2f}x for the 55.4% constant-exposure control, {end['w_dbb']:.2f}x for "
        f"DBB buy and hold, and {end['w_inv']:.2f}x for the inverted gate.",
    )
    first, last = xs[0] - 0.3, xs[-1] + 1.3
    p_top = Panel(
        fig, (58, fig.body_top + 22, 622, 182), (first, last), (math.log10(0.32), math.log10(4.8))
    )
    p_bot = Panel(fig, (58, p_top.top + p_top.height + 44, 622, 124), (first, last), (-68.0, 2.0))

    for lv, lbl in (
        (math.log10(0.5), "0.5x"),
        (0.0, "1x"),
        (math.log10(2.0), "2x"),
        (math.log10(4.0), "4x"),
    ):
        p_top.horizontal(lv, "grid")
        fig.text(p_top.left - 8, p_top.y(lv) + 3.5, lbl, "small", "end")
    ticks_x = [2008, 2011, 2014, 2017, 2020, 2023, 2026]
    p_top.grid_x(ticks_x, 0)
    p_top.head("growth of 1 (log scale)")
    p_top.horizontal(0.0, "dip")
    p_bot.grid_y([-60, -40, -20, 0], 0)
    p_bot.grid_x(ticks_x, 0)
    p_bot.head("drawdown from peak, %")
    p_bot.horizontal(0.0, "dip")
    p_top.vertical(2020.0, "dip")
    p_bot.vertical(2020.0, "dip")
    fig.text(p_top.x(2020.0) + 5, p_top.top + 12, "2020-01 split (OOS)", "small")

    # Reveal each macro era sequentially so the 2008 and 2022 exits stand out.
    n_eras = len(ERA_BOUNDS) - 1
    starts = [100.0 * k / n_eras * 0.78 for k in range(n_eras)]
    styles = [reveal(f"dk{k}", at, CYCLE) for k, at in enumerate(starts)]
    for k in range(n_eras):
        lo, hi = ERA_BOUNDS[k], ERA_BOUNDS[k + 1]
        idxs = [i for i, x in enumerate(xs) if lo <= x <= hi]
        if idxs and idxs[0] > 0:
            idxs = [idxs[0] - 1, *idxs]
        fig.marks.append(f'<g class="dk{k}">')
        for key, cls, _, _ in WEALTH_LINES:
            p_top.curve(
                [xs[i] for i in idxs],
                [math.log10(max(pts[i][key], 0.32)) for i in idxs],
                cls,
            )
        for key, cls in (
            ("dd_dbb", "line sc2"),
            ("dd_ctrl", "line sc3 dash"),
            ("dd_rule", "line sc1"),
        ):
            p_bot.curve([xs[i] for i in idxs], [pts[i][key] * 100.0 for i in idxs], cls)
        fig.marks.append("</g>")

    ex = p_top.x(xs[-1]) + 4
    fig.marks.append(f'<g class="dk{n_eras - 1}">')
    fig.text(ex, p_top.y(math.log10(end["w_rule"])) + 3, f"{end['w_rule']:.2f}x", "small fc1")
    fig.text(ex, p_top.y(math.log10(end["w_ctrl"])) - 2, f"{end['w_ctrl']:.2f}x", "small fc3")
    fig.text(ex, p_top.y(math.log10(end["w_dbb"])) + 8, f"{end['w_dbb']:.2f}x", "small fc2")
    fig.marks.append("</g>")

    below = p_bot.top + p_bot.height
    for (cls, css), name in zip(counter("dke", starts, CYCLE), ERA_NAMES, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(p_bot.left, below + 32, f"era: {name}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.legend(below + 56, [(fc, lbl) for _, _, fc, lbl in WEALTH_LINES])
    fig.bottom = below + 84
    return fig.render()


def placebo_and_controls(lines: list[dict[str, Any]]) -> str:  # long-function: two-panel figure
    """Draw Figure 2: monthly placebo distribution and matched-exposure Sharpes.

    Args:
        lines: Recorded rows from results.jsonl.
    """
    dist = next(r for r in lines if r["kind"] == "placebo_dist" and r["window"] == "full")
    reg = next(r for r in lines if r["kind"] == "monthly_regime" and r["window"] == "full")
    perfs = {(r["window"], r["run"]): r for r in lines if r["kind"] == "performance"}

    fig = Figure(
        [
            "The gate beats 99% of random timing and matched-exposure controls",
            "in both the pre-source (2007-2019) and out-of-sample (2020-2026) windows",
        ],
        [
            "Left: 2,000 random monthly gates and 238 shifts (2007-2026).",
            "Right: naive annualized daily excess Sharpe ratio by period.",
        ],
        "Two side-by-side panels. Left shows the placebo histogram centered at +0.06 with the "
        f"rule at {dist['obs_sr']:+.2f} (p={reg['perm_sr_p']:.3f}). Right shows the rule beating "
        "constant-exposure controls, DBB buy and hold, and the inverted gate in both eras.",
    )

    # Left panel: placebo histogram + circular shift ticks + observed rule line.
    edges = dist["hist_edges"]
    counts = dist["hist_counts"]
    max_c = max(counts) * 1.32
    p_l = Panel(
        fig,
        (56, fig.body_top + 26, 290, 200),
        (min(edges[0], -0.45), max(edges[-1], 0.55)),
        (0.0, max_c),
    )
    p_l.grid_y([v for v in (0, 100, 200, 300) if v <= max_c], 0)
    p_l.grid_x([-0.4, -0.2, 0.0, 0.2, 0.4], 1)
    p_l.head("random monthly gates (count)")
    fig.text(
        p_l.left + p_l.width / 2,
        p_l.top + p_l.height + 34,
        "monthly excess Sharpe ratio",
        "small",
        "middle",
    )

    for idx, cnt in enumerate(counts):
        x0 = p_l.x(edges[idx])
        x1 = p_l.x(edges[idx + 1])
        y0 = p_l.y(float(cnt))
        y1 = p_l.y(0.0)
        fig.marks.append(
            f'<rect class="fc2" opacity="0.38" x="{x0:.1f}" y="{y0:.1f}" '
            f'width="{max(x1 - x0 - 1.0, 1.0):.1f}" height="{max(y1 - y0, 0.0):.1f}"/>'
        )

    tick_y0 = p_l.y(0.0) + 2.0
    tick_y1 = tick_y0 + 7.0
    for sr_val in dist["shift_srs"]:
        sx = p_l.x(sr_val)
        fig.marks.append(
            f'<line class="sc3" opacity="0.45" stroke-width="1" '
            f'x1="{sx:.1f}" y1="{tick_y0:.1f}" x2="{sx:.1f}" y2="{tick_y1:.1f}"/>'
        )

    obs_x = p_l.x(dist["obs_sr"])
    fig.marks.append(
        f'<line class="line sc1" x1="{obs_x:.1f}" y1="{p_l.top:.1f}" '
        f'x2="{obs_x:.1f}" y2="{p_l.top + p_l.height:.1f}"/>'
    )
    fig.text(obs_x - 5, p_l.top + 14, f"rule {dist['obs_sr']:+.2f}", "small fc1", "end")
    fig.text(obs_x - 5, p_l.top + 28, f"perm p={reg['perm_sr_p']:.3f}", "small", "end")
    fig.text(
        obs_x - 5,
        p_l.top + 42,
        f"shift {reg['shift_sr_ge']}/{reg['n_shifts']} (p={reg['shift_sr_p']:.3f})",
        "small",
        "end",
    )

    # Right panel: grouped vertical bars for pre-2020 and post-2020 excess Sharpe.
    p_r = Panel(fig, (414, fig.body_top + 26, 286, 200), (0.0, 2.0), (-0.48, 0.92))
    p_r.grid_y([-0.4, -0.2, 0.0, 0.2, 0.4, 0.6, 0.8], 1)
    p_r.head("daily excess Sharpe (naive)")
    p_r.horizontal(0.0, "dip")
    z_y = p_r.y(0.0)

    bar_spec = (
        ("rule", "fc1", "rule"),
        ("ctrl_full", "fc3", "control"),
        ("dbb", "fc2", "DBB B&H"),
        ("inverted", "", "inverted"),
    )
    for g_idx, (win_key, win_lbl) in enumerate(
        (("pre", "2007-2019 (pre)"), ("post", "2020-2026 (OOS)"))
    ):
        gx_center = p_r.x(0.5 + g_idx)
        fig.text(gx_center, p_r.top + p_r.height + 20, win_lbl, "small", "middle")
        bar_w = 22.0
        gap = 8.0
        start_x = gx_center - 2.0 * bar_w - 1.5 * gap
        for b_idx, (run_key, fc, _lbl) in enumerate(bar_spec):
            rk = "ctrl_post" if (win_key == "post" and run_key == "ctrl_full") else run_key
            val = perfs[(win_key, rk)]["sr_naive"]
            bx = start_x + b_idx * (bar_w + gap)
            by = p_r.y(max(val, 0.0))
            bh = abs(p_r.y(val) - z_y)
            style_attr = ' style="fill:#6b7280"' if not fc else ""
            fig.marks.append(
                f'<rect class="{fc}"{style_attr} opacity="0.88" x="{bx:.1f}" y="{by:.1f}" '
                f'width="{bar_w:.1f}" height="{max(bh, 1.0):.1f}"/>'
            )
            lbl_y = by - 4.0 if val >= 0 else by + bh + 11.0
            fig.text(bx + bar_w / 2, lbl_y, f"{val:+.2f}", "small", "middle")

    below = p_l.top + p_l.height
    fig.legend(below + 56, [(fc, lbl) for _, fc, lbl in bar_spec])
    fig.bottom = below + 84
    return fig.render()


def siblings_and_dsr(lines: list[dict[str, Any]]) -> str:  # long-function: two-panel figure
    """Draw Figure 3: five rate-easing siblings and DSR sensitivity to trials.

    Args:
        lines: Recorded rows from results.jsonl.
    """
    sibs = sorted(
        [r for r in lines if r["kind"] == "sibling_strategy"],
        key=lambda r: r["oos_sr_naive_ex"],
        reverse=True,
    )
    dsrs = [r for r in lines if r["kind"] == "dsr_sensitivity"]

    fig = Figure(
        [
            "Only one of five rate-easing strategies passes; DSR falls below 0.95 at N = 3",
            "when evaluated with the cross-sectional variance of the five sibling units",
        ],
        [
            "Left: post-2020 naive excess Sharpe of all five rate-easing units.",
            "Right: post-2020 DSR across trial counts N (log scale).",
        ],
        "Left panel shows horizontal bars for five rate-easing strategies, with only "
        "dbb-danish-rate-easing passing. Right panel shows DSR dropping from 0.981 at N=1 to "
        "0.951 at N=2, 0.919 at N=3, and 0.871 at N=5.",
    )

    # Left panel: horizontal bars for the five rate-easing strategies.
    p_l = Panel(fig, (118, fig.body_top + 26, 232, 195), (0.0, 1.02), (0.0, float(len(sibs))))
    p_l.grid_x([0.0, 0.2, 0.4, 0.6, 0.8], 1)
    p_l.head("five rate-easing units (2020-2026)")
    fig.text(
        p_l.left + p_l.width / 2,
        p_l.top + p_l.height + 34,
        "post-2020 daily excess Sharpe (naive)",
        "small",
        "middle",
    )

    for idx, sib in enumerate(sibs):
        yc = p_l.y(len(sibs) - idx - 0.5)
        val = sib["oos_sr_naive_ex"]
        bw = p_l.x(val) - p_l.x(0.0)
        fc = "fc1" if sib["verdict"] == "paper trade" else "fc2"
        fig.marks.append(
            f'<rect class="{fc}" opacity="0.88" x="{p_l.x(0.0):.1f}" '
            f'y="{yc - 10:.1f}" width="{max(bw, 1.0):.1f}" height="20"/>'
        )
        lbl = SIBLING_LABELS.get(sib["slug"], sib["slug"])
        fig.text(p_l.left - 8, yc + 4, lbl, "small", "end")
        badge = "PAPER" if sib["verdict"] == "paper trade" else "REJ"
        bx = p_l.x(val) + 5.0
        bw_pill = 40.0 if badge == "PAPER" else 28.0
        fig.marks.append(
            f'<rect class="{fc}" rx="3" x="{bx:.1f}" y="{yc - 8:.1f}" '
            f'width="{bw_pill:.1f}" height="16"/>'
        )
        fig.marks.append(
            f'<text class="small" style="fill:#ffffff;font-weight:600" text-anchor="middle" '
            f'x="{bx + bw_pill / 2:.1f}" y="{yc + 3.5:.1f}">{badge}</text>'
        )

    # Right panel: DSR vs log10(trials) with 0.95 threshold.
    p_r = Panel(
        fig,
        (424, fig.body_top + 26, 276, 195),
        (math.log10(0.82), math.log10(62.0)),
        (0.55, 1.03),
    )
    p_r.grid_y([0.60, 0.70, 0.80, 0.90, 1.00], 2)
    for t in (1, 2, 3, 5, 10, 20, 50):
        tx = p_r.x(math.log10(t))
        fig.marks.append(
            f'<line class="grid" x1="{tx:.1f}" y1="{p_r.top:.1f}" '
            f'x2="{tx:.1f}" y2="{p_r.top + p_r.height:.1f}"/>'
        )
        fig.text(tx, p_r.top + p_r.height + 14, str(t), "small", "middle")
    p_r.head("post-2020 DSR vs trial count")
    fig.text(
        p_r.left + p_r.width / 2,
        p_r.top + p_r.height + 34,
        "number of trials N (log scale)",
        "small",
        "middle",
    )

    thresh_y = p_r.y(0.95)
    fig.marks.append(
        f'<line class="line sc2 dash" x1="{p_r.left:.1f}" y1="{thresh_y:.1f}" '
        f'x2="{p_r.left + p_r.width:.1f}" y2="{thresh_y:.1f}"/>'
    )
    fig.text(p_r.left + p_r.width - 4, thresh_y - 5, "0.95 threshold", "small fc2", "end")

    p_r.curve(
        [math.log10(r["trials"]) for r in dsrs],
        [r["dsr"] for r in dsrs],
        "line sc1",
    )
    for r in dsrs:
        px = p_r.x(math.log10(r["trials"]))
        py = p_r.y(r["dsr"])
        fc = "fc1" if r["passes_95"] else "fc2"
        fig.marks.append(f'<circle class="{fc}" cx="{px:.1f}" cy="{py:.1f}" r="4.0"/>')
        if r["trials"] == 1:
            fig.text(px + 6.0, py - 7.0, f"N=1: {r['dsr']:.3f}", "small", "start")
        elif r["trials"] == 5:
            fig.text(px + 8.0, py - 5.0, f"N=5: {r['dsr']:.3f}", "small", "start")
        elif r["trials"] == 50:
            fig.text(px - 8.0, py + 12.0, f"N=50: {r['dsr']:.3f}", "small", "end")

    fig.bottom = p_l.top + p_l.height + 54
    return fig.render()


FIGURES = {
    PAPER / "media" / "wealth.svg": wealth,
    PAPER / "media" / "placebo_and_controls.svg": placebo_and_controls,
    PAPER / "media" / "siblings_and_dsr.svg": siblings_and_dsr,
}
