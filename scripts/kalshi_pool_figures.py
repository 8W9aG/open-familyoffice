"""The figures of the paper on ``kalshi-daily-fade-maker-yield-pool`` (#4021).

``scripts/kalshi_pool_study.py`` writes ``results.jsonl``.
``scripts/unit_paper_figures.py`` registers each figure here, so ``tests/test_paper_figures.py``
redraws them and fails if stale.
"""

from __future__ import annotations

import math
import sys
from itertools import accumulate
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

UNIT = "kalshi-daily-fade-maker-yield-pool"
PAPER = Path(__file__).resolve().parents[1] / "papers" / UNIT
CYCLE = "12s"  # the loop of Figure 1's build-up
UNTIL = 85.0  # the share of the loop, in percent, by which the last release shows
SERIES = {"payrolls": "sc1", "GDP": "sc2", "CPI": "sc3", "Fed": "sneutral"}
LEVEL = 0.95  # the DSR that the verdict "paper trade" needs


def _rows(lines: list[dict[str, Any]], kind: str) -> list[dict[str, Any]]:
    """The rows of one kind.

    Args:
        lines: The rows of ``results.jsonl``.
        kind: The kind.

    Returns:
        The rows, in order.
    """
    return [r for r in lines if r["kind"] == kind]


def _year(day: str) -> float:
    """A day as a decimal year, to place it on an axis.

    Args:
        day: The day, ``YYYY-MM-DD``.

    Returns:
        The year, with its months and days as a fraction.
    """
    return int(day[:4]) + (int(day[5:7]) - 1) / 12 + (int(day[8:10]) - 1) / 365.25


def releases(lines: list[dict[str, Any]]) -> str:  # long-function: four curves, by stage
    """Figure 1, animated: the points of each series of releases so far.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    rows = _rows(lines, "release")
    total = sum(r["total"] for r in rows)
    first, last = _year(rows[0]["day"]), _year(rows[-1]["day"])
    sums = {}
    for name in SERIES:
        own = [r for r in rows if r["series"] == name]
        sums[name] = ([first, *(_year(r["day"]) for r in own)],
                      [0.0, *accumulate(r["total"] for r in own)])  # fmt: skip
    ends = {name: ys[-1] for name, (_, ys) in sums.items()}
    fig = Figure(
        [f"Payrolls releases gave {ends['payrolls']:.0f} of the pool's {total:.0f} points of "
         f"profit, or {ends['payrolls'] / total:.0%}"],
        ["The profit of the pool's settled positions, summed release by release for each "
         "economic series,",
         "in points of the bankroll. The figure builds up by year."],
        "A line chart of four running sums. At the end: "
        + "; ".join(f"{name} {v:+.1f} points" for name, v in ends.items()) + ".",
    )  # fmt: skip
    values = [y for _, ys in sums.values() for y in ys]
    low, high = 10 * math.floor(min(values) / 10), 10 * math.ceil(max(values) / 10)
    panel = Panel(fig, (56, fig.body_top + 14, 500, 260), (first - 0.05, last + 0.05), (low, high))
    years = range(math.ceil(first), math.floor(last) + 1)
    panel.grid_x(list(years), 0)
    panel.grid_y(list(range(low, high + 1, 10)), 0)
    stops = [*years, math.inf]
    starts = [UNTIL * k / len(stops) for k in range(len(stops))]
    styles, before = [], -math.inf
    for k, stop in enumerate(stops):
        styles.append(reveal(f"st{k}", starts[k], CYCLE))
        fig.marks.append(f'<g class="st{k}">')
        for name, (xs, ys) in sums.items():
            idx = [i for i, x in enumerate(xs) if before <= x < stop]
            if idx and idx[0]:
                idx.insert(0, idx[0] - 1)  # start at the release before, so that the curves join
            if len(idx) > 1:
                panel.curve([xs[i] for i in idx], [ys[i] for i in idx], f"line {SERIES[name]}")
        fig.marks.append("</g>")
        before = stop
    at = -math.inf
    for name in sorted(ends, key=lambda n: -ends[n]):  # labels at least 15 pixels apart
        at = max(panel.y(ends[name]) + 4, at + 15)
        fig.text(panel.left + panel.width + 8, at, f"{name} {ends[name]:+.0f}", "small")
    below = panel.top + panel.height
    for (cls, css), stop in zip(counter("yr", starts, CYCLE), stops, strict=True):
        styles.append(css)
        said = "to the end of the record" if stop == math.inf else f"to the end of {stop - 1}"
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left, below + 44, f"shown: {said}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.bottom = below + 58
    return fig.render()


def capital(lines: list[dict[str, Any]]) -> str:
    """Figure 2: two sets of members under two rules of capital.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    rows = {r["members"]: r for r in _rows(lines, "capital")}
    bars = [(f"{who} members, {rule}", rows[key][field]["sharpe"], rows[key][field]["a_year"], cls)
            for key, who, cls in (("old", "parent's", "fneutral"), ("new", "new", "fc1"))
            for field, rule in (("thirds", "fixed thirds"), ("shared", "shared pool"))]  # fmt: skip
    fig = Figure(
        ["The shared pool did not change the reward for risk;",
         "the choice of new members made the whole gain"],
        ["The Sharpe ratio over bills of the parent's three members and of the new three, each",
         "in equal thirds and in one shared pool. The label adds the return a year."],
        "Four horizontal bars. " + "; ".join(f"{n}: ratio {s:.2f}, {a:.1%} a year"
                                             for n, s, a, _ in bars) + ".",
    )  # fmt: skip
    panel = Panel(fig, (210, fig.body_top + 10, 330, 36 * len(bars)), (0, 1), (0, 1))
    panel.grid_x([0, 0.2, 0.4, 0.6, 0.8, 1.0], 1)
    panel.x_title("Sharpe ratio over bills, a year")
    for i, (name, ratio, year, cls) in enumerate(bars):
        y = panel.top + 36 * i
        fig.text(panel.left - 10, y + 23, name, "small", "end")
        fig.bar(panel.x(0), y + 8, panel.x(max(ratio, 0.0)) - panel.x(0), 20, cls)
        fig.text(panel.x(max(ratio, 0.0)) + 6, y + 23, f"{ratio:.2f}, {year:.1%} a year", "small")
    fig.bottom = panel.top + panel.height + 44
    return fig.render()


def margin(lines: list[dict[str, Any]]) -> str:
    """Figure 3: the DSR at higher counts of trials, and at worse fills.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    trials = _rows(lines, "trials")
    fills = [r for r in _rows(lines, "fills") if r["who"] == "all"]
    five = next(r["dsr"] for r in trials if r["trials"] == 5)
    fails = next(r for r in fills if r["psr"] < LEVEL)
    fig = Figure(
        [f"The verdict's margin is thin: the DSR is {five:.2f} over the line's five trials,",
         f"and {fails['psr']:.2f} over one trial with each contract {fails['cents']:.0f}c dearer"],
        ["Left: the deflated Sharpe ratio (DSR) by the number of trials counted. Right: over one",
         "trial, by the extra cost of each contract. The line is the 0.95 that the verdict needs."],
        "Two line charts. By trials: "
        + "; ".join(f"{r['trials']}: {r['dsr']:.3f}" for r in trials) + ". By extra cents: "
        + "; ".join(f"{r['cents']:.0f}c: {r['psr']:.3f}" for r in fills) + ".",
    )  # fmt: skip
    for left, xs, ys, title in (
            (56, [r["trials"] for r in trials], [r["dsr"] for r in trials], "trials counted"),
            (356, [r["cents"] for r in fills], [r["psr"] for r in fills],
             "extra cost of a contract, cents")):  # fmt: skip
        panel = Panel(fig, (left, fig.body_top + 14, 250, 210), (0, max(xs)), (0.4, 1.0))
        panel.grid_x(xs, 0)
        panel.grid_y([0.4, 0.6, 0.8, 1.0], 1)
        panel.horizontal(LEVEL, "line sc2")
        panel.curve(xs, ys, "line sc1")
        panel.x_title(title)
    fig.bottom = fig.body_top + 14 + 210 + 44
    return fig.render()


FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (releases, capital, margin)}
