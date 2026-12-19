"""The figures of the paper on copying insiders by their purchases alone (#3538).

``scripts/insider_copy_figures.py`` registers them with its own, so
``tests/test_paper_figures.py`` checks that every SVG matches
``papers/insider-copy-purchases/results.jsonl``.
"""

from __future__ import annotations

import math
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402
from wallet_copy_figures import _line  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "insider-copy-purchases"
CYCLE = "8s"  # the animated figure's loop
HOLD = 80.0  # the share of the loop, in percent, when the last holding shows
KEYS = ("x5", "x21", "x63", "x126")  # the holdings
MAIN = "x126"
LEAST = 3  # the rules' fewest outcomes
SP, SPIN = "S&P 100", "spin-offs"
# Each follow group, its colour class, whether its dots are open, and its label.
GROUPS = (("skilled", "c1", False, "Skilled insiders"), ("hashed", "c3", True, "Insiders by hash"),
          ("all", "neutral", False, "Every purchase"))  # fmt: skip
# Each class of trade, its colour class, whether its dots are open, and its label.
CLASSES = (("routine", "c3", True, "Routine"), ("opportunistic", "c1", False, "Opportunistic"),
           ("unclassified", "neutral", False, "Shorter history"))  # fmt: skip
# Each pair of rules, by the middle of its members' ids, and its label.
PAIRS = (("", "All trades"), ("purchases-", "Purchases"),
         ("opportunistic-", "Opportunistic"), ("spin-offs-", "Spin-offs"))  # fmt: skip


def scale(rows: Sequence[dict[str, Any]], step: float) -> tuple[float, float, list[float]]:
    """An axis that holds each mean with two standard errors on both sides, and zero.

    Args:
        rows: The marks, each with ``mean`` and ``se``.
        step: The gap between two grid lines.

    Returns:
        The lowest and the highest value, and the grid lines.
    """
    low = min(0, math.floor(min(r["mean"] - 2 * r["se"] for r in rows) / step))
    high = max(0, math.ceil(max(r["mean"] + 2 * r["se"] for r in rows) / step))
    return low * step, high * step, [round(k * step, 4) for k in range(low, high + 1)]


def mark(fig: Figure, panel: Panel, x: float, row: dict[str, Any], colour: str,
         hollow: bool) -> None:  # fmt: skip
    """Draw a mean as a dot, over a line of two standard errors on each side.

    Args:
        fig: The figure.
        panel: The panel.
        x: The pixel position.
        row: The mark, with ``mean`` and ``se``.
        colour: The colour class.
        hollow: Whether the dot is open.
    """
    fig.line(x, panel.y(row["mean"] - 2 * row["se"]), x, panel.y(row["mean"] + 2 * row["se"]),
             f"range s{colour}")  # fmt: skip
    fig.dot(x, panel.y(row["mean"]), 5, f"open s{colour}" if hollow else f"f{colour} ring")


def legend(groups: Sequence[tuple[str, str, bool, str]]) -> list[tuple[str, str]]:
    """The legend's entries of some groups.

    Args:
        groups: Each group's name, colour class, whether its dots are open, and label.

    Returns:
        Each entry's class and label.
    """
    return [(f"open s{c}" if hollow else f"f{c}", label) for _, c, hollow, label in groups]


def classes(lines: list[dict[str, Any]]) -> str:
    """Figure 1: what S&P 100 stocks do after each class of trade.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = {(side, c): _line(lines, "class", universe=SP, side=side, **{"class": c})[MAIN]
            for side in ("purchases", "sales") for c, *_ in CLASSES}  # fmt: skip
    gap = _line(lines, "class gap", universe=SP, side="purchases")[MAIN]
    sold = _line(lines, "class gap", universe=SP, side="sales")[MAIN]
    fig = Figure(
        [f"Opportunistic purchases differ from routine ones by {gap['mean'] * 100:+.1f} points "
         f"(t = {gap['t']:.1f}),",
         f"and opportunistic sales from routine ones by {sold['mean'] * 100:+.1f} points "
         f"(t = {sold['t']:.1f})"],
        ["Mean return of S&P 100 stocks over the equal-weighted universe in the 126 bars after "
         "an insider's",
         "trade was public, with each month averaged first; each line spans 2 standard errors "
         "on each side"],
        "Dot chart of six means with error bars. After purchases: "
        + ", ".join(f"{label.lower()} {rows['purchases', c]['mean']:+.1%}"
                    for c, _, _, label in CLASSES)
        + ". After sales: "
        + ", ".join(f"{label.lower()} {rows['sales', c]['mean']:+.1%}"
                    for c, _, _, label in CLASSES) + ".",
    )  # fmt: skip
    low, high, grid = scale(list(rows.values()), 0.05)
    panel = Panel(fig, (68, fig.body_top + 28, 520, 220), (-0.5, 1.5), (low, high))
    panel.grid_y(grid, 2)
    panel.head("Mean excess return, next 126 bars")
    panel.horizontal(0.0, "axis")
    for i, side in enumerate(("purchases", "sales")):
        for k, (c, colour, hollow, _) in enumerate(CLASSES):
            mark(fig, panel, panel.x(i + (k - 1) * 0.2), rows[side, c], colour, hollow)
        fig.text(panel.x(i), panel.top + panel.height + 16, f"After {side}", "small", "middle")
    fig.legend(panel.top + panel.height + 40, legend(CLASSES))
    fig.bottom = panel.top + panel.height + 48
    return fig.render()


def _panels(fig: Figure, by: dict[tuple[str, str], dict[str, Any]]) -> Panel:
    """Draw a panel of each universe, with each holding's marks in a group of their own.

    Args:
        fig: The figure.
        by: Each universe and group's line of the results.

    Returns:
        The right panel.
    """
    low, high, grid = scale([v[k] for v in by.values() for k in KEYS], 0.1)
    for j, (u, title) in enumerate(((SP, "S&P 100"), (SPIN, "Spin-offs"))):
        panel = Panel(fig, (60 + 305 * j, fig.body_top + 44, 260, 220), (-0.4, 3.4), (low, high))
        panel.grid_y(grid, 1)
        panel.head(title)
        panel.horizontal(0.0, "axis")
        for i, key in enumerate(KEYS):
            fig.text(panel.x(i), panel.top + panel.height + 16, key[1:], "small", "middle")
            fig.marks.append(f'<g class="h{i}">')
            for k, (g, colour, hollow, _) in enumerate(GROUPS):
                row, shift = by[u, g][key], (k - 1) * 0.12
                if i:
                    x0, x1 = panel.x(i - 1 + shift), panel.x(i + shift)
                    y0, y1 = panel.y(by[u, g][KEYS[i - 1]]["mean"]), panel.y(row["mean"])
                    fig.line(x0, y0, x1, y1, f"line s{colour}")
                mark(fig, panel, panel.x(i + shift), row, colour, hollow)
            fig.marks.append("</g>")
        panel.x_title("Bars held")
    return panel


def follow(lines: list[dict[str, Any]]) -> str:
    """Figure 2, animated: a follower's excess return, by holding and universe.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    by = {(u, g): _line(lines, "follow", universe=u, trades="purchases", least=LEAST, group=g)
          for u in (SP, SPIN) for g, *_ in GROUPS}  # fmt: skip
    ends = {k: round(v[MAIN]["mean"], 3) + 0.0 for k, v in by.items()}  # no "-0.0%"
    fig = Figure(
        [f"Insiders with the best purchases: {ends[SP, 'skilled']:+.1%} over the universe after "
         "126 bars in the",
         f"S&P 100 and {ends[SPIN, 'skilled']:+.1%} in spin-offs, against "
         f"{ends[SP, 'hashed']:+.1%} and {ends[SPIN, 'hashed']:+.1%} by hash"],
        ["Mean return over the equal-weighted universe from the close at which a purchase was "
         "public, by",
         "holding, with each month averaged first; each line spans 2 standard errors on each "
         "side"],
        "Two panels of three lines over holdings of 5, 21, 63 and 126 bars. "
        + " ".join(f"In the {u}, skilled insiders' purchases reach {ends[u, 'skilled']:+.1%}, "
                   f"those chosen by a hash {ends[u, 'hashed']:+.1%}, and every purchase "
                   f"{ends[u, 'all']:+.1%}." for u in (SP, SPIN))
        + " The lines build up one holding at a time.",
    )  # fmt: skip
    starts = [HOLD * i / (len(KEYS) - 1) for i in range(len(KEYS))]
    styles = [reveal(f"h{i}", at, CYCLE) for i, at in enumerate(starts)]
    right = _panels(fig, by)
    for (cls, css), key in zip(counter("n", starts, CYCLE), KEYS, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(right.left + right.width, right.top - 8, f"Held: {key[1:]} bars", "head", "end")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.legend(right.top + right.height + 56, legend(GROUPS))
    fig.bottom = right.top + right.height + 64
    return fig.render()


def rules(lines: list[dict[str, Any]]) -> str:
    """Figure 3: each rule's Sharpe ratio beside its control's and its benchmark's.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    found = {(v, p): _line(lines, "record", member=f"insider-copy-{v}{p}")
             for v, _ in PAIRS for p in ("skilled", "hashed")}  # fmt: skip
    sharpe = {k: r["strategy, net"]["sharpe"] for k, r in found.items()}
    base = {v: found[v, "skilled"]["buy and hold"]["sharpe"] for v, _ in PAIRS}
    ahead = sum(sharpe[v, "skilled"] > base[v] for v, _ in PAIRS)
    best = sum(sharpe[v, "skilled"] > sharpe[v, "hashed"] for v, _ in PAIRS)
    fig = Figure(
        [f"{ahead or 'None'} of the {len(PAIRS)} rules that copy skilled insiders beat buy-and-hold of their "
         "universe,",
         f"and {best} beat the same rule with insiders chosen by a hash"],
        ["Sharpe ratio of each weekly rule over bills, net of costs and before tax, by the trades "
         "that count",
         "in an insider's record; the short line is buy-and-hold of the rule's universe"],
        "Dot chart of Sharpe ratios. "
        + " ".join(f"{label}: skilled {sharpe[v, 'skilled']:.2f}, hash {sharpe[v, 'hashed']:.2f}, "
                   f"buy-and-hold {base[v]:.2f}." for v, label in PAIRS),
    )  # fmt: skip
    values = [*sharpe.values(), *base.values()]
    low, high = min(0.0, math.floor(min(values) * 5) / 5), math.ceil(max(values) * 5) / 5
    panel = Panel(fig, (68, fig.body_top + 28, 520, 220), (-0.5, len(PAIRS) - 0.5), (low, high))
    panel.grid_y([round(low + 0.2 * k, 1) for k in range(round((high - low) / 0.2) + 1)], 1)
    panel.head("Sharpe ratio")
    for i, (v, label) in enumerate(PAIRS):
        x = panel.x(i)
        fig.line(x - 40, panel.y(base[v]), x + 40, panel.y(base[v]), "line sneutral")
        fig.dot(x - 14, panel.y(sharpe[v, "skilled"]), 6, "fc1 ring")
        fig.dot(x + 14, panel.y(sharpe[v, "hashed"]), 6, "open sc3")
        fig.text(x, panel.top + panel.height + 16, label, "small", "middle")
    fig.legend(panel.top + panel.height + 40,
               [("fc1", "Skilled insiders"), ("open sc3", "Insiders by hash"),
                ("fneutral", "Buy-and-hold")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 48
    return fig.render()


FIGURES = {PAPER / "media" / f"{f.__name__}.svg": f for f in (classes, follow, rules)}
