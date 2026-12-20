"""The figures of the paper that ranks Polymarket wallets across series (#3386).

``scripts/paper_figures.py`` registers each figure, so ``tests/test_paper_figures.py`` checks
that every SVG matches ``papers/polymarket-wallet-wide-ranking/results.jsonl``.
"""

from __future__ import annotations

import math
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import wallet_copy_figures  # noqa: E402
from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402
from wallet_copy_figures import _labels, _line  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "polymarket-wallet-wide-ranking"
CYCLE = "9s"  # the animated figure's loop
HOLD = 70.0  # the share of the loop, in percent, when the last ranking shows
# Each ranking of the persistence test, its colour class and its label.
RANKINGS = (
    ("series only", "c1", "Daily Bitcoin series only"),
    ("wider, same wallets", "c2", "All series, same wallets"),
    ("wider, every wallet", "c3", "All series, every wallet"),
)
TOP = "top 20 by skill"  # the latency group that the third figure draws


def scale(values: list[float], step: float) -> tuple[float, float]:
    """The panel's range: the values' range, out to whole steps, with 0 inside it.

    Args:
        values: The values.
        step: The grid's step.

    Returns:
        The low and the high end.
    """
    low = math.floor(min(0.0, *values) / step) * step
    high = math.ceil(max(0.0, *values) / step) * step
    return round(low, 2), round(high, 2)


def build_up(fig: Figure, panel: Panel, by: dict[str, list[dict[str, Any]]],
             rankings: Sequence[tuple[str, str, str]] = RANKINGS) -> str:  # fmt: skip
    """Draw each ranking's bars, one ranking at a time, with a label of the one shown.

    Args:
        fig: The figure.
        panel: The panel.
        by: Each ranking's rows of the decile table.
        rankings: Each ranking, its colour class and its label, in the order that they appear.

    Returns:
        The motion's CSS.
    """
    starts = [HOLD * i / (len(rankings) - 1) for i in range(len(rankings))]
    css = "".join(reveal(f"r{i}", at, CYCLE) for i, at in enumerate(starts))
    for i, (ranking, colour, _) in enumerate(rankings):
        fig.marks.append(f'<g class="r{i}">')
        for g in by[ranking][:-1]:
            x = panel.x(g["decile"]) + (i - 1) * 14
            fig.bar(x - 6, panel.y(0.0), 12, panel.y(g["mean"]) - panel.y(0.0), f"f{colour}")
        fig.marks.append("</g>")
    for (cls, style), (_, _, label) in zip(counter("n", starts, CYCLE), rankings, strict=True):
        css += style
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left + panel.width, panel.top - 8, f"Showing: {label}", "head", "end")
        fig.marks.append("</g>")
    return css


def deciles(lines: list[dict[str, Any]]) -> str:
    """Figure 1, animated: each decile's next 30 days under each ranking, one at a time.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    by = {r: _line(lines, "deciles", ranking=r)["rows"] for r, _, _ in RANKINGS}
    spreads = {r: rows[-1] for r, rows in by.items()}
    one, same, every = (spreads[r] for r, _, _ in RANKINGS)
    fig = Figure(
        [f"Ranking on every series gives a top-less-bottom spread of {every['mean'] * 100:+.1f}"
         f" points (t = {every['t']:.1f}),",
         f"against {one['mean'] * 100:+.1f} points (t = {one['t']:.1f}) for the daily Bitcoin "
         "series alone"],
        ["Mean return per dollar in the daily Bitcoin markets that settled in the 30 days after",
         "each cut-off, by decile of skill at the cut-off, under each ranking, before fees"],
        "Ten groups of three bars, one group per decile of skill at the cut-off. The bars "
        "build up one ranking at a time. On the Bitcoin series alone, the top decile less the "
        f"bottom is {one['mean'] * 100:+.1f} points, with a t-statistic of {one['t']:.1f}. On "
        f"every series, for the same wallets, it is {same['mean'] * 100:+.1f} points "
        f"(t = {same['t']:.1f}). On every series, for every wallet, it is "
        f"{every['mean'] * 100:+.1f} points (t = {every['t']:.1f}).",
    )  # fmt: skip
    groups = [g for rows in by.values() for g in rows[:-1]]
    low, high = scale([g["mean"] for g in groups], 0.05)
    panel = Panel(fig, (68, fig.body_top + 44, 590, 220), (0.5, 10.5), (low, high))
    panel.grid_y([round(low + 0.05 * k, 2) for k in range(round((high - low) * 20) + 1)], 2)
    panel.head("Mean return per dollar, next 30 days")
    panel.horizontal(0.0, "axis")
    fig.motion = build_up(fig, panel, by)
    for d in range(1, 11):
        fig.text(panel.x(d), panel.top + panel.height + 16, str(d), "small", "middle")
    panel.x_title("Decile of skill at the cut-off: 1 is the lowest t-statistic, 10 the highest")
    fig.legend(panel.top + panel.height + 52, [(f"f{c}", label) for _, c, label in RANKINGS])
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


def coverage(lines: list[dict[str, Any]]) -> str:
    """Figure 2: the eligible wallets at each cut-off, on one series and on every series.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = _line(lines, "coverage")["rows"]
    last = rows[-1]
    shares = [r["share with more"] for r in rows if r["share with more"] is not None]
    fig = Figure(
        [f"The other series add to the record of {statistics_mean(shares):.0%} of the "
         "eligible wallets on average,",
         f"and every series makes {last['eligible wider']:,} wallets eligible by the last "
         f"cut-off, against {last['eligible']:,}"],
        ["Wallets with at least 25 settled markets at each cut-off: in the daily Bitcoin series",
         "alone, and in every series pulled"],
        f"Two lines over {len(rows)} cut-offs from {rows[0]['cutoff']} to {last['cutoff']}. "
        f"Wallets eligible on the Bitcoin series alone grow to {last['eligible']:,}. Wallets "
        f"eligible on every series grow to {last['eligible wider']:,}.",
    )  # fmt: skip
    high = max(r["eligible wider"] for r in rows)
    top = 10 ** math.floor(math.log10(high)) if high else 1
    high = math.ceil(high / top) * top
    panel = Panel(fig, (68, fig.body_top + 28, 520, 220), (0, len(rows) - 1), (0, high))
    panel.grid_y([top * k for k in range(round(high / top) + 1)], 0)
    panel.head("Eligible wallets")
    xs = list(range(len(rows)))
    panel.curve(xs, [r["eligible"] for r in rows], "line sc1")
    panel.curve(xs, [r["eligible wider"] for r in rows], "line sc3")
    for i in (0, len(rows) - 1):
        fig.text(panel.x(i), panel.top + panel.height + 16, rows[i]["cutoff"], "small", "middle")
    _labels(fig, panel.left + panel.width + 6,
            [(panel.y(last["eligible"]), "Bitcoin series"),
             (panel.y(last["eligible wider"]), "Every series")])  # fmt: skip
    panel.x_title("Cut-off, 30 days apart")
    fig.bottom = panel.top + panel.height + 40
    return fig.render()


def statistics_mean(values: list[float]) -> float:
    """The mean of ``values``, or 0 for none.

    Args:
        values: The values.

    Returns:
        The mean.
    """
    return sum(values) / len(values) if values else 0.0


def delay_line(fig: Figure, panel: Panel, rows: list[dict[str, Any]], shift: float,
                colour: str) -> None:  # fmt: skip
    """Draw one ranking's line over the delays, with a dot and a range of 2 standard errors.

    Args:
        fig: The figure.
        panel: The panel.
        rows: The ranking's line of the results at each delay, in order.
        shift: The line's offset from each delay, in tenths of a delay.
        colour: The colour class.
    """
    xs = [panel.x(i + shift * 0.1) for i in range(len(rows))]
    fig.path([(x, panel.y(row["mean"])) for x, row in zip(xs, rows, strict=True)],
             f"line s{colour}")  # fmt: skip
    for x, row in zip(xs, rows, strict=True):
        fig.line(x, panel.y(row["mean"] - 2 * row["se"]), x,
                 panel.y(row["mean"] + 2 * row["se"]), f"range s{colour}")  # fmt: skip
        fig.dot(x, panel.y(row["mean"]), 5, f"f{colour} ring")


def latency(lines: list[dict[str, Any]]) -> str:
    """Figure 3: a follower of the top 20 wallets at each delay, under each ranking.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    found = [x for x in lines if x["experiment"] == "latency" and x["group"] == TOP]
    delays = list(dict.fromkeys(x["delay"] for x in found))
    by = {(x["ranking"], x["delay"]): x for x in found}
    shown = [(r, c, label) for r, c, label in RANKINGS if (r, delays[0]) in by]
    one, wide = (by[(shown[0][0], delays[1])], by[(shown[-1][0], delays[1])])
    late = by[(shown[-1][0], delays[-1])]
    fig = Figure(
        [f"Copying the top 20 wallets of every series pays {wide['mean']:+.1%} a dollar at the "
         "next trade,",
         f"against {one['mean']:+.1%} for the top 20 of the Bitcoin series, and "
         f"{late['mean']:+.1%} an hour later"],
        ["Mean return per dollar of a follower who buys the leader's side in the daily Bitcoin",
         "markets, by delay, after the taker fee; each bar spans 2 standard errors"],
        "Two lines over four delays: the leader's own price, the next trade, 1 minute and 1 "
        "hour. " + " ".join(
            f"Following the top 20 of the ranking '{label}' goes from "
            f"{round(by[(r, delays[0])]['mean'], 3) + 0.0:+.1%} to "
            f"{by[(r, delays[-1])]['mean']:+.1%}."
            for r, _, label in shown),
    )  # fmt: skip
    marks = [by[(r, d)] for r, _, _ in shown for d in delays]
    low, high = scale([x["mean"] + s * 2 * x["se"] for x in marks for s in (-1, 1)], 0.05)
    panel = Panel(fig, (68, fig.body_top + 28, 500, 220), (-0.4, len(delays) - 0.6), (low, high))
    panel.grid_y([round(low + 0.05 * k, 2) for k in range(round((high - low) * 20) + 1)], 2)
    panel.head("Mean return per dollar, after the fee")
    panel.horizontal(0.0, "axis")
    for k, (r, colour, _) in enumerate(shown):
        delay_line(fig, panel, [by[(r, d)] for d in delays], k - 0.5, colour)
    for i, d in enumerate(delays):
        fig.text(panel.x(i), panel.top + panel.height + 16, d, "small", "middle")
    panel.x_title("The follower's delay after the leader's trade")
    fig.legend(panel.top + panel.height + 52, [(f"f{c}", label) for _, c, label in shown])
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


# The rankings of the figure on both sides of each fill (#3408): (ranking, colour, label).
SIDES = (
    ("taker side, series only", "c1", "Taker side only"),
    ("both sides, series only, same wallets", "c2", "Both sides, same wallets"),
    ("both sides, series only, every wallet", "c3", "Both sides, every wallet"),
)


def sides(lines: list[dict[str, Any]]) -> str:
    """Figure 4: each decile's next 30 days, ranked on the taker side and on both sides.

    Args:
        lines: The paper's results, with those of ``scripts/wallet_both_sides_study.py``.

    Returns:
        The SVG.
    """
    by = {r: _line(lines, "deciles", ranking=r)["rows"] for r, _, _ in SIDES}
    one, same, every = (by[r][-1] for r, _, _ in SIDES)
    fig = Figure(
        [f"Ranking on both sides of each fill gives a top-less-bottom spread of "
         f"{same['mean'] * 100:+.1f} points (t = {same['t']:.1f}),",
         f"against {one['mean'] * 100:+.1f} points (t = {one['t']:.1f}) on the taker side, "
         f"and the top decile still loses {-by[SIDES[1][0]][-2]['mean']:.1%}"],
        ["Mean return per dollar in the daily Bitcoin markets that settled in the 30 days after",
         "each cut-off, by decile of skill in that series at the cut-off, before fees"],
        "Ten groups of three bars, one group per decile of skill at the cut-off. Ranked on the "
        f"taker side, the top decile less the bottom is {one['mean'] * 100:+.1f} points, with a "
        f"t-statistic of {one['t']:.1f}. Ranked on both sides, for the same wallets, it is "
        f"{same['mean'] * 100:+.1f} points (t = {same['t']:.1f}). Ranked on both sides, for "
        f"every wallet, it is {every['mean'] * 100:+.1f} points (t = {every['t']:.1f}).",
    )  # fmt: skip
    groups = [g for rows in by.values() for g in rows[:-1]]
    low, high = scale([g["mean"] for g in groups], 0.05)
    panel = Panel(fig, (68, fig.body_top + 28, 590, 220), (0.5, 10.5), (low, high))
    panel.grid_y([round(low + 0.05 * k, 2) for k in range(round((high - low) * 20) + 1)], 2)
    panel.head("Mean return per dollar, next 30 days")
    panel.horizontal(0.0, "axis")
    for i, (ranking, colour, _) in enumerate(SIDES):
        for g in by[ranking][:-1]:
            x = panel.x(g["decile"]) + (i - 1) * 14
            fig.bar(x - 6, panel.y(0.0), 12, panel.y(g["mean"]) - panel.y(0.0), f"f{colour}")
    for d in range(1, 11):
        fig.text(panel.x(d), panel.top + panel.height + 16, str(d), "small", "middle")
    panel.x_title("Decile of skill at the cut-off: 1 is the lowest t-statistic, 10 the highest")
    fig.legend(panel.top + panel.height + 52, [(f"f{c}", label) for _, c, label in SIDES])
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


# This paper's figures, and the earlier paper's, so that paper_figures.py imports one module.
FIGURES = {
    **wallet_copy_figures.FIGURES,
    **{PAPER / "media" / f"{f.__name__}.svg": f for f in (deciles, coverage, latency, sides)},
}
