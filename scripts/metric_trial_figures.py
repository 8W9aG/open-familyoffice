"""The figures of the paper on metrics before and after a source's date (#4412).

``scripts/metric_trial_study.py`` writes the results. ``scripts/paper_figures.py`` registers
each figure here, so its test draws them again and fails if a file differs from the results.
"""

from __future__ import annotations

import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import animate, translate  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "metrics-after-publication"
CYCLE = "8s"  # the animated figure's loop
ROW = 34  # the height of one metric's row
LABEL = 190  # the left edge of the panel, after the metrics' names
MAIN = "market and horizon"
# Each metric's name in the figures, on the side that Huang (2026) finds favourable.
NAMES = {"sharpe": "Higher Sharpe ratio", "sortino": "Higher Sortino ratio",
         "drawdown": "Shallower drawdown", "time_in_market": "More time in market",
         "holding_days": "Longer holding period", "turnover": "Lower turnover",
         "cost_drag": "Lower cost drag"}  # fmt: skip

Line = Mapping[str, Any]


def _pick(lines: Sequence[Line], check: str, pool: str, outcome: str) -> dict[str, Line]:
    """One check's correlations by metric, resampled by market and horizon.

    Args:
        lines: The paper's results.
        check: The check's name.
        pool: "all" or "screen".
        outcome: "sharpe" or "drawdown".

    Returns:
        The line of each metric.
    """
    want = ("correlation", check, MAIN, pool, outcome)
    keys = ("experiment", "check", "grouping", "pool", "outcome")
    return {x["metric"]: x for x in lines if tuple(x.get(k) for k in keys) == want}


def _pairs(fig: Figure, first: Mapping[str, Line], second: Mapping[str, Line],
           names: tuple[str, str], title: str, move: bool = False) -> None:  # fmt: skip
    """Draw two correlations of each metric, each with its interval, on two lines of one row.

    The first is a filled circle and the second an open one, so the two differ without colour.

    Args:
        fig: The figure.
        first: The first correlation of each metric.
        second: The second.
        names: The two states' names in the legend.
        title: The axis's name.
        move: Whether the second mark starts on the first and moves to its own place.
    """
    top = fig.body_top + 34
    fig.legend(fig.body_top + 12, [("fc1", names[0]), ("open sc2", names[1])], LABEL)
    panel = Panel(fig, (LABEL, top, 520, ROW * len(NAMES)), (-0.5, 0.8), (0.0, 1.0))
    panel.grid_x([-0.4, -0.2, 0.0, 0.2, 0.4, 0.6, 0.8])
    panel.vertical(0.0, "axis")
    panel.x_title(title)
    for k, (metric, name) in enumerate(NAMES.items()):
        high, low = top + k * ROW + 11, top + k * ROW + 23
        a, b = first[metric], second[metric]
        fig.text(LABEL - 10, top + k * ROW + 21, name, "small", "end")
        fig.line(panel.x(a["low"]), high, panel.x(a["high"]), high, "range sc1")
        fig.dot(panel.x(a["rho"]), high, 5, "fc1 ring")
        fig.marks.append(f'<g class="i{k}">' if move else "<g>")
        fig.line(panel.x(b["low"]), low, panel.x(b["high"]), low, "range sc2")
        fig.marks.append("</g>")
        if not move:
            fig.dot(panel.x(b["rho"]), low, 5, "open sc2")
            continue
        start, end = (translate(panel.x(x["rho"]), y) for x, y in ((a, high), (b, low)))
        fig.marks.append(f'<circle class="open sc2 m{k}" r="5"/>')
        stops = [("0%", f"{start};opacity:1"), ("25%", f"{start};opacity:1"),
                 ("60%", f"{end};opacity:1")]  # fmt: skip
        fig.motion += animate(f"m{k}", stops, CYCLE, timing="ease-in-out",
                              hold=f"{end};opacity:1", rest=f"{end};opacity:1")  # fmt: skip
        fig.motion += animate(f"i{k}", [("0%", "opacity:0"), ("60%", "opacity:0"),
                                        ("68%", "opacity:1")], CYCLE,
                              hold="opacity:1", rest="opacity:1")  # fmt: skip


def screen(lines: Sequence[Line]) -> str:
    """Figure 1, animated: each metric against the later Sharpe ratio, before the screen and in it.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    every, inside = (_pick(lines, "main", pool, "sharpe") for pool in ("all", "screen"))
    n = [max(x["units"] for x in pool.values()) for pool in (every, inside)]
    fig = Figure(
        ["Past returns rank later returns over all strategies, but not among",
         "those that already look good"],
        ["Rank correlation of each metric before the source's date with the Sharpe ratio after "
         "it, with 95%", "intervals. The open marks move from all strategies to those that pass "
         "the screen. Both ends are measured"],
        "A forest plot of seven metrics. Over all strategies, every metric but the drawdown has "
        "a rank correlation well above zero with the later Sharpe ratio. Inside the screen, the "
        "Sharpe and Sortino ratios fall below zero and the others stay above it, with wide "
        "intervals.",
    )  # fmt: skip
    _pairs(fig, every, inside, (f"all {n[0]} strategies", f"the {n[1]} with a Sharpe ratio of at "
                                "least 0.5 before the date"),
           "rank correlation with the Sharpe ratio after the date", move=True)  # fmt: skip
    return fig.render()


def drawdown(lines: Sequence[Line]) -> str:
    """Figure 2: each metric against the later Sharpe ratio and against the later drawdown.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    ratio, loss = (_pick(lines, "main", "all", o) for o in ("sharpe", "drawdown"))
    fig = Figure(
        ["A shallow drawdown is followed by a shallow drawdown, not by a higher",
         "Sharpe ratio"],
        ["Rank correlation of each metric before the source's date with two outcomes after it, "
         "over all", "strategies, with 95% intervals"],
        "A forest plot of seven metrics against two later outcomes. A shallower drawdown and a "
        "lower cost drag have the highest rank correlations with a shallower later drawdown. "
        "The Sharpe and Sortino ratios have almost none.",
    )  # fmt: skip
    _pairs(fig, ratio, loss, ("with a higher Sharpe ratio later", "with a shallower drawdown "
                              "later"),
           "rank correlation with the outcome after the date")  # fmt: skip
    return fig.render()


def costs(lines: Sequence[Line]) -> str:
    """Figure 3: each metric against the later Sharpe ratio after costs and before them.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    net, gross = (_pick(lines, c, "all", "sharpe") for c in ("after costs", "before costs"))
    fig = Figure(
        ["Most of what low costs predict is the costs themselves"],
        ["Rank correlation of each metric before the source's date with the Sharpe ratio after "
         "it, taken after", "trading costs and before them, with 95% intervals. The check before "
         "costs was chosen after the results"],
        "A forest plot of seven metrics against the later Sharpe ratio, after trading costs and "
        "before them.",
    )  # fmt: skip
    _pairs(fig, net, gross, ("later Sharpe ratio after costs", "before costs"),
           "rank correlation with the Sharpe ratio after the date")  # fmt: skip
    return fig.render()


# This paper's figures, by file: each file is named after the function that draws it.
FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (screen, drawdown, costs)}
