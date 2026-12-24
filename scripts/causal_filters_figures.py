"""The figures of the paper on causal filters (#3787).

``scripts/paper_figures_extra.py`` registers each figure, so ``tests/test_paper_figures.py``
checks that every SVG matches the paper's results.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "causal-filters"
CYCLE = "8s"  # the animated figure's loop
FRAMES = (0.0, 16.0, 32.0, 48.0, 64.0)  # when each stage of the season shows, in percent
FORECASTS = (("F1", "Kalman beta"), ("F2", "Shrunk beta"), ("F3", "Kalman hedge ratio, on prices"),
             ("F4", "HAR variance"), ("F5", "Shrunk goal difference"))  # fmt: skip
RULES = (("S1", "Betting against beta, Kalman"), ("S2", "Betting against beta, shrunk"),
         ("S3", "Pairs, Kalman"), ("S4", "Volatility-managed, HAR"))  # fmt: skip
HEDGES = (("ratio of 1", "Ratio of 1"), ("252-day window on prices", "252-day window on prices"),
          ("filter on prices", "Filter on prices"),
          ("252-day window on returns", "252-day window on returns"),
          ("filter on returns", "Filter on returns"))  # fmt: skip
Lines = list[dict[str, Any]]


def _find(lines: Lines, kind: str, test: str | None = None) -> dict[str, Any]:
    """The first record of a kind, and of a test when one is given.

    Args:
        lines: The paper's results.
        kind: The record's kind.
        test: The test's name, or None for any.

    Returns:
        The record.
    """
    return next(r for r in lines if r["kind"] == kind and test in (None, r.get("test")))


def _whiskers(panel: Panel, rows: list[tuple[str, float, float, bool]]) -> None:
    """One dot and 95% whisker a row. A filled dot passes Holm's correction, an open one fails.

    Args:
        panel: The panel, with one unit of its y axis for each row.
        rows: Each row's name, value, standard error, and whether it passes.
    """
    fig = panel.figure
    for i, (name, value, error, passes) in enumerate(rows):
        y = panel.y(i + 0.5)
        fig.text(panel.left - 10, y + 4, name, "head", "end")
        fig.line(panel.x(value - 1.96 * error), y, panel.x(value + 1.96 * error), y, "line sc1")
        fig.dot(panel.x(value), y, 5, "fc1" if passes else "open sc1")


def nine(lines: Lines) -> str:
    """Figure 1: the nine tests, with their 95% intervals.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    holm = _find(lines, "verdict")["holm"]
    top = [(name, (r := _find(lines, "forecast", t))["gain"], r["error"], holm[t])
           for t, name in FORECASTS]  # fmt: skip
    low = [(name, (r := _find(lines, "sharpe", t))["difference"], r["error"], holm[t])
           for t, name in RULES]  # fmt: skip
    better, richer = (sum(r[3] for r in rows) for rows in (top, low))
    fig = Figure(
        [f"{better} of 5 forecasts improve on their fixed window,",
         f"and {richer} of 4 trading rules do after Holm's correction"],
        ["Each causal estimator against the fixed window that it replaces, with 95% intervals.",
         "A filled dot passes Holm's correction over the nine tests. An open dot does not.",
         "The hedge ratio's gain comes from a weak baseline, as Figure 2 shows."],
        f"Two panels of dots with whiskers. The top one has five forecast tests, {better} pass. "
        f"The bottom one has four differences of Sharpe ratios, and {richer} pass.",
    )  # fmt: skip
    a = Panel(fig, (245, fig.body_top + 26, 450, 150), (-2, 14), (5, 0))
    a.grid_x([0, 4, 8, 12], 0)
    a.vertical(0, "line sneutral")
    a.head("Forecasts: fall in the loss, %")
    _whiskers(a, top)
    b = Panel(fig, (245, a.top + a.height + 58, 450, 120), (-0.4, 1.0), (4, 0))
    b.grid_x([-0.4, 0, 0.4, 0.8], 1)
    b.vertical(0, "line sneutral")
    b.head("Trading rules: rise in the annual net Sharpe ratio")
    _whiskers(b, low)
    return fig.render()


def hedges(lines: Lines) -> str:
    """Figure 2: the hedging error of each hedge ratio of the pairs.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    error = _find(lines, "hedges")["error"]
    fig = Figure(
        ["Fitting returns, not filtering, is what improves the hedge"],
        ["Mean daily squared error of the hedged return of 12 pairs, in units of 0.0001.",
         "The two on prices are the planned test. The others were added after it was read."],
        "Five bars. " + " ".join(f"{name}: {1e4 * error[key]:.2f}." for key, name in HEDGES),
    )  # fmt: skip
    panel = Panel(fig, (215, fig.body_top + 12, 440, 34 * len(HEDGES)), (0, 2), (len(HEDGES), 0))
    panel.grid_x([0, 0.5, 1.0, 1.5, 2.0], 1)
    for i, (key, name) in enumerate(HEDGES):
        y, value = panel.y(i + 0.5), 1e4 * error[key]
        cls = "fc1" if key.startswith("filter") else "fneutral"
        fig.text(panel.left - 10, y + 4, name, "head", "end")
        fig.bar(panel.left, y - 9, panel.x(value) - panel.left, 18, cls)
        fig.text(panel.x(value) + 8, y + 4, f"{value:.2f}", "ink")
    return fig.render()


def season(lines: Lines) -> str:
    """Figure 3, animated: the gain from shrinkage as a football season goes on.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    r = _find(lines, "played", "F5")
    bins, gain = r["bins"], r["gain"]
    fig = Figure(
        [f"Shrinkage helps most early in a season: {gain[0]:.1f}% after {bins[0]} matches,",
         f"and {gain[-1]:.1f}% after {bins[-1].split('-')[0]} or more"],
        ["Fall in the squared error of a match's goal difference, shrunk against raw ratings, by",
         "the matches that the less-played team had played. The stages appear in order."],
        "Five bars that appear in order. "
        + " ".join(f"{b} matches: {g:.1f}%." for b, g in zip(bins, gain, strict=True)),
    )  # fmt: skip
    panel = Panel(fig, (70, fig.body_top + 30, 620, 220), (0, len(bins)), (0, 16))
    panel.grid_y([0, 4, 8, 12, 16], 0)
    panel.head("Fall in the squared error, %")
    css = []
    for i, (name, value) in enumerate(zip(bins, gain, strict=True)):
        x = panel.x(i + 0.5)
        fig.marks.append(f'<g class="b{i}">')
        fig.bar(x - 38, panel.y(0), 76, panel.y(value) - panel.y(0), "fc1")
        fig.text(x, panel.y(value) - 7, f"{value:.1f}", "ink", "middle")
        fig.marks.append("</g>")
        fig.text(x, panel.top + panel.height + 16, name, "small", "middle")
        css.append(reveal(f"b{i}", FRAMES[i], CYCLE))
    for (cls, rule), name in zip(counter("n", FRAMES, CYCLE), bins, strict=True):
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left + panel.width, panel.top - 8, f"{name} matches played", "head", "end")
        fig.marks.append("</g>")
        css.append(rule)
    panel.x_title("Matches played this season")
    fig.motion = "".join(css)
    return fig.render()


FIGURES = {PAPER / "media" / f"{fn.__name__}.svg": fn for fn in (nine, hedges, season)}
