"""The figures of the paper on which strategy families the project can test (#2760).

``scripts/strategy_families.py`` writes the results. ``scripts/paper_figures.py`` registers each
figure here, so its test draws them again and fails if a file differs from the results.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import reveal  # noqa: E402
from figure_svg import Figure, Panel, columns  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "strategy-families"
CYCLE = "10s"  # the animated figure's loop
# Each verdict's colour class and its name in the legend, in the order of the stacked bars.
SHADES = (("rejected", "fneutral", "rejected"), ("candidate", "fc1", "candidate"),
          ("paper trade", "fc2", "paper trade"))  # fmt: skip
# The census's groups as the figure names them, in the order of the paper's ranking.
GROUPS = (("stat_arb", "Statistical arbitrage"), ("factor", "Factor (cross-section)"),
          ("volatility", "Volatility"), ("ml", "Forecasts (linear)"),
          ("regime", "Regime"), ("control", "Sizing control"),
          ("basic", "No family"), ("code", "Code (betting, Kalshi)"))  # fmt: skip
NAMES = {"hrp": "HRP", "shrunk_min_variance": "shrunk minimum variance"}  # weightings' names
LABEL = 190  # the left edge of the bars, after the row labels
ROW = 26  # the height of one row of bars


def _lines(lines: list[dict], experiment: str) -> list[dict]:
    """The results of one experiment.

    Args:
        lines: The paper's results.
        experiment: The experiment's name.

    Returns:
        Its lines, in their order.
    """
    return [x for x in lines if x["experiment"] == experiment]


def _rows(fig: Figure, rows: list[tuple[str, dict]], top: float, most: int) -> list[str]:
    """Draw one stacked bar of verdicts for each row, each in its own group, for a reveal.

    Args:
        fig: The figure.
        rows: Each row's label and its counts of verdicts.
        top: The top of the first row.
        most: The count at the right end of the scale.

    Returns:
        The group's class of each row, in order.
    """
    panel = Panel(fig, (LABEL, top, 400, ROW * len(rows)), (0.0, float(most)), (0.0, 1.0))
    names = []
    for k, (label, counts) in enumerate(rows):
        name = f"r{k}"
        names.append(name)
        y = top + k * ROW + 4
        fig.marks.append(f'<g class="{name}">')
        fig.text(LABEL - 8, y + 13, label, "small", "end")
        left = 0
        for verdict, cls, _ in SHADES:
            if counts[verdict]:
                fig.bar(panel.x(left), y, panel.x(counts[verdict]) - panel.x(0), ROW - 8, cls)
            left += counts[verdict]
        share = counts["paper trade"] / counts["units"] if counts["units"] else 0.0
        fig.text(panel.x(left) + 6, y + 13,
                 f"{counts['units']} ({counts['paper trade']} paper trade, {share:.1%})",
                 "small")  # fmt: skip
        fig.marks.append("</g>")
    fig.legend(top + ROW * len(rows) + 22, [(cls, name) for _, cls, name in SHADES])
    fig.bottom = top + ROW * len(rows) + 10
    return names


def census(lines: list[dict]) -> str:
    """Figure 1, animated: the recorded strategies of each family, by verdict.

    The families appear one at a time, in the order of the paper's ranking.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    got = {x["family"]: x for x in _lines(lines, "census")}
    every = got["all"]
    fig = Figure(
        [f"{every['paper trade']} of {every['units']} recorded strategies have the verdict "
         f"\"paper trade\" ({every['paper trade'] / every['units']:.1%}).",
         "No family that the grammar can already say stands out"],
        ["The recorded strategies whose rules use each family's building blocks, by verdict. "
         "A rule can be",
         "in more than one family. The families appear in turn"],
        "A bar chart with one stacked bar for each family of strategies: the count rejected, "
        "candidate and paper trade, with the count of paper trades and its share beside it.",
    )  # fmt: skip
    rows = [(label, got[key]) for key, label in GROUPS]
    names = _rows(fig, rows, fig.body_top + 14, max(r["units"] for _, r in rows))
    fig.motion = "".join(reveal(n, 8.0 + 72.0 * k / len(names), CYCLE)
                         for k, n in enumerate(names))  # fmt: skip
    return fig.render()


def portfolios(lines: list[dict]) -> str:
    """Figure 2: the recorded portfolios of each weighting, by verdict.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    got = _lines(lines, "portfolios")
    total = sum(x["units"] for x in got)
    best = sum(x["paper trade"] for x in got)
    fig = Figure(
        [f"{best} of {total} recorded portfolios have the verdict \"paper trade\", "
         "whichever weighting they use"],
        ["The recorded portfolios of each weighting, by verdict. HRP is hierarchical risk "
         "parity"],
        "A bar chart with one stacked bar for each weighting of portfolios: the count rejected, "
        "candidate and paper trade.",
    )  # fmt: skip
    ordered = sorted(got, key=lambda x: -x["units"])
    rows = [(NAMES.get(x["weighting"], x["weighting"].replace("_", " ")), x) for x in ordered]
    _rows(fig, rows, fig.body_top + 14, max(x["units"] for x in got))
    return fig.render()


def parameters(lines: list[dict]) -> str:
    """Figure 3: the median DSR and the median change in Sharpe ratio, by count of parameters.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    bins = _lines(lines, "parameters")
    [test] = _lines(lines, "parameters test")
    fig = Figure(
        ["Rules with more parameters have lower DSRs, but they lose no more of their Sharpe",
         f"ratio after their source's date (rank correlation {test['spearman']:+.2f})"],
        ["Left: the median DSR of the rules in each group of parameter counts. Under each "
         "group: its rules (paper trades).",
         "Right: the median change in annual Sharpe ratio from before the source's date to "
         "after it"],
        "Two bar charts over four groups of parameter counts, 0 to 2, 3 to 4, 5 to 6 and 7 or "
        "more. The left bars, the median DSR, fall from group to group. The right bars, the "
        "median change in Sharpe ratio, are all below zero and show no trend.",
    )  # fmt: skip
    low = math.floor(10 * min(0.0, min(b["median_change"] for b in bins)) - 0.5) / 10
    left, right = columns(fig, 2, 60, fig.body_top + 34, 200, (0.0, float(len(bins))), (0.0, 1.0))
    right.y_range = (low, 0.1)
    left.grid_y([0.0, 0.25, 0.5, 0.75, 1.0], 2)
    right.grid_y([low, low / 2, 0.0], 2)
    left.head("median DSR")
    right.head("median change in Sharpe ratio")
    width = (left.x(1) - left.x(0)) * 0.6
    for k, b in enumerate(bins):
        group = f"{b['least']}–{b['most']}" if b["most"] < 99 else f"{b['least']}+"
        for panel, value in ((left, b["median_dsr"]), (right, b["median_change"])):
            x = panel.x(k + 0.2)
            fig.bar(x, panel.y(0), width, panel.y(value) - panel.y(0), "fc1")
            above = panel.y(max(value, 0)) - 5
            fig.text(x + width / 2, above, f"{value:.2f}", "small", "middle")
            fig.text(x + width / 2, panel.top + panel.height + 16, group, "small", "middle")
        fig.text(left.x(k + 0.2) + width / 2, left.top + left.height + 31,
                 f"{b['units']} ({b['paper trade']})", "small", "middle")  # fmt: skip
    right.x_title("parameters")
    fig.bottom += 20
    return fig.render()


# This paper's figures, by file: each file is named after the function that draws it.
FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (census, portfolios, parameters)}
