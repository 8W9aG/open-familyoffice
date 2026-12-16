"""The figures of the paper on ``kalshi-payrolls-two-year-yield`` (#3171).

``scripts/paper_figures.py`` registers each figure, so ``tests/test_paper_figures.py`` checks
that every SVG matches ``papers/kalshi-payrolls-two-year-yield/results.jsonl``.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cpi_nowcast_value_figures import _line  # noqa: E402
from cryptovol_figures import _year  # noqa: E402
from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "kalshi-payrolls-two-year-yield"
CYCLE = "12s"  # the animated figure's loop
UNTIL = 85.0  # the share of the loop, in percent, by which the last release shows
SIDES = {"yes": "fc1", "no": "fc2"}  # the class of each side, the same in every figure
LOOKBACKS = {14: "fneutral", 28: "fc1", 56: "fc3"}  # the class of each look-back in Figure 5
# The months' short names, for the labels of the releases.
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
DAYS = 365.25  # the daily periods a year, which annualise a Sharpe ratio a period
# The short name of each payrolls rule in Figure 4.
NAMES = {"kalshi-payrolls-claims": "Claims", "kalshi-payrolls-adp-bridge": "ADP bridge",
         "kalshi-payrolls-base-rate": "Base rate", "kalshi-payrolls-claims-agree": "Claims agree",
         "kalshi-payrolls-small-cap-lead": "Small-cap lead",
         "kalshi-payrolls-two-year-yield": "2-year yield"}  # fmt: skip


def _label(release: str) -> str:
    """A release day as ``Apr 2024``.

    Args:
        release: The day, ``YYYY-MM-DD``.

    Returns:
        The label.
    """
    return f"{MONTHS[int(release[5:7]) - 1]} {release[:4]}"


def wealth(lines: list[dict[str, Any]]) -> str:
    """Figure 1: the bankroll, the same orders on the opposite side, and bills.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rule = _line(lines, "curve", run="rule")["rows"]
    flip = _line(lines, "curve", run="opposite side")["rows"]
    fig = Figure(
        [f"The bankroll grew {rule[-1][1] - 1:.0%} against bills' {rule[-1][2] - 1:.0%}, most "
         "of it in 2026; the same orders",
         f"on the other side of each market lost {1 - flip[-1][1]:.0%}"],
        ["Wealth from 1 at 12 March 2023, after Kalshi's fee and before tax: the recorded run,",
         "the same markets and days on the opposite side, and three-month bills"],
        f"Three lines from March 2023 to December 2026. Bills rise smoothly to "
        f"{rule[-1][2]:.2f}. The recorded bankroll ends at {rule[-1][1]:.2f}, flat with steps "
        f"until 2026 and then rising fast. The bankroll that buys the opposite side ends at "
        f"{flip[-1][1]:.2f}, below the bills.",
    )  # fmt: skip
    x0, x1 = _year(rule[0][0]), _year(rule[-1][0])
    low = math.floor(min(w for _, w, _ in flip) * 10) / 10
    top = math.ceil(max(w for _, w, _ in rule) * 10) / 10
    panel = Panel(fig, (68, fig.body_top + 28, 540, 230), (x0, x1), (low, top))
    panel.grid_y([round(low + 0.1 * k, 1) for k in range(round((top - low) * 10) + 1)], 1)
    panel.head("Wealth, from 1")
    for year in range(2024, 2027):
        fig.text(panel.x(year), panel.top + panel.height + 16, str(year), "small", "middle")
    end = panel.x(x1) + 6
    for rows, k, cls, name in ((rule, 2, "line sneutral", "Bills"),
                               (flip, 1, "line sc2", "Opposite side"),
                               (rule, 1, "line sc1", "Recorded")):  # fmt: skip
        panel.curve([_year(r[0]) for r in rows], [r[k] for r in rows], cls)
        fig.text(end, panel.y(rows[-1][k]) + 4, name, "small")
    fig.legend(panel.top + panel.height + 44, [("fc1", "Recorded run"),
                                               ("fc2", "Opposite side"),
                                               ("fneutral", "Bills")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 52
    return fig.render()


def releases(lines: list[dict[str, Any]]) -> str:
    """Figure 3, animated: each release's profit, built up release by release.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = _line(lines, "release rows", run="rule")["rows"]
    q = _line(lines, "releases", run="rule")
    best = sorted(rows, key=lambda r: r["profit"], reverse=True)[:3]
    years = sorted({r["release"][:4] for r in best})
    fig = Figure(
        [f"{q['made_money']} of {q['count']} payrolls releases made money, and three gave "
         f"{q['top_share']:.0%} of the ${q['total']:,.0f}",
         "summed; " + (f"all three were in {years[0]}" if len(years) == 1
                       else f"they were in {' and '.join(years)}")],
        ["The profit after fees of each release's settled positions, by the day of the report;",
         "the colour is the side that the 2-year yield's move chose"],
        f"Bars for the {q['count']} payrolls releases from April 2023 to November 2026 with a "
        f"settled position, added one at a time with the running total. The largest are "
        + "; ".join(f"{_label(r['release'])}, {'/'.join(r['sides'])}, ${r['profit']:,.0f}"
                    for r in best)
        + f". {q['count'] - q['made_money']} releases lost, the worst "
        f"${min(r['profit'] for r in rows):,.0f}.",
    )  # fmt: skip
    high = math.ceil(max(r["profit"] for r in rows) / 1000)
    low = math.floor(min(r["profit"] for r in rows) / 1000)
    panel = Panel(fig, (68, fig.body_top + 40, 560, 220), (0, len(rows)), (low, high))
    panel.grid_y([v for v in range(low, high + 1) if v % 2 == 0], 0)
    panel.head("Profit, thousands of $")
    panel.horizontal(0, "line sneutral")
    step = UNTIL / len(rows)
    styles = _bars(fig, panel, rows, step) + _running(fig, panel, rows, step)
    fig.motion = "".join(styles)
    fig.legend(panel.top + panel.height + 44, [("fc1", "Bought yes, after a rise"),
                                               ("fc2", "Bought no, after a fall")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 52
    return fig.render()


def _bars(fig: Figure, panel: Panel, rows: list[dict[str, Any]], step: float) -> list[str]:
    """Draw Figure 3's bars, each in a group that the motion reveals in turn, and the years.

    Args:
        fig: The figure.
        panel: The profit panel.
        rows: The releases' rows, in time order.
        step: The share of the loop, in percent, between two releases.

    Returns:
        The motion's CSS of each bar.
    """
    styles, width, seen = [], panel.x(1) - panel.x(0), set()
    for i, r in enumerate(rows):
        styles.append(reveal(f"q{i}", i * step, CYCLE))
        fig.marks.append(f'<g class="q{i}">')
        fig.bar(panel.x(i) + 0.15 * width, panel.y(0), 0.7 * width,
                panel.y(r["profit"] / 1000) - panel.y(0), SIDES[r["sides"][0]])  # fmt: skip
        fig.marks.append("</g>")
        if r["release"][:4] not in seen:  # the year's label, under its first release
            seen.add(r["release"][:4])
            fig.text(panel.x(i + 0.5), panel.top + panel.height + 16, r["release"][:4],
                     "small", "start")  # fmt: skip
    return styles


def _running(fig: Figure, panel: Panel, rows: list[dict[str, Any]], step: float) -> list[str]:
    """Draw Figure 3's running total, one label for each release that the motion shows in turn.

    Args:
        fig: The figure.
        panel: The profit panel.
        rows: The releases' rows, in time order.
        step: The share of the loop, in percent, between two releases.

    Returns:
        The motion's CSS of each label.
    """
    styles, run = [], 0.0
    for (cls, css), r in zip(counter("n", [i * step for i in range(len(rows))], CYCLE), rows,
                             strict=True):  # fmt: skip
        run += r["profit"]
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left, panel.top - 24, f"Through {_label(r['release'])}: ${run:,.0f} "
                 "summed", "small")  # fmt: skip
        fig.marks.append("</g>")
    return styles


def calibration(lines: list[dict[str, Any]]) -> str:
    """Figure 2: the price paid against the share that won, by band of the price.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    bands = [x for x in lines if x["experiment"] == "calibration"]
    wins = _line(lines, "wins")
    fig = Figure(
        [f"The sides bought won {wins['won']} of {wins['count']} times against "
         f"{wins['expected_price']:.1f} by their prices; the",
         f"cheapest sides, at {bands[0]['price']:.2f}, won {bands[0]['won_share']:.0%}, and "
         "the dearest won less than their price"],
        ["Each band of the price paid for the side bought: the share of its settled positions",
         "that won, against the band's mean price; the diagonal is a fair price"],
        "Four bands of the price paid, with a diagonal where the share that won equals the "
        "price: "
        + "; ".join(f"price {b['price']:.2f}, won {b['won_share']:.2f} ({b['count']} "
                    f"positions)" for b in bands) + ".",
    )  # fmt: skip
    panel = Panel(fig, (68, fig.body_top + 28, 400, 260), (0.0, 1.0), (0.0, 1.0))
    ticks = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
    panel.grid_x(ticks, 1)
    panel.grid_y(ticks, 1)
    panel.head("Share that won")
    fig.line(panel.x(0.0), panel.y(0.0), panel.x(1.0), panel.y(1.0), "line sneutral")
    fig.text(panel.x(0.97), panel.y(0.88), "Fair price", "small", "end")
    for b in bands:
        x = panel.x(b["price"])
        fig.line(x, panel.y(b["price"]), x, panel.y(b["won_share"]), "line sneutral")
        fig.dot(x, panel.y(b["won_share"]), 6, "fc1")
        fig.text(x + 9, panel.y(b["won_share"]) - 6, str(b["count"]), "small")
    panel.x_title("Mean price paid for the side, before the fee")
    fig.legend(panel.top + panel.height + 52, [("fc1", "Share that won; the number is the "
                                                       "count")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


def grid(lines: list[dict[str, Any]]) -> str:
    """Figure 5: the Sharpe ratio over bills of each diagnostic run of the grid.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    runs = [x for x in lines if x["experiment"] == "grid"]
    moves = sorted({x["move"] for x in runs})
    rule = _line(lines, "run", run="rule")
    flip = _line(lines, "run", run="opposite side")
    positive = sum(x["sharpe"] > 0 for x in runs)
    second = sorted(x["sharpe"] for x in runs)[-2]
    fig = Figure(
        [f"{positive} of {len(runs)} nearby rules beat bills, but the recorded one, at "
         f"{rule['sharpe']:.2f}, is the best of them,",
         f"and the next best is {second:.2f}"],
        ["The Sharpe ratio over bills of the rule with each least move of the 2-year yield and",
         "each look-back; the ring is the recorded rule. None of these runs is a trial"],
        f"Twelve dots over four least moves, from {moves[0]:.2f} to {moves[-1]:.2f} points, for "
        f"three look-backs. "
        + "; ".join(f"move {x['move']}, {x['lookback']} days: {x['sharpe']:.2f}" for x in runs)
        + f". The opposite side of the recorded rule has {flip['sharpe']:.2f}.",
    )  # fmt: skip
    panel = Panel(fig, (68, fig.body_top + 28, 420, 230), (0.025, 0.225), (-0.8, 1.2))
    panel.grid_y([-0.5, 0.0, 0.5, 1.0], 1)
    panel.grid_x(moves, 2)
    panel.head("Sharpe ratio over bills")
    panel.horizontal(0.0, "line sneutral")
    panel.horizontal(flip["sharpe"], "line sc2")
    fig.text(panel.x(0.225) - 4, panel.y(flip["sharpe"]) - 6, "Opposite side, recorded rule",
             "small", "end")  # fmt: skip
    for days, cls in LOOKBACKS.items():
        pts = sorted((x["move"], x["sharpe"]) for x in runs if x["lookback"] == days)
        fig.path([(panel.x(m), panel.y(s)) for m, s in pts], f"line s{cls[1:]}")
        for m, s in pts:
            fig.dot(panel.x(m), panel.y(s), 5, cls)
    fig.dot(panel.x(0.10), panel.y(rule["sharpe"]), 9, "open sc1")
    panel.x_title("Least change of the 2-year yield, in percentage points")
    fig.legend(panel.top + panel.height + 52, [(cls, f"{d}-day look-back")
                                               for d, cls in LOOKBACKS.items()])  # fmt: skip
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


def family(lines: list[dict[str, Any]]) -> str:
    """Figure 4: the Sharpe ratio over bills of each rule tried on the payrolls markets.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    f = _line(lines, "family")
    units = sorted(f["units"], key=lambda u: u["sharpe"])
    year = math.sqrt(DAYS)
    rejected = sum(u["verdict"] == "rejected" for u in units)
    fig = Figure(
        [f"{rejected} of the {f['trials']} rules tried on Kalshi's payrolls markets were "
         "rejected; counted as",
         f"trials, they cut the 2-year rule's deflated Sharpe ratio from {f['psr']:.2f} to "
         f"{f['dsr']:.2f}"],
        ["The Sharpe ratio over bills a year of each rule's recorded run, over the same "
         f"{f['periods']:,} days;",
         "the 2-year yield's rule alone has the verdict \"paper trade\""],
        "Six bars, one for each rule: "
        + "; ".join(f"{NAMES[u['unit']]}, {u['sharpe'] * year:.2f}, {u['verdict']}"
                    for u in units) + ".",
    )  # fmt: skip
    panel = Panel(fig, (68, fig.body_top + 28, 520, 220), (0, len(units)), (-0.8, 1.0))
    panel.grid_y([-0.5, 0.0, 0.5, 1.0], 1)
    panel.head("Sharpe ratio over bills, a year")
    panel.horizontal(0.0, "line sneutral")
    width = panel.x(1) - panel.x(0)
    for i, u in enumerate(units):
        cls = "fc1" if u["verdict"] == "paper trade" else "fneutral"
        value = u["sharpe"] * year
        fig.bar(panel.x(i) + 0.2 * width, panel.y(0), 0.6 * width,
                panel.y(value) - panel.y(0), cls)  # fmt: skip
        fig.text(panel.x(i + 0.5), panel.top + panel.height + 16, NAMES[u["unit"]], "small",
                 "middle")  # fmt: skip
    fig.legend(panel.top + panel.height + 44, [("fc1", "Paper trade"),
                                               ("fneutral", "Rejected")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 52
    return fig.render()


FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d
           for d in (wealth, releases, calibration, grid, family)}  # fmt: skip
