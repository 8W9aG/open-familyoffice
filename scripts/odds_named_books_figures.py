"""The figures of the paper on ``football-odds-dispersion-named-books`` (#3466).

``scripts/unit_paper_figures.py`` registers each figure, so ``tests/test_paper_figures.py``
checks that every SVG matches ``papers/football-odds-dispersion-named-books/results.jsonl``.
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
from flb_portugal_figures import _line  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "football-odds-dispersion-named-books"
CYCLE = "8s"  # the animated figure's loop
STAGES = (0.0, 45.0)  # when each stage of Figure 1 shows, in percent of the loop
Z95 = 1.96  # the half width of a 95% interval, in standard errors
# Figure 2's rows: (the line's experiment, its key field, its value, the sub-summary, the label).
# An empty key reads the experiment's only line, and an empty sub-summary the line itself.
ROWS = (
    ("group", "group", "all", "", "All bets, at the price taken"),
    ("price", "price", "capped at Max", "", "Same bets, capped at Max"),
    ("price", "price", "average price", "", "Same bets, at the average price"),
    ("group", "group", "above Max", "", "Bets above Max"),
    ("group", "group", "at or under Max", "", "Bets at or under Max"),
    ("group", "group", "Betbrain, above Max", "", "To 2018/19, above Max"),
    ("group", "group", "Betbrain, at or under Max", "", "To 2018/19, at or under Max"),
    ("group", "group", "Oddsportal, above Max", "", "From 2019/20, above Max"),
    ("price", "price", "best named closing price", "taken", "Bets with a close, price taken"),
    ("price", "price", "best named closing price", "", "Same bets, best named close"),
    ("held", "", "", "taken", "Own book closes, price taken"),
    ("held", "", "", "at_close", "Same bets, own book's close"),
    ("run", "run", "parent", "", "Parent rule, at Max"),
)


def wealth(lines: list[dict[str, Any]]) -> str:
    """Figure 1, animated: the parent's bankroll at ``Max``, then the rule's at a named price.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    curves = {r: _line(lines, "curve", run=r)["rows"] for r in ("parent", "rule")}
    runs = {r: _line(lines, "run", run=r) for r in curves}
    rule, parent = curves["rule"], curves["parent"]
    fig = Figure(
        [f"Betting at a named bookmaker's price, the rule grew the bankroll {rule[-1][1] - 1:.0%},",
         f"where the parent at the anonymous best price grew it {parent[-1][1] - 1:.0%}, "
         f"after a {-runs['parent']['drawdown']:.0%} fall"],
        ["Wealth from 1, at each month's end from July 2005: the parent rule at football-data's",
         "Max, the rule at the best named price, and three-month bills, staking 1% a bet"],
        f"Three lines from 2005 to 2026. Bills rise smoothly to {rule[-1][2]:.2f}. The parent "
        f"falls to about {1 + runs['parent']['drawdown']:.2f} of its peak in its first two "
        f"seasons and ends at {parent[-1][1]:.2f}. The rule's bankroll rises from the first "
        f"season, with a largest fall of {-runs['rule']['drawdown']:.0%}, and ends at "
        f"{rule[-1][1]:.2f}. Both lines are nearly flat after 2018, when they place few bets. "
        "The figure shows the parent first, then adds the rule.",
    )  # fmt: skip
    high = math.ceil(max(w for c in curves.values() for _, w, _ in c))
    low = math.floor(min(w for c in curves.values() for _, w, _ in c) * 2) / 2
    panel = Panel(fig, (68, fig.body_top + 40, 540, 230), (_year(rule[0][0]), 2026.5),
                  (low, high))  # fmt: skip
    panel.grid_y(list(range(math.ceil(low), high + 1)), 0)
    panel.head("Wealth, from 1")
    for year in range(2006, 2027, 4):
        fig.text(panel.x(year), panel.top + panel.height + 16, str(year), "small", "middle")
    fig.motion = _stages(fig, panel, curves)
    fig.legend(panel.top + panel.height + 44, [("fc2", "Parent, at Max"),
                                               ("fc1", "The rule, at a named price"),
                                               ("fneutral", "Bills")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 52
    return fig.render()


def _stages(fig: Figure, panel: Panel, curves: dict[str, list[list[Any]]]) -> str:
    """Draw Figure 1's two stages, each in a group that the motion reveals in turn.

    Args:
        fig: The figure.
        panel: The wealth panel.
        curves: The monthly rows of each run.

    Returns:
        The motion's CSS.
    """
    styles = [reveal(f"s{i}", at, CYCLE) for i, at in enumerate(STAGES)]
    end = panel.x(2026.5) + 6
    for i, (run, cls, label) in enumerate((("parent", "sc2", "Parent"),
                                           ("rule", "sc1", "The rule"))):  # fmt: skip
        rows = curves[run]
        fig.marks.append(f'<g class="s{i}">')
        if run == "parent":
            panel.curve([_year(d) for d, _, _ in rows], [b for _, _, b in rows], "line sneutral")
            fig.text(end, panel.y(rows[-1][2]) + 12, "Bills", "small")
        panel.curve([_year(d) for d, _, _ in rows], [w for _, w, _ in rows], f"line {cls}")
        fig.text(end, panel.y(rows[-1][1]) + 4, label, "small")
        fig.marks.append("</g>")
    labels = ("1 of 2: the parent, at Max", "2 of 2: the rule, at a named price")
    for (cls, css), label in zip(counter("n", list(STAGES), CYCLE), labels, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left, panel.top - 24, label, "small")
        fig.marks.append("</g>")
    return "".join(styles)


def _row(lines: list[dict[str, Any]], kind: str, key: str, value: str, part: str) -> dict:
    """One row of Figure 2: a line, or one of its sub-summaries.

    Args:
        lines: The paper's results.
        kind: The line's experiment.
        key: The field that names it, or "" for the experiment's only line.
        value: That field's value.
        part: The sub-summary to read, or "" for the line itself.

    Returns:
        A dict with ``count``, ``roi`` and ``sd``.
    """
    found = _line(lines, kind, **({key: value} if key else {}))
    return found[part] if part else found


def prices(lines: list[dict[str, Any]]) -> str:
    """Figure 2: the return per unit staked of each price and group, with 95% intervals.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = [(label, kind, _row(lines, kind, key, value, part))
            for kind, key, value, part, label in ROWS]  # fmt: skip
    lo = min(r["roi"] - Z95 * r["sd"] / math.sqrt(r["count"]) for _, _, r in rows)
    hi = max(r["roi"] + Z95 * r["sd"] / math.sqrt(r["count"]) for _, _, r in rows)
    lo, hi = math.floor(lo * 10) / 10, math.ceil(hi * 10) / 10
    fig = Figure(
        ["The return rests on prices above the market's maximum: capped at Max it",
         "halves, and at the average or the closing price it is near zero"],
        ["Mean profit per unit staked, with a 95% interval, of the rule's bets at the price",
         "taken and at other prices, of its groups, and of the parent rule"],
        "A dot and an interval for each row. "
        + "; ".join(f"{label}: {r['roi']:+.1%} over {r['count']:,} bets" for label, _, r in rows)
        + ".",
    )  # fmt: skip
    step = 22
    panel = Panel(fig, (250, fig.body_top + 24, 440, step * len(rows)), (lo, hi),
                  (len(rows), 0))  # fmt: skip
    ticks = [round(lo + 0.1 * k, 1) for k in range(round((hi - lo) / 0.1) + 1)]
    panel.grid_x(ticks, 1)
    panel.vertical(0.0, "line sneutral")
    for i, (label, kind, r) in enumerate(rows):
        y = panel.y(i + 0.5)
        half = Z95 * r["sd"] / math.sqrt(r["count"])
        fig.line(panel.x(r["roi"] - half), y, panel.x(r["roi"] + half), y, "line sneutral")
        cls = "fc1" if kind == "group" else "fc3" if kind == "run" else "fc2"
        fig.dot(panel.x(r["roi"]), y, 5, cls)
        fig.text(panel.left - 10, y + 4, label, "small", "end")
    panel.x_title("Mean profit per unit staked")
    fig.legend(panel.top + panel.height + 52, [("fc1", "The rule's bets"),
                                               ("fc2", "A price, or the bets it has"),
                                               ("fc3", "The parent rule")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


def seasons(lines: list[dict[str, Any]]) -> str:
    """Figure 3: the bets of the rule and of the parent in each season.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    overlap = _line(lines, "overlap")
    names = sorted(set(overlap["rule_seasons"]) | set(overlap["parent_seasons"]))
    rule = [overlap["rule_seasons"].get(s, 0) for s in names]
    parent = [overlap["parent_seasons"].get(s, 0) for s in names]
    length = _line(lines, "length")
    fig = Figure(
        [f"The rule placed {rule[0]} bets in 2005/06 but about {length['a_season']:.0f} a season "
         "from 2019/20,", "so the files now give too few bets to test its profit quickly"],
        ["Bets in each season, from 2005/06 to 2025/26: the rule at a named price, and the",
         "parent rule at football-data's Max"],
        "Paired bars for 21 seasons. "
        + "; ".join(f"{_label(s)}: rule {r}, parent {p}"
                    for s, r, p in zip(names, rule, parent, strict=True))
        + ".",
    )  # fmt: skip
    high = math.ceil(max(rule + parent) / 100) * 100
    panel = Panel(fig, (68, fig.body_top + 34, 600, 220), (0, len(names)), (0, high))
    panel.grid_y(list(range(0, high + 1, 100)), 0)
    panel.head("Bets")
    width = panel.width / len(names) / 2.6
    for i, (s, r, p) in enumerate(zip(names, rule, parent, strict=True)):
        x = panel.x(i + 0.5)
        fig.bar(x - width - 1, panel.y(0), width, panel.y(p) - panel.y(0), "fc2")
        fig.bar(x + 1, panel.y(0), width, panel.y(r) - panel.y(0), "fc1")
        if i % 3 == 0:
            fig.text(x, panel.top + panel.height + 16, _label(s), "small", "middle")
    fig.legend(panel.top + panel.height + 44, [("fc2", "Parent, at Max"),
                                               ("fc1", "The rule, at a named price")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 52
    return fig.render()


def _label(season: str) -> str:
    """A season's label, such as "2005/06" for "0506".

    Args:
        season: football-data's season code.

    Returns:
        The label.
    """
    return f"20{season[:2]}/{season[2:]}"


FIGURES = {
    PAPER / "media" / "wealth.svg": wealth,
    PAPER / "media" / "prices.svg": prices,
    PAPER / "media" / "seasons.svg": seasons,
}
