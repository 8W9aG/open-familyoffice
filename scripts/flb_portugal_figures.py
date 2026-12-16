"""The figures of the paper on ``football-flb-calibration-portugal`` (#3169).

``scripts/paper_figures.py`` registers each figure, so ``tests/test_paper_figures.py`` checks
that every SVG matches ``papers/football-flb-calibration-portugal/results.jsonl``.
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

PAPER = Path(__file__).resolve().parents[1] / "papers" / "football-flb-calibration-portugal"
CYCLE = "9s"  # the animated figure's loop
STAGES = (0.0, 30.0, 60.0)  # when each stage of Figure 1 shows, in percent of the loop
Z95 = 1.96  # the half width of a 95% interval, in standard errors
# Figure 3's rows: (the line's experiment, its key field, its value, the row's label).
ROWS = (
    ("group", "group", "all", "All 1,530 bets"),
    ("group", "group", "to 2017", "To 2017"),
    ("group", "group", "after 2017", "After 2017"),
    ("group", "group", "home", "Home team"),
    ("group", "group", "away", "Away team"),
    ("group", "group", "booksum 1.02 or more", "Booksum 1.02 or more"),
    ("group", "group", "other clubs", "Not the four large clubs"),
    ("group", "group", "without Interwetten", "Without Interwetten"),
    ("price", "price", "average price", "Same bets, average price"),
    ("price", "price", "best closing price", "Same bets, best closing price"),
    ("run", "run", "short", "Control: every side below 1.50"),
    ("run", "run", "favourite", "Control: every favourite"),
)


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


def calibration(lines: list[dict[str, Any]]) -> str:
    """Figure 2: the share that won against Shin's closing probability, by band of price.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    every = [x for x in lines if x["experiment"] == "calibration" and x["of"] == "every side"]
    bets = [x for x in lines if x["experiment"] == "calibration" and x["of"] == "bets"]
    top = every[-1]
    fig = Figure(
        ["Portuguese favourites won more often than the closing line said: at a closing",
         f"probability of {top['closing']:.2f}, they won {top['won_closed']:.1%} of the time"],
        ["Home and away teams from November 2003 with a closing price, in five bands of",
         "1 / best pre-match odds: the share that won, with a 95% interval, against the mean",
         "of Shin's closing probability"],
        "Two sets of five points near a diagonal, where the share that won equals the closing "
        "probability. Every side: "
        + "; ".join(f"closing {x['closing']:.2f}, won {x['won_closed']:.3f} ({x['closed']} "
                    f"sides)" for x in every)
        + ". The rule's bets: "
        + "; ".join(f"closing {x['closing']:.2f}, won {x['won_closed']:.3f} ({x['closed']} "
                    f"bets)" for x in bets)
        + ". Above a closing probability of about 0.7, both sets lie above the diagonal.",
    )  # fmt: skip
    panel = Panel(fig, (68, fig.body_top + 28, 420, 280), (0.2, 1.0), (0.2, 1.0))
    ticks = [0.2, 0.4, 0.6, 0.8, 1.0]
    panel.grid_x(ticks, 1)
    panel.grid_y(ticks, 1)
    panel.head("Share that won")
    fig.line(panel.x(0.2), panel.y(0.2), panel.x(1.0), panel.y(1.0), "line sneutral")
    fig.text(panel.x(0.36), panel.y(0.27), "Won as often as priced", "small")
    for rows, cls, shift in ((every, "fc1", -4), (bets, "open sc2", 4)):
        for x in rows:
            se = math.sqrt(x["won_closed"] * (1.0 - x["won_closed"]) / x["closed"])
            px = panel.x(x["closing"]) + shift
            fig.line(px, panel.y(x["won_closed"] - Z95 * se), px,
                     panel.y(x["won_closed"] + Z95 * se), "line sneutral")  # fmt: skip
            fig.dot(px, panel.y(x["won_closed"]), 5, cls)
    panel.x_title("Mean Shin closing probability of the band")
    fig.legend(panel.top + panel.height + 52, [("fc1", "Every home and away team"),
                                               ("open sc2", "The rule's bets")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


def wealth(lines: list[dict[str, Any]]) -> str:
    """Figure 1, animated: the rule's bankroll, then the two controls' bankrolls.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    curves = {r: _line(lines, "curve", run=r)["rows"] for r in ("rule", "short", "favourite")}
    runs = {r: _line(lines, "run", run=r) for r in curves}
    rule = curves["rule"]
    fig = Figure(
        [f"Staking 1% a bet, the rule grew the bankroll {rule[-1][1] - 1:.0%}. Every side below "
         f"1.50 grew it {curves['short'][-1][1] - 1:.0%},",
         f"and every favourite lost {1 - curves['favourite'][-1][1]:.0%}, all at the best "
         "prices"],
        ["Wealth from 1, at each month's end from November 2003: the rule, two controls on",
         "the same matches from the rule's first bet, and three-month bills"],
        f"Four lines from 2003 to 2026. Bills rise smoothly to {rule[-1][2]:.2f}. The rule's "
        f"bankroll ends at {rule[-1][1]:.2f}, with a largest fall of "
        f"{-runs['rule']['drawdown']:.0%}. The control that bets every side below 1.50 ends at "
        f"{curves['short'][-1][1]:.2f}. The control that bets every favourite ends at "
        f"{curves['favourite'][-1][1]:.2f}, after a largest fall of "
        f"{-runs['favourite']['drawdown']:.0%}. The figure adds the two controls one at a time.",
    )  # fmt: skip
    high = math.ceil(max(w for c in curves.values() for _, w, _ in c) * 2) / 2
    low = math.floor(min(w for c in curves.values() for _, w, _ in c) * 5) / 5
    panel = Panel(fig, (68, fig.body_top + 40, 540, 230), (_year(rule[0][0]), 2026.5),
                  (low, high))  # fmt: skip
    panel.grid_y([k / 2 for k in range(math.ceil(low * 2), int(high * 2) + 1)], 1)
    panel.head("Wealth, from 1")
    for year in range(2005, 2027, 5):
        fig.text(panel.x(year), panel.top + panel.height + 16, str(year), "small", "middle")
    fig.motion = _stages(fig, panel, curves)
    fig.legend(panel.top + panel.height + 44, [("fc1", "The rule"),
                                               ("fc2", "Every side below 1.50"),
                                               ("fc3", "Every favourite"),
                                               ("fneutral", "Bills")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 52
    return fig.render()


def _stages(fig: Figure, panel: Panel, curves: dict[str, list[list[Any]]]) -> str:
    """Draw Figure 1's three stages, each in a group that the motion reveals in turn.

    Args:
        fig: The figure.
        panel: The wealth panel.
        curves: The monthly rows of each run.

    Returns:
        The motion's CSS.
    """
    styles = [reveal(f"s{i}", at, CYCLE) for i, at in enumerate(STAGES)]
    end = panel.x(2026.5) + 6
    rule = curves["rule"]
    groups = (("rule", "sc1", "The rule"), ("short", "sc2", "Below 1.50"),
              ("favourite", "sc3", "Favourites"))  # fmt: skip
    for i, (run, cls, label) in enumerate(groups):
        rows = curves[run]
        fig.marks.append(f'<g class="s{i}">')
        if run == "rule":
            panel.curve([_year(d) for d, _, _ in rule], [b for _, _, b in rule], "line sneutral")
            fig.text(end, panel.y(rule[-1][2]) + 12, "Bills", "small")
        panel.curve([_year(d) for d, _, _ in rows], [w for _, w, _ in rows], f"line {cls}")
        fig.text(end, panel.y(rows[-1][1]) + 4, label, "small")
        fig.marks.append("</g>")
    labels = ("1 of 3: the rule", "2 of 3: every side below 1.50", "3 of 3: every favourite")
    for (cls, css), label in zip(counter("n", list(STAGES), CYCLE), labels, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left, panel.top - 24, label, "small")
        fig.marks.append("</g>")
    return "".join(styles)


def groups(lines: list[dict[str, Any]]) -> str:
    """Figure 3: the return per unit staked of each group, price and control, with 95% intervals.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = [(label, _line(lines, kind, **{key: value})) for kind, key, value, label in ROWS]
    lo = min(r["roi"] - Z95 * r["sd"] / math.sqrt(r["count"]) for _, r in rows)
    hi = max(r["roi"] + Z95 * r["sd"] / math.sqrt(r["count"]) for _, r in rows)
    lo, hi = math.floor(lo * 20) / 20, math.ceil(hi * 20) / 20
    fig = Figure(
        ["The edge holds after 2017 and at the closing price, but it rests on the large",
         "clubs and on Interwetten, and every favourite at the best price earns nothing"],
        ["Mean profit per unit staked, with a 95% interval, of groups of the rule's bets,",
         "of the same bets at other prices, and of two controls at the best prices"],
        "A dot and an interval for each row. "
        + "; ".join(f"{label}: {r['roi']:+.1%} over {r['count']:,} bets" for label, r in rows)
        + ".",
    )  # fmt: skip
    step = 22
    panel = Panel(fig, (250, fig.body_top + 24, 440, step * len(rows)), (lo, hi),
                  (len(rows), 0))  # fmt: skip
    ticks = [round(lo + 0.05 * k, 2) for k in range(round((hi - lo) / 0.05) + 1)]
    panel.grid_x(ticks, 2)
    panel.vertical(0.0, "line sneutral")
    for i, (label, r) in enumerate(rows):
        y = panel.y(i + 0.5)
        half = Z95 * r["sd"] / math.sqrt(r["count"])
        fig.line(panel.x(r["roi"] - half), y, panel.x(r["roi"] + half), y, "line sneutral")
        cls = (
            "fc1" if r["experiment"] == "group" else "fc2" if r["experiment"] == "price" else "fc3"
        )
        fig.dot(panel.x(r["roi"]), y, 5, cls)
        fig.text(panel.left - 10, y + 4, label, "small", "end")
    panel.x_title("Mean profit per unit staked")
    fig.legend(panel.top + panel.height + 52, [("fc1", "The rule's bets"),
                                               ("fc2", "The same bets at another price"),
                                               ("fc3", "A control")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


FIGURES = {
    PAPER / "media" / "calibration.svg": calibration,
    PAPER / "media" / "wealth.svg": wealth,
    PAPER / "media" / "groups.svg": groups,
}
