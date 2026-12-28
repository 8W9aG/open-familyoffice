"""Figures for the paper on ``closed-end-fund-discounts-within-type`` (#4713)."""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parent.parent / "papers" / "closed-end-fund-discounts-within-type"
CYCLE = "10s"

ERA_BOUNDS = (2000.0, 2008.0, 2018.0, 2027.2)
ERA_NAMES = (
    "2000-2007 (early narrow basket)",
    "2008-2017 (GFC surge & pre-pub)",
    "2018-2026 (post-pub & 2022-2026)",
)

# Capital-size sensitivity from PR #4487 (docs/analyses/closed-end-fund-discounts.md)
CAPACITY_POINTS = (
    ("100k", 1.02, 1.09, 0.06),
    ("300k", 1.32, 1.50, 0.50),
    ("1M", 1.29, 1.47, 0.46),
    ("3M", 1.15, 1.31, 0.28),
    ("10M", 0.80, 0.93, -0.09),
)


def _month_year(ym: str) -> float:
    """Convert a YYYY-MM string to a decimal year.

    Args:
        ym: Calendar month string in YYYY-MM format.
    """
    return int(ym[:4]) + (int(ym[5:7]) - 0.5) / 12.0


def wealth(lines: list[dict[str, Any]]) -> str:  # long-function: two-panel animated wealth chart
    """Draw Figure 1 (animated): cumulative excess wealth and rolling 36-month Sharpe, 2000 to 2026.

    Args:
        lines: Recorded rows from results.jsonl.
    """
    pts = [r for r in lines if r["kind"] == "monthly_path"]
    xs = [_month_year(p["month"]) for p in pts]
    end = pts[-1]
    fig = Figure(
        [
            f"Excess wealth over bills reaches {end['excess_wealth']:.2f}x by 2026, "
            "driven by 2008, 2009 and 2022",
            "while the rolling 36-month Sharpe ratio fades to +0.27 by late 2026",
        ],
        [
            "Monthly net returns over 3-month Treasury bills (2000-2026).",
            "Shaded bands mark 2008-2009 and 2022; "
            "vertical lines mark 2004-03, 2018 pub, and 2023.",
        ],
        f"Two stacked charts from 2000 to 2026. Cumulative excess wealth over bills ends at "
        f"{end['excess_wealth']:.2f}x, with sharp rises in 2008, 2009, and 2022. The rolling "
        "36-month Sharpe ratio peaks above +2 in 2009 and 2022-2023 before falling near +0.5.",
    )
    first, last = xs[0] - 0.3, xs[-1] + 1.3
    p_top = Panel(fig, (58, fig.body_top + 22, 622, 182), (first, last), (0.90, 1.56))
    p_bot = Panel(fig, (58, p_top.top + p_top.height + 44, 622, 128), (first, last), (-1.4, 3.6))

    ticks_x = [2000, 2004, 2008, 2012, 2016, 2020, 2024]
    for yv in (0.95, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5):
        p_top.horizontal(yv, "grid")
        fig.text(p_top.left - 8, p_top.y(yv) + 3.5, f"{yv:.2f}x", "small", "end")
    p_top.grid_x(ticks_x, 0)
    p_top.head("cumulative excess wealth over bills (2000 = 1.00)")
    p_top.horizontal(1.0, "dip")

    p_bot.grid_y([-1, 0, 1, 2, 3], 0)
    p_bot.grid_x(ticks_x, 0)
    p_bot.head("rolling 36-month annualised excess Sharpe ratio")
    p_bot.horizontal(0.0, "dip")

    # Shade 2008-2009 and 2022 stress years in both panels
    for panel in (p_top, p_bot):
        for x0, x1 in ((2008.0, 2010.0), (2022.0, 2023.0)):
            px0, px1 = panel.x(x0), panel.x(x1)
            fig.marks.append(
                f'<rect fill="currentColor" opacity="0.08" x="{px0:.1f}" y="{panel.top:.1f}" '
                f'width="{px1 - px0:.1f}" height="{panel.height:.1f}"/>'
            )
        for split_x, lbl in ((2004.17, "2004-03"), (2018.0, "2018 pub"), (2023.0, "2023")):
            panel.vertical(split_x, "dip")
            if panel is p_top:
                fig.text(panel.x(split_x) + 4, panel.top + 12, lbl, "small")

    n_eras = len(ERA_BOUNDS) - 1
    starts = [100.0 * k / n_eras * 0.78 for k in range(n_eras)]
    styles = [reveal(f"cef{k}", at, CYCLE) for k, at in enumerate(starts)]
    roll_pts = [
        (x, p["rolling_36m_sr"])
        for x, p in zip(xs, pts, strict=True)
        if p["rolling_36m_sr"] is not None
    ]

    for k in range(n_eras):
        lo, hi = ERA_BOUNDS[k], ERA_BOUNDS[k + 1]
        idxs = [i for i, x in enumerate(xs) if lo <= x <= hi]
        if idxs and idxs[0] > 0:
            idxs = [idxs[0] - 1, *idxs]
        fig.marks.append(f'<g class="cef{k}">')
        p_top.curve([xs[i] for i in idxs], [pts[i]["excess_wealth"] for i in idxs], "line sc1")
        rseg = [(x, y) for x, y in roll_pts if lo - 0.15 <= x <= hi]
        if len(rseg) >= 2:
            p_bot.curve([p[0] for p in rseg], [p[1] for p in rseg], "line sc2")
        fig.marks.append("</g>")

    ex = p_top.x(xs[-1]) + 4
    fig.marks.append(f'<g class="cef{n_eras - 1}">')
    fig.text(ex, p_top.y(end["excess_wealth"]) + 3, f"{end['excess_wealth']:.2f}x", "small fc1")
    last_sr = roll_pts[-1][1]
    fig.text(ex, p_bot.y(last_sr) + 3, f"{last_sr:+.2f}", "small fc2")
    fig.marks.append("</g>")

    below = p_bot.top + p_bot.height
    for (cls, css), name in zip(counter("cefe", starts, CYCLE), ERA_NAMES, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(p_bot.left, below + 32, f"era: {name}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.legend(
        below + 54,
        [
            ("fc1", "cumulative excess wealth over bills"),
            ("fc2", "rolling 36-month excess Sharpe ratio"),
        ],
    )
    fig.bottom = below + 80
    return fig.render()


def stress_and_dsr(lines: list[dict[str, Any]]) -> str:  # long-function: two-panel stress & DSR
    """Draw Figure 2 (static): flagged-day return concentration and DSR sensitivity across trials.

    Args:
        lines: Recorded rows from results.jsonl.
    """
    abl = {r["slug"]: r for r in lines if r["kind"] == "stress_ablation"}
    dsr_rows = [r for r in lines if r["kind"] == "dsr_sensitivity"]
    fig = Figure(
        [
            "Multi-fund stress days supply 74% of excess return, and DSR fails by 10 trials",
            "Left: share of days vs excess return since 2004; right: monthly DSR vs trial count N",
        ],
        [
            "Daily excess returns from 2004-03 to 2026-12 (5,743 days) "
            "split by funds flagged > 4\u03c3.",
            "Right: deflated Sharpe ratio across N = 1 to 100 trials "
            "under two cross-trial variances.",
        ],
        "Two side-by-side panels. Left shows clean days (67.8% of days) contributing only 6.6% of "
        "excess return, while days with 2 or more flagged funds (14.7% of days) supply 73.9%. "
        "Right shows monthly DSR falling below 0.95 by N=10 from 2004 and by N=30 from 2018.",
    )

    # Left panel compares share of trading days against share of excess return by stress breadth.
    p_left = Panel(fig, (132, fig.body_top + 24, 218, 224), (0.0, 82.0), (0.0, 4.0))
    p_left.grid_x([0, 20, 40, 60, 80], 0)
    p_left.head("share of days vs excess return (%)")

    buckets = [
        ("clean_days", "0 funds > 4\u03c3"),
        ("flagged_1", "1 fund > 4\u03c3"),
        ("flagged_2_4", "2-4 funds > 4\u03c3"),
        ("flagged_5plus", "5+ funds > 4\u03c3"),
    ]
    for i, (slug, lbl) in enumerate(buckets):
        r = abl[slug]
        yc = 3.5 - i
        py_days = p_left.y(yc + 0.17)
        py_ret = p_left.y(yc - 0.17)
        bh = 13.0
        fig.text(p_left.left - 8, p_left.y(yc) + 3.5, lbl, "small", "end")
        w_days = p_left.x(r["share_days_pct"]) - p_left.x(0.0)
        fig.marks.append(
            f'<rect class="fc3" x="{p_left.x(0.0):.1f}" y="{py_days - bh / 2:.1f}" '
            f'width="{max(w_days, 1.0):.1f}" height="{bh:.1f}" opacity="0.55"/>'
        )
        fig.text(
            p_left.x(r["share_days_pct"]) + 4, py_days + 3.5, f"{r['share_days_pct']:.1f}%", "small"
        )
        w_ret = p_left.x(r["share_excess_pct"]) - p_left.x(0.0)
        fig.marks.append(
            f'<rect class="fc1" x="{p_left.x(0.0):.1f}" y="{py_ret - bh / 2:.1f}" '
            f'width="{max(w_ret, 1.0):.1f}" height="{bh:.1f}"/>'
        )
        fig.text(
            p_left.x(r["share_excess_pct"]) + 4,
            py_ret + 3.5,
            f"{r['share_excess_pct']:.1f}%",
            "small fc1",
        )

    p_right = Panel(fig, (428, fig.body_top + 24, 252, 224), (0.0, 2.05), (0.0, 1.05))
    p_right.grid_y([0.0, 0.25, 0.5, 0.75, 1.0], 2)
    for n_val in (1, 5, 10, 30, 50, 100):
        lx = math.log10(n_val)
        p_right.vertical(lx, "grid")
        fig.text(p_right.x(lx), p_right.top + p_right.height + 15, f"{n_val}", "small", "middle")
    p_right.head("monthly DSR vs trial count N (log scale)")
    p_right.horizontal(0.95, "dip")
    fig.text(p_right.x(2.02), p_right.y(0.95) - 5, "0.95 gate", "small", "end")

    curves = [
        ("monthly_2004_2026", "dsr_family", "line sc1", "fc1", "2004-2026 (C1-C5 var)"),
        ("monthly_2004_2026", "dsr_wide", "line sc1 dash", "fc1", "2004-2026 (wider var)"),
        ("monthly_2018_2026", "dsr_family", "line sc2", "fc2", "2018-2026 (C1-C5 var)"),
        ("monthly_2018_2026", "dsr_wide", "line sc2 dash", "fc2", "2018-2026 (wider var)"),
    ]
    for series, key, lcls, fcls, _ in curves:
        pts_c = sorted([r for r in dsr_rows if r["series"] == series], key=lambda x: x["trials"])
        p_right.curve([math.log10(r["trials"]) for r in pts_c], [r[key] for r in pts_c], lcls)
        for r in pts_c:
            fig.marks.append(
                f'<circle class="{fcls}" cx="{p_right.x(math.log10(r["trials"])):.1f}" '
                f'cy="{p_right.y(r[key]):.1f}" r="2.8"/>'
            )

    below = p_left.top + p_left.height
    fig.legend(
        below + 34,
        [
            ("fc3", "share of days (left)"),
            ("fc1", "share of excess return / 2004-2026 DSR"),
            ("fc2", "2018-2026 DSR (dashed = wider var)"),
        ],
    )
    fig.bottom = below + 62
    return fig.render()


def costs_and_horizon(lines: list[dict[str, Any]]) -> str:  # long-function: capacity & paper trade
    """Draw Figure 3 (static): capital-size Sharpe profile and paper-trading confirmation horizons.

    Args:
        lines: Recorded rows from results.jsonl.
    """
    pt_rows = [r for r in lines if r["kind"] == "paper_trading"]
    fig = Figure(
        [
            "Minimum commissions hurt at USD 100k, impact bites above USD 3M, "
            "and proof takes years",
            "Monthly Sharpe by book size (PR #4487) and paper-trading horizons",
        ],
        [
            "Left: measured-cost model from PR #4487 across fund-book sizes.",
            "Right: years to confirm in paper trading at 5% one-sided, 80% power (weekly returns).",
        ],
        "Two side-by-side panels. Left shows Sharpe peaking at USD 300k (+1.32 since 2004, +1.50 "
        "since 2018) and declining at USD 100k (minimum commissions) and USD 10M (price impact). "
        "Right shows confirmation needing 3.8 to 32.7 years fixed "
        "(2.1 to 17.1 years SPRT median).",
    )

    # Left panel plots the measured-cost Sharpe curve from PR #4487 across dedicated book sizes.
    p_left = Panel(fig, (58, fig.body_top + 24, 245, 224), (-0.2, 4.4), (-0.2, 1.65))
    p_left.grid_y([0.0, 0.5, 1.0, 1.5], 1)
    p_left.horizontal(0.0, "dip")
    for j, row in enumerate(CAPACITY_POINTS):
        p_left.vertical(float(j), "grid")
        fig.text(p_left.x(float(j)), p_left.top + p_left.height + 15, row[0], "small", "middle")
    p_left.head("monthly Sharpe by book capital (PR #4487)")

    for col, lcls, fcls in (
        (1, "line sc1", "fc1"),
        (2, "line sc2", "fc2"),
        (3, "line sc3 dash", "fc3"),
    ):
        xs_c = [float(j) for j in range(len(CAPACITY_POINTS))]
        ys_c = [row[col] for row in CAPACITY_POINTS]
        p_left.curve(xs_c, ys_c, lcls)
        for x, y in zip(xs_c, ys_c, strict=True):
            fig.marks.append(
                f'<circle class="{fcls}" cx="{p_left.x(x):.1f}" cy="{p_left.y(y):.1f}" r="3.0"/>'
            )

    p_right = Panel(fig, (440, fig.body_top + 24, 240, 224), (0.0, 44.0), (0.0, 5.0))
    p_right.grid_x([0, 10, 20, 30, 40], 0)
    p_right.head("paper-trading years (SPRT median-p90 vs fixed)")

    labels = {
        "post_2018_full": "S = 1.27 (post-2018)",
        "since_2004_full": "S = 0.87 (since 2004)",
        "post_2018_halved": "S = 0.64 (2018 halved)",
        "since_2023_full": "S = 0.52 (since 2023)",
        "since_2004_halved": "S = 0.44 (2004 halved)",
    }
    for i, r in enumerate(pt_rows):
        yc = 4.5 - i
        py = p_right.y(yc)
        fig.text(p_right.left - 8, py + 3.5, labels[r["scenario"]], "small", "end")
        fx = p_right.x(min(r["fixed_years"], 35.0))
        fig.marks.append(
            f'<line class="line sc3" x1="{p_right.x(0.0):.1f}" y1="{py:.1f}" '
            f'x2="{fx:.1f}" y2="{py:.1f}" opacity="0.45"/>'
        )
        mx = p_right.x(r["sprt_edge_median_yr"])
        px90 = p_right.x(r["sprt_edge_p90_yr"])
        fig.marks.append(
            f'<line class="line sc1" x1="{mx:.1f}" y1="{py:.1f}" x2="{px90:.1f}" y2="{py:.1f}"/>'
        )
        fig.marks.append(f'<circle class="fc1" cx="{mx:.1f}" cy="{py:.1f}" r="3.6"/>')
        fig.marks.append(f'<circle class="fc2" cx="{fx:.1f}" cy="{py:.1f}" r="3.2"/>')
        fig.text(
            max(fx, px90) + 4,
            py + 3.5,
            f"{r['sprt_edge_median_yr']:.1f}/{r['fixed_years']:.1f}y",
            "small",
        )

    below = p_left.top + p_left.height
    fig.legend(
        below + 34,
        [
            ("fc1", "from 2004 (left) / SPRT median to p90 (right)"),
            ("fc2", "from 2018 (left) / fixed 80% power (right)"),
            ("fc3", "from 2023 (left)"),
        ],
    )
    fig.bottom = below + 62
    return fig.render()


FIGURES = {
    PAPER / "media" / "wealth.svg": wealth,
    PAPER / "media" / "stress_and_dsr.svg": stress_and_dsr,
    PAPER / "media" / "costs_and_horizon.svg": costs_and_horizon,
}
