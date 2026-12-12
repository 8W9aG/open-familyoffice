"""The figures of the paper on an open-to-open variance target for the news count (#2600).

``scripts/paper_figures.py`` registers each figure, so ``tests/test_paper_figures.py`` checks
that every SVG matches ``papers/news-volatility-open-to-open/results.jsonl``. The rows of both
pairs of strategies are in that file. Figures 1 and 3 draw the pair ``hold`` as the first
paper's Figures 1 and 3 draw its pair (:mod:`newsvol_figures`).
"""

from __future__ import annotations

import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import newsvol_figures as first  # noqa: E402
from figure_svg import Figure, Panel, number  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "news-volatility-open-to-open"
Z = 1.96  # the normal quantile of a two-sided 95% interval
BEFORE, AFTER = ("free", "Before costs"), ("net", "After all costs")


def pair(lines: list[dict[str, Any]], name: str) -> list[dict[str, Any]]:
    """The rows of one pair of strategies.

    Args:
        lines: The paper's results.
        name: The pair, ``range`` or ``hold``.

    Returns:
        Its rows.
    """
    return [r for r in lines if r.get("pair") == name]


def stages(lines: list[dict[str, Any]]) -> str:
    """Figure 1, animated: the Sharpe ratio that the count adds with the new target, by cost.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    return first.stages(pair(lines, "hold"))


def breakeven(lines: list[dict[str, Any]]) -> str:
    """Figure 3: the daily gain from the count with the new target, against a flat cost.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    return first.breakeven(pair(lines, "hold"))


def _rows(fig: Figure, rows: Sequence[tuple[str, dict[str, Any]]], span: float) -> float:
    """Draw one dot and its 95% interval for each mean daily difference.

    Args:
        fig: The figure.
        rows: Each row's label and its paired row, with ``mean bp`` and ``se bp``.
        span: The axis runs from minus this to plus this, in basis points a day.

    Returns:
        The bottom of the panel.
    """
    panel = Panel(fig, (250, fig.body_top + 28, 440, 40 * len(rows)), (-span, span),
                  (len(rows), 0))  # fmt: skip
    panel.grid_x([-span, -span / 2, 0.0, span / 2, span], 2)
    panel.vertical(0.0, "line sneutral")
    panel.head("Mean daily difference, bp")
    for i, (label, r) in enumerate(rows):
        mean, half = r["mean bp"], Z * r["se bp"]
        cls, y = ("c3" if mean - half > 0 else "c1"), panel.y(i + 0.5)
        fig.text(panel.left - 10, y + 4, label, "head", "end")
        fig.line(panel.x(mean - half), y, panel.x(mean + half), y, f"line s{cls}")
        fig.dot(panel.x(mean), y, 5, f"f{cls}")
        fig.text(panel.x(mean + half) + 8, y + 4, f"{number(mean, 3)} (t = {number(r['t'])})",
                 "small")  # fmt: skip
    return panel.top + panel.height


def news(lines: list[dict[str, Any]]) -> str:
    """Figure 2: the daily gain from the news count with each target, before and after costs.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    found = {(p, s): first.found(pair(lines, p), "paired", s)
             for p in ("range", "hold") for s, _ in (BEFORE, AFTER)}  # fmt: skip
    labels = {"range": "Session target", "hold": "Open-to-open target"}
    rows = [(f"{labels[p]}, {name.lower()}", found[(p, s)])
            for p in ("range", "hold") for s, name in (BEFORE, AFTER)]  # fmt: skip
    fig = Figure(
        ["With the open-to-open target, the news count adds "
         f"{number(found[('hold', 'free')]['mean bp'], 2)} bp a day before costs,",
         f"and {number(found[('hold', 'net')]['mean bp'], 2)} bp after the costs of USD 100,000"],
        ["The mean daily return of the book sized with the overnight news count less that of "
         "the book sized",
         "without it, for each target of the forecast, with a 95% Newey-West interval"],
        "Four rows of a dot and a whisker. " + " ".join(
            f"{label}: {number(r['mean bp'], 3)} bp a day, t = {number(r['t'])}."
            for label, r in rows),
    )  # fmt: skip
    fig.bottom = _rows(fig, rows, 0.5) + 28
    return fig.render()


def target(lines: list[dict[str, Any]]) -> str:
    """Figure 4: what the open-to-open target adds to each strategy, before and after costs.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    found = {(r["role"], r["stage"]): r for r in lines if r["experiment"] == "target"}
    labels = {"baseline": "Without the count", "news": "With the count"}
    rows = [(f"{labels[role]}, {name.lower()}", found[(role, s)])
            for role in ("baseline", "news") for s, name in (BEFORE, AFTER)]  # fmt: skip
    fig = Figure(
        ["The open-to-open target adds nothing before costs to the book without the count,",
         f"but {number(found[('baseline', 'net')]['mean bp'], 2)} bp a day after costs, "
         "because it trades less"],
        ["The mean daily return of each strategy with the open-to-open target less that of its "
         "twin",
         "with the session target, with a 95% Newey-West interval"],
        "Four rows of a dot and a whisker. " + " ".join(
            f"{label}: {number(r['mean bp'], 3)} bp a day, t = {number(r['t'])}."
            for label, r in rows),
    )  # fmt: skip
    fig.bottom = _rows(fig, rows, 0.5) + 28
    return fig.render()


# Each figure's file, with the function that draws it (``scripts/paper_figures.py``).
FIGURES = {
    PAPER / "media" / f"{draw.__name__}.svg": draw for draw in (stages, news, breakeven, target)
}
