"""The figures of the paper on the strategy ``pre-fomc-drift-overlay`` (#1856).

``scripts/paper_figures.py`` registers each figure, so ``tests/test_paper_figures.py``
checks that every SVG matches ``papers/pre-fomc-drift-overlay/results.jsonl``.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cryptovol_figures import _year  # noqa: E402
from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

OVERLAY = Path(__file__).resolve().parents[1] / "papers" / "pre-fomc-drift-overlay"
CYCLE = "12s"  # the animated figure's loop
HOLD = 85.0  # the share of the loop, in percent, when the last year shows; the rest holds it
SPLIT = "2011-03-31"  # the end of the source's sample
BIN = 0.01  # the width of the null histogram's bins, in Sharpe-ratio units
PERIODS = ("2000-2011", "2011-2015", "2016-2020", "2021-2026")  # the bars of Figure 3


def _line(lines: list[dict[str, Any]], experiment: str, **match: str) -> dict[str, Any]:
    """The first line of an experiment whose fields match.

    Args:
        lines: The paper's results.
        experiment: The experiment's name.
        **match: Fields that the line must have, with their values.

    Returns:
        The line.
    """
    return next(x for x in lines if x["experiment"] == experiment
                and all(x.get(k) == v for k, v in match.items()))  # fmt: skip


def summed(rows: list[list[Any]]) -> list[tuple[str, float]]:
    """The running sum of the eves' net addition, one point for each eve.

    Args:
        rows: The eves' rows: day, SPY's return, the extra unit's, and the net addition.

    Returns:
        (day, the sum to that eve, in percent) for each eve.
    """
    out, total = [], 0.0
    for row in rows:
        total += row[3]
        out.append((row[0], total * 100))
    return out


def _build_up(fig: Figure, panel: Panel, pts: list[tuple[str, float]]) -> None:
    """Draw the step line one year to a group, and the motion that shows each year in turn.

    Args:
        fig: The figure.
        panel: The panel.
        pts: The summed points (:func:`summed`).
    """
    years = list(range(int(pts[0][0][:4]), int(pts[-1][0][:4]) + 1))
    starts = [HOLD * i / len(years) for i in range(len(years))]
    styles = [reveal(f"y{i}", at, CYCLE) for i, at in enumerate(starts)]
    prev = (_year(pts[0][0]), 0.0)
    for i, year in enumerate(years):
        fig.marks.append(f'<g class="y{i}">')
        step = [prev]
        # Each eve is a flat run to its day, then a jump to its new sum.
        for day, total in (p for p in pts if int(p[0][:4]) == year):
            step += [(_year(day), prev[1]), (_year(day), total)]
            prev = (_year(day), total)
        fig.path([(panel.x(x), panel.y(y)) for x, y in step], "line sc1")
        fig.marks.append("</g>")
    for (cls, css), year in zip(counter("n", starts, CYCLE), years, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left + 8, panel.top + 14, f"to the end of {year}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)


def _marks(fig: Figure, panel: Panel, rule: float, near: dict[str, Any]) -> None:
    """Draw a labelled line at the rule's ratio, at SPY at 1's, and at the neighbours'.

    Args:
        fig: The figure.
        panel: The histogram's panel.
        rule: The rule's ratio.
        near: The neighbours' line of the results.
    """
    marks = ((rule, "sc1", f"Eves {rule:.2f}"), (near["base"], "sneutral", "SPY at 1"),
             (near["shifts"]["-1"], "sc2", "Day before"),
             (near["shifts"]["1"], "sc3", "Day after"))  # fmt: skip
    for n, (value, cls, label) in enumerate(marks):
        panel.vertical(value, f"line {cls}")
        # The ratio of SPY at 1 is close to the day before's, so its label goes to the left.
        left = cls == "sneutral"
        fig.text(panel.x(value) + (-4 if left else 4), panel.top + 14 + 13 * n, label, "small",
                 "end" if left else "start")  # fmt: skip


def eves(lines: list[dict[str, Any]]) -> str:
    """Figure 1, animated: the eves' summed net addition to SPY at 1, eve by eve.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = _line(lines, "eve_days")["rows"]
    pts = summed(rows)
    spans = {x["window"]: x for x in lines if x["experiment"] == "span"}
    before, after = spans["2000-2011"]["eves_a_year"], spans["2011-2026"]["eves_a_year"]
    late = spans["2016-2020"]["eves_a_year"], spans["2021-2026"]["eves_a_year"]
    fig = Figure(
        [f"The eves added {before:.1%} a year before the source's sample end and",
         f"{after:.1%} after it, and about nothing from 2016 on ({late[0]:.2%} and {late[1]:.2%})"],
        ["The summed net return that the extra unit adds on each FOMC eve, %, after costs",
         "and financing; one step for each of the 211 eves from 2000 to 2026"],
        "A rising step line over 2000 to 2026, built up one year at a time. It climbs steeply "
        "to 2011, the end of Lucca and Moench's sample, which a vertical line marks. It keeps "
        f"climbing to 2015, and is about flat from 2016 on. It ends at {pts[-1][1]:.0f}%.",
    )  # fmt: skip
    top = math.ceil(max(p[1] for p in pts) / 10) * 10
    low = math.floor(min(0.0, *(p[1] for p in pts)) / 10) * 10
    panel = Panel(fig, (68, fig.body_top + 28, 590, 240), (2000.0, 2027.0), (low, top))
    panel.grid_y(list(range(low, top + 1, 10)), 0)
    panel.head("Summed net addition of the eves, %")
    panel.vertical(_year(SPLIT), "line sneutral")
    fig.text(panel.x(_year(SPLIT)) + 4, panel.top + 28, "Source's sample ends", "small")
    for x in range(2000, 2027, 5):
        fig.text(panel.x(x), panel.top + panel.height + 16, str(x), "small", "middle")
    _build_up(fig, panel, pts)
    fig.bottom = panel.top + panel.height + 30
    return fig.render()


def placebo(lines: list[dict[str, Any]]) -> str:
    """Figure 2: the rule's Sharpe ratio before costs among random placebo days.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rand, shift = _line(lines, "null", null="random"), _line(lines, "null", null="shift")
    near = _line(lines, "neighbours")
    values, rule = rand["values"], rand["rule"]
    low = math.floor(min(values) / BIN) * BIN
    bins = int(math.ceil((max(*values, rule) - low) / BIN)) + 1
    counts = [0] * bins
    for v in values:
        counts[int((v - low) // BIN)] += 1
    fig = Figure(
        [f"Only {rand['p_value']:.1%} of {rand['size']:,} sets of random days, and "
         f"{shift['p_value']:.1%} of shifted",
         f"eves, give the extra unit a Sharpe ratio as high as the eves' {rule:.2f}"],
        ["The Sharpe ratio over bills, before costs, of SPY at 1 with the extra unit on 211",
         "random days that are not eves, from 2000 to 2026; lines mark the eves and neighbours"],
        f"A histogram of {rand['size']:,} Sharpe ratios from {min(values):.2f} to "
        f"{max(values):.2f}, centred near {rand['p50']:.2f}. A line marks the rule's "
        f"{rule:.2f}, in the right tail. Lines also mark SPY at 1 alone, "
        f"{near['base']:.2f}, and the extra unit on the day before each eve, "
        f"{near['shifts']['-1']:.2f}, and on the day after, {near['shifts']['1']:.2f}.",
    )  # fmt: skip
    top = math.ceil((max(counts) + 250) / 100) * 100  # room above the bars for the labels
    panel = Panel(fig, (68, fig.body_top + 28, 590, 220), (low, low + bins * BIN), (0, top))
    panel.grid_y(list(range(0, top + 1, 100)), 0)
    panel.head("Random placebo days, count")
    for i, c in enumerate(counts):
        x0 = panel.x(low + i * BIN)
        fig.bar(x0 + 1, panel.y(c), panel.x(low + (i + 1) * BIN) - x0 - 2,
                panel.y(0) - panel.y(c), "fneutral")  # fmt: skip
    _marks(fig, panel, rule, near)
    for k in range(math.ceil(low * 20), math.floor((low + bins * BIN) * 20) + 1):
        fig.text(panel.x(k / 20), panel.top + panel.height + 16, f"{k / 20:.2f}", "small",
                 "middle")  # fmt: skip
    panel.x_title("Sharpe ratio over bills, before costs")
    fig.bottom = panel.top + panel.height + 44
    return fig.render()


def periods(lines: list[dict[str, Any]]) -> str:
    """Figure 3: SPY's mean return on the eves and on other days, by period.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = {x["window"]: x for x in lines if x["experiment"] == "eves"}
    got = [(p, rows[p]["spy"]["eves"]["mean"] * 1e4, rows[p]["spy"]["others"]["mean"] * 1e4)
           for p in PERIODS]  # fmt: skip
    first, last = got[0], got[-1]
    fig = Figure(
        [f"SPY rose {first[1]:.0f} bp on a mean eve from 2000 to 2011, and "
         f"{last[1]:.0f} bp from 2021,",
         f"less than its {last[2]:.0f} bp on a mean other day"],
        ["SPY's mean daily return, close to close, in basis points: on the statement days",
         "that the rule holds the extra unit, and on all other days, by period"],
        "A grouped bar chart over four periods. On the eves SPY's mean return is "
        + ", ".join(f"{e:.1f} bp in {p}" for p, e, _ in got)
        + ". On other days it is " + ", ".join(f"{o:.1f} bp" for _, _, o in got) + ".",
    )  # fmt: skip
    top = math.ceil(max(max(e, o) for _, e, o in got) / 5) * 5
    panel = Panel(fig, (68, fig.body_top + 28, 590, 220), (-0.5, len(got) - 0.5), (0, top))
    panel.grid_y(list(range(0, top + 1, 5)), 0)
    panel.head("Mean daily return, bp")
    for x, (label, eve, other) in enumerate(got):
        for n, (value, cls) in enumerate(((eve, "fc1"), (other, "fneutral"))):
            left = panel.x(x) - 32 + 34 * n
            y = panel.y(max(value, 0.0))
            fig.bar(left, y, 30, panel.y(0) - y, cls)
            fig.text(left + 15, y - 4, f"{value:.1f}", "small", "middle")
        n_eves = rows[label]["spy"]["eves"]["days"]
        fig.text(panel.x(x), panel.top + panel.height + 16, f"{label} ({n_eves} eves)", "small",
                 "middle")  # fmt: skip
    fig.legend(panel.top + panel.height + 40, [("fc1", "FOMC eves"), ("fneutral", "Other days")])
    fig.bottom = panel.top + panel.height + 50
    return fig.render()
