"""The figures of the paper on ``polymarket-btc-monthly-taker-flow-fade`` (#1982).

``scripts/paper_figures.py`` registers each figure, so ``tests/test_paper_figures.py`` checks
that every SVG matches ``papers/polymarket-btc-monthly-taker-flow-fade/results.jsonl``.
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

PAPER = Path(__file__).resolve().parents[1] / "papers" / "polymarket-btc-monthly-taker-flow-fade"
CYCLE = "12s"  # the animated figure's loop
HOLD = 85.0  # the share of the loop, in percent, when the last position shows
BIN = 0.05  # the width of the null histogram's bins, in return on each dollar
SPLIT = "2025-05-01"  # the first day after the source's sample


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


def settled(lines: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The rows of the positions that settled, in the order of their decisions.

    Args:
        lines: The paper's results.

    Returns:
        The rows.
    """
    return [r for r in _line(lines, "positions")["rows"] if r["payout"] is not None]


def _build_up(fig: Figure, panel: Panel, curve: list[list[Any]],
              rows: list[dict[str, Any]]) -> float:  # fmt: skip
    """Draw the bankroll one position at a time, with each position's dot on a strip below.

    Args:
        fig: The figure.
        panel: The wealth panel.
        curve: The daily rows of the bankroll's and the bills' wealth.
        rows: The settled positions' rows.

    Returns:
        The strip's y pixel.
    """
    strip = panel.top + panel.height + 34
    fig.text(panel.left - 7, strip + 4, "Positions", "small", "end")
    starts = [HOLD * i / len(rows) for i in range(len(rows))]
    styles = [reveal(f"p{i}", at, CYCLE) for i, at in enumerate(starts)]
    ends = [*(r["decided"] for r in rows[1:]), curve[-1][0]]
    for i, (row, end) in enumerate(zip(rows, ends, strict=True)):
        fig.marks.append(f'<g class="p{i}">')
        part = [(d, w) for d, w, _ in curve if (i == 0 or d >= row["decided"]) and d <= end]
        fig.path([(panel.x(_year(d)), panel.y(w)) for d, w in part], "line sc1")
        cls = "fc1" if row["payout"] == 1.0 else "open sc2"
        fig.dot(panel.x(_year(row["decided"])), strip, 4, cls)
        fig.marks.append("</g>")
    for (cls, css), i in zip(counter("n", starts, CYCLE), range(len(rows)), strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left + 8, panel.top + 14, f"{i + 1} of {len(rows)} positions", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    return strip


def wealth(lines: list[dict[str, Any]]) -> str:
    """Figure 1, animated: the bankroll against bills, built up one position at a time.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    curve = _line(lines, "curve")["rows"]
    rows = settled(lines)
    rule = _line(lines, "run", run="rule")
    won = sum(r["payout"] == 1.0 for r in rows)
    fig = Figure(
        [f"The bankroll grew {rule['total']:.0%} in 26 months, against bills' "
         f"{curve[-1][2] - 1:.0%}, with {won} of",
         f"{len(rows)} positions won; each step is one market bought and held to its end"],
        ["Wealth of the bankroll and of bills, from 1 at 3 October 2024; a dot marks each",
         "position's decision, filled when it won and open when it lost"],
        f"A line of the bankroll's wealth rises in steps from 1 to {curve[-1][1]:.2f} between "
        f"October 2024 and December 2026, above a smooth line of bills that ends at "
        f"{curve[-1][2]:.2f}. Dots on a strip below mark the {len(rows)} positions: {won} won "
        f"and {len(rows) - won} lost. The figure builds up one position at a time.",
    )  # fmt: skip
    x0, x1 = _year(curve[0][0]), _year(curve[-1][0])
    top = math.ceil(max(w for _, w, _ in curve) * 10) / 10
    panel = Panel(fig, (68, fig.body_top + 28, 590, 220), (x0, x1), (0.9, top))
    panel.grid_y([round(0.9 + 0.1 * k, 1) for k in range(round((top - 0.9) * 10) + 1)], 1)
    panel.head("Wealth, from 1")
    for year in (2025, 2026):
        fig.text(panel.x(year), panel.top + panel.height + 16, str(year), "small", "middle")
    panel.vertical(_year(SPLIT), "line sneutral")
    fig.text(panel.x(_year(SPLIT)) + 4, panel.top + 14, "Source's sample ends", "small")
    panel.curve([_year(d) for d, _, _ in curve], [b for _, _, b in curve], "line sneutral")
    strip = _build_up(fig, panel, curve, rows)
    entries = [("fc1", "Bankroll, and a position that won"),
               ("open sc2", "A position that lost"), ("fneutral", "Bills")]  # fmt: skip
    fig.legend(strip + 26, entries)
    fig.bottom = strip + 34
    return fig.render()


def positions(lines: list[dict[str, Any]]) -> str:
    """Figure 2: each settled position's price, its strike's direction and whether it won.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = settled(lines)
    groups = {x["group"]: x for x in lines if x["experiment"] == "group"}
    up, down = groups["upside strike"], groups["downside strike"]
    fig = Figure(
        [f"On upside strikes {up['won']} of {up['count']} positions won "
         f"({up['on_stake']:+.0%} on each dollar);",
         f"on downside strikes {down['won']} of {down['count']} ({down['on_stake']:+.0%})"],
        ["Each settled position at the mean price it paid for one contract, before the fee,",
         "in a row for the positions that won and a row for those that lost"],
        f"Two rows of dots over a price axis from 0 to 1. The upper row holds the "
        f"{sum(r['payout'] == 1.0 for r in rows)} positions that won and the lower row the "
        f"{sum(r['payout'] == 0.0 for r in rows)} that lost. Dots for upside strikes are "
        f"mostly in the upper row. Dots for downside strikes split evenly between the rows.",
    )  # fmt: skip
    panel = Panel(fig, (100, fig.body_top + 28, 560, 140), (0.0, 1.0), (-0.5, 1.5))
    panel.grid_x([0.0, 0.2, 0.4, 0.6, 0.8, 1.0], 1)
    panel.head("Positions by outcome")
    for value, label in ((1, "Won"), (0, "Lost")):
        fig.text(panel.left - 10, panel.y(value) + 4, label, "head", "end")
    for k, row in enumerate(sorted(rows, key=lambda r: r["price"])):
        lift = (k % 3 - 1) * 0.18  # spread close dots up and down
        cls = "fc1" if row["direction"] == "up" else "fc2"
        fig.dot(panel.x(row["price"]), panel.y(row["payout"] + lift), 5, f"{cls} ring")
    panel.x_title("Price paid for one contract of the side bought, $")
    fig.legend(panel.top + panel.height + 52, [("fc1", "Upside strike (reach)"),
                                               ("fc2", "Downside strike (dip to)")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


def nulls(lines: list[dict[str, Any]]) -> str:
    """Figure 3: the rule's return on each dollar among sets of the same markets' days.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    sides = _line(lines, "null", null="the rule's sides")
    rand = _line(lines, "null", null="random side")
    values, rule = sides["values"], sides["rule"]
    low = math.floor(min(values) / BIN) * BIN
    bins = int(math.ceil((max(*values, rule) - low) / BIN)) + 1
    counts = [0] * bins
    for v in values:
        counts[int((v - low) // BIN)] += 1
    fig = Figure(
        [f"Only {sides['p_value']:.1%} of {sides['size']:,} sets of the same markets, bought on "
         f"the same sides,",
         f"match the rule's {rule:+.0%} on each dollar ({rand['p_value']:.1%} with random sides)"],
        ["The mean return on each dollar of 28 positions in markets that the rule could have",
         "bought, at a random eligible day each, priced at the last trade with the fee"],
        f"A histogram of {sides['size']:,} mean returns from {min(values):+.0%} to "
        f"{max(values):+.0%}, centred near {sides['p50']:+.0%}. A line marks the rule's "
        f"{rule:+.0%}, in the right tail.",
    )  # fmt: skip
    top = math.ceil((max(counts) + 150) / 200) * 200
    panel = Panel(fig, (68, fig.body_top + 28, 590, 220), (low, low + bins * BIN), (0, top))
    panel.grid_y(list(range(0, top + 1, 200)), 0)
    panel.head("Sets of positions, count")
    for i, c in enumerate(counts):
        x0 = panel.x(low + i * BIN)
        fig.bar(x0 + 1, panel.y(c), panel.x(low + (i + 1) * BIN) - x0 - 2,
                panel.y(0) - panel.y(c), "fneutral")  # fmt: skip
    panel.vertical(rule, "line sc1")
    fig.text(panel.x(rule) - 4, panel.top + 14, f"The rule {rule:+.0%}", "small", "end")
    for k in range(math.ceil(low * 4), math.floor((low + bins * BIN) * 4) + 1):
        fig.text(panel.x(k / 4), panel.top + panel.height + 16, f"{k / 4:+.0%}", "small",
                 "middle")  # fmt: skip
    panel.x_title("Mean return on each dollar staked")
    fig.bottom = panel.top + panel.height + 44
    return fig.render()


def grid(lines: list[dict[str, Any]]) -> str:
    """Figure 4: the return on each dollar over the imbalance edge, for each lookback.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    cells = [x for x in lines if x["experiment"] == "grid"]
    lookbacks = sorted({x["lookback"] for x in cells})
    edges = sorted({x["edge"] for x in cells})
    cell = {(x["edge"], x["lookback"]): x for x in cells}
    loose, chosen = cell[(edges[0], 7)], cell[(0.7, 7)]
    fig = Figure(
        [f"Every edge earned on each dollar staked, from {loose['on_stake']:+.0%} at "
         f"{edges[0]:.1f} to {chosen['on_stake']:+.0%}",
         "at the spec's 0.7; a looser edge buys more markets for less on each one"],
        ["The return on each dollar staked over the imbalance edge, one line for each lookback;",
         "the 14-day line lies under the 7-day line from 0.6; read to describe, not as trials"],
        "Three lines over the edges 0.5 to 0.9, for lookbacks of "
        + ", ".join(str(lb) for lb in lookbacks)
        + " days. Each is above zero at every edge. "
        + "; ".join(f"at {e:.1f}, {cell[(e, 7)]['on_stake']:+.0%} from {cell[(e, 7)]['settled']} "
                    f"positions" for e in edges)
        + ", for the lookback of 7 days. The lines of 7 and 14 days coincide from 0.6 on.",
    )  # fmt: skip
    top = math.ceil(max(x["on_stake"] for x in cells) * 10) / 10 + 0.1  # room for the labels
    panel = Panel(fig, (68, fig.body_top + 28, 590, 200), (0.45, 0.95), (0.0, top))
    panel.grid_y([k / 10 for k in range(round(top * 10) + 1)], 1)
    panel.grid_x(edges, 1)
    panel.head("Return on each dollar staked")
    # The spec's 7 days is drawn last, on top of the 14 days that it matches from 0.6.
    for lb, cls in sorted(zip(lookbacks, ("sc2", "sc1", "sc3"), strict=True),
                          key=lambda pair: pair[0] == 7):  # fmt: skip
        panel.curve(edges, [cell[(e, lb)]["on_stake"] for e in edges], f"line {cls}")
    for e in edges:
        x = cell[(e, 7)]
        fig.text(panel.x(e), panel.y(x["on_stake"]) - 9, f"{x['settled']}", "small", "middle")
    fig.dot(panel.x(0.7), panel.y(chosen["on_stake"]), 5, "fc1 ring")
    panel.x_title("Imbalance edge; the numbers are the settled positions at 7 days")
    fig.legend(panel.top + panel.height + 52, [("fc2", "3 days"), ("fc1", "7 days (the spec)"),
                                               ("fc3", "14 days")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (wealth, positions, nulls, grid)}
