"""Figures for the paper on ``crypto-nasdaq-trend-two-votes`` (#2989).

``scripts/crypto_nasdaq_two_votes_study.py`` writes ``results.jsonl``.
``scripts/paper_figures.py`` registers each figure here so
``tests/test_paper_figures.py`` redraws them and fails if stale.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parent.parent / "papers" / "crypto-nasdaq-trend-two-votes"
CYCLE = "10s"

WEALTH_SERIES = (
    ("w_two_votes", "dd_two_votes", "line sc1", "fc1", "two-votes (net)"),
    ("w_bench", "dd_bench", "line sc2", "fc2", "monthly 1/N BTC-ETH"),
    ("w_bench_exp", "dd_bench_exp", "line sc3 dash", "fc3", "1/N at 68.7% exposure"),
)
ERA_BOUNDS = (2016.0, 2018.0, 2020.0, 2022.04, 2027.0)
ERA_NAMES = (
    "2016-2017 (boom)",
    "2018-2019 (crypto bust)",
    "2020-2021 (rally)",
    "2022-2026 (post-Iyer)",
)


def _year(month: str) -> float:
    """Convert ``YYYY-MM`` to a decimal year at month midpoint.

    Args:
        month: Calendar month string ``YYYY-MM``.

    Returns:
        Decimal year at month midpoint.
    """
    return int(month[:4]) + (int(month[5:]) - 0.5) / 12.0


def _step_labels(fig: Figure, x: float, y: float, starts: list[float]) -> list[str]:
    """Attach animated era labels to Figure 1.

    Args:
        fig: Target figure instance.
        x: Left x-coordinate.
        y: Baseline y-coordinate.
        starts: Start percentages for each era.

    Returns:
        CSS animation rules for the era counter labels.
    """
    styles: list[str] = []
    for (cls, css), name in zip(counter("cnv", starts, CYCLE), ERA_NAMES, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(x, y, f"era: {name}", "head")
        fig.marks.append("</g>")
    return styles


def wealth(lines: list[dict[str, Any]]) -> str:  # long-function: two-panel animated wealth chart
    """Figure 2, animated: log growth of 1 and drawdown from peak, 2016 to 2026.

    Args:
        lines: Recorded rows from ``results.jsonl``.

    Returns:
        Rendered SVG markup.
    """
    months = [r for r in lines if r["kind"] == "monthly_path"]
    xs = [_year(m["month"]) for m in months]
    end = months[-1]
    dd_tv = min(m["dd_two_votes"] for m in months) * 100
    dd_b = min(m["dd_bench"] for m in months) * 100
    dd_be = min(m["dd_bench_exp"] for m in months) * 100
    fig = Figure(
        [
            f"Two votes ended at {end['w_two_votes']:.0f} vs 1/N's {end['w_bench']:.0f}; "
            "all of the edge came",
            "before Iyer (2022), while post-2022 trailed 1/N at matched exposure",
        ],
        [
            "Month-end growth of 1 on a log10 scale (top) and drawdown from peak in % (bottom),",
            "net of costs and before tax, 2016-2026. Vertical line marks Iyer (11 January 2022).",
        ],
        f"Two stacked line charts from 2016 to 2026. Log10 wealth ends at {end['w_two_votes']:.1f} "
        f"for two-votes, {end['w_bench']:.1f} for monthly 1/N, and {end['w_bench_exp']:.1f} for "
        f"1/N at 68.7% exposure. Maximum monthly drawdown is {dd_tv:.1f}% for two-votes, "
        f"{dd_b:.1f}% for 1/N, and {dd_be:.1f}% for 68.7%-exposure 1/N.",
    )
    first, last = xs[0] - 0.2, xs[-1] + 0.25
    p_top = Panel(fig, (64, fig.body_top + 22, 610, 175), (first, last), (-0.3, 3.0))
    p_bot = Panel(fig, (64, p_top.top + p_top.height + 44, 610, 125), (first, last), (-92, 5))
    # Log10 gridlines labeled in wealth multiples (1x, 10x, 100x, 1000x).
    for lv, lbl in ((0.0, "1"), (1.0, "10"), (2.0, "100"), (3.0, "1000")):
        p_top.horizontal(lv, "grid")
        fig.text(p_top.left - 8, p_top.y(lv) + 3.5, lbl, "small", "end")
    p_top.grid_x([2016, 2018, 2020, 2022, 2024, 2026], 0)
    p_top.head("growth of 1 (log scale)")
    p_top.horizontal(0.0, "dip")
    p_bot.grid_y([-80, -60, -40, -20, 0], 0)
    p_bot.grid_x([2016, 2018, 2020, 2022, 2024, 2026], 0)
    p_bot.head("monthly drawdown from peak, %")
    p_bot.horizontal(0.0, "dip")
    p_top.vertical(2022.04, "dip")
    p_bot.vertical(2022.04, "dip")
    fig.text(p_top.x(2022.04) + 4, p_top.top + 12, "Iyer (2022)", "small")

    n_eras = len(ERA_BOUNDS) - 1
    starts = [100.0 * k / n_eras * 0.8 for k in range(n_eras)]
    styles = [reveal(f"cn{k}", at, CYCLE) for k, at in enumerate(starts)]
    for k, (lo, hi) in enumerate(zip(ERA_BOUNDS, ERA_BOUNDS[1:], strict=False)):
        idx = [i for i, x in enumerate(xs) if lo <= x < hi]
        idx = ([idx[0] - 1] if idx[0] > 0 else []) + idx
        fig.marks.append(f'<g class="cn{k}">')
        for wkey, dkey, cls, _, _ in WEALTH_SERIES:
            p_top.curve([xs[i] for i in idx], [math.log10(months[i][wkey]) for i in idx], cls)
            p_bot.curve([xs[i] for i in idx], [months[i][dkey] * 100 for i in idx], cls)
        if k == n_eras - 1:
            fig.text(
                p_top.x(last) + 5,
                p_top.y(math.log10(end["w_two_votes"])) - 4,
                f"two-votes {end['w_two_votes']:.0f}",
                "small",
            )
            fig.text(
                p_top.x(last) + 5,
                p_top.y(math.log10(end["w_bench"])) + 8,
                f"1/N {end['w_bench']:.0f}",
                "small",
            )
            fig.text(
                p_top.x(last) + 5,
                p_top.y(math.log10(end["w_bench_exp"])) + 12,
                f"68.7% {end['w_bench_exp']:.0f}",
                "small",
            )
        fig.marks.append("</g>")
    below = p_bot.top + p_bot.height
    styles.extend(_step_labels(fig, p_bot.left, below + 36, starts))
    fig.motion = "".join(styles)
    fig.legend(below + 60, [(c, n) for _, _, _, c, n in WEALTH_SERIES])
    fig.bottom = below + 88
    return fig.render()


def stepm_stability(lines: list[dict[str, Any]]) -> str:  # long-function: two-panel StepM chart
    """Figure 1: StepM end-date flips and sensitivity to blocks, dropped years, and split.

    Args:
        lines: Recorded rows from ``results.jsonl``.

    Returns:
        Rendered SVG markup.
    """
    base = next(r for r in lines if r["kind"] == "stepm_baseline")
    ends = sorted((r for r in lines if r["kind"] == "stepm_end_date"), key=lambda r: r["end"])
    blocks = {r["block"]: r for r in lines if r["kind"] == "stepm_block"}
    loos = {r["dropped_year"]: r for r in lines if r["kind"] == "stepm_loo_year"}
    splits = {r["era"]: r for r in lines if r["kind"] == "stepm_split"}
    n_pass = sum(1 for r in ends if r["pass_10"])
    fig = Figure(
        [
            f"StepM passes on only {n_pass} of the last 15 end dates and fails at monthly",
            "blocks, without 2016/2017/2018/2022, or after Iyer (2022)",
        ],
        [
            "Left: studentized alpha t-stat across the last 15 end dates (blue = pass at 10%",
            "FWER, grey = fail, harness 1,000-rep seed 0). Right: t-stat under sensitivity tests",
            f"against the 10,000-rep 10% FWER cutoff (t = {base['q90_t']:.2f}).",
        ],
        f"Two-panel StepM stability chart. Left panel plots t-statistics for the last 15 end "
        f"dates (2026-11-29 to 2026-12-13); {n_pass} of 15 pass at 10% FWER. Right panel shows "
        f"t-statistics for 5-day blocks ({blocks[5]['child_t']:.2f}), 20-day blocks "
        f"({blocks[20]['child_t']:.2f}), 30-day blocks ({blocks[30]['child_t']:.2f}), dropping "
        f"2016 ({loos['2016']['child_t']:.2f}), 2017 ({loos['2017']['child_t']:.2f}), 2018 "
        f"({loos['2018']['child_t']:.2f}), 2022 ({loos['2022']['child_t']:.2f}), and post-Iyer "
        f"({splits['post_iyer']['child_t']:.2f}).",
    )
    # Left panel: last 15 end dates (Nov 29 to Dec 13).
    p_left = Panel(fig, (64, fig.body_top + 28, 305, 220), (-0.5, len(ends) - 0.5), (1.30, 1.70))
    p_left.grid_y([1.35, 1.45, 1.55, 1.65], 2)
    p_left.horizontal(base["q90_t"], "dip")
    p_left.head("last 15 end dates (NW t, lags=5)")
    fig.text(
        p_left.left + 4,
        p_left.y(base["q90_t"]) - 5,
        f"10% FWER ({base['q90_t']:.2f})",
        "small",
    )
    xs_l = list(range(len(ends)))
    p_left.curve(xs_l, [r["child_t"] for r in ends], "line sc2")
    for i, r in enumerate(ends):
        cx, cy = p_left.x(i), p_left.y(r["child_t"])
        dot_cls = "fc1" if r["pass_10"] else "fneutral"
        fig.marks.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4.0" class="{dot_cls}"/>')
    bot = p_left.top + p_left.height
    for i in (0, 4, 9, 14):
        fig.text(p_left.x(i), bot + 16, ends[i]["end"][5:], "small", "middle")

    # Right panel: sensitivity tests horizontal bars.
    sens = [
        ("harness (5d block)", blocks[5]["child_t"], True),
        ("20d block/lags", blocks[20]["child_t"], False),
        ("30d block (monthly)", blocks[30]["child_t"], False),
        ("drop 2016", loos["2016"]["child_t"], False),
        ("drop 2017", loos["2017"]["child_t"], False),
        ("drop 2018", loos["2018"]["child_t"], False),
        ("drop 2022", loos["2022"]["child_t"], False),
        ("post-Iyer (2022-26)", splits["post_iyer"]["child_t"], False),
    ]
    p_right = Panel(fig, (505, fig.body_top + 28, 245, 220), (-0.75, 1.9), (-0.5, len(sens) - 0.5))
    p_right.grid_x([0.0, 0.5, 1.0, 1.5], 1)
    p_right.vertical(0.0, "grid")
    p_right.vertical(base["q90_t"], "dip")
    p_right.head("StepM sensitivity (child t-stat)")
    bar_h = 16.0
    x0 = p_right.x(0.0)
    for i, (lbl, val, ok) in enumerate(sens):
        yc = p_right.y(len(sens) - 1 - i)
        xv = p_right.x(val)
        cls = "fc1" if ok else "fneutral"
        fig.bar(min(x0, xv), yc - bar_h / 2, max(abs(xv - x0), 1.5), bar_h, cls)
        fig.text(p_right.left - 8, yc + 4, lbl, "small", "end")
        tx = xv + 5 if val >= 0 else xv - 5
        anchor = "start" if val >= 0 else "end"
        fig.text(tx, yc + 4, f"{val:+.2f}", "small", anchor)
    fig.legend(bot + 40, [("fc1", "passes StepM (10% FWER)"), ("fneutral", "fails StepM")])
    fig.bottom = bot + 66
    return fig.render()


def risk_matched(lines: list[dict[str, Any]]) -> str:  # long-function: bootstrap & era comparison
    """Figure 3: paired Sharpe-difference bootstrap intervals and pre/post-Iyer Sharpe.

    Args:
        lines: Recorded rows from ``results.jsonl``.

    Returns:
        Rendered SVG markup.
    """
    boots = {(r["era"], r["pair"]): r for r in lines if r["kind"] == "bootstrap_sr"}
    bm = next(r for r in lines if r["kind"] == "bootstrap_sr_monthly")
    eras = {(r["era"], r["id"]): r for r in lines if r["kind"] == "era"}
    fig = Figure(
        [
            "Every Sharpe-difference interval crosses zero, and post-Iyer the rule",
            "trails both 1/N and its parent on Sharpe and drawdown at matched exposure",
        ],
        [
            "Left: paired circular block-bootstrap 95% intervals for annualized Sharpe difference",
            "(5,000 draws, 30-day blocks daily, 6-month blocks monthly). Right: annualized Sharpe",
            "over bills before and after Iyer (11 January 2022).",
        ],
        "Two-panel figure. Left panel shows five 95% bootstrap intervals for Sharpe difference; "
        "all cross zero with P(<=0) from 0.26 to 0.63. Right panel compares pre-Iyer and "
        "post-Iyer annualized Sharpe over bills for two-votes, parent, and monthly 1/N.",
    )
    items = [
        ("full (vs 1/N)", boots[("full", "two_votes_vs_bench")]),
        ("pre-Iyer (vs 1/N)", boots[("pre_iyer", "two_votes_vs_bench")]),
        ("post-Iyer (vs 1/N)", boots[("post_iyer", "two_votes_vs_bench")]),
        ("monthly (vs 1/N)", bm),
        ("full (vs parent)", boots[("full", "two_votes_vs_parent")]),
    ]
    p_left = Panel(fig, (124, fig.body_top + 28, 270, 215), (-0.85, 0.70), (-0.5, len(items) - 0.5))
    p_left.grid_x([-0.5, 0.0, 0.5], 1)
    p_left.vertical(0.0, "dip")
    p_left.head("annualized Sharpe diff (95% CI)")
    for i, (lbl, row) in enumerate(items):
        y = p_left.y(len(items) - 1 - i)
        x_lo, x_pt, x_hi = p_left.x(row["ci_lo"]), p_left.x(row["diff"]), p_left.x(row["ci_hi"])
        fig.marks.append(
            f'<line x1="{x_lo:.1f}" y1="{y:.1f}" x2="{x_hi:.1f}" y2="{y:.1f}" class="line sc1"/>'
        )
        fig.marks.append(f'<circle cx="{x_pt:.1f}" cy="{y:.1f}" r="3.5" class="fc1"/>')
        fig.text(p_left.left - 8, y + 4, lbl, "small", "end")
        fig.text(x_pt, y - 8, f"{row['diff']:+.2f} (p={row['p_le_zero']:.2f})", "small", "middle")

    # Right panel: pre-Iyer vs post-Iyer vs full Sharpe over bills.
    p_right = Panel(fig, (458, fig.body_top + 28, 290, 215), (-0.5, 2.5), (-0.1, 1.95))
    p_right.grid_y([0.0, 0.5, 1.0, 1.5], 1)
    p_right.horizontal(0.0, "dip")
    p_right.head("annualized Sharpe over bills by era")
    groups = (
        ("pre-Iyer", "pre_iyer"),
        ("post-Iyer", "post_iyer"),
        ("full sample", "full"),
    )
    bars = (("two_votes", "fc1", "two-votes"), ("parent", "fc3", "parent"), ("bench", "fc2", "1/N"))
    offsets = (-0.25, 0.0, 0.25)
    bw = p_right.x(0.22) - p_right.x(0.0)
    bot = p_right.top + p_right.height
    for k, (lbl, ekey) in enumerate(groups):
        for shift, (skey, cls, _) in zip(offsets, bars, strict=True):
            val = eras[(ekey, skey)]["sr_ann"]
            cx = p_right.x(k + shift)
            y0, yv = p_right.y(0.0), p_right.y(val)
            fig.bar(cx - bw / 2, min(y0, yv), bw, max(abs(yv - y0), 1.5), cls)
            fig.text(cx, yv - 4, f"{val:.2f}", "small", "middle")
        fig.text(p_right.x(k), bot + 16, lbl, "small", "middle")
    fig.legend(bot + 42, [(c, n) for _, c, n in bars])
    fig.bottom = bot + 68
    return fig.render()


FIGURES = {
    PAPER / "media" / f"{d.__name__}.svg": d for d in (wealth, stepm_stability, risk_matched)
}
