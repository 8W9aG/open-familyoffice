"""The figures of the paper on a better volatility forecast and the book it sizes (#2092).

``scripts/paper_figures.py`` registers each figure, so ``tests/test_paper_figures.py`` checks
that every SVG matches ``papers/news-managed-volatility/results.jsonl``.
"""

from __future__ import annotations

import sys
from itertools import pairwise
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel, number  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "news-managed-volatility"
CYCLE = "8s"  # the animated figure's loop
CAPITAL = 100_000.0
LABEL_GAP = 15  # pixels between the labels at the lines' ends
STAGES = (("free", "Before costs"), ("spread", "After the spread"),
          ("commission", "After commissions"), ("net", "After margin interest"))  # fmt: skip
LINES = (("free", "c3", "Before costs"), ("spread", "c1", "After the spread"),
         ("net", "c2", "After all costs"))  # fmt: skip


def found(lines: list[dict[str, Any]], experiment: str, stage: str,
          capital: float = CAPITAL) -> dict[str, Any]:  # fmt: skip
    """The row of an experiment at one cost stage and capital.

    Args:
        lines: The paper's results.
        experiment: The experiment's name.
        stage: The cost stage.
        capital: The starting capital.

    Returns:
        The row.
    """
    return next(r for r in lines if r["experiment"] == experiment and r["stage"] == stage
                and r["capital"] == capital)  # fmt: skip


def crossing(points: list[tuple[float, float]]) -> float:
    """Where a falling line through ``points`` first reaches zero.

    Args:
        points: The x and y of each point, in order of x.

    Returns:
        The x, on the straight line between the two points around it.

    Raises:
        ValueError: The line does not reach zero.
    """
    for (a, high), (b, low) in pairwise(points):
        if high > 0 >= low:
            return a + (b - a) * high / (high - low)
    raise ValueError("the line does not reach zero")


def flat(lines: list[dict[str, Any]]) -> list[tuple[float, float]]:
    """The mean daily difference of the two books at each flat cost.

    Args:
        lines: The paper's results.

    Returns:
        Each cost, in basis points of the value traded, with the difference in basis points.
    """
    return sorted((float(r["stage"].removeprefix("flat ")), r["mean bp"]) for r in lines
                  if r["experiment"] == "paired" and r["stage"].startswith("flat "))  # fmt: skip


def stages(lines: list[dict[str, Any]]) -> str:
    """Figure 1, animated: the Sharpe ratio that the news count adds, after each cost.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = [found(lines, "paired", stage) for stage, _ in STAGES]
    first, last = rows[0]["sharpe"], rows[-1]["sharpe"]
    fig = Figure(
        [f"The news count changes the Sharpe ratio by {number(first, 3)} before costs",
         f"and by {number(last, 3)} after them"],
        ["The yearly Sharpe ratio of the book sized with the overnight news count, less that "
         "of the book",
         "sized without it, as each cost is added, with a 95% block bootstrap interval"],
        "Four rows of a dot and a whisker, shown one at a time. " + " ".join(
            f"{name}: {number(r['sharpe'], 3)}."
            for (_, name), r in zip(STAGES, rows, strict=True)),
    )  # fmt: skip
    panel = Panel(fig, (200, fig.body_top + 28, 500, 46 * len(STAGES)), (-0.1, 0.1),
                  (len(STAGES), 0))  # fmt: skip
    panel.grid_x([-0.1, -0.05, 0.0, 0.05, 0.1], 2)
    panel.vertical(0.0, "line sneutral")
    panel.head("Difference in the Sharpe ratio")
    starts = [20.0 * i for i in range(len(STAGES))]
    styles = []
    for i, ((_, name), r) in enumerate(zip(STAGES, rows, strict=True)):
        cls, y = ("c3" if r["sharpe"] > 0 else "c2"), panel.y(i + 0.5)
        low, high = r["sharpe interval"]
        fig.marks.append(f'<g class="s{i}">')
        fig.text(panel.left - 10, y + 4, name, "head", "end")
        fig.line(panel.x(low), y, panel.x(high), y, f"line s{cls}")
        fig.dot(panel.x(r["sharpe"]), y, 5, f"f{cls}")
        fig.text(panel.x(high) + 8, y + 4, number(r["sharpe"], 3), "small")
        fig.marks.append("</g>")
        styles.append(reveal(f"s{i}", starts[i], CYCLE))
    for i, (cls, css) in enumerate(counter("n", starts, CYCLE)):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left + panel.width, panel.top - 8, f"Cost stage {i + 1} of {len(STAGES)}",
                 "small", "end")  # fmt: skip
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.bottom = panel.top + panel.height + 28
    return fig.render()


def breakeven(lines: list[dict[str, Any]]) -> str:
    """Figure 3: the daily gain from the news count against a flat cost of trading.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    points = flat(lines)
    even = crossing(points)
    charged = next(r["cost bp of value traded"] for r in lines if r["experiment"] == "run"
                   and r["stage"] == "spread")  # fmt: skip
    fig = Figure(
        [f"The news count pays for its trades while a trade costs under {even:.0f} bp,",
         f"and the harness charges about {charged:.0f} bp for the spread alone"],
        ["The mean daily return of the book with the news count less that of the book without "
         "it, when every",
         "trade pays one flat cost. The thin vertical line is the harness's spread"],
        f"A falling line of {len(points)} points, from {number(points[0][1])} bp a day at no "
        f"cost to {number(points[-1][1])} bp a day at {points[-1][0]:.0f} bp. It crosses zero "
        f"near {even:.0f} bp.",
    )  # fmt: skip
    panel = Panel(fig, (78, fig.body_top + 28, 620, 220), (0, 40), (-0.1, 0.2))
    panel.grid_y([-0.1, 0.0, 0.1, 0.2], 1)
    panel.grid_x([0, 10, 20, 30, 40], 0)
    panel.horizontal(0.0, "line sneutral")
    panel.vertical(charged, "dip")
    panel.head("Gain from the news count, bp a day")
    panel.curve([x for x, _ in points], [y for _, y in points], "line sc1")
    for x, y in points:
        fig.dot(panel.x(x), panel.y(y), 4, "fc1")
    panel.x_title("Flat cost of each trade, bp of its value")
    fig.bottom = panel.top + panel.height + 44
    return fig.render()


def running(lines: list[dict[str, Any]]) -> str:
    """Figure 2: the sum of the daily differences so far, before and after costs.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    paths = {stage: found(lines, "monthly", stage)["sums"] for stage, _, _ in LINES}
    months = [m for m, _ in paths["free"]]
    end = {stage: path[-1][1] for stage, path in paths.items()}
    fig = Figure(
        [f"The daily gains from the news count sum to {number(end['free'], 0)} bp before costs",
         f"and to {number(end['net'], 0)} bp after all costs, in three years"],
        ["The sum so far of the daily returns of the book with the news count less those of the",
         "book without it, at the end of each month"],
        f"Three lines over {len(months)} months. The line before costs ends at "
        f"{number(end['free'], 0)} bp, the line after the spread at {number(end['spread'], 0)} "
        f"bp, and the line after all costs at {number(end['net'], 0)} bp.",
    )  # fmt: skip
    values = [v for path in paths.values() for _, v in path]
    low, high = 50 * (min(values) // 50), 50 * (max(values) // 50 + 1)
    panel = Panel(fig, (78, fig.body_top + 28, 520, 230), (0, len(months) - 1), (low, high))
    panel.grid_y([low + 50 * k for k in range(int((high - low) / 50) + 1)], 0)
    panel.horizontal(0.0, "line sneutral")
    panel.head("Sum of the daily differences, bp")
    label = panel.top - LABEL_GAP  # the last label's height, so that no two overlap
    for stage, cls, name in sorted(LINES, key=lambda line: -end[line[0]]):
        panel.curve(range(len(months)), [v for _, v in paths[stage]], f"line s{cls}")
        fig.dot(panel.x(len(months) - 1), panel.y(end[stage]), 4, f"f{cls}")
        label = max(panel.y(end[stage]) + 4, label + LABEL_GAP)
        fig.text(panel.x(len(months) - 1) + 8, label, f"{name}: {number(end[stage], 0)}", "small")
    for k, month in enumerate(months):
        if month.endswith("-01"):
            fig.text(panel.x(k), panel.top + panel.height + 16, month[:4], "small", "middle")
    fig.legend(panel.top + panel.height + 42, [(f"f{cls}", name) for _, cls, name in LINES])
    fig.bottom = panel.top + panel.height + 50
    return fig.render()


# Each figure's file, with the function that draws it (``scripts/paper_figures.py``).
FIGURES = {PAPER / "media" / f"{draw.__name__}.svg": draw for draw in (stages, breakeven, running)}
