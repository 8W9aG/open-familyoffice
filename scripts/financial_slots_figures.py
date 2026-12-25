"""The figures of the paper on ``futures-dual-ma-trend-financial-slots`` (#4179), from its results.

``scripts/financial_slots_study.py`` writes the results. ``scripts/paper_figures.py``
registers each figure here, so its test draws them again and fails if a file differs from the
results.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel, columns  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "futures-dual-ma-trend-financial-slots"
CYCLE = "9s"  # the animated figure's loop
# Each book of Figure 1: its key in the results, its line, its legend's dot and its name.
ENDS = {"rule": "rule", "held": "held", "matched": "scaled"}  # each line's name at its end
BOOKS = (("rule", "line sc1", "fc1", "the rule"),
         ("held", "line sc2", "fc2", "always held"),
         ("matched", "line sc3", "fc3", "held, scaled to the rule's volatility"))  # fmt: skip
STEPS = (2001, 2009, 2017, 2027)  # the years at which the animation adds the next part
NAMES = ("2001-2008", "2009-2016", "2017-2026")  # each part's period


def _line(lines: list[dict], kind: str, **keys: object) -> dict:
    """The first line of a kind whose fields have the given values.

    Args:
        lines: The paper's results.
        kind: The kind.
        **keys: The fields and their values.
    """
    return next(r for r in lines if r["kind"] == kind and all(r[k] == v for k, v in keys.items()))


def _year(month: str) -> float:
    """The middle of a month, as a year with a fraction.

    Args:
        month: The month, as ``YYYY-MM``.
    """
    return int(month[:4]) + (int(month[5:]) - 0.5) / 12


def _parts(fig: Figure, panel: Panel, months: list[dict], label: tuple[float, float]) -> None:
    """Draw the lines of Figure 1 one period at a time, with the name of each period.

    Args:
        fig: The figure.
        panel: The panel, with years on its x axis.
        months: The ``path`` lines of the results, with the log of each book's growth.
        label: The left and the baseline of the period's name.
    """
    xs = [_year(m["month"]) for m in months]
    starts = [100 * k / len(NAMES) * 0.8 for k in range(len(NAMES))]
    styles = [reveal(f"g{k}", at, CYCLE) for k, at in enumerate(starts)]
    for k, (low, high) in enumerate(zip(STEPS, STEPS[1:], strict=False)):
        # Each part starts at the last month of the part before, so the lines have no gap.
        idx = [i for i, x in enumerate(xs) if low <= x < high]
        idx = ([idx[0] - 1] if idx[0] else []) + idx
        fig.marks.append(f'<g class="g{k}">')
        for key, cls, _, _ in BOOKS:
            panel.curve([xs[i] for i in idx], [months[i][key] for i in idx], cls)
            if high == STEPS[-1]:
                fig.text(panel.left + panel.width + 6, panel.y(months[-1][key]) + 4,
                         f"{ENDS[key]} {math.exp(months[-1][key]):.2f}", "small")  # fmt: skip
        fig.marks.append("</g>")
    for (cls, css), name in zip(counter("gc", starts, CYCLE), NAMES, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(*label, f"adding: {name}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)


def growth(lines: list[dict]) -> str:
    """Figure 1, animated: the growth of 1 in the rule and in the contracts always held.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    months = [r for r in lines if r["kind"] == "path"]
    end = months[-1]
    fall = {b: _line(lines, "book", book=b, net=True, period="all")["max drawdown"]
            for b, _, _, _ in BOOKS}  # fmt: skip
    fig = Figure(
        [f"The same contracts always held end higher than the rule, {end['held']:.2f} against "
         f"{end['rule']:.2f},",
         f"but their largest fall is {fall['held']:.0%} against {fall['rule']:.0%}"],
        ["The growth of 1 from June 2001 at each month end, net of costs, on a log scale. The "
         "third line holds the same",
         "contracts at the rule's volatility, with the rest of the book in Treasury bills"],
        f"Three rising lines from 2001 to late 2026. The rule ends at {end['rule']:.2f}, the "
        f"contracts always held at {end['held']:.2f}, and the same contracts at the rule's "
        f"volatility at {end['matched']:.2f}. The always-held line falls most in 2008 and in "
        f"2022, when the rule falls much less.",
    )  # fmt: skip
    (panel,) = columns(fig, 1, 60, fig.body_top + 24, 290, (2001.3, 2027.1), (-0.12, 1.85),
                       right=90)  # fmt: skip
    ticks = (1, 1.5, 2, 3, 4, 6)
    logs = [dict(m) | {k: math.log(m[k]) for k, _, _, _ in BOOKS} for m in months]
    for tick in ticks:
        panel.horizontal(math.log(tick), "grid")
        fig.text(panel.left - 7, panel.y(math.log(tick)) + 4, f"{tick:g}", "small", "end")
    panel.grid_x([2002, 2006, 2010, 2014, 2018, 2022, 2026], 0)
    panel.head("growth of 1, log scale")
    below = panel.top + panel.height
    _parts(fig, panel, logs, (panel.left, below + 40))
    fig.legend(below + 66, [(dot, name) for _, _, dot, name in BOOKS])
    fig.bottom += 50
    return fig.render()


def _bars(panel: Panel, bins: list[list[float]], width: float, style: str,
          outline: bool = False) -> None:  # fmt: skip
    """Draw a histogram.

    Args:
        panel: The panel.
        bins: Each bin's lower edge and its count.
        width: The width of a bin.
        style: The class of the bars, or of the line around them.
        outline: True to draw only the line around the bars.
    """
    if outline:
        points = [(panel.x(bins[0][0]), panel.y(0))]
        for low, n in bins:
            points += [(panel.x(low), panel.y(n)), (panel.x(low + width), panel.y(n))]
        panel.figure.path([*points, (panel.x(bins[-1][0] + width), panel.y(0))], style)
        return
    for low, n in bins:
        left, right = panel.x(low), panel.x(low + width)
        panel.figure.bar(left, panel.y(n), right - left - 1, panel.y(0) - panel.y(n), style)


def _mark(panel: Panel, value: float, style: str, label: str, y: float, side: str = "end") -> None:
    """Draw a vertical line at a value, with its label.

    Args:
        panel: The panel.
        value: The value.
        style: The line's class.
        label: The label.
        y: How far the label is below the panel's top, in pixels.
        side: ``end`` for a label left of the line, ``start`` for one right of it.
    """
    panel.vertical(value, style)
    x = panel.x(value) + (4 if side == "start" else -4)
    panel.figure.text(x, panel.top + y, label, "small", side)


def _pair(fig: Figure, height: float, left: tuple[tuple[float, float], float],
          right: tuple[tuple[float, float], float]) -> tuple[Panel, Panel]:  # fmt: skip
    """Two panels side by side, each with its own ranges.

    Args:
        fig: The figure.
        height: The panels' height.
        left: The left panel's x range and its largest count.
        right: The same for the right panel.
    """
    spots = columns(fig, 2, 30, fig.body_top + 24, height, (0, 1), (0, 1), gap=40)
    made = [Panel(fig, (p.left, p.top, p.width, p.height), x, (0, top * 1.12))
            for p, (x, top) in zip(spots, (left, right), strict=True)]  # fmt: skip
    return made[0], made[1]


def sets(lines: list[dict]) -> str:
    """Figure 2: every set of six contracts, by its Sharpe ratio and by its lead over holding.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    s = _line(lines, "sets")
    rule, held, lead = s["sharpe"], s["held"], s["lead"]
    fig = Figure(
        [f"Only {rule['at or above']:.1%} of the {s['sets']:,} sets of six futures did as well "
         f"as the chosen six under the rule,",
         f"but {lead['at or above']:.0%} of the sets gained as much over holding"],
        ["Left: the Sharpe ratio, net of costs, of every set of six of 21 futures. Bars: "
         "under the rule. Line: always held.",
         "Right: the first less the second, for each set. The upright lines mark the chosen six"],
        f"Two histograms. Left, the sets under the rule centre near {rule['median']:.2f} and the "
        f"sets always held near {held['median']:.2f}. The chosen six are far in the right tail "
        f"of both, at {rule['chosen']:.2f} and {held['chosen']:.2f}. Right, the differences "
        f"centre near {lead['median']:.2f}, and the chosen six are near the middle, at "
        f"{lead['chosen']:.2f}.",
    )  # fmt: skip
    left, right = _pair(fig, 230, ((-0.4, 1.0), max(n for _, n in s["bins"])),
                        ((-0.35, 0.45), max(n for _, n in s["lead bins"])))  # fmt: skip
    left.grid_x([-0.2, 0.0, 0.2, 0.4, 0.6, 0.8], 1)
    left.head("sets by Sharpe ratio")
    _bars(left, s["bins"], s["bin"], "fc1")
    _bars(left, s["held bins"], s["bin"], "line sc2", outline=True)
    _mark(left, rule["chosen"], "line sc1", f"rule {rule['chosen']:.2f}", 12, "start")
    _mark(left, held["chosen"], "line sc2", f"held {held['chosen']:.2f}", 28)
    left.x_title("Sharpe ratio over bills, a year")
    right.grid_x([-0.2, 0.0, 0.2, 0.4], 1)
    right.head("sets by the rule's lead over holding")
    _bars(right, s["lead bins"], s["bin"], "fneutral")
    _mark(right, lead["chosen"], "line sc1", f"chosen six {lead['chosen']:+.2f}", 12, "start")
    right.x_title("Sharpe ratio, rule less always held")
    fig.legend(left.top + left.height + 58, [("fc1", "under the rule"), ("fc2", "always held"),
                                             ("fneutral", "difference")])  # fmt: skip
    fig.bottom += 42
    return fig.render()


def timing(lines: list[dict]) -> str:
    """Figure 3: the rule against the same days held at random times.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    s = _line(lines, "shift", together=False)
    ratio, fall = s["sharpe"], s["drawdown"]
    falls = [[100 * low, n] for low, n in s["fall bins"]]
    fig = Figure(
        [f"At random times the same exposure had a Sharpe ratio as high in {ratio['p']:.0%} of "
         f"draws,",
         f"and a drawdown as small in {fall['p']:.1%} of them"],
        [f"Each of {s['draws']:,} draws moves each contract's days held by a random number of "
         "days, which keeps the number of days",
         "and the lengths of the spells. All books are before costs. The upright lines mark the "
         "rule"],
        f"Two histograms of random timing. Left, the Sharpe ratio centres near "
        f"{ratio['mean']:.2f}, and the rule is in the right tail at {ratio['rule']:.2f}. Right, "
        f"the maximum drawdown centres near {fall['mean']:.0%}, and the rule is at the left "
        f"edge at {fall['rule']:.1%}.",
    )  # fmt: skip
    left, right = _pair(fig, 220, ((0.35, 1.35), max(n for _, n in s["bins"])),
                        ((4, 27), max(n for _, n in falls)))  # fmt: skip
    left.grid_x([0.4, 0.6, 0.8, 1.0, 1.2], 1)
    left.head("Sharpe ratio over bills, a year")
    _bars(left, s["bins"], s["bin"], "fneutral")
    _mark(left, ratio["rule"], "line sc1", f"the rule {ratio['rule']:.2f}", 12, "start")
    right.grid_x([5, 10, 15, 20, 25], 0)
    right.head("maximum drawdown, %")
    _bars(right, falls, 100 * s["fall bin"], "fneutral")
    _mark(right, 100 * fall["rule"], "line sc1", f"the rule {100 * fall['rule']:.1f}", 12)
    fig.legend(left.top + left.height + 46, [("fneutral", "random timing"), ("fc1", "the rule")])
    fig.bottom += 30
    return fig.render()


FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (growth, sets, timing)}
