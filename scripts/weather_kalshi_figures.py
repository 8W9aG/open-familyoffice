"""The figures of the paper on GFS forecasts and Kalshi's daily-high markets (#3119).

``scripts/weather_kalshi_study.py`` writes the results. ``scripts/paper_figures.py``
registers each figure, so its test draws them again and fails if a file differs from the
results.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "weather-forecast-kalshi"
DECISIONS = ("day before", "day of")  # the panels, left to right
SOURCES = (("price", "fc1"), ("forecast", "open sc2"))  # each series and its mark


def _line(lines: list[dict[str, Any]], kind: str, **match: Any) -> dict[str, Any]:
    """The first result of a kind whose fields match.

    Args:
        lines: The paper's results.
        kind: The result's kind.
        **match: Fields that the line must have, with their values.

    Returns:
        The line.
    """
    return next(x for x in lines if x["kind"] == kind
                and all(x.get(k) == v for k, v in match.items()))  # fmt: skip


def _described(lines: list[dict[str, Any]]) -> str:
    """Figure 1's bands in words, for its text alternative.

    Args:
        lines: The paper's results.
    """
    described = []
    for d in DECISIONS:
        for s, _ in SOURCES:
            bands = _line(lines, "calibration", decision=d, source=s)["bands"]
            text = "; ".join(
                f"mean {b['chance']:.2f}, paid {b['paid']:.2f} ({b['n']})" for b in bands
            )
            described.append(f"{d}, {s}: {text}")
    return ". ".join(described) + "."


def _calibration_panel(fig: Figure, lines: list[dict[str, Any]], k: int, decision: str) -> None:
    """One panel of Figure 1: the bands of one decision time, with the diagonal.

    Args:
        fig: The figure.
        lines: The paper's results.
        k: The panel's place, from the left.
        decision: The decision time.
    """
    panel = Panel(fig, (68 + k * 300, fig.body_top + 28, 240, 240), (0.0, 1.0), (0.0, 1.0))
    ticks = [0.0, 0.25, 0.5, 0.75, 1.0]
    panel.grid_x(ticks, 2)
    panel.grid_y(ticks, 2, labels=k == 0)
    panel.head(f"{decision.capitalize()}: share that paid")
    fig.line(panel.x(0), panel.y(0), panel.x(1), panel.y(1), "line sneutral")
    for source, mark in SOURCES:
        for b in _line(lines, "calibration", decision=decision, source=source)["bands"]:
            fig.dot(panel.x(b["chance"]), panel.y(b["paid"]), 5, mark)
    panel.x_title("Mean chance of the band")


def calibration(lines: list[dict[str, Any]]) -> str:
    """Figure 1: the share of markets that paid against the price and the forecast's chance.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    scores = {
        (d, s): _line(lines, "score", decision=d, source=s)["brier"]
        for d in DECISIONS
        for s, _ in SOURCES
    }
    described = _described(lines)
    # The title quotes the scores. The text alternative lists every band.
    fig = Figure(
        [
            "The price was close to the share of markets that paid; the forecast's chance was not",
            f"(Brier score {scores[('day before', 'price')]:.3f} against "
            f"{scores[('day before', 'forecast')]:.3f} the day before)",
        ],
        [
            "Each band of chance: the share of markets that paid against the mean chance of the",
            "band, for the quote's midpoint (filled) and the GFS forecast's chance (open)",
        ],
        "Two panels, the day before and the day itself. A diagonal marks a chance that comes "
        "true as often as it says. " + described,
    )
    for k, decision in enumerate(DECISIONS):
        _calibration_panel(fig, lines, k, decision)
    fig.legend(
        fig.body_top + 28 + 240 + 52,
        [("fc1", "Price (the quote's midpoint)"), ("open sc2", "GFS forecast's chance")],
    )
    fig.bottom = fig.body_top + 28 + 240 + 60
    return fig.render()


def _bars(fig: Figure, panel: Panel, rows: list[dict[str, Any]]) -> None:
    """Figure 2's bars and dots: the profit after the fee, before it, and at the midpoint.

    Args:
        fig: The figure.
        panel: The panel.
        rows: The taker lines.
    """
    for k, r in enumerate(rows):
        bar = "fc1" if r["decision"] == DECISIONS[0] else "fc2"
        x = panel.x(k)
        top, bottom = panel.y(100 * max(r["mean"], 0)), panel.y(100 * min(r["mean"], 0))
        fig.bar(x - 18, top, 36, bottom - top, bar)
        fig.dot(x, panel.y(100 * r["before fee"]["mean"]), 5, "fneutral")
        fig.dot(x, panel.y(100 * r["at mid"]["mean"]), 5, "open sneutral")
        fig.text(x, panel.top + panel.height + 16, f"{r['gap']:.2f}", "small", "middle")


def _taker_alt(rows: list[dict[str, Any]]) -> str:
    """Figure 2 in words, for its text alternative.

    Args:
        rows: The taker lines.
    """
    return (
        "Six groups, one for each gap and decision time. "
        + "; ".join(
            f"{r['decision']}, gap {r['gap']:.2f}: {100 * r['at mid']['mean']:.1f}c at the "
            f"midpoint, {100 * r['before fee']['mean']:.1f}c before the fee, "
            f"{100 * r['mean']:.1f}c after it ({r['n']} trades)"
            for r in rows
        )
        + "."
    )


def taker(lines: list[dict[str, Any]]) -> str:
    """Figure 2: the taker rule's profit a contract at the midpoint, before and after the fee.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = [x for x in lines if x["kind"] == "taker"]
    marks = [r[k]["mean"] for r in rows for k in ("at mid", "before fee")]
    marks += [r["mean"] for r in rows]
    low = min(min(marks) - 0.005, -0.01)
    high = max(max(marks) + 0.005, 0.01)
    best = 100 * max(r["at mid"]["mean"] for r in rows)
    fig = Figure(
        [
            f"The forecast's side was worth at most {best:.1f}c a contract at the midpoint; the",
            "half-spread and the fee turned that into a loss at every gap and decision time",
        ],
        [
            "Mean profit a contract, in cents: at the quote's midpoint (open), at the ask or bid",
            "before the fee (filled dot), and net of Kalshi's taker fee (bar)",
        ],
        _taker_alt(rows),
    )
    # The axis spans every mark, with room on both sides of zero.
    panel = Panel(
        fig, (68, fig.body_top + 28, 480, 220), (-0.5, len(rows) - 0.5), (100 * low, 100 * high)
    )
    ticks = list(range(int(100 * low) - 1, int(100 * high) + 2))
    panel.grid_y([t for t in ticks if 100 * low <= t <= 100 * high], 0)
    panel.head("Profit a contract, cents")
    panel.horizontal(0, "line sneutral")
    _bars(fig, panel, rows)
    panel.x_title("Gap, in dollars")
    fig.legend(
        panel.top + panel.height + 52,
        [("fc1", "The day before, at noon"), ("fc2", "The day itself, at 10:00")],
    )
    fig.legend(
        panel.top + panel.height + 74,
        [("open sneutral", "At the midpoint"), ("fneutral", "Before the fee")],
    )
    fig.bottom = panel.top + panel.height + 82
    return fig.render()


FIGURES = {
    PAPER / "media" / "calibration.svg": calibration,
    PAPER / "media" / "taker.svg": taker,
}
