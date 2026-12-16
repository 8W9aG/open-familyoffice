"""The figures of the paper on ``kalshi-gdp-stock-quarter`` (#3170).

``scripts/paper_figures.py`` registers each figure, so ``tests/test_paper_figures.py`` checks
that every SVG matches ``papers/kalshi-gdp-stock-quarter/results.jsonl``.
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

PAPER = Path(__file__).resolve().parents[1] / "papers" / "kalshi-gdp-stock-quarter"
CYCLE = "12s"  # the animated figure's loop
UNTIL = 85.0  # the share of the loop, in percent, by which the last quarter shows
SIDES = {"yes": "fc1", "no": "fc2"}  # the class of each side, the same in every figure
WINDOWS = {30: "fneutral", 60: "fc3", 90: "fc1"}  # the class of each window in Figure 4


def _label(quarter: str) -> str:
    """A quarter's first day as ``2025 Q1``.

    Args:
        quarter: The first day, ``YYYY-MM-DD``.

    Returns:
        The label.
    """
    return f"{quarter[:4]} Q{(int(quarter[5:7]) - 1) // 3 + 1}"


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
        [f"The bankroll grew {rule[-1][1] - 1:.0%} against bills' {rule[-1][2] - 1:.0%}; the "
         f"same orders on the other side",
         f"of each market grew {flip[-1][1] - 1:.0%}, less than the bills alone"],
        ["Wealth from 1 at 2 July 2021, after Kalshi's fee and before tax: the recorded run, the",
         "same markets and days on the opposite side, and three-month bills"],
        f"Three lines from July 2021 to December 2026. Bills rise smoothly to "
        f"{rule[-1][2]:.2f}. The recorded bankroll ends at {rule[-1][1]:.2f}, with steps up "
        f"in 2022 and 2025. The bankroll that buys the opposite side ends at "
        f"{flip[-1][1]:.2f}, below the bills.",
    )  # fmt: skip
    x0, x1 = _year(rule[0][0]), _year(rule[-1][0])
    top = math.ceil(max(w for _, w, _ in rule) * 10) / 10
    panel = Panel(fig, (68, fig.body_top + 28, 540, 230), (x0, x1), (0.95, top))
    panel.grid_y([round(1.0 + 0.1 * k, 1) for k in range(round((top - 1.0) * 10) + 1)], 1)
    panel.head("Wealth, from 1")
    for year in range(2022, 2027):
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


def quarters(lines: list[dict[str, Any]]) -> str:
    """Figure 2, animated: each quarter's profit, built up quarter by quarter.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = _line(lines, "quarter rows", run="rule")["rows"]
    q = _line(lines, "quarters", run="rule")
    best = sorted(rows, key=lambda r: r["profit"], reverse=True)[:3]
    fig = Figure(
        [f"{q['made_money']} of {q['count']} quarters made money, but three gave "
         f"{q['top_share']:.0%} of the ${q['total']:,.0f}:",
         "the no side after the falls of 2022 and 2025, and the yes side in mid-2025"],
        ["The profit after fees of each quarter's settled positions, by the quarter that the",
         "GDP print resolves; the colour is the side that the stock market's move chose"],
        f"Bars for the {q['count']} quarters from 2021 to 2026 with a settled position, added "
        f"one at a time with the running total. The largest are "
        + "; ".join(f"{_label(r['quarter'])}, {'/'.join(r['sides'])}, "
                    f"${r['profit']:,.0f}" for r in best)
        + f". {q['count'] - q['made_money']} quarters lost, the worst "
        f"${min(r['profit'] for r in rows):,.0f}.",
    )  # fmt: skip
    high = math.ceil(max(r["profit"] for r in rows) / 1000)
    low = math.floor(min(r["profit"] for r in rows) / 1000)
    panel = Panel(fig, (68, fig.body_top + 40, 560, 220), (0, len(rows)), (low, high))
    panel.grid_y(list(range(low, high + 1)), 0)
    panel.head("Profit, thousands of $")
    panel.horizontal(0, "line sneutral")
    step = UNTIL / len(rows)
    styles, width = [], panel.x(1) - panel.x(0)
    for i, r in enumerate(rows):
        styles.append(reveal(f"q{i}", i * step, CYCLE))
        fig.marks.append(f'<g class="q{i}">')
        fig.bar(panel.x(i) + 0.15 * width, panel.y(0), 0.7 * width,
                panel.y(r["profit"] / 1000) - panel.y(0), SIDES[r["sides"][0]])  # fmt: skip
        fig.marks.append("</g>")
        if r["quarter"][5:7] == "01":
            fig.text(panel.x(i + 0.5), panel.top + panel.height + 16, r["quarter"][:4],
                     "small", "middle")  # fmt: skip
    styles += _running(fig, panel, rows, step)
    fig.motion = "".join(styles)
    fig.legend(panel.top + panel.height + 44, [("fc1", "Bought yes, after a rise"),
                                               ("fc2", "Bought no, after a fall")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 52
    return fig.render()


def _running(fig: Figure, panel: Panel, rows: list[dict[str, Any]], step: float) -> list[str]:
    """Draw Figure 2's running total, one label for each quarter that the motion shows in turn.

    Args:
        fig: The figure.
        panel: The profit panel.
        rows: The quarters' rows, in time order.
        step: The share of the loop, in percent, between two quarters.

    Returns:
        The motion's CSS of each label.
    """
    styles, run = [], 0.0
    for (cls, css), r in zip(counter("n", [i * step for i in range(len(rows))], CYCLE), rows,
                             strict=True):  # fmt: skip
        run += r["profit"]
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left, panel.top - 24, f"Through {_label(r['quarter'])}: ${run:,.0f} "
                 "summed", "small")  # fmt: skip
        fig.marks.append("</g>")
    return styles


def calibration(lines: list[dict[str, Any]]) -> str:
    """Figure 3: the price paid against the share that won, by band of the price.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    bands = [x for x in lines if x["experiment"] == "calibration"]
    wins = _line(lines, "wins")
    fig = Figure(
        [f"The sides bought won {wins['won']} of {wins['count']} times against "
         f"{wins['expected_price']:.1f} by their prices,",
         "and every band of price won more often than its price said"],
        ["Each band of the price paid for the side bought: the share of its settled positions",
         "that won, against the band's mean price; the diagonal is a fair price"],
        "Four bands of the price paid, with a diagonal where the share that won equals the "
        "price. Every band is above it: "
        + "; ".join(f"price {b['price']:.2f}, won {b['won_share']:.2f} ({b['count']} "
                    f"positions)" for b in bands) + ".",
    )  # fmt: skip
    panel = Panel(fig, (68, fig.body_top + 28, 400, 260), (0.0, 1.0), (0.0, 1.0))
    ticks = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
    panel.grid_x(ticks, 1)
    panel.grid_y(ticks, 1)
    panel.head("Share that won")
    fig.line(panel.x(0.0), panel.y(0.0), panel.x(1.0), panel.y(1.0), "line sneutral")
    fig.text(panel.x(0.97), panel.y(0.72), "Fair price", "small", "end")
    for b in bands:
        x = panel.x(b["price"])
        fig.line(x, panel.y(b["price"]), x, panel.y(b["won_share"]), "line sneutral")
        fig.dot(x, panel.y(b["won_share"]), 6, "fc1")
        fig.text(x + 9, panel.y(b["won_share"]) + 4, str(b["count"]), "small")
    panel.x_title("Mean price paid for the side, before the fee")
    fig.legend(panel.top + panel.height + 52, [("fc1", "Share that won; the number is the "
                                                       "count")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


def grid(lines: list[dict[str, Any]]) -> str:
    """Figure 4: the Sharpe ratio over bills of each diagnostic run of the grid.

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
    fig = Figure(
        [f"{positive} of {len(runs)} nearby rules beat bills, but the recorded one, at "
         f"{rule['sharpe']:.2f}, is the best of them",
         "and the next best is near 1"],
        ["The Sharpe ratio over bills of the rule with each least move and each window of",
         "days to the close; the ring is the recorded rule. None of these runs is a trial"],
        f"Twelve dots over four least moves, from {moves[0]:.3f} to {moves[-1]:.2f}, in three "
        f"windows of days to the close. "
        + "; ".join(f"move {x['move']}, {x['days']} days: {x['sharpe']:.2f}" for x in runs)
        + f". The opposite side of the recorded rule has {flip['sharpe']:.2f}.",
    )  # fmt: skip
    panel = Panel(fig, (68, fig.body_top + 28, 420, 230), (0.0, 0.125), (-0.6, 1.4))
    panel.grid_y([-0.5, 0.0, 0.5, 1.0], 1)
    panel.grid_x(moves, 3)
    panel.head("Sharpe ratio over bills")
    panel.horizontal(0.0, "line sneutral")
    panel.horizontal(flip["sharpe"], "line sc2")
    fig.text(panel.x(0.125) - 4, panel.y(flip["sharpe"]) - 6, "Opposite side, recorded rule",
             "small", "end")  # fmt: skip
    for days, cls in WINDOWS.items():
        pts = sorted((x["move"], x["sharpe"]) for x in runs if x["days"] == days)
        fig.path([(panel.x(m), panel.y(s)) for m, s in pts], f"line s{cls[1:]}")
        for m, s in pts:
            fig.dot(panel.x(m), panel.y(s), 5, cls)
    fig.dot(panel.x(0.05), panel.y(rule["sharpe"]), 9, "open sc1")
    panel.x_title("Least log move of the S&P 500 fund in the quarter")
    fig.legend(panel.top + panel.height + 52, [(cls, f"{d} days to the close")
                                               for d, cls in WINDOWS.items()])  # fmt: skip
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d
           for d in (wealth, quarters, calibration, grid)}  # fmt: skip
