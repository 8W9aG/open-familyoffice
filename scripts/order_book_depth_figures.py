"""The figures of the paper on order-book depth (#2436), from its results.

``scripts/order_book_depth_study.py`` writes the results. ``scripts/paper_figures.py``
registers each figure, so its test draws them again and fails if a file differs from the
results.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import animate, translate  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "order-book-depth"
LOW, HIGH = 2, 10  # the capacity axis, as powers of ten dollars
CYCLE = "7s"
# The markets in the order of their rows, thinnest first by median capacity.
ORDER = ("crypto", "commodities", "bonds", "mixed", "equities", "futures")
COLOUR = {"hourly": "fc2", "slower": "fc1"}


def _log(value: float) -> float:
    """A capacity's place on the axis: its power of ten, kept inside the axis.

    Args:
        value: The capacity, in dollars.

    Returns:
        Its power of ten, between ``LOW`` and ``HIGH``.
    """
    return min(max(math.log10(value), LOW), HIGH)


def _dollars(power: int) -> str:
    """A tick's label: ``$1k``, ``$1m`` or ``$1bn`` and so on.

    Args:
        power: The tick's power of ten.

    Returns:
        The label.
    """
    for step, unit in ((9, "bn"), (6, "m"), (3, "k")):
        if power >= step:
            return f"${10 ** (power - step):g}{unit}"
    return f"${10**power:g}"


def _axis(fig: Figure, top: float, rows: int, head: str) -> Panel:
    """The capacity panel, with one row per market and a line at the project's capital.

    Args:
        fig: The figure.
        top: The panel's top, in pixels.
        rows: How many market rows it has.
        head: The panel's name.

    Returns:
        The panel.
    """
    panel = Panel(fig, (120, top, 600, 30.0 * rows), (LOW, HIGH), (0, rows))
    for power in range(LOW, HIGH + 1):
        panel.vertical(power, "grid")
        fig.text(panel.x(power), panel.top + panel.height + 15, _dollars(power), "small", "middle")
    panel.vertical(5, "dip")
    panel.head(head)
    panel.x_title("Capital at which the largest position is 10% of the mean bar volume")
    return panel


def _strategies(lines: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The strategy lines of the results.

    Args:
        lines: The paper's results.

    Returns:
        The lines whose kind is ``strategy``.
    """
    return [line for line in lines if line["kind"] == "strategy"]


def markets(lines: list[dict[str, Any]]) -> str:
    """Figure 1: each strategy's capacity over its whole run, by market.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = _strategies(lines)
    total = next(g for g in lines if g["kind"] == "group" and g["market"] == "all"
                 and g["horizon"] == "all")  # fmt: skip
    sized = total["n"] - total["no_volume"]
    fig = Figure(
        [f"Started with $100k, {total['past_cap']} of {sized} strategies hold more than 10% of "
         "a bar's mean volume",
         "at some point in their run; crypto strategies do so most"],
        ["Each dot is one price strategy: the starting capital at which its largest position, "
         "on its compounded",
         "wealth, is 10% of the mean volume of the 20 bars before it. The grey line is $100k"],
        f"Dots for {sized} strategies in {len(ORDER)} rows, one per market, on a log scale of "
        f"capital from $100 to $10bn. Crypto's dots lie furthest left. {total['no_volume']} "
        "strategies, every currency strategy among them, report no volume and have no dot.",
    )  # fmt: skip
    panel = _axis(fig, fig.body_top + 24, len(ORDER), "Market")
    for k, market in enumerate(ORDER):
        y = panel.y(len(ORDER) - k - 0.5)
        mine = [r for r in rows if r["market"] == market and r["capacity"]]
        fig.text(panel.left - 8, y + 4, f"{market} ({len(mine)})", "small", "end")
        for i, r in enumerate(sorted(mine, key=lambda r: r["id"])):
            jitter = ((i * 7) % 11 - 5) * 1.6  # spread the dots of a row a little
            cls = COLOUR["hourly" if r["horizon"] == "hourly" else "slower"]
            fig.dot(panel.x(_log(r["capacity"])), y + jitter, 3, cls)
    fig.legend(panel.top + panel.height + 52,
               [(COLOUR["slower"], "daily or slower"), (COLOUR["hourly"], "hourly")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


def today(lines: list[dict[str, Any]]) -> str:  # long-function: one figure, its text first
    """Figure 2, animated: the passing strategies' capacity, whole run against the last year.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = [line for line in lines if line["kind"] == "today" and line["whole"]]
    rows = [r for r in rows if r["capacity"]]
    ratios = sorted(r["capacity"] / r["whole"] for r in rows)
    median = ratios[len(ratios) // 2] if len(ratios) % 2 else (
        ratios[len(ratios) // 2 - 1] + ratios[len(ratios) // 2]) / 2  # fmt: skip
    fig = Figure(
        [f"At $100k of wealth in their last year, the passing strategies' median capacity is "
         f"{median:,.0f}×",
         "the capacity that their whole run's worst point gives"],
        ["Each dot is one strategy whose verdict is candidate or paper trade. It starts at its "
         "whole run's",
         "capacity, as in Figure 1, and moves to the capacity of its largest position in its last "
         "year, at $100k"],
        f"{len(rows)} dots in rows by market move right on a log scale of capital, from their "
        "whole-run capacity to their last year's capacity. The median dot moves by a factor of "
        f"{median:,.0f}.",
    )  # fmt: skip
    present = [m for m in ORDER if any(r["market"] == m for r in rows)]
    panel = _axis(fig, fig.body_top + 24, len(present), "Market")
    styles = []
    for k, market in enumerate(present):
        y = panel.y(len(present) - k - 0.5)
        mine = sorted((r for r in rows if r["market"] == market), key=lambda r: r["id"])
        fig.text(panel.left - 8, y + 4, f"{market} ({len(mine)})", "small", "end")
        for i, r in enumerate(mine):
            jitter = ((i * 7) % 11 - 5) * 1.6
            start = (panel.x(_log(r["whole"])), y + jitter)
            end = (panel.x(_log(r["capacity"])), y + jitter)
            fig.dot(*start, 2, "fneutral soft")
            name = f"m{k}_{i}"
            styles.append(animate(name, [("0%,15%", translate(*start)), ("70%", translate(*end))],
                                  CYCLE, timing="ease-in-out", hold=translate(*end),
                                  rest=translate(*end) + ";opacity:1"))  # fmt: skip
            cls = COLOUR["hourly" if r["horizon"] == "hourly" else "slower"]
            fig.marks.append(f'<circle class="{cls} {name}" cx="0" cy="0" r="3.5"/>')
    fig.motion = "".join(styles)
    fig.legend(panel.top + panel.height + 52,
               [("fneutral", "whole run"), (COLOUR["slower"], "last year, daily or slower"),
                (COLOUR["hourly"], "last year, hourly")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


def curve(lines: list[dict[str, Any]]) -> str:  # long-function: one figure, its text first
    """Figure 3: the share of each market's strategies past the cap, as the capital grows.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    points = [line for line in lines if line["kind"] == "curve"]
    at = {m: [p for p in points if p["market"] == m] for m in (*ORDER, "all")}
    every = at["all"]
    million = next(p for p in every if p["capital"] == 1e6)
    fig = Figure(
        [f"At $1m of starting capital, {million['past']} of {million['n']} strategies would "
         "take more than 10% of a bar",
         "at their worst point, which is where the volume cap starts to cut their fills"],
        ["The share of each market's strategies whose largest position exceeds 10% of the mean "
         "bar volume,",
         "by starting capital, on a log scale; the grey line is the project's $100k"],
        "One line per market and a thick line for all strategies, each rising from near 0 at "
        "$10k to 1 by $10bn. Crypto rises first, futures last.",
    )  # fmt: skip
    panel = Panel(fig, (120, fig.body_top + 24, 600, 220), (4, 10), (0, 1))
    panel.grid_y([0, 0.25, 0.5, 0.75, 1], 2)
    for power in range(4, 11):
        panel.vertical(power, "grid")
        fig.text(panel.x(power), panel.top + panel.height + 15, _dollars(power), "small", "middle")
    panel.vertical(5, "dip")
    panel.head("Share of strategies past the cap")
    panel.x_title("Starting capital")
    classes = dict(zip(ORDER, ("sc2", "sc3", "sneutral", "swash", "sc1", "sc1"), strict=True))
    for market in ORDER:
        mine = at[market]
        if not mine or not mine[0]["n"]:
            continue
        xs = [math.log10(p["capital"]) for p in mine]
        ys = [p["past"] / p["n"] for p in mine]
        dash = ' stroke-dasharray="5 4"' if market == "futures" else ""
        steps = "L".join(f"{panel.x(a):.1f} {panel.y(b):.1f}" for a, b in zip(xs, ys, strict=True))
        fig.marks.append(f'<path class="line {classes[market]}"{dash} d="M{steps}"/>')
    panel.curve([math.log10(p["capital"]) for p in every], [p["past"] / p["n"] for p in every],
                "curve")  # fmt: skip
    keys = {"sc2": "fc2", "sc3": "fc3", "sneutral": "fneutral", "swash": "fwash", "sc1": "fc1"}
    fig.legend(panel.top + panel.height + 52,
               [(keys[classes[m]], m + (" (dashed)" if m == "futures" else "")) for m in ORDER]
               + [("ink", "all")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (markets, today, curve)}
