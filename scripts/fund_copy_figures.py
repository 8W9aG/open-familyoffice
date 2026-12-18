"""The figures of the paper on the fund-copy family (#3391).

``scripts/paper_figures.py`` registers each figure, so ``tests/test_paper_figures.py`` checks
that every SVG matches ``papers/fund-copy/results.jsonl``.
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
from insider_copy_figures import _ticks  # noqa: E402
from wallet_copy_figures import _labels, _line  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "fund-copy"
CYCLE = "8s"  # the animated figure's loop
HOLD = 80.0  # the share of the loop, in percent, when the last holding shows
# Each unit's key, its colour and its label.
UNITS = (("fund-copy-skilled", "1", "Skilled filers"),
         ("fund-copy-hashed", "3", "Filers by hash"))  # fmt: skip
# Each follow group, its colour class, whether its dots are open, and its label.
GROUPS = (
    ("skilled", "c1", False, "Skilled filers"),
    ("hashed", "c3", True, "Filers by hash"),
    ("all opened", "neutral", False, "Every opened position"),
)


def wealth(lines: list[dict[str, Any]]) -> str:
    """Figure 3: each unit's wealth against buy-and-hold of the universe.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    curves = {u: _line(lines, "record", member=u)["wealth"] for u, _, _ in UNITS}
    base = curves[UNITS[0][0]]
    ends = {u: rows[-1][1] for u, rows in curves.items()}
    skilled, hashed = (ends[u] for u, _, _ in UNITS)
    fig = Figure(
        [f"Copying skilled 13F filers grew 1 to {skilled:.2f}, against {hashed:.2f} for filers "
         "chosen",
         f"by a hash and {base[-1][2]:.2f} for buy-and-hold of the universe"],
        [f"Wealth of each unit and of buy-and-hold, from 1 on {base[0][0]}, net of costs; "
         "weekly holdings of",
         "S&P 100 members that more chosen filers opened than closed in the last 63 bars"],
        f"Three lines of wealth from {base[0][0][:4]} to {base[-1][0][:4]}. Copying the skilled "
        f"filers ends at {skilled:.2f}, filers chosen by a hash at {hashed:.2f}, and "
        f"buy-and-hold of the universe at {base[-1][2]:.2f}. A vertical line marks "
        f"{_line(lines, 'since', member=UNITS[0][0])['first']}, the first day that a rule held "
        "stocks.",
    )  # fmt: skip
    values = [w for rows in curves.values() for _, w, _ in rows] + [b for _, _, b in base]
    high = math.ceil(max(values))
    x0, x1 = _year(base[0][0]), _year(base[-1][0])
    panel = Panel(fig, (68, fig.body_top + 28, 520, 240), (x0, x1), (0.0, float(high)))
    panel.grid_y(_ticks(0.0, float(high), 1.0 if high <= 8 else 2.0), 0)
    panel.head("Wealth, from 1")
    for year in range(math.ceil(x0 / 2) * 2, int(x1) + 1, 2):
        fig.text(panel.x(year), panel.top + panel.height + 16, str(year), "small", "middle")
    first = _line(lines, "since", member=UNITS[0][0])["first"]
    panel.vertical(_year(first), "axis")
    fig.text(panel.x(_year(first)) + 4, panel.top + 12, "First 13F positions", "small")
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
    """Figure 1: each quintile of skill's mean signed outcome over the next 63 bars.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    found = _line(lines, "persistence", outcome="signed excess, 63 bars")
    groups, spread = found["quintiles"], found["spread"]
    fig = Figure(
        [f"A filer's skill does not rank its next positions: the top fifth less the bottom is "
         f"{spread['mean']:+.2%}",
         f"over the next 63 bars (t = {spread['t']:.1f}, Newey-West, {spread['n']} months)"],
        ["Mean signed return over the equal-weighted universe in the 63 bars after each "
         "eligible filer's opened",
         "or closed position, by quintile of skill that month; a closed position counts with "
         "its sign turned;",
         "each bar spans 2 standard errors"],
        f"Five bars, one per quintile of skill. The bottom quintile is at "
        f"{groups[0]['mean']:+.2%} and the top at {groups[-1]['mean']:+.2%}. The monthly "
        f"spread of the top over the bottom is {spread['mean']:+.2%}, with a t-statistic of "
        f"{spread['t']:.1f}.",
    )  # fmt: skip
    low = min(0.0, math.floor(min(g["mean"] - 2 * g["se"] for g in groups) * 1000) / 1000)
    high = max(0.0, math.ceil(max(g["mean"] + 2 * g["se"] for g in groups) * 1000) / 1000)
    panel = Panel(fig, (68, fig.body_top + 28, 520, 220), (0.5, 5.5), (low, high))
    panel.grid_y(_ticks(low, high, 0.001), 3)
    panel.head("Mean signed excess return, next 63 bars")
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
    """Figure 2, animated: a follower's excess return after an opened position, by holding.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    by = {x["group"]: x for x in lines if x["experiment"] == "follow"}
    keys = sorted((k for k in by["skilled"] if k.startswith("x")), key=lambda k: int(k[1:]))
    skilled, everyone = by["skilled"][keys[-1]], by["all opened"][keys[-1]]
    fig = Figure(
        [f"Copying the positions that skilled filers open: {skilled['mean']:+.2%} over the "
         "universe",
         f"after {keys[-1][1:]} bars, against {everyone['mean']:+.2%} for every opened position"],
        ["Mean return over the equal-weighted universe from the close of the first bar at "
         "which a report was",
         "public, by holding, with each month's positions averaged first; each bar spans "
         "2 standard errors"],
        f"Three lines over {len(keys)} holdings, from {keys[0][1:]} to {keys[-1][1:]} bars. "
        f"Positions opened by skilled filers reach {skilled['mean']:+.2%}, by filers chosen by "
        f"a hash {by['hashed'][keys[-1]]['mean']:+.2%}, and every opened position "
        f"{everyone['mean']:+.2%}. The lines build up one holding at a time.",
    )  # fmt: skip
    marks = [by[g][k] for g, *_ in GROUPS for k in keys]
    low = min(0.0, math.floor(min(x["mean"] - 2 * x["se"] for x in marks) * 100) / 100)
    high = max(0.0, math.ceil(max(x["mean"] + 2 * x["se"] for x in marks) * 100) / 100)
    panel = Panel(fig, (68, fig.body_top + 44, 500, 220), (-0.4, len(keys) - 0.6), (low, high))
    panel.grid_y(_ticks(low, high, 0.01), 2)
    panel.head("Mean excess return after an opened position")
    panel.horizontal(0.0, "axis")
    fig.motion = _build_up(fig, panel, by, keys)
    _labels(fig, panel.left + panel.width + 10,
            [(panel.y(by[g][keys[-1]]["mean"]), label) for g, _, _, label in GROUPS])  # fmt: skip
    panel.x_title("How long the follower holds, in trading days")
    entries = [(f"open s{c}" if h else f"f{c}", label) for _, c, h, label in GROUPS]
    fig.legend(panel.top + panel.height + 56, entries)
    fig.bottom = panel.top + panel.height + 64
    return fig.render()


KINDS = (("opened", "Opened"), ("increased", "Increased"), ("amended", "Opened by an amendment"),
         ("closed", "Closed"), ("cut", "Cut"))  # fmt: skip


def sizes(lines: list[dict[str, Any]]) -> str:
    """Figure 4: the signed return over the universe after each kind of event (#3411).

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    by = {x["kind"]: x["s63"] for x in lines if x["experiment"] == "kind"}
    up = _line(lines, "kind difference", kind="increased")
    fig = Figure(
        [f"An increase earns {by['increased']['mean']:+.2%} over the universe in 63 bars, "
         f"against {by['opened']['mean']:+.2%} for an opened",
         f"position: {up['mean']:+.2%} a month more (t = {up['t']:.1f}, Newey-West, "
         f"{up['n']} months)"],
        ["Mean return over the equal-weighted universe in the 63 bars after each kind of "
         "13F event, times its",
         "sign: a closed position or a cut counts as right when the stock then trails; each "
         "month's events",
         "are averaged first; each bar spans 2 Newey-West standard errors"],
        "Five bars, one per kind of event: "
        + ", ".join(f"{label.lower()} {by[k]['mean']:+.2%}" for k, label in KINDS) + ".",
    )  # fmt: skip
    low = min(0.0, math.floor(min(by[k]["mean"] - 2 * by[k]["se"] for k, _ in KINDS) * 500) / 500)
    high = max(0.0, math.ceil(max(by[k]["mean"] + 2 * by[k]["se"] for k, _ in KINDS) * 500) / 500)
    panel = Panel(fig, (68, fig.body_top + 28, 520, 220), (0.5, len(KINDS) + 0.5), (low, high))
    panel.grid_y(_ticks(low, high, 0.002), 3)
    panel.head("Mean signed excess return, next 63 bars")
    panel.horizontal(0.0, "axis")
    for i, (kind, label) in enumerate(KINDS, start=1):
        x, row = panel.x(i), by[kind]
        colour = "fc1" if row["mean"] >= 0 else "fc3"
        fig.bar(x - 24, min(panel.y(0.0), panel.y(row["mean"])), 48,
                abs(panel.y(row["mean"]) - panel.y(0.0)), colour)  # fmt: skip
        fig.line(x, panel.y(row["mean"] - 2 * row["se"]), x, panel.y(row["mean"] + 2 * row["se"]),
                 "range sneutral")  # fmt: skip
        for k, word in enumerate(label.split(" ", 1) if len(label) > 12 else [label]):
            fig.text(x, panel.top + panel.height + 16 + 12 * k, word, "small", "middle")
    fig.bottom = panel.top + panel.height + 48
    return fig.render()


def factors(lines: list[dict[str, Any]]) -> str:
    """Figure 5: the excess after an opened position, before and after the factors (#3458).

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    by = {x["group"]: x for x in lines if x["experiment"] == "factor follow"}
    every = by["all opened"]
    raw, adjusted = every["e126"], every["a126"]
    fig = Figure(
        [f"The factors take every opened position's excess from {raw['mean']:+.2%} to "
         f"{adjusted['mean']:+.2%} after 126 bars",
         f"(t = {adjusted['t']:.1f}); its stocks load on momentum and on firms that invest "
         "more"],
        ["Mean return over the equal-weighted universe in the 126 bars after an opened "
         "position, and the same",
         "less the Fama-French five factors and momentum at the stock's loadings over the "
         "252 bars before",
         "its month; each month's positions are averaged first; each bar spans 2 Newey-West "
         "standard errors"],
        "Three pairs of bars, one pair per group. "
        + " ".join(f"{label}: {by[g]['e126']['mean']:+.2%} before the factors and "
                   f"{by[g]['a126']['mean']:+.2%} after." for g, _, _, label in GROUPS),
    )  # fmt: skip
    marks = [by[g][k] for g, *_ in GROUPS for k in ("e126", "a126")]
    low = min(0.0, math.floor(min(x["mean"] - 2 * x["se"] for x in marks) * 100) / 100)
    high = max(0.0, math.ceil(max(x["mean"] + 2 * x["se"] for x in marks) * 100) / 100)
    panel = Panel(fig, (68, fig.body_top + 28, 520, 220), (0.5, len(GROUPS) + 0.5), (low, high))
    panel.grid_y(_ticks(low, high, 0.01), 2)
    panel.head("Mean excess return, next 126 bars")
    panel.horizontal(0.0, "axis")
    for i, (group, _, _, label) in enumerate(GROUPS, start=1):
        for k, (key, colour) in enumerate((("e126", "neutral"), ("a126", "c1"))):
            x, row = panel.x(i) + (k - 0.5) * 52, by[group][key]
            fig.bar(x - 22, min(panel.y(0.0), panel.y(row["mean"])), 44,
                    abs(panel.y(row["mean"]) - panel.y(0.0)), f"f{colour}")  # fmt: skip
            fig.line(x, panel.y(row["mean"] - 2 * row["se"]), x,
                     panel.y(row["mean"] + 2 * row["se"]), "range sneutral")  # fmt: skip
        fig.text(panel.x(i), panel.top + panel.height + 16, label, "small", "middle")
    fig.legend(panel.top + panel.height + 44,
               [("fneutral", "Over the universe"), ("fc1", "After the factors")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 52
    return fig.render()


FIGURES = {PAPER / "media" / f"{f.__name__}.svg": f
           for f in (persistence, follow, wealth, sizes, factors)}  # fmt: skip
