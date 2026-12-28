"""The figures of the paper on election forecasts and prediction markets (#4622).

``scripts/election_forecast_study.py`` writes ``results.jsonl``.
``scripts/paper_figures_extra.py`` registers each figure here, so
``tests/test_paper_figures.py`` redraws them and fails if stale.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import animate, counter, translate  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "election-forecasts-against-markets"
CYCLE = "9s"
LEADS = (30, 7, 1)  # days before election day, in the order that the animation shows
STARTS = (0.0, 33.3, 66.6)  # the percent of the loop at which each lead starts
SHARES = {0.25: "a quarter of the way", 0.5: "half of the way", 1.0: "all the way"}
# The three questions of Figure 3: the field, the label and the colour.
TESTS = (("reject", "Is the price wrong?", "fc1"), ("profit", "Does the rule profit?", "fc3"),
         ("better", "Is the forecaster better?", "fc2"))  # fmt: skip

Row = dict[str, Any]


def _rows(lines: list[Row], kind: str, **fields: Any) -> list[Row]:
    """The rows of one kind that have the given fields.

    Args:
        lines: The rows of ``results.jsonl``.
        kind: The kind.
        fields: The values that a row must have.
    """
    return [r for r in lines if r["kind"] == kind and all(r[k] == v for k, v in fields.items())]


def _marks(fig: Figure, panel: Panel, held: list[dict[int, Row]]) -> list[str]:
    """Draw one moving mark a race.

    Args:
        fig: The figure.
        panel: The scatter's panel.
        held: Each race's row at each lead.

    Returns:
        The CSS of the marks' motion.
    """
    styles = []
    for i, by in enumerate(held):
        places = [translate(panel.x(by[t]["market"]), panel.y(by[t]["model"])) for t in LEADS]
        stops = [(f"{a}%", p) for a, p in zip(STARTS, places, strict=True)]
        styles.append(animate(f"p{i}", stops, CYCLE, timing="step-end", hold=places[-1],
                              rest=places[-1] + ";opacity:1"))  # fmt: skip
        fig.marks.append(f'<g class="p{i}">')
        if by[1]["won"]:
            fig.bar(-4.5, -4.5, 9, 9, "fc2")
        else:
            fig.marks.append('<circle cx="0" cy="0" r="4.5" class="line sc1" fill="none"/>')
        fig.marks.append("</g>")
    return styles


def _key(fig: Figure, x: float, top: float) -> None:
    """Say what the scatter's marks and its diagonal mean.

    Args:
        fig: The figure.
        x: The left edge of the text.
        top: The top of the panel.
    """
    fig.bar(x, top + 52, 9, 9, "fc2")
    fig.text(x + 16, top + 60, "The Republican won")
    fig.marks.append(f'<circle cx="{x + 4.5}" cy="{top + 78}" r="4.5" class="line sc1" '
                     'fill="none"/>')  # fmt: skip
    fig.text(x + 16, top + 82, "The Republican lost")
    fig.text(x, top + 112, "Above the line, the model")
    fig.text(x, top + 128, "is higher than the market")


def races(lines: list[Row]) -> str:
    """Figure 1, animated: each race's two chances, 30, 7 and 1 days before the election.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    held: dict[tuple[str, str], dict[int, Row]] = {}
    for r in _rows(lines, "race", kept=True):
        held.setdefault((r["office"], r["state"]), {})[r["lead"]] = r
    full = {k: v for k, v in held.items() if set(v) == set(LEADS)}
    last = _rows(lines, "compare", lead=1, set="all")[0]
    apart = [r for r in _rows(lines, "race", kept=True, lead=1)
             if abs(r["model"] - r["market"]) >= 0.05]  # fmt: skip
    closer = sum(abs(r["model"] - r["won"]) < abs(r["market"] - r["won"]) for r in apart)
    fig = Figure(
        ["The model and the market mostly agree. A day before, they differ by 5 points",
         f"or more in {len(apart)} races, and the model is closer in {closer} of them"],
        ["The Republican's chance in each of the "
         f"{len(full)} races priced at all three times. Filled squares: the",
         "Republican won. Open circles: the Republican lost. The marks jump between the times."],
        f"A scatter of {len(full)} races in three steps, 30, 7 and 1 days before the election. The "
        "horizontal axis is Kalshi's chance for the Republican and the vertical axis is the "
        "model's. Most races lie near the diagonal. A day before, over all "
        f"{last['n']} races, the Brier score is {last['model_brier']:.3f} for the model and "
        f"{last['market_brier']:.3f} for the market.",
    )  # fmt: skip
    panel = Panel(fig, (56, fig.body_top + 30, 380, 380), (0, 1), (0, 1))
    panel.grid_y([0, 0.25, 0.5, 0.75, 1], 2)
    panel.grid_x([0, 0.25, 0.5, 0.75, 1], 2)
    panel.head("The model's chance")
    panel.x_title("Kalshi's chance, the middle of the bid and the ask")
    fig.line(panel.x(0), panel.y(0), panel.x(1), panel.y(1), "line sneutral")
    styles = _marks(fig, panel, [by for _, by in sorted(full.items())])
    x = panel.left + panel.width + 28
    for (cls, css), lead in zip(counter("t", STARTS, CYCLE), LEADS, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(x, panel.top + 30, f"{lead} day{'s' if lead > 1 else ''} before", "head")
        fig.marks.append("</g>")
    _key(fig, x, panel.top)
    fig.motion = "".join(styles)
    fig.bottom = panel.top + panel.height + 44
    return fig.render()


def errors(lines: list[Row]) -> str:
    """Figure 2: the mean error of the model in each past cycle.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    rows = _rows(lines, "bias")
    fig = Figure(
        ["All the races of a cycle tend to miss in the same direction, by up to 8 points"],
        ["The model's mean error in each cycle, in points of margin, when it is fitted on the",
         "other cycles. Below zero, the forecasts were too Democratic."],
        "Bars of the mean error by cycle: "
        + ", ".join(f"{r['cycle']}: {r['error']:+.1f}" for r in rows) + ".",
    )  # fmt: skip
    panel = Panel(fig, (56, fig.body_top + 14, 560, 230), (-0.6, len(rows) - 0.4), (-9, 6))
    panel.grid_y([-8, -6, -4, -2, 0, 2, 4, 6], 0)
    panel.horizontal(0, "line sneutral")
    for i, r in enumerate(rows):
        top, low = panel.y(max(0, r["error"])), panel.y(min(0, r["error"]))
        fig.bar(panel.x(i) - 14, top, 28, low - top, "fc1" if r["error"] < 0 else "fc2")
        label = low + 13 if r["error"] < 0 else top - 5
        said = f"{r['error']:+.1f}" if abs(r["error"]) >= 0.1 else "0.0"
        fig.text(panel.x(i), label, said, "small", "middle")
        fig.text(panel.x(i), panel.top + panel.height + 16, str(r["cycle"]), "small", "middle")
    fig.bottom = panel.top + panel.height + 28
    return fig.render()


def cycles(lines: list[Row]) -> str:
    """Figure 3: the cycles that would show an edge, for three questions and three sizes.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    rows = [r for r in _rows(lines, "power", lead=1) if r["rho"] > 0]
    fig = Figure(
        ["A large edge would show within a few elections, a small one only after decades"],
        ["The two-year cycles that give an 80% chance of a significant result, for a forecaster",
         "who knows the truth, by how far the truth lies from the price towards the model"],
        "Three bars for each size of edge. " + " ".join(
            f"{SHARES[r['share']].capitalize()}: " + ", ".join(
                f"{said.lower()} {r[key]:.0f} cycles" for key, said, _ in TESTS) + "."
            for r in rows),
    )  # fmt: skip
    top = max(r[key] for r in rows for key, *_ in TESTS)
    ticks = [float(t) for t in range(0, int(top) + 40, 40)]
    panel = Panel(fig, (170, fig.body_top + 10, 400, 84 * len(rows)), (0, ticks[-1]), (0, 1))
    panel.grid_x(ticks, 0)
    panel.x_title("election cycles of two years")
    for i, r in enumerate(rows):
        fig.text(panel.left - 10, panel.top + 84 * i + 46, SHARES[r["share"]].capitalize(),
                 "small", "end")  # fmt: skip
        for k, (key, said, colour) in enumerate(TESTS):
            y = panel.top + 84 * i + 8 + 23 * k
            fig.bar(panel.x(0), y, panel.x(r[key]) - panel.x(0), 18, colour)
            fig.text(panel.x(r[key]) + 6, y + 13, f"{r[key]:.0f}  {said}", "small")
    fig.bottom = panel.top + panel.height + 44
    return fig.render()


FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (races, errors, cycles)}
