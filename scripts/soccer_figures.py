"""The figures of the paper on the soccer loss effect out of sample (#1912).

``scripts/paper_figures.py`` registers each figure, so ``tests/test_paper_figures.py`` checks
that every SVG matches ``papers/soccer-loss-effect/results.jsonl``.
"""

from __future__ import annotations

import math
import sys
from datetime import date
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "soccer-loss-effect"
CYCLE = "12s"  # the animated figure's loop
HOLD = 85.0  # the share of the loop, in percent, when the last year shows
Z = 1.96  # a 95% interval's half width, in standard errors
BP = 1e4  # basis points in one unit of return
# Edmans, García and Norli (2007), Table II A: the loss effect on raw abnormal returns, 1973
# to 2004, in basis points. Their date portfolios (Table IV A) use returns scaled to unit
# variance, so those are not in basis points.
SOURCE = {"all": -21.2, "elimination": -38.4}
GROUPS = ("all", "elimination", "group", "world cup", "continental")
NAMES = {"all": "All games", "elimination": "Elimination", "group": "Group",
         "world cup": "World Cup", "continental": "Continental cups"}  # fmt: skip
KINDS = (("fund", "c1", "US-listed fund"), ("index", "c2", "Local index"))
GAP = 40.0  # the least distance, in pixels, between two year labels
FIRST = 20  # the first day with a loss that the animated figure draws: before it, few days


def _test(lines: list[dict[str, Any]], kind: str, games: str) -> dict[str, Any]:
    """The loss test of one instrument and subgroup.

    Args:
        lines: The paper's results.
        kind: ``fund`` or ``index``.
        games: The subgroup, one of :data:`GROUPS`.

    Returns:
        The test's line.
    """
    return next(x for x in lines if x["kind"] == "test" and x["instrument"] == kind
                and x["games"] == games and x["result"] == -1.0)  # fmt: skip


def effects(lines: list[dict[str, Any]]) -> str:
    """Figure 1: the mean abnormal return after a loss, by subgroup, against the paper's.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    fund = _test(lines, "fund", "all")["dates"]
    fig = Figure(
        [f"From 2005, a loss moves the loser's fund by {fund['mean'] * BP:+.1f} bp the next day, "
         f"against",
         f"the paper's {SOURCE['all']:.1f} bp from 1973 to 2004; no subgroup's interval "
         f"excludes 0"],
        ["The mean abnormal return on the first trading day after a loss, over date portfolios,",
         "with its 95% interval; an open ring is the paper's raw estimate, where it gives one"],
        f"Ten rows of a dot and a whisker, two for each of five subgroups of games: the fund "
        f"and the local index. The fund's mean over all games is {fund['mean'] * BP:+.1f} basis "
        f"points. Each whisker crosses zero. Open rings at {SOURCE['all']:.1f} and "
        f"{SOURCE['elimination']:.1f} basis points mark the paper's estimates for all games "
        f"and for elimination games, left of the funds' whiskers.",
    )  # fmt: skip
    low, high = -60.0, 60.0
    rows = len(GROUPS) * len(KINDS)
    panel = Panel(fig, (150, fig.body_top + 28, 500, 26 * rows), (low, high), (rows, 0))
    panel.grid_x([-60, -40, -20, 0, 20, 40, 60], 0)
    panel.vertical(0.0, "line sneutral")
    panel.head("Abnormal return, bp")
    row = 0
    for games in GROUPS:
        fig.text(panel.left - 10, panel.y(row + 1) + 4, NAMES[games], "head", "end")
        for kind, cls, _ in KINDS:
            got = _test(lines, kind, games)["dates"]
            y = panel.y(row + 0.5)
            mean, half = got["mean"] * BP, Z * got["se"] * BP
            fig.line(panel.x(max(low, mean - half)), y, panel.x(min(high, mean + half)), y,
                     f"line s{cls}")  # fmt: skip
            fig.dot(panel.x(mean), y, 4.5, f"f{cls}")
            if games in SOURCE and kind == "fund":
                fig.dot(panel.x(SOURCE[games]), y + 13, 5, "open sneutral")
            row += 1
    entries = [(f"f{cls}", name) for _, cls, name in KINDS]
    fig.legend(panel.top + panel.height + 30, [*entries, ("open sneutral", "The paper, 1973-2004")])
    fig.bottom = panel.top + panel.height + 38
    return fig.render()


def _running(lines: list[dict[str, Any]]) -> list[tuple[str, float, float]]:
    """The running mean of the funds' loss date portfolios, with its standard error.

    Args:
        lines: The paper's results.

    Returns:
        Each date's day, the running mean and its standard error, in order.
    """
    by: dict[str, list[float]] = {}
    for x in lines:
        if x["kind"] == "event" and x["instrument"] == "fund" and x["result"] == -1.0:
            by.setdefault(x["day"], []).append(x["abnormal"])
    out, values = [], []
    for day in sorted(by):
        values.append(sum(by[day]) / len(by[day]))
        n = len(values)
        mean = sum(values) / n
        sd = math.sqrt(sum((v - mean) ** 2 for v in values) / (n - 1)) if n > 1 else 0.0
        out.append((day, mean, sd / math.sqrt(n)))
    return out


def _band(fig: Figure, panel: Panel, every: list[tuple[str, float, float]], begin: int,
          last: int) -> None:  # fmt: skip
    """Draw the running mean and its 95% band over rows ``begin`` to ``last``.

    Args:
        fig: The figure.
        panel: The panel.
        every: The running means (:func:`_running`).
        begin: The first row to draw.
        last: The last row to draw.
    """
    rows = list(enumerate(every))[begin : last + 1]
    upper = [(panel.x(k), panel.y((m + Z * s) * BP)) for k, (_, m, s) in rows]
    lower = [(panel.x(k), panel.y((m - Z * s) * BP)) for k, (_, m, s) in rows]
    fig.shaded([*upper, *reversed(lower)], "fc1", 0.15)
    fig.path([(panel.x(k), panel.y(m * BP)) for k, (_, m, _) in rows], "line sc1")


def _years(fig: Figure, panel: Panel, every: list[tuple[str, float, float]],
           years: list[str], starts: list[float]) -> list[str]:  # fmt: skip
    """Draw each year's part of the band in a group that shows at its start in the loop.

    Args:
        fig: The figure.
        panel: The panel.
        every: The running means (:func:`_running`).
        years: The years from the first drawn row, in order.
        starts: The share of the loop, in percent, at which each year shows.

    Returns:
        The CSS of each year's group.
    """
    shown, label = FIRST - 1, -math.inf
    for i, year in enumerate(years):
        part = [k for k, r in enumerate(every) if r[0][:4] == year and k >= FIRST - 1]
        fig.marks.append(f'<g class="y{i}">')
        _band(fig, panel, every, max(shown - 1, FIRST - 1), part[-1])
        centre = panel.x((part[0] + part[-1]) / 2)
        if centre - label >= GAP:  # a year too close to the last label shows no label
            fig.text(centre, panel.top + panel.height + 16, year, "small", "middle")
            label = centre
        fig.marks.append("</g>")
        shown = part[-1] + 1
    return [reveal(f"y{i}", at, CYCLE) for i, at in enumerate(starts)]


def buildup(lines: list[dict[str, Any]]) -> str:
    """Figure 2, animated: the funds' mean loss effect, built up one cup year at a time.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    every = _running(lines)
    years = sorted({d[:4] for d, _, _ in every[FIRST - 1 :]})
    end = every[-1]
    since = next(d for k, (d, _, _) in enumerate(every)
                 if all((m - Z * s) * BP > SOURCE["all"] for _, m, s in every[k:]))  # fmt: skip
    month = date.fromisoformat(since).strftime("%B %Y")
    fig = Figure(
        [f"Over {len(every)} days with a loss, the funds' mean effect settles at "
         f"{end[1] * BP:+.1f} bp;",
         f"from {month} on, its interval excludes the paper's {SOURCE['all']:.1f} bp"],
        ["The running mean abnormal return of the losers' funds over date portfolios, in order",
         f"of date, with its 95% interval, from the {FIRST}th day, one year with a cup at a time"],
        f"A line of the running mean starts in {years[0]} and ends in {years[-1]} at "
        f"{end[1] * BP:+.1f} basis points, inside a band that narrows around zero. A grey "
        f"line marks the paper's {SOURCE['all']:.1f} basis points, below the band from "
        f"{month} on. The figure adds one year with a cup at a time.",
    )  # fmt: skip
    panel = Panel(fig, (68, fig.body_top + 28, 590, 220), (FIRST - 1, len(every) - 1),
                  (-100.0, 60.0))  # fmt: skip
    panel.grid_y([-80, -40, 0, 40], 0)
    panel.head("Running mean, bp")
    panel.horizontal(SOURCE["all"], "line sneutral")
    fig.text(panel.left + panel.width - 4, panel.y(SOURCE["all"]) + 14, "The paper", "small",
             "end")  # fmt: skip
    starts = [HOLD * i / len(years) for i in range(len(years))]
    styles = _years(fig, panel, every, years, starts)
    for (cls, css), year in zip(counter("n", starts, CYCLE), years, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left + 8, panel.top + 14, f"Through {year}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    panel.x_title("Days with a loss, in order of date")
    fig.legend(panel.top + panel.height + 52, [("fc1", "Running mean and its 95% interval"),
                                               ("fneutral", "The paper, 1973-2004")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 60
    return fig.render()
