"""The figures of the paper on coherent prediction-market boards (#3785).

``scripts/coherent_ladders_study.py`` writes ``results.jsonl``.
``scripts/paper_figures_extra.py`` registers each figure here, so
``tests/test_paper_figures.py`` redraws them and fails if stale.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "coherent-strike-ladders"
CYCLE = "9s"
Z = 1.96  # the normal quantile of a 95% interval
STEPS = (("raw", "sc3", "1. The midpoints: a higher strike can cost more than a lower one"),
         ("coherent", "sc1", "2. The repair: the closest chances that never rise with the strike"),
         ("curve", "sc2", "3. The curve: the Normal distribution closest to them"))  # fmt: skip
GROUPS = (("macro", "all four macro ladders"), ("macro, wide", "boards with a spread over 10c"),
          ("macro, tight", "boards with every spread to 10c"), ("cpi", "CPI"),
          ("payrolls", "payrolls"), ("gdp", "GDP"), ("fed", "Fed"))  # fmt: skip
FAIRS = {"curve": "fitted curve", "blend": "with the nowcast"}
SHAPES = {"single": "one contract", "vertical": "spread"}


def _rows(lines: list[dict[str, Any]], kind: str) -> list[dict[str, Any]]:
    """The rows of one kind.

    Args:
        lines: The rows of ``results.jsonl``.
        kind: The kind.
    """
    return [r for r in lines if r["kind"] == kind]


def repair(lines: list[dict[str, Any]]) -> str:
    """Figure 1, animated: one board as quoted, repaired and fitted.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    r = _rows(lines, "example")[0]
    n = len(r["strikes"])
    fig = Figure(
        ["Wide quotes put the midpoints out of order, and the repair moves only those"],
        [f"The board of {r['event']}, {r['lead']} days before its cutoff. Bars run from the bid "
         "to the ask", "of each strike. The points and the line change by step."],
        "A chart in three steps. " + " ".join(
            f"{name}: " + ", ".join(f"{k:g}: {p:.2f}" for k, p in
                                    zip(r["strikes"], r[name], strict=True)) + "."
            for name, *_ in STEPS),
    )  # fmt: skip
    panel = Panel(fig, (56, fig.body_top + 14, 560, 250), (-0.5, n - 0.5), (0, 1))
    panel.grid_y([0, 0.25, 0.5, 0.75, 1], 2)
    for i, (k, b, a) in enumerate(zip(r["strikes"], r["bids"], r["asks"], strict=True)):
        fig.bar(panel.x(i) - 5, panel.y(a), 10, panel.y(b) - panel.y(a), "fneutral")
        fig.text(panel.x(i), panel.top + panel.height + 13, f"{k:g}", "small", "middle")
    styles = []
    starts = [100 * k / len(STEPS) for k in range(len(STEPS))]
    for (cls, css), (name, colour, said) in zip(counter("st", starts, CYCLE), STEPS, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        panel.curve(list(range(n)), r[name], f"line {colour}")
        for i, p in enumerate(r[name]):
            fig.bar(panel.x(i) - 3, panel.y(p) - 3, 6, 6, colour.replace("s", "f", 1))
        fig.text(panel.left, panel.top + panel.height + 62, said, "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    panel.x_title("strike: the contract pays when the number is above it")
    fig.bottom = panel.top + panel.height + 78
    return fig.render()


def _forest(fig: Figure, rows: list[tuple[str, float, float, float, str]],
            span: tuple[float, float], ticks: list[float], unit: str, places: int
            ) -> None:  # fmt: skip
    """Draw one row a line: a name, a point and its interval.

    Args:
        fig: The figure.
        rows: Each row's name, value, low, high and colour class.
        span: The range of the axis.
        ticks: The axis's grid.
        unit: The axis's title.
        places: The decimals of the axis's labels.
    """
    panel = Panel(fig, (240, fig.body_top + 10, 380, 28 * len(rows)), span, (0, 1))
    panel.grid_x(ticks, places)
    panel.x_title(unit)
    for i, (name, value, low, high, colour) in enumerate(rows):
        y = panel.top + 28 * i + 14
        fig.text(panel.left - 10, y + 4, name, "small", "end")
        low, high = max(low, span[0]), min(high, span[1])
        fig.bar(panel.x(low), y - 1, panel.x(high) - panel.x(low), 2, colour)
        fig.bar(panel.x(value) - 4, y - 4, 8, 8, colour)
    fig.bottom = panel.top + panel.height + 44


def gains(lines: list[dict[str, Any]]) -> str:
    """Figure 2: the change in the Brier score from the repair, by group of boards.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    found = {r["group"]: r["brier"] for r in _rows(lines, "score")
             if (r["method"], r["against"]) == ("coherent", "raw")}  # fmt: skip
    rows = [(said, *(1000 * found[g][k] for k in ("difference", "low", "high")),
             "fc1" if g == "macro" else "fneutral") for g, said in GROUPS]  # fmt: skip
    fig = Figure(
        ["The repair improves the score almost only where the quotes are wide"],
        ["The Brier score of the repaired chances less that of the midpoints, in thousandths.",
         "Left of zero is better. Bars are 95% intervals from resampled events."],
        "Points with intervals. " + "; ".join(f"{n}: {v:+.2f} ({a:+.2f} to {b:+.2f})"
                                              for n, v, a, b, _ in rows) + ".",
    )  # fmt: skip
    _forest(fig, rows, (-12.5, 1), [-12, -9, -6, -3, 0], "change, in thousandths", 0)
    return fig.render()


def profits(lines: list[dict[str, Any]]) -> str:
    """Figure 3: the profit of a trade under each taker rule that traded.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    rows = [(f"{FAIRS[r['fair']]}, {SHAPES[r['shape']]}, {100 * r['gap']:.0f}c",
             100 * r["profit"], 100 * (r["profit"] - Z * r["se"]),
             100 * (r["profit"] + Z * r["se"]), "fc1" if r["fair"] == "curve" else "fc2")
            for r in _rows(lines, "trade") if r["group"] == "all" and r["trades"]]  # fmt: skip
    fig = Figure(
        ["No fair value earned a profit that is clear of zero after the spread and the fee"],
        ["The mean profit of a trade, in cents, for each fair value, shape and least edge.",
         "Bars are 95% intervals, clustered by event."],
        "Points with intervals. " + "; ".join(f"{n}: {v:+.1f}c ({a:+.1f} to {b:+.1f})"
                                              for n, v, a, b, _ in rows) + ".",
    )  # fmt: skip
    _forest(fig, rows, (-40, 15), [-40, -30, -20, -10, 0, 10], "profit of a trade, cents", 0)
    return fig.render()


FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (repair, gains, profits)}
