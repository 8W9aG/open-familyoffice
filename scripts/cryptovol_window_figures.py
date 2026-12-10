"""The figures of the paper on ``crypto-vol-managed-variance-30d`` (#2544), from its results.

``scripts/cryptovol_window_experiments.py`` writes the results. ``scripts/paper_figures.py``
registers each figure, so its test draws them again and fails if a file differs from the
results.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cryptovol_figures import CYCLE, HOLD, _wealth_panels, _year_pieces  # noqa: E402
from cryptovol_variance_figures import _one, _runs  # noqa: E402
from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel, columns  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "crypto-vol-managed-variance-30d"
# Each series of the wealth figure: its key in the results, its colour and its label.
SERIES = (("rule-net", "c1", "30 days"), ("variance-net", "c2", "90 days"),
          ("root-matched", "neutral", "Volatility scale"))  # fmt: skip
END_LABELS = (("rule-net", "30 d"), ("variance-net", "90 d"), ("root-matched", "Vol."))
WINDOWS = ((30, "c1", "30-day window"), (90, "c2", "90-day window"))
SCALES = (("variance", "c1", "variance scale"), ("volatility", "c2", "volatility scale"))
HORIZONS = (("quarter", "next quarter"), ("month, 30 days", "next 30 days"),
            ("month, 90 days", "next 90 days"))  # fmt: skip


def wealth(lines: list[dict[str, Any]]) -> str:
    """Figure 1, animated: wealth and drawdown of the two windows and the root, by year.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    curves, runs = _one(lines, "curves"), _runs(lines)
    rule, var = runs["rule-net"], runs["variance-net"]
    fig = Figure(
        [f"On a 30-day window the variance scale ends with {rule['total'] + 1:.0f}× and falls "
         f"{rule['max_dd']:.0%} at worst;",
         f"on a 90-day window it ends with {var['total'] + 1:.0f}× and falls "
         f"{var['max_dd']:.0%}"],
        ["Wealth of 1 (log scale, top) and the fall from its last peak (bottom), net of costs.",
         f"The volatility scale is held at the 30-day rule's mean exposure of "
         f"{rule['mean_gross']:.0%}; 2016 to 2026, weekly"],
        "Two stacked line charts over 2016 to 2026, built up one year at a time. The top shows "
        "the wealth of the variance scale on a 30-day window, on a 90-day window, and of the "
        "volatility scale at the 30-day rule's mean exposure, on a log scale. The bottom shows "
        "each one's drawdown. The 30-day rule falls least in 2018 and falls most from 2024.",
    )  # fmt: skip
    top, low = _wealth_panels(fig, curves, SERIES)
    years = list(range(int(curves["rule-net"][0][0][:4]), int(curves["rule-net"][-1][0][:4]) + 1))
    starts = [HOLD * i / len(years) for i in range(len(years))]
    styles = [reveal(f"y{i}", at, CYCLE) for i, at in enumerate(starts)]
    _year_pieces(fig, curves, top, low, years, SERIES)
    _end_labels(fig, curves, top, len(years) - 1)
    for (cls, css), year in zip(counter("n", starts, CYCLE), years, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(top.left + 8, top.top + 34, f"to the end of {year}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.legend(low.top + low.height + 42, [(f"f{c}", lbl) for _, c, lbl in SERIES])
    fig.bottom = low.top + low.height + 52
    return fig.render()


def _end_labels(fig: Figure, curves: dict[str, Any], top: Panel, last: int) -> None:
    """Replace the end labels of ``_year_pieces`` with short ones, 14 points apart at least.

    The three curves end close together, so the shared labels would overlap.

    Args:
        fig: The figure, whose last group holds the shared labels.
        curves: The recorded weekly curves.
        top: The wealth panel.
        last: The index of the last year, whose group shows the labels.
    """
    del fig.marks[len(fig.marks) - fig.marks[::-1].index(f'<g class="y{last}">') - 1 :]
    fig.marks.append(f'<g class="y{last}">')
    ends = sorted(((curves[k][-1][1], short) for k, short in END_LABELS), reverse=True)
    y = top.top
    for w, short in ends:
        y = max(top.y(math.log10(w)) + 4, y + 14)
        fig.text(top.left + top.width + 6, y, f"{short} {w:,.0f}×", "small")
    fig.marks.append("</g>")


def forecast(lines: list[dict[str, Any]]) -> str:
    """Figure 2: how well each trailing window forecasts the book's volatility to come.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    got = {(x["at"], x["window"]): x for x in lines if x["experiment"] == "forecast"}
    q30, q90 = got[("quarter", 30)], got[("quarter", 90)]
    fig = Figure(
        ["A month's volatility forecasts the next quarter's worse than 90 days' do:",
         f"a rank correlation of {q30['rank']:.2f}, not {q90['rank']:.2f}, and worse at each "
         "horizon tried"],
        ["The book's trailing volatility against its realised volatility to come. Left: rank "
         "correlation.",
         "Right: mean absolute error of the log forecast. Quarter starts, and month starts for "
         "the 30 and 90 days after"],
        "Two grouped bar charts over three horizons: the next quarter, the next 30 days and "
        "the next 90 days. In each group, one bar is the 30-day window and one the 90-day "
        "window. The 90-day window has the higher rank correlation and the lower error in all "
        "three groups.",
    )  # fmt: skip
    left, right = columns(fig, 2, 68, fig.body_top + 28, 220, (-0.5, 2.5), (0.0, 0.8))
    for panel, head, key in ((left, "Rank correlation", "rank"),
                             (right, "Mean absolute log error", "mae_log")):  # fmt: skip
        panel.grid_y([0.0, 0.2, 0.4, 0.6, 0.8], 1)
        panel.head(head)
        for i, (at, label) in enumerate(HORIZONS):
            for k, (window, cls, _) in enumerate(WINDOWS):
                v = got[(at, window)][key]
                x = panel.x(i) - 22 + 24 * k
                fig.bar(x, panel.y(v), 20, panel.y(0) - panel.y(v), f"f{cls}")
                fig.text(x + 10, panel.y(v) - 4, f"{v:.2f}", "small", "middle")
            fig.text(panel.x(i), panel.top + panel.height + 14, label, "small", "middle")
    fig.legend(left.top + left.height + 40, [(f"f{c}", lbl) for _, c, lbl in WINDOWS])
    fig.bottom += 34
    return fig.render()


def sweep(lines: list[dict[str, Any]]) -> str:  # long-function: one figure, its text first
    """Figure 3: the Sharpe ratio and the drawdown of both scales against the window.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    pts = [x for x in lines if x["experiment"] == "sweep"]
    windows = sorted({p["window"] for p in pts})
    var = {p["window"]: p for p in pts if p["scale"] == "variance"}
    best = max(var.values(), key=lambda p: p["excess_sharpe"])
    fig = Figure(
        [f"Both scales do worst on the shortest windows; the variance scale's best, "
         f"{best['excess_sharpe']:.2f} at {best['window']} days,",
         f"is one of six windows tried after the fact, against {var[30]['excess_sharpe']:.2f} "
         f"at 30 days and {var[90]['excess_sharpe']:.2f} at 90"],
        ["Each scale at trailing windows of "
         f"{windows[0]} to {windows[-1]} days, net of costs, on the shared span.",
         "Left: Sharpe ratio over bills. Right: maximum drawdown. Ringed: the registered rules; "
         "a diagnostic, not trials"],
        "Two line charts against the trailing window, from 14 to 120 days. Each has one line "
        "for the variance scale and one for the volatility scale, with a dot at each window. "
        "Both lines are lowest at 14 and 30 days in the Sharpe ratio and highest in the "
        "drawdown.",
    )  # fmt: skip
    xs = (math.log(windows[0]) - 0.15, math.log(windows[-1]) + 0.15)
    left, right = columns(fig, 2, 68, fig.body_top + 28, 220, xs, (0.9, 1.3))
    right_p = Panel(fig, (right.left, right.top, right.width, right.height), xs, (0.0, 1.0))
    left.grid_y([0.9, 1.0, 1.1, 1.2, 1.3], 1)
    right_p.grid_y([0.0, 0.25, 0.5, 0.75, 1.0], 2)
    for panel, head in ((left, "Sharpe ratio over bills"), (right_p, "Maximum drawdown")):
        panel.head(head)
        for w in windows:
            fig.text(panel.x(math.log(w)), panel.top + panel.height + 14, str(w), "small",
                     "middle")  # fmt: skip
        fig.text(panel.left + panel.width / 2, panel.top + panel.height + 30,
                 "trailing window, days (log scale)", "small", "middle")  # fmt: skip
    for scale, cls, _ in SCALES:
        mine = sorted((p for p in pts if p["scale"] == scale), key=lambda p: p["window"])
        ringed = (30, 90) if scale == "variance" else (90,)  # the registered members
        for panel, key in ((left, "excess_sharpe"), (right_p, "max_dd")):
            fig.path([(panel.x(math.log(p["window"])), panel.y(p[key])) for p in mine],
                     f"line s{cls}")  # fmt: skip
            for p in mine:
                if p["window"] in ringed:
                    fig.dot(panel.x(math.log(p["window"])), panel.y(p[key]), 7.5,
                            f"open s{cls}")  # fmt: skip
                fig.dot(panel.x(math.log(p["window"])), panel.y(p[key]), 3.5, f"f{cls}")
    fig.legend(left.top + left.height + 56, [(f"f{c}", lbl) for _, c, lbl in SCALES])
    fig.bottom += 50
    return fig.render()


def thirds(lines: list[dict[str, Any]]) -> str:  # long-function: one figure, its text first
    """Figure 4: each window's exposure and the pay in each third of the quarters.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = [x for x in lines if x["experiment"] == "third"]
    calm, mid, wild = rows
    fig = Figure(
        [f"The most volatile third of quarters paid {wild['pay']:.2f} per unit of risk, and "
         f"the middle {mid['pay']:.2f},",
         f"but the 30-day rule held {wild['exposure']:.0%} of its book there, and "
         f"{calm['exposure']:.0%} in the calm third"],
        ["The quarters in thirds by the book's trailing 30-day volatility. Left: each rule's "
         "mean exposure after",
         "the rebalance. Right: the third's mean return over its mean realised volatility, "
         "before any scale"],
        "Two bar charts over the three thirds of the quarters, from calm to volatile. On the "
        "left, in each third, one bar is the 30-day rule's mean exposure and one the 90-day "
        "rule's. On the right, one bar a third gives its pay per unit of risk. The pay is high "
        "in the calm and the volatile thirds and near zero in the middle third.",
    )  # fmt: skip
    left, right = columns(fig, 2, 68, fig.body_top + 28, 220, (-0.5, 2.5), (0.0, 1.0))
    left.grid_y([0.0, 0.25, 0.5, 0.75, 1.0], 2)
    left.head("Mean exposure")
    right_p = Panel(fig, (right.left, right.top, right.width, right.height), (-0.5, 2.5),
                    (-0.2, 0.8))  # fmt: skip
    right_p.grid_y([-0.2, 0.0, 0.2, 0.4, 0.6, 0.8], 1)
    right_p.head("Pay per unit of risk")
    for i, row in enumerate(rows):
        for k, (key, (_, cls, _)) in enumerate(zip(("exposure", "parent_exposure"), WINDOWS,
                                                   strict=True)):  # fmt: skip
            x = left.x(i) - 22 + 24 * k
            fig.bar(x, left.y(row[key]), 20, left.y(0) - left.y(row[key]), f"f{cls}")
            fig.text(x + 10, left.y(row[key]) - 4, f"{row[key]:.0%}", "small", "middle")
        v = row["pay"]
        y0, y1 = sorted((right_p.y(0), right_p.y(v)))
        fig.bar(right_p.x(i) - 12, y0, 24, y1 - y0, "fneutral")
        fig.text(right_p.x(i), min(y0, y1) - 4, f"{v:.2f}", "small", "middle")
        for panel in (left, right_p):
            label = ("calm", "middle", "volatile")[i]
            fig.text(panel.x(i), panel.top + panel.height + 14, label, "small", "middle")
            fig.text(panel.x(i), panel.top + panel.height + 27, f"{row['prior_vol']:.0%} vol.",
                     "small", "middle")  # fmt: skip
    fig.legend(left.top + left.height + 50, [(f"f{c}", lbl) for _, c, lbl in WINDOWS])
    fig.bottom += 44
    return fig.render()
