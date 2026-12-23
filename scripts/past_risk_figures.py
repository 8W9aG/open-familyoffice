"""The figures of the paper on ``eight-sources-past-risk`` (#3755).

``scripts/past_risk_study.py`` writes ``results.jsonl``.
``scripts/unit_paper_figures.py`` registers each figure here, so ``tests/test_paper_figures.py``
redraws them and fails if stale.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from eight_sources_figures import JOIN_ORDER, LABEL  # noqa: E402
from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "eight-sources-past-risk"
CYCLE = "10s"  # the loop of Figure 3's build-up
STAGES = (1, 2, 5, 10, 20, 37)  # the years of sizes that each stage of Figure 3 reaches
SPAN_NAMES = (
    ("full", "1990-2026"),
    ("1990-1999", "1990-1999"),
    ("2000-2015", "2000-2015"),
    ("2016-2026", "2016-2026"),
    ("all eight", "July 2021-2026"),
)


def _rows(lines: list[dict], kind: str, **keys: str) -> list[dict]:
    """The rows of one kind, with the given values.

    Args:
        lines: The rows of ``results.jsonl``.
        kind: The kind.
        keys: The values that a row must have.

    Returns:
        The rows, in order.
    """
    return [r for r in lines if r["kind"] == kind and all(r[k] == v for k, v in keys.items())]


def _month(month: str) -> int:
    """A month's count from year 0, so that two months can be subtracted.

    Args:
        month: The month, ``YYYY-MM``.

    Returns:
        The count.
    """
    return int(month[:4]) * 12 + int(month[5:])


def sizes(lines: list[dict]) -> str:  # long-function: eight small panels, built up by stage
    """Figure 3, animated: each member's size from the past over its size from the whole record.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    rows = {r["member"]: r for r in _rows(lines, "size")}
    first = {s: rows[s]["first"] / rows[s]["hindsight"] for s in JOIN_ORDER}
    fig = Figure(
        [
            f"A member's first size from its past was {min(first.values()):.1f} to "
            f"{max(first.values()):.1f} times the size that knew",
            "its whole record, and the sizes close in as the record grows",
        ],
        [
            "Each member's size from its past over its size from its whole record, at each "
            "month's end, on a log scale,",
            "by the years since its first size. The line at 1 is the size with hindsight.",
        ],
        "Eight small line charts of the ratio of two sizes. "
        + " ".join(
            f"{LABEL[s]}: first {first[s]:.2f} in {rows[s]['start'][:7]}, lowest "
            f"{rows[s]['low']:.2f}, highest {rows[s]['high']:.2f}, last "
            f"{rows[s]['last'] / rows[s]['hindsight']:.2f}."
            for s in JOIN_ORDER
        ),
    )
    lo = min(0.5, *(rows[s]["low"] for s in JOIN_ORDER)) * 0.95
    hi = max(2.0, *(rows[s]["high"] for s in JOIN_ORDER)) * 1.05
    starts = [80.0 * k / len(STAGES) for k in range(len(STAGES))]
    styles = [reveal(f"pr{k}", at, CYCLE) for k, at in enumerate(starts)]
    wide, tall = 148, 104
    for n, s in enumerate(JOIN_ORDER):
        left, top = 50 + (n % 4) * (wide + 22), fig.body_top + 26 + (n // 4) * (tall + 58)
        panel = Panel(fig, (left, top, wide, tall), (0, 36), (math.log10(lo), math.log10(hi)))
        panel.head(LABEL[s])
        panel.grid_x([0, 10, 20, 30], 0)
        for tick in (0.5, 1, 2, 4):
            if lo <= tick <= hi:
                y = panel.y(math.log10(tick))
                fig.line(left, y, left + wide, y, "dip" if tick == 1 else "grid")
                if n % 4 == 0:
                    fig.text(left - 6, y + 4, f"{tick:g}×", "small", "end")
        months = list(rows[s]["path"])
        xs = [(_month(m) - _month(months[0])) / 12 for m in months]
        ys = [math.log10(v) for v in rows[s]["path"].values()]
        before = 0.0
        for k, end in enumerate(STAGES):
            # Start each stage at the month before, so that the curves join.
            idx = [i for i, x in enumerate(xs) if before <= x < end]
            before = end
            if not idx:
                continue
            idx = ([idx[0] - 1] if idx[0] else []) + idx
            fig.marks.append(f'<g class="pr{k}">')
            panel.curve([xs[i] for i in idx], [ys[i] for i in idx], "line sc1")
            fig.marks.append("</g>")
    below = fig.body_top + 26 + 2 * tall + 58
    fig.text(50, below + 34, "years since the member's first size", "small")
    for (cls, css), end in zip(counter("prn", starts, CYCLE), STAGES, strict=True):
        styles.append(css)
        said = "all years" if end == STAGES[-1] else f"the first {end} year{'s' * (end > 1)}"
        fig.marks.append(f'<g class="{cls}">')
        fig.text(50, below + 56, f"shown: {said}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.bottom = below + 70
    return fig.render()


def split(lines: list[dict]) -> str:  # long-function: paired bars by span, with alt text
    """Figure 2: the warm-up's part and the sizes' part of the gap, by span.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    rows = {r["span"]: r for r in _rows(lines, "split", freq="daily")}
    full = rows["full"]
    fig = Figure(
        [
            f"The sizes' hindsight is worth {full['sizes']:.2f} of Sharpe ratio, and the "
            f"warm-up year",
            f"costs another {full['warm_up']:.2f}",
        ],
        [
            "The daily Sharpe ratio with the parent's sizes less that with sizes from the past, "
            "by span, in two parts.",
            "Each part is the mean of two orders: taking the warm-up out first, or the sizes.",
        ],
        "Grouped horizontal bars, two a span. "
        + " ".join(
            f"{name}: warm-up {rows[s]['warm_up']:+.3f}, sizes {rows[s]['sizes']:+.3f}, "
            f"gap {rows[s]['gap']:+.3f}."
            for s, name in SPAN_NAMES
        ),
    )
    # The axis holds a negative part too, so that a later rerun can't draw outside the panel.
    every = [rows[s][k] for s, _ in SPAN_NAMES for k in ("warm_up", "sizes")]
    low, high = min(-0.05, *every) - 0.02, max(0.2, *every) + 0.06
    step = 44
    panel = Panel(fig, (150, fig.body_top + 14, 480, step * len(SPAN_NAMES)), (low, high), (0, 1))
    panel.grid_x([t / 10 for t in range(math.ceil(low * 10), math.floor(high * 10) + 1)], 1)
    panel.vertical(0.0, "dip")
    panel.x_title("part of the gap in the Sharpe ratio")
    for i, (span, name) in enumerate(SPAN_NAMES):
        y = panel.top + step * i
        fig.text(panel.left - 10, y + 25, name, "small", "end")
        for k, (key, cls) in enumerate((("warm_up", "fc1"), ("sizes", "fc2"))):
            value = rows[span][key]
            at = y + 5 + 17 * k
            fig.bar(panel.x(min(value, 0)), at, abs(panel.x(value) - panel.x(0)), 14, cls)
            fig.text(panel.x(max(value, 0)) + 6, at + 11, f"{value:+.2f}", "small")
    below = panel.top + panel.height
    fig.legend(below + 52, [("fc1", "warm-up year (upper bar)"), ("fc2", "sizes (lower bar)")])
    fig.bottom = below + 60
    return fig.render()


def swaps(lines: list[dict]) -> str:
    """Figure 4: the fall when one member is sized from its past, by member, on the full run.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    # Rounding first, and adding 0, stops a label of -0.000.
    change = {r["member"]: round(-r["change"]["full"], 3) + 0.0
              for r in _rows(lines, "swap", rule="past")}  # fmt: skip
    order = sorted(change, key=lambda s: -change[s])
    top, total = order[:2], sum(change.values())
    fig = Figure(
        [
            f"{LABEL[top[0]].capitalize()} and {LABEL[top[1]]} give "
            f"{(change[top[0]] + change[top[1]]) / total * 100:.0f}% of the fall when one "
            "member",
            "at a time is sized from its past",
        ],
        [
            "The fall in the pool's daily Sharpe ratio over the full run when one member is "
            "sized from its past only,",
            "with its warm-up year, and the other seven keep the parent's sizes.",
        ],
        "Horizontal bars, one a member: "
        + "; ".join(f"{LABEL[s]} {change[s]:+.3f}" for s in order)
        + f". They sum to {total:.3f}.",
    )
    low, high = min(0.0, *change.values()) - 0.01, max(change.values()) + 0.02
    panel = Panel(fig, (170, fig.body_top + 14, 440, 26 * len(order)), (low, high), (0, 1))
    ticks = range(math.ceil(low * 50), math.floor(high * 50) + 1)
    panel.grid_x([t / 50 for t in ticks], 2)
    panel.vertical(0.0, "dip")
    panel.x_title("fall in the pool's Sharpe ratio")
    for i, s in enumerate(order):
        y, value = panel.top + 26 * i, change[s]
        fig.text(panel.left - 8, y + 16, LABEL[s], "small", "end")
        fig.bar(panel.x(min(value, 0)), y + 5, abs(panel.x(value) - panel.x(0)), 15, "fc1")
        fig.text(panel.x(max(value, 0)) + 6, y + 16, f"{value:+.3f}", "small")
    fig.bottom = panel.top + panel.height + 40
    return fig.render()


def wealth(lines: list[dict]) -> str:  # long-function: two panels, growth and fall from peak
    """Figure 1: growth of 1 and fall from the peak, of the portfolio, its parent and bills.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    months, end = _rows(lines, "path"), _rows(lines, "path")[-1]
    series = (
        ("past", "line sc1", "fc1", "sizes from the past"),
        ("hindsight", "line sc2", "fc2", "the parent's sizes"),
        ("bills", "line sneutral", "fneutral", "bills"),
    )
    deep = {k: -min(m[f"{k} fall"] for m in months) * 100 for k in ("past", "hindsight")}
    fig = Figure(
        [
            f"With sizes from the past, 1 grew to {end['past']:.1f}, and to "
            f"{end['hindsight']:.1f} with the parent's sizes;",
            f"the worst month-end falls were {deep['past']:.1f}% and {deep['hindsight']:.1f}%",
        ],
        [
            "Month-end growth of 1 on a log scale (top) and fall from peak in percent (bottom), "
            "net of costs and before UK tax,",
            "October 1990 to December 2026. Both pools hold the same eight members.",
        ],
        f"Two stacked line charts. Wealth ends at {end['past']:.2f} with sizes from the past, "
        f"{end['hindsight']:.2f} with the parent's sizes and {end['bills']:.2f} in bills. The "
        f"largest month-end falls are {deep['past']:.1f}% and {deep['hindsight']:.1f}%.",
    )
    xs = [_month(m["month"]) / 12 for m in months]
    across = (xs[0] - 0.3, xs[-1] + 0.3)
    ceiling = math.log10(max(m["hindsight"] for m in months) * 1.15)
    top = Panel(fig, (64, fig.body_top + 22, 600, 175), across, (-0.05, ceiling))
    low = Panel(fig, (64, top.top + top.height + 44, 600, 100), across, (-11, 1))
    for panel in (top, low):
        panel.grid_x([1990, 1995, 2000, 2005, 2010, 2015, 2020, 2025], 0)
    for tick in (1, 2, 5, 10, 20):
        y = top.y(math.log10(tick))
        fig.line(top.left, y, top.left + top.width, y, "grid")
        fig.text(top.left - 7, y + 4, str(tick), "small", "end")
    top.head("growth of 1 (log scale)")
    low.grid_y([-10, -5, 0], 0)
    low.head("fall from peak, %")
    # Bills never fall, so they have no line in the lower panel.
    for key, cls, _, _ in series:
        top.curve(xs, [math.log10(m[key]) for m in months], cls)
        if key != "bills":
            low.curve(xs, [m[f"{key} fall"] * 100 for m in months], cls)
    below = low.top + low.height
    fig.legend(below + 46, [(c, n) for _, _, c, n in series])
    fig.bottom = below + 66
    return fig.render()


FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (wealth, split, sizes, swaps)}
