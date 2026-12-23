"""The figures of the paper on ``eight-sources-equal-risk`` (#3608).

``scripts/eight_sources_study.py`` writes ``results.jsonl``.
``scripts/unit_paper_figures.py`` registers each figure here, so ``tests/test_paper_figures.py``
redraws them and fails if stale.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from eight_sources_study import (  # noqa: E402
    CREDIT,
    CRYPTO,
    FOMC,
    FOOTBALL,
    FUTURES,
    GOLD,
    KALSHI,
    MEMBERS,
    PAPER,
    QUALITY,
)
from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

CYCLE = "10s"  # the loop of Figure 1's build-up
LABEL = {
    CREDIT: "high-yield bonds",
    FOMC: "Fed days",
    FUTURES: "diversified futures",
    GOLD: "gold",
    FOOTBALL: "football bets",
    QUALITY: "company quality",
    CRYPTO: "crypto timing",
    KALSHI: "prediction markets",
}
JOIN_ORDER = (CREDIT, FOMC, FUTURES, GOLD, FOOTBALL, QUALITY, CRYPTO, KALSHI)
WEALTH_SERIES = (
    ("eq", "line sc1", "fc1", "the pool"),
    ("credit", "line sc2", "fc2", "high-yield member alone"),
    ("bills", "line sneutral", "fneutral", "bills"),
)
MEASURES = (
    ("daily", "record's daily ratio"),
    ("monthly", "monthly ratio"),
    ("ex_ante", "sizes from the past only (monthly)"),
    ("lo", "monthly, Lo's correction"),
    ("best", "best member (monthly)"),
)
SPAN_NAMES = (("full", "1990-2026"), ("2016-2026", "2016-2026"), ("all eight", "July 2021-2026"))


def _year(month: str) -> float:
    """Convert ``YYYY-MM`` to a decimal year at the month's middle.

    Args:
        month: The month, ``YYYY-MM``.

    Returns:
        The decimal year.
    """
    return int(month[:4]) + (int(month[5:]) - 0.5) / 12.0


def wealth(lines: list[dict]) -> str:  # long-function: two-panel animated wealth and drawdown chart
    """Figure 1, animated: growth of 1 and fall from peak, built up as each source joins.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    months = [r for r in lines if r["kind"] == "path"]
    first = next(r for r in lines if r["kind"] == "record")["first_trade"]
    xs = [_year(m["month"]) for m in months]
    end = months[-1]
    dd = {k: -min(m[f"{k}_dd"] for m in months) * 100 for k, *_ in WEALTH_SERIES}
    fig = Figure(
        [
            f"The pool grew 1 to {end['eq']:.1f} as the sources joined one by one, and its "
            f"worst month-end fall",
            f"was {dd['eq']:.1f}%, against {dd['credit']:.1f}% for its first member alone",
        ],
        [
            "Month-end growth of 1 on a log scale (top) and fall from peak in percent "
            "(bottom), net of costs and before UK tax,",
            "October 1990 to December 2026. Each stage starts when one more source first trades.",
        ],
        f"Two stacked line charts from October 1990 to December 2026. Wealth ends at "
        f"{end['eq']:.2f} for the pool, {end['credit']:.2f} for the high-yield member alone "
        f"and {end['bills']:.2f} for bills. The largest month-end falls are {dd['eq']:.1f}% "
        f"for the pool and {dd['credit']:.1f}% for the high-yield member. The sources join "
        "in this order: " + ", ".join(f"{LABEL[s]} ({first[s][:7]})" for s in JOIN_ORDER) + ".",
    )
    lo_x, hi_x = xs[0] - 0.3, xs[-1] + 0.3
    top = math.log10(max(m["eq"] for m in months) * 1.15)
    p_top = Panel(fig, (64, fig.body_top + 22, 600, 175), (lo_x, hi_x), (-0.05, top))
    p_bot = Panel(fig, (64, p_top.top + p_top.height + 44, 600, 110), (lo_x, hi_x), (-11, 1))
    bounds = [_year(first[s][:7]) for s in JOIN_ORDER] + [hi_x]
    for panel in (p_top, p_bot):
        panel.grid_x([1990, 1995, 2000, 2005, 2010, 2015, 2020, 2025], 0)
        for year in bounds[1:-1]:
            panel.vertical(year, "dip")
    for tick in (1, 2, 5, 10, 20):
        y = p_top.y(math.log10(tick))
        fig.line(p_top.left, y, p_top.left + p_top.width, y, "grid")
        fig.text(p_top.left - 7, y + 4, str(tick), "small", "end")
    p_top.head("growth of 1 (log scale)")
    p_bot.grid_y([-10, -5, 0], 0)
    p_bot.head("fall from peak, %")
    starts = [100.0 * k / len(JOIN_ORDER) * 0.8 for k in range(len(JOIN_ORDER))]
    styles = [reveal(f"ew{k}", at, CYCLE) for k, at in enumerate(starts)]
    for k, (lo, hi) in enumerate(zip(bounds, bounds[1:], strict=False)):
        # Start each stage at the month before, so that the curves join.
        idx = [i for i, x in enumerate(xs) if lo <= x < hi]
        if not idx:
            continue
        idx = ([idx[0] - 1] if idx[0] > 0 else []) + idx
        fig.marks.append(f'<g class="ew{k}">')
        for key, cls, _, _ in WEALTH_SERIES:
            p_top.curve([xs[i] for i in idx], [math.log10(months[i][key]) for i in idx], cls)
            if key != "bills":
                p_bot.curve([xs[i] for i in idx], [months[i][f"{key}_dd"] * 100 for i in idx],
                            cls)  # fmt: skip
        fig.marks.append("</g>")
    below = p_bot.top + p_bot.height
    for k, ((cls, css), source) in enumerate(zip(counter("ewn", starts, CYCLE), JOIN_ORDER,
                                                 strict=True)):  # fmt: skip
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(p_bot.left, below + 36,
                 f"sources trading: {k + 1} of 8 (from {first[source][:7]}: {LABEL[source]})",
                 "head")  # fmt: skip
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.legend(below + 60, [(c, n) for _, _, c, n in WEALTH_SERIES])
    fig.bottom = below + 80
    return fig.render()


def shares(lines: list[dict]) -> str:  # long-function: two panels of paired bars, with alt text
    """Figure 2: each member's share of the pool's risk beside its share of the return.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    rows = {r["span"]: r for r in lines if r["kind"] == "shares"}
    late, eight = rows["2016-2026"], rows["all eight"]
    fig = Figure(
        [
            f"Each source carries between {min(late['risk'].values()) * 100:.0f}% and "
            f"{max(late['risk'].values()) * 100:.0f}% of the risk, but crypto gives "
            f"{late['return'][CRYPTO] * 100:.0f}% of the",
            "return from 2016, and high-yield bonds and futures lose money from July 2021",
        ],
        [
            "Each member's share of the rebuilt pool's daily risk (upper bar) and of its mean "
            "excess return (lower bar), in percent.",
            "The risk shares sum to 100%. Left: 2016-2026. Right: July 2021-2026, with all "
            "eight trading.",
        ],
        "Two panels of paired horizontal bars, one pair a member. "
        + " ".join(
            f"{name}: "
            + "; ".join(f"{LABEL[s]} risk {row['risk'][s] * 100:.0f}%, return "
                        f"{row['return'][s] * 100:.0f}%" for s in MEMBERS)
            + "."
            for name, row in (("2016-2026", late), ("July 2021-2026", eight))
        ),
    )  # fmt: skip
    step = 30
    box = (-20, 50), (0, 1)
    p_left = Panel(fig, (170, fig.body_top + 34, 250, step * len(MEMBERS)), *box)
    p_right = Panel(fig, (480, fig.body_top + 34, 250, step * len(MEMBERS)), *box)
    for panel, row, head in ((p_left, late, "2016-2026"), (p_right, eight, "July 2021-2026")):
        panel.grid_x([-20, 0, 20, 40], 0)
        panel.vertical(0.0, "dip")
        panel.head(head)
        panel.x_title("share, %")
        for i, s in enumerate(MEMBERS):
            y = panel.top + step * i
            risk, ret = row["risk"][s] * 100, row["return"][s] * 100
            fig.bar(panel.x(min(risk, 0)), y + 4, abs(panel.x(risk) - panel.x(0)), 10, "fc1")
            fig.bar(panel.x(min(ret, 0)), y + 15, abs(panel.x(ret) - panel.x(0)), 10, "fneutral")
            if panel is p_left:
                fig.text(panel.left - 8, y + 18, LABEL[s], "small", "end")
    entries = [("fc1", "share of risk"), ("fneutral", "share of mean return")]
    fig.legend(p_left.top + p_left.height + 52, entries)
    fig.bottom = p_left.top + p_left.height + 60
    return fig.render()


def measures(lines: list[dict]) -> str:  # long-function: one dot row per measure and span
    """Figure 3: the pool's Sharpe ratio under each measure, beside its best member's.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    spans = {(r["freq"], r["span"]): r for r in lines if r["kind"] == "span"}
    smooth = next(r for r in lines if r["kind"] == "smoothing")
    best = {r["span"]: r["best"] for r in lines if r["kind"] == "versus"}

    def value(measure: str, span: str) -> float:
        """The Sharpe ratio of one measure on one span.

        Args:
            measure: A measure of :data:`MEASURES`.
            span: A span of :data:`SPAN_NAMES`.

        Returns:
            The annual Sharpe ratio.
        """
        if measure == "daily":
            return spans[("daily", span)]["series"]["eq"]["sharpe"]
        if measure == "monthly":
            return spans[("monthly", span)]["series"]["eq"]["sharpe"]
        if measure == "ex_ante":
            return spans[("monthly", span)]["series"]["ex_ante"]["sharpe"]
        if measure == "lo":
            return smooth[span]["eq"]["lo"]
        name = best[span]
        return spans[("monthly", span)]["series"][name]["sharpe"]

    full = {m: value(m, "full") for m, _ in MEASURES}
    fig = Figure(
        [
            f"The record's Sharpe ratio of {full['daily']:.2f} falls to {full['monthly']:.2f} "
            f"on months, {full['ex_ante']:.2f} with sizes from",
            f"the past only, and {full['lo']:.2f} once the months' autocorrelation is "
            "counted",
        ],
        [
            "The pool's Sharpe ratio over bills under four measures, on three spans, and that "
            "of the member with",
            "the highest daily ratio on each span. Lo's correction reads 11 monthly "
            "autocorrelations.",
        ],
        "A dot chart with one row a measure and one column of dots a span. "
        + " ".join(
            f"{name}: "
            + "; ".join(f"{label} {value(m, span):.2f}" for m, label in MEASURES)
            + "."
            for span, name in SPAN_NAMES
        ),
    )  # fmt: skip
    panel = Panel(fig, (260, fig.body_top + 30, 440, 30 * len(MEASURES)), (0, 2),
                  (-0.5, len(MEASURES) - 0.5))  # fmt: skip
    panel.grid_x([0, 0.5, 1.0, 1.5, 2.0], 1)
    panel.x_title("Sharpe ratio over bills, a year")
    marks = (("fc1", 4.5), ("fc2", 4.5), ("fc3", 4.5))
    for i, (m, label) in enumerate(MEASURES):
        y = panel.y(len(MEASURES) - 1 - i)
        fig.text(panel.left - 10, y + 4, label, "small", "end")
        fig.line(panel.left, y, panel.left + panel.width, y, "grid")
        for (span, _), (cls, radius) in zip(SPAN_NAMES, marks, strict=True):
            fig.dot(panel.x(value(m, span)), y, radius, f"{cls} ring")
    fig.legend(panel.top + panel.height + 52, [(c, n) for (_, n), (c, _) in
                                                zip(SPAN_NAMES, marks, strict=True)])  # fmt: skip
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


def covid(lines: list[dict]) -> str:
    """Figure 4: each member's part of the pool's fall from 17 February to 23 March 2020.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    row = next(r for r in lines if r["kind"] == "window" and r["name"] == "covid")
    order = sorted(MEMBERS, key=lambda s: row["parts"][s])
    fig = Figure(
        [
            f"In the crash of 2020 the pool fell {abs(row['eq_over_bills_low']) * 100:.1f}% "
            "against bills at worst, and three members",
            "that hold stocks or crypto gave almost all of it",
        ],
        [
            f"Each member's part of the pool's return over bills from {row['first']} to "
            f"{row['last']}, in percent: its size times",
            "its excess return alone, summed by day. The label gives the member's own return "
            "over the window.",
        ],
        f"Horizontal bar chart of each member's part of the pool's return from {row['first']} "
        f"to {row['last']}: "
        + "; ".join(f"{LABEL[s]} {row['parts'][s] * 100:+.2f}% (alone "
                    f"{row['alone'][s] * 100:+.1f}%)" for s in order)
        + f". The pool returned {row['eq'] * 100:+.1f}% over the window.",
    )  # fmt: skip
    panel = Panel(fig, (190, fig.body_top + 24, 400, 26 * len(order)), (-3, 0.5), (0, 1))
    panel.grid_x([-3, -2, -1, 0], 0)
    panel.vertical(0.0, "dip")
    panel.x_title("part of the pool's return over bills, %")
    for i, s in enumerate(order):
        y = panel.top + 26 * i
        value = row["parts"][s] * 100
        fig.text(panel.left - 8, y + 16, LABEL[s], "small", "end")
        cls = "fc1" if value < -0.5 else "fneutral"
        fig.bar(panel.x(min(value, 0.0)), y + 5, abs(panel.x(value) - panel.x(0.0)), 15, cls)
        fig.text(panel.x(0.0) + 8, y + 16,
                 f"{value:+.2f}  (alone {row['alone'][s] * 100:+.1f}%)", "small")  # fmt: skip
    fig.bottom = panel.top + panel.height + 30
    return fig.render()


FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (wealth, shares, measures, covid)}
