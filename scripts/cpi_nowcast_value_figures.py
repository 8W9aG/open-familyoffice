"""The figures of the paper on ``kalshi-cpi-nowcast-value`` (#2845).

``scripts/paper_figures.py`` registers each figure, so ``tests/test_paper_figures.py`` checks
that every SVG matches ``papers/kalshi-cpi-nowcast-value/results.jsonl``.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cryptovol_figures import _year  # noqa: E402
from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "kalshi-cpi-nowcast-value"
CYCLE = "9s"  # the animated figure's loop
STAGES = (0.0, 30.0, 60.0)  # when each stage of Figure 1 shows, in percent of the loop
CUT = "until the release"  # the run that cancels each order at the next CPI release


def _line(lines: list[dict[str, Any]], experiment: str, **match: Any) -> dict[str, Any]:
    """The first line of an experiment whose fields match.

    Args:
        lines: The paper's results.
        experiment: The experiment's name.
        **match: Fields that the line must have, with their values.

    Returns:
        The line.
    """
    return next(x for x in lines if x["experiment"] == experiment
                and all(x.get(k) == v for k, v in match.items()))  # fmt: skip


def wealth(lines: list[dict[str, Any]]) -> str:
    """Figure 1, animated: the bankroll, then the bankroll whose orders stop at the release.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rule, cut = _line(lines, "curve", run="rule")["rows"], _line(lines, "curve", run=CUT)["rows"]
    big = max((r for r in _line(lines, "positions")["rows"] if r["profit"] is not None),
              key=lambda r: r["profit"])  # fmt: skip
    fig = Figure(
        [f"The bankroll grew {rule[-1][1] - 1:.0%}, but only {cut[-1][1] - 1:.0%} when each "
         f"order stops at the CPI",
         f"release; bills grew {rule[-1][2] - 1:.0%}, and one fill at the release made most of "
         "the gap"],
        ["Wealth from 1 at 2 July 2021, net of Kalshi's fee: the recorded run, the same rule",
         "with each order cancelled at the next release, and three-month bills"],
        f"Three lines from July 2021 to December 2026. Bills rise smoothly to "
        f"{rule[-1][2]:.2f}. The recorded bankroll ends at {rule[-1][1]:.2f}, and most of its "
        f"rise past bills is one jump in October 2026. The bankroll whose orders stop at the "
        f"release ends at {cut[-1][1]:.2f}, with no such jump. The figure adds the second "
        f"bankroll and then marks the October 2026 fill.",
    )  # fmt: skip
    x0, x1 = _year(rule[0][0]), _year(rule[-1][0])
    top = math.ceil(max(w for _, w, _ in rule) * 5) / 5
    panel = Panel(fig, (68, fig.body_top + 40, 560, 230), (x0, x1), (0.9, top))
    panel.grid_y([round(1.0 + 0.2 * k, 1) for k in range(round((top - 1.0) * 5) + 1)], 1)
    panel.head("Wealth, from 1")
    for year in range(2022, 2027):
        fig.text(panel.x(year), panel.top + panel.height + 16, str(year), "small", "middle")
    fig.motion = _stages(fig, panel, rule, cut, big)
    fig.legend(panel.top + panel.height + 44, [("fc1", "Recorded run"),
                                               ("fc2", "Orders stop at the release"),
                                               ("fneutral", "Bills")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 52
    return fig.render()


def _stages(fig: Figure, panel: Panel, rule: list[list[Any]], cut: list[list[Any]],
            big: dict[str, Any]) -> str:  # fmt: skip
    """Draw Figure 1's three stages, each in a group that the motion reveals in turn.

    Args:
        fig: The figure.
        panel: The wealth panel.
        rule: The recorded run's daily rows of the bankroll's and the bills' wealth.
        cut: The same rows of the run whose orders stop at the release.
        big: The row of the position that made the most.

    Returns:
        The motion's CSS.
    """
    styles = [reveal(f"s{i}", at, CYCLE) for i, at in enumerate(STAGES)]
    end = panel.x(_year(rule[-1][0])) + 6
    fig.marks.append('<g class="s0">')
    panel.curve([_year(d) for d, _, _ in rule], [b for _, _, b in rule], "line sneutral")
    panel.curve([_year(d) for d, _, _ in rule], [w for _, w, _ in rule], "line sc1")
    fig.text(end, panel.y(rule[-1][1]) + 4, "Recorded", "small")
    fig.text(end, panel.y(rule[-1][2]) + 12, "Bills", "small")
    fig.marks.append('</g><g class="s1">')
    panel.curve([_year(d) for d, _, _ in cut], [w for _, w, _ in cut], "line sc2")
    fig.text(end, panel.y(cut[-1][1]) + 4, "Stops at release", "small")
    fig.marks.append('</g><g class="s2">')
    day = big["decided"][:10]
    panel.vertical(_year(day), "line sneutral")
    fig.text(panel.x(_year(day)) - 6, panel.top + 14,
             f"Yes on {big['market']} at {big['price'] * 100:.1f}c: +${big['profit']:,.0f}",
             "small", "end")  # fmt: skip
    fig.marks.append("</g>")
    labels = ("1 of 3: the recorded run", "2 of 3: orders stop at the release",
              "3 of 3: the fill at the release")  # fmt: skip
    for (cls, css), label in zip(counter("n", list(STAGES), CYCLE), labels, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left, panel.top - 24, label, "small")
        fig.marks.append("</g>")
    return "".join(styles)


def calibration(lines: list[dict[str, Any]]) -> str:
    """Figure 2: the nowcast's chance, the share that won and the price, by band of chance.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    bands = [x for x in lines if x["experiment"] == "calibration"]
    wins = _line(lines, "wins")
    allg = _line(lines, "group", group="all")
    fig = Figure(
        [f"The sides bought won {allg['won_share']:.0%} of the time against a mean chance of "
         f"{allg['chance']:.0%}:",
         "in every band the nowcast was too sure, and the price was nearer the outcome"],
        ["Each band of the nowcast's chance for the side bought: the share of its settled",
         "positions that won (filled) and their mean price before the fee (open)"],
        f"Five bands of the nowcast's chance, from {bands[0]['chance']:.2f} to "
        f"{bands[-1]['chance']:.2f} on average. A diagonal marks a chance that comes true as "
        f"often as it says. Every band's share that won is below the diagonal: "
        + "; ".join(f"chance {b['chance']:.2f}, won {b['won_share']:.2f}, price {b['price']:.2f}"
                    f" ({b['count']} positions)" for b in bands)
        + f". In all, {wins['won']} of {wins['count']} won, against "
        f"{wins['expected_chance']:.1f} by the chances and {wins['expected_price']:.1f} by the "
        f"prices.",
    )  # fmt: skip
    panel = Panel(fig, (68, fig.body_top + 28, 400, 260), (0.2, 1.0), (0.2, 1.0))
    ticks = [0.2, 0.4, 0.6, 0.8, 1.0]
    panel.grid_x(ticks, 1)
    panel.grid_y(ticks, 1)
    panel.head("Share that won, or price")
    fig.line(panel.x(0.2), panel.y(0.2), panel.x(1.0), panel.y(1.0), "line sneutral")
    fig.text(panel.x(0.93), panel.y(0.97), "Chance comes true", "small", "end")
    for b in bands:
        x = panel.x(b["chance"])
        fig.line(x, panel.y(b["price"]), x, panel.y(b["won_share"]), "line sneutral")
        fig.dot(x, panel.y(b["won_share"]), 6, "fc1")
        fig.dot(x, panel.y(b["price"]), 5, "open sc2")
        fig.text(x + 9, panel.y(b["won_share"]) + 4, str(b["count"]), "small")
    panel.x_title("Mean chance of the band, under the nowcast with its 0.14-point error")
    fig.legend(panel.top + panel.height + 52, [("fc1", "Share that won; the number is the count"),
                                               ("open sc2", "Mean price paid")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


def concentration(lines: list[dict[str, Any]]) -> str:
    """Figure 3: the profit summed over the positions, from the best to the worst.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = [r for r in _line(lines, "positions")["rows"] if r["profit"] is not None]
    profits = sorted((r["profit"] for r in rows), reverse=True)
    total, run, path = sum(profits), 0.0, [(0, 0.0)]
    for k, p in enumerate(profits, 1):
        run += p
        path.append((k, run))
    peak = max(v for _, v in path)
    five = _line(lines, "group", group="without the 5 best")
    fig = Figure(
        [f"The best position made ${profits[0]:,.0f} of the ${total:,.0f}; without the five "
         f"best, the other {five['count']}",
         f"made ${five['profit']:,.0f}, or {five['on_stake']:+.1%} on each dollar staked"],
        [f"The profit after fees summed over the {len(rows)} settled positions of the recorded",
         "run, from the position that made the most to the one that lost the most"],
        f"A curve that jumps to ${profits[0]:,.0f} at the first position, climbs to a peak of "
        f"${peak:,.0f}, and then falls with the losing positions to ${total:,.0f} at position "
        f"{len(rows)}.",
    )  # fmt: skip
    high = math.ceil(peak / 20_000) * 20  # the axis is in thousands of dollars
    panel = Panel(fig, (78, fig.body_top + 28, 560, 220), (0, len(rows)), (0, high))
    panel.grid_y(list(range(0, high + 1, 20)), 0)
    panel.grid_x([0, 50, 100, 150, 200], 0)
    panel.head("Profit summed, thousands of $")
    panel.horizontal(total / 1000, "line sneutral")
    fig.text(panel.x(len(rows)) - 4, panel.y(total / 1000) - 6, f"All: ${total:,.0f}", "small",
             "end")  # fmt: skip
    fig.path([(panel.x(k), panel.y(v / 1000)) for k, v in path], "line sc1")
    fig.dot(panel.x(1), panel.y(profits[0] / 1000), 5, "fc1 ring")
    fig.text(panel.x(1) + 9, panel.y(profits[0] / 1000) + 4, "The October 2026 fill", "small")
    panel.x_title("Positions, ranked by profit")
    fig.bottom = panel.top + panel.height + 44
    return fig.render()


FIGURES = {
    PAPER / "media" / "wealth.svg": wealth,
    PAPER / "media" / "calibration.svg": calibration,
    PAPER / "media" / "concentration.svg": concentration,
}
