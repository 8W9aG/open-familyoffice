"""The figures of the paper on the insider-copy family (#3385).

``scripts/paper_figures.py`` registers each figure, so ``tests/test_paper_figures.py`` checks
that every SVG matches ``papers/insider-copy/results.jsonl``.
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
from insider_purchases_figures import FIGURES as PURCHASES  # noqa: E402
from wallet_copy_figures import _labels, _line  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "insider-copy"
CYCLE = "8s"  # the animated figure's loop
HOLD = 80.0  # the share of the loop, in percent, when the last holding shows
# Each unit's key, its colour and its label.
UNITS = (
    ("insider-copy-skilled", "1", "Skilled insiders"),
    ("insider-copy-hashed", "3", "Insiders by hash (control)"),
    ("insider-open-market-buyers", "2", "Any insider purchase"),
)
# Each follow group, its colour class, whether its dots are open, and its label.
GROUPS = (
    ("skilled", "c1", False, "Skilled insiders"),
    ("hashed", "c3", True, "Insiders by hash"),
    ("all purchases", "neutral", False, "Every purchase"),
)


def _ticks(low: float, high: float, step: float) -> list[float]:
    """The grid lines from ``low`` to ``high``, ``step`` apart.

    Args:
        low: The first.
        high: The last.
        step: The gap.

    Returns:
        The values, rounded to 4 places.
    """
    return [round(low + step * k, 4) for k in range(round((high - low) / step) + 1)]


def wealth(lines: list[dict[str, Any]]) -> str:
    """Figure 1: each unit's wealth against buy-and-hold of the universe.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    curves = {u: _line(lines, "record", member=u)["wealth"] for u, _, _ in UNITS}
    base = curves[UNITS[0][0]]
    ends = {u: rows[-1][1] for u, rows in curves.items()}
    skilled, hashed, anyone = (ends[u] for u, _, _ in UNITS)
    fig = Figure(
        [f"Copying skilled insiders grew 1 to {skilled:.2f}, against {hashed:.2f} for insiders "
         "chosen",
         f"by a hash and {base[-1][2]:.2f} for buy-and-hold of the universe"],
        [f"Wealth of each unit and of buy-and-hold, from 1 on {base[0][0]}, net of costs; "
         "weekly holdings",
         "of S&P 100 members whose chosen insiders bought on the open market in 126 bars"],
        f"Four lines of wealth from {base[0][0][:4]} to {base[-1][0][:4]}. Copying the skilled "
        f"insiders ends at {skilled:.2f}, insiders chosen by a hash at {hashed:.2f}, any "
        f"insider purchase at {anyone:.2f}, and buy-and-hold of the universe at "
        f"{base[-1][2]:.2f}.",
    )  # fmt: skip
    values = [w for rows in curves.values() for _, w, _ in rows] + [b for _, _, b in base]
    high = math.ceil(max(values))
    x0, x1 = _year(base[0][0]), _year(base[-1][0])
    panel = Panel(fig, (68, fig.body_top + 28, 520, 240), (x0, x1), (0.0, float(high)))
    step = 1.0 if high <= 8 else 2.0
    panel.grid_y(_ticks(0.0, float(high), step), 0)
    panel.head("Wealth, from 1")
    for year in range(math.ceil(x0 / 4) * 4, int(x1) + 1, 4):
        fig.text(panel.x(year), panel.top + panel.height + 16, str(year), "small", "middle")
    panel.curve([_year(d) for d, _, _ in base], [b for _, _, b in base], "line sneutral")
    for unit, colour, _ in UNITS:
        rows = curves[unit]
        panel.curve([_year(d) for d, _, _ in rows], [w for _, w, _ in rows], f"line sc{colour}")
    _labels(fig, panel.left + panel.width + 6, [(panel.y(base[-1][2]), "Buy-and-hold")]
            + [(panel.y(ends[u]), label) for u, _, label in UNITS])  # fmt: skip
    fig.legend(panel.top + panel.height + 40, [(f"fc{c}", label) for _, c, label in UNITS])
    fig.bottom = panel.top + panel.height + 48
    return fig.render()


def persistence(lines: list[dict[str, Any]]) -> str:
    """Figure 2: each quintile of skill's mean signed outcome over the next 126 bars.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    found = _line(lines, "persistence", outcome="signed excess, 126 bars")
    groups, spread = found["quintiles"], found["spread"]
    fig = Figure(
        [f"Skill at a trade barely ranks its outcome: the top fifth of insiders beat the bottom "
         f"by {spread['mean']:+.1%}",
         f"over the next 126 bars (t = {spread['t']:.1f}, Newey-West, {spread['n']} months)"],
        ["Mean signed return over the equal-weighted universe in the 126 bars after each "
         "eligible insider's",
         "trade, by quintile of skill that month; a sale counts with its sign turned; each bar "
         "spans 2 standard errors"],
        f"Five bars, one per quintile of skill. The bottom quintile is at "
        f"{groups[0]['mean']:+.1%} and the top at {groups[-1]['mean']:+.1%}. The monthly "
        f"spread of the top over the bottom is {spread['mean']:+.1%}, with a t-statistic of "
        f"{spread['t']:.1f}.",
    )  # fmt: skip
    low = min(0.0, math.floor(min(g["mean"] - 2 * g["se"] for g in groups) * 50) / 50)
    high = max(0.0, math.ceil(max(g["mean"] + 2 * g["se"] for g in groups) * 50) / 50)
    panel = Panel(fig, (68, fig.body_top + 28, 520, 220), (0.5, 5.5), (low, high))
    panel.grid_y(_ticks(low, high, 0.02), 2)
    panel.head("Mean signed excess return, next 126 bars")
    panel.horizontal(0.0, "axis")
    for g in groups:
        x = panel.x(g["quintile"])
        fig.bar(x - 24, min(panel.y(0.0), panel.y(g["mean"])), 48,
                abs(panel.y(g["mean"]) - panel.y(0.0)), "fc1")  # fmt: skip
        fig.line(x, panel.y(g["mean"] - 2 * g["se"]), x, panel.y(g["mean"] + 2 * g["se"]),
                 "range sneutral")  # fmt: skip
        fig.text(x, panel.top + panel.height + 16, str(g["quintile"]), "small", "middle")
    panel.x_title("Quintile of skill: 1 is the lowest t-statistic, 5 the highest")
    fig.bottom = panel.top + panel.height + 40
    return fig.render()


def _build_up(fig: Figure, panel: Panel, by: dict[str, dict[str, Any]],
              keys: list[str]) -> str:  # fmt: skip
    """Draw each group's marks at each holding, one holding at a time, with a counter.

    Args:
        fig: The figure.
        panel: The panel.
        by: Each group's line of the results.
        keys: The holdings' fields, such as ``x5``, in order.

    Returns:
        The motion's CSS.
    """
    starts = [HOLD * i / (len(keys) - 1) for i in range(len(keys))]
    styles = [reveal(f"h{i}", at, CYCLE) for i, at in enumerate(starts)]
    for i, key in enumerate(keys):
        fig.text(panel.x(i), panel.top + panel.height + 16, f"{key[1:]} bars", "small", "middle")
        fig.marks.append(f'<g class="h{i}">')
        for k, (group, colour, hollow, _) in enumerate(GROUPS):
            x, row = panel.x(i + (k - 1) * 0.08), by[group][key]
            fig.line(x, panel.y(row["mean"] - 2 * row["se"]), x,
                     panel.y(row["mean"] + 2 * row["se"]), f"range s{colour}")  # fmt: skip
            if i:
                prev = by[group][keys[i - 1]]
                fig.line(panel.x(i - 1 + (k - 1) * 0.08), panel.y(prev["mean"]), x,
                         panel.y(row["mean"]), f"line s{colour}")  # fmt: skip
            fig.dot(x, panel.y(row["mean"]), 5, f"open s{colour}" if hollow else f"f{colour} ring")
        fig.marks.append("</g>")
    for (cls, css), key in zip(counter("n", starts, CYCLE), keys, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left + panel.width, panel.top - 8, f"Held: {key[1:]} bars", "head", "end")
        fig.marks.append("</g>")
    return "".join(styles)


def follow(lines: list[dict[str, Any]]) -> str:
    """Figure 3, animated: a follower's excess return after a purchase, by holding.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    by = {x["group"]: x for x in lines if x["experiment"] == "follow"}
    keys = sorted((k for k in by["skilled"] if k.startswith("x")), key=lambda k: int(k[1:]))
    skilled, everyone = by["skilled"][keys[-1]], by["all purchases"][keys[-1]]
    fig = Figure(
        [f"Copying skilled insiders' purchases earns no edge: {skilled['mean']:+.1%} over the "
         "universe",
         f"after 126 bars, against {everyone['mean']:+.1%} for every insider purchase"],
        ["Mean return over the equal-weighted universe from the close of the first bar at "
         "which a purchase",
         "was public, by holding, with each month's purchases averaged first; each bar spans "
         "2 standard errors"],
        f"Three lines over {len(keys)} holdings, from {keys[0][1:]} to {keys[-1][1:]} bars. "
        f"Purchases by skilled insiders reach {skilled['mean']:+.1%}, by insiders chosen by a "
        f"hash {by['hashed'][keys[-1]]['mean']:+.1%}, and every purchase "
        f"{everyone['mean']:+.1%}. The lines build up one holding at a time.",
    )  # fmt: skip
    marks = [by[g][k] for g, *_ in GROUPS for k in keys]
    low = min(0.0, math.floor(min(x["mean"] - 2 * x["se"] for x in marks) * 25) / 25)
    high = math.ceil(max(x["mean"] + 2 * x["se"] for x in marks) * 25) / 25
    panel = Panel(fig, (68, fig.body_top + 44, 500, 220), (-0.4, len(keys) - 0.6), (low, high))
    panel.grid_y(_ticks(low, high, 0.04), 2)
    panel.head("Mean excess return after a purchase")
    panel.horizontal(0.0, "axis")
    fig.motion = _build_up(fig, panel, by, keys)
    _labels(fig, panel.left + panel.width + 10,
            [(panel.y(by[g][keys[-1]]["mean"]), label) for g, _, _, label in GROUPS])  # fmt: skip
    panel.x_title("How long the follower holds, in trading days")
    entries = [(f"open s{c}" if h else f"f{c}", label) for _, c, h, label in GROUPS]
    fig.legend(panel.top + panel.height + 56, entries)
    fig.bottom = panel.top + panel.height + 64
    return fig.render()


FIGURES = {PAPER / "media" / f"{f.__name__}.svg": f for f in (wealth, persistence, follow)}
FIGURES |= PURCHASES  # the paper on purchases alone (#3538)
