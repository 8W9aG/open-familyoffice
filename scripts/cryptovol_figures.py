"""The figures of the paper on the strategy ``crypto-vol-managed`` (#1852).

``scripts/paper_figures.py`` registers each figure, so ``tests/test_paper_figures.py``
checks that every SVG matches ``papers/crypto-vol-managed/results.jsonl``.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel, columns  # noqa: E402
from inference_figures import whisker as _whisker  # noqa: E402

CRYPTOVOL = Path(__file__).resolve().parents[1] / "papers" / "crypto-vol-managed"
CYCLE = "9s"  # the animated figure's loop
HOLD = 82.0  # the share of the loop, in percent, when the last year shows; the rest holds it
# Each series of the wealth figure: its key in the results, its colour and its label.
SERIES = (("rule-net", "c1", "Rule"), ("equal-net", "c2", "1/N"), ("btc-hold", "neutral", "BTC"))
# The runs of the comparison figure, in order, with their labels.
RUNS = (("btc-hold", "BTC hold"), ("equal-net", "1/N"), ("book-net", "Inverse vol"),
        ("equal-matched", "1/N at 77%"), ("book-matched", "Inv. vol at 77%"),
        ("rule-net", "Rule"))  # fmt: skip


def _year(day: str) -> float:
    """A day as a fractional year, for the time axes.

    Args:
        day: "YYYY-MM-DD".

    Returns:
        The year plus the share of the year gone.
    """
    y, m, d = (int(p) for p in day.split("-"))
    return y + ((m - 1) * 30.4 + d - 1) / 365.25


def _curves(lines: list[dict[str, Any]]) -> dict[str, Any]:
    """The recorded weekly curves.

    Args:
        lines: The paper's results.

    Returns:
        The curves' line.
    """
    return next(x for x in lines if x["experiment"] == "curves")


def _runs(lines: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Each run's measures, by its name.

    Args:
        lines: The paper's results.

    Returns:
        The runs.
    """
    return {x["name"]: x for x in lines if x["experiment"] == "run"}


Series = tuple[tuple[str, str, str], ...]  # each curve's key, colour and label


def _wealth_panels(fig: Figure, curves: dict[str, Any],
                   series: Series = SERIES) -> tuple[Panel, Panel]:  # fmt: skip
    """The wealth panel on a log scale, and the drawdown panel under it, with their axes.

    Args:
        fig: The figure.
        curves: The recorded weekly curves.
        series: Each curve's key, colour and label (:data:`SERIES` by default).

    Returns:
        The top and the lower panel.
    """
    first, last = _year(curves["rule-net"][0][0]), _year(curves["rule-net"][-1][0])
    top_max = math.ceil(max(math.log10(p[1]) for k, _, _ in series for p in curves[k]))
    top = Panel(fig, (68, fig.body_top + 20, 610, 200), (first, last), (-0.3, top_max))
    top.grid_y(list(range(0, top_max + 1)), 0, labels=False)
    for k in range(0, top_max + 1):
        fig.text(top.left - 8, top.y(k) + 4, f"{10**k:,}×", "small", "end")
    top.head("Wealth of 1, log scale")
    low = Panel(fig, (68, top.top + top.height + 36, 610, 110), (first, last), (-1.0, 0.0))
    low.grid_y([-1.0, -0.75, -0.5, -0.25, 0.0], 2, labels=False)
    for v in (-1.0, -0.5, 0.0):
        fig.text(low.left - 8, low.y(v) + 4, f"{v:.0%}", "small", "end")
    low.head("Fall from the last peak")
    for x in range(int(first) + 1, int(last) + 1, 2):
        fig.text(low.x(x), low.top + low.height + 16, str(x), "small", "middle")
    return top, low


def _year_pieces(fig: Figure, curves: dict[str, Any], top: Panel, low: Panel, years: list[int],
                 series: Series = SERIES) -> None:  # fmt: skip
    """Draw each year's piece of each curve in its own group, which the motion reveals.

    Each piece starts at the last point of the year before, so the pieces join.

    Args:
        fig: The figure.
        curves: The recorded weekly curves.
        top: The wealth panel.
        low: The drawdown panel.
        years: The years, in order.
        series: Each curve's key, colour and label (:data:`SERIES` by default).
    """
    for i, year in enumerate(years):
        fig.marks.append(f'<g class="y{i}">')
        for key, cls, _ in series:
            pts = curves[key]
            piece = [p for j, p in enumerate(pts) if int(p[0][:4]) == year
                     or (j + 1 < len(pts) and int(pts[j + 1][0][:4]) == year)]  # fmt: skip
            fig.path([(top.x(_year(p[0])), top.y(math.log10(p[1]))) for p in piece],
                     f"line s{cls}")  # fmt: skip
            fig.path([(low.x(_year(p[0])), low.y(p[2])) for p in piece], f"line s{cls}")
        fig.marks.append("</g>")
    # The end labels name each curve, so no reading rests on colour alone.
    fig.marks.append(f'<g class="y{len(years) - 1}">')
    ends = sorted(((curves[k][-1][1], label) for k, _, label in series), reverse=True)
    for n, (w, label) in enumerate(ends):
        y = min(top.y(math.log10(w)) + 4, top.y(math.log10(ends[0][0])) + 4 + 13 * n)
        fig.text(top.left + top.width + 6, max(y, top.top + 4 + 13 * n), f"{label} {w:,.0f}×",
                 "small")  # fmt: skip
    fig.marks.append("</g>")


def wealth(lines: list[dict[str, Any]]) -> str:
    """Figure 1, animated: wealth and drawdown of the rule, 1/N and BTC, built up by year.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    curves, runs = _curves(lines), _runs(lines)
    rule, ew = runs["rule-net"], runs["equal-net"]
    fig = Figure(
        [f"The rule ends with less wealth than 1/N, but its worst fall is {rule['max_dd']:.0%},",
         f"not {ew['max_dd']:.0%}, and its Sharpe ratio is about the same"],
        ["Wealth of 1 (log scale, top) and the fall from its last peak (bottom), net of costs,",
         "for the rule, quarterly 1/N in BTC and ETH, and BTC held; 2016 to 2026, weekly"],
        "Two stacked line charts over 2016 to 2026, built up one year at a time. The top shows "
        "the wealth of the rule, of 1/N and of BTC on a log scale. The bottom shows each one's "
        "drawdown. The rule's drawdowns are shallower in 2018 and 2022.",
    )  # fmt: skip
    top, low = _wealth_panels(fig, curves)
    years = list(range(int(curves["rule-net"][0][0][:4]), int(curves["rule-net"][-1][0][:4]) + 1))
    starts = [HOLD * i / len(years) for i in range(len(years))]
    styles = [reveal(f"y{i}", at, CYCLE) for i, at in enumerate(starts)]
    _year_pieces(fig, curves, top, low, years)
    for (cls, css), year in zip(counter("n", starts, CYCLE), years, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(top.left + 8, top.top + 34, f"to the end of {year}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.legend(low.top + low.height + 42, [(f"f{c}", lbl) for _, c, lbl in SERIES])
    fig.bottom = low.top + low.height + 52
    return fig.render()


def compare(lines: list[dict[str, Any]]) -> str:
    """Figure 2: Sharpe ratio and drawdown of the rule beside its nulls, with 95% intervals.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    runs = _runs(lines)
    rule, ew = runs["rule-net"], runs["equal-net"]
    gap = max(abs(rule["excess_sharpe"] - runs[k]["excess_sharpe"]) for k, _ in RUNS)
    saved = (ew["max_dd"] - runs["equal-matched"]["max_dd"]) / (ew["max_dd"] - rule["max_dd"])
    low = runs["btc-hold"]["excess_sharpe"]
    high = max(runs[k]["excess_sharpe"] for k, _ in RUNS)
    fig = Figure(
        [f"Every null's Sharpe ratio is within {gap:.2f} of the rule's,",
         f"and holding 77% in 1/N gives {saved:.0%} of the rule's smaller drawdown"],
        ["Left: yearly Sharpe ratio over bills, net of costs, ± 1.96 standard errors (Lo, IID).",
         "Right: maximum drawdown ± 1.96 bootstrap standard errors; 2016 to 2026"],
        "Two bar charts over six runs: BTC held, 1/N, the inverse-volatility book, 1/N and the "
        f"book at 77% exposure, and the rule. Sharpe ratios run from {low:.2f} to {high:.2f}, "
        f"with intervals of about ±0.6. Drawdowns fall from {ew['max_dd']:.0%} for 1/N to "
        f"{rule['max_dd']:.0%} for the rule.",
    )  # fmt: skip
    left, right = columns(fig, 2, 68, fig.body_top + 28, 220, (-0.5, len(RUNS) - 0.5), (0, 2.0))
    left.grid_y([0, 0.5, 1.0, 1.5, 2.0], 1)
    left.head("Sharpe ratio over bills")
    right_p = Panel(fig, (right.left, right.top, right.width, right.height),
                    (-0.5, len(RUNS) - 0.5), (0, 100))  # fmt: skip
    right_p.grid_y([0, 25, 50, 75, 100], 0)
    right_p.head("Maximum drawdown, %")
    for x, (key, label) in enumerate(RUNS):
        row = runs[key]
        cls = "fc1" if key == "rule-net" else ("fc2" if key == "equal-net" else "fneutral")
        s, se = row["excess_sharpe"], row["excess_sharpe_se"]
        fig.bar(left.x(x) - 10, left.y(s), 20, left.y(0) - left.y(s), cls)
        _whisker(left, left.x(x), s - 1.96 * se, s + 1.96 * se)
        dd, dse = row["max_dd"] * 100, row["max_dd_se"] * 100
        fig.bar(right_p.x(x) - 10, right_p.y(dd), 20, right_p.y(0) - right_p.y(dd), cls)
        _whisker(right_p, right_p.x(x), max(0.0, dd - 1.96 * dse), min(100.0, dd + 1.96 * dse))
        for panel in (left, right_p):
            fig.text(panel.x(x), panel.top + panel.height + (14 if x % 2 == 0 else 27), label,
                     "small", "middle")  # fmt: skip
    fig.bottom += 30
    return fig.render()


def quarters(lines: list[dict[str, Any]]) -> str:
    """Figure 3: a quarter's trailing volatility predicts its volatility, not its return.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    q = next(x for x in lines if x["experiment"] == "quarters")
    tert = [x for x in lines if x["experiment"] == "tertile"]
    rows = q["rows"]
    fig = Figure(
        ["A quarter's trailing volatility predicts its volatility (rank correlation "
         f"{q['rank_prior_next_vol']:.2f}),",
         f"but not its return ({q['rank_prior_next_return']:+.2f})"],
        [f"Each dot is one of {len(rows)} quarters of the inverse-volatility book before the "
         "target,",
         "gross; the large blue dots are the means of each third of the quarters, by trailing "
         "volatility"],
        "Two scatter plots against the trailing 90-day volatility at each quarter's start. Left: "
        "the quarter's realised volatility, which rises with it. Right: the quarter's return, "
        "which shows no trend.",
    )  # fmt: skip
    hi = math.ceil(max(max(r["prior_vol"], r["next_vol"]) for r in rows) * 10) / 10
    left, right = columns(fig, 2, 68, fig.body_top + 28, 220, (0.2, hi), (0.2, hi))
    left.grid_y([v / 10 for v in range(2, int(hi * 10) + 1, 2)], 1)
    left.grid_x([v / 10 for v in range(2, int(hi * 10) + 1, 4)], 1)
    left.head("Next quarter's volatility")
    left.x_title("trailing 90-day volatility")
    top_ret = math.ceil(max(r["next_return"] for r in rows))
    right_p = Panel(fig, (right.left, right.top, right.width, right.height), (0.2, hi),
                    (-1.0, top_ret))  # fmt: skip
    right_p.grid_y([v / 2 for v in range(-2, 2 * top_ret + 1)], 1)
    right_p.grid_x([v / 10 for v in range(2, int(hi * 10) + 1, 4)], 1)
    right_p.horizontal(0.0, "dip")
    right_p.head("Next quarter's return")
    right_p.x_title("trailing 90-day volatility")
    # Each quarter as a small grey dot, then each third's mean as a large blue one.
    for group, size, cls in ((rows, 3.0, "fneutral"), (tert, 6.5, "fc1")):
        for r, (panel, key) in (
            (r, p) for r in group for p in ((left, "next_vol"), (right_p, "next_return"))
        ):
            fig.dot(panel.x(r["prior_vol"]), panel.y(r[key]), size, cls)
    fig.legend(left.top + left.height + 46, [("fneutral", "one quarter"),
                                             ("fc1", "mean of a third")])  # fmt: skip
    fig.bottom += 40
    return fig.render()


def grid(lines: list[dict[str, Any]]) -> str:
    """Figure 4: the Sharpe ratio and drawdown over the window and the target.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    cells = [x for x in lines if x["experiment"] == "grid"]
    windows = sorted({c["window"] for c in cells})
    targets = sorted({c["target"] for c in cells})
    lo, hi = min(c["excess_sharpe"] for c in cells), max(c["excess_sharpe"] for c in cells)
    fig = Figure(
        [f"Across 25 windows and targets the Sharpe ratio stays between {lo:.2f} and {hi:.2f};",
         "a lower target trades return for a smaller drawdown"],
        ["Net Sharpe ratio over bills (top number) and maximum drawdown (bottom) for each",
         "trailing window and target; a diagnostic, not trials. The ringed cell is the "
         "registered rule"],
        "A five by five table of cells, windows from 30 to 365 days down, targets from 30% to "
        "80% across. Each cell gives the Sharpe ratio and the maximum drawdown. Darker cells "
        "have a higher Sharpe ratio.",
    )  # fmt: skip
    x0, y0, cw, ch = 150, fig.body_top + 40, 100, 44
    for j, t in enumerate(targets):
        fig.text(x0 + cw * j + cw / 2, y0 - 8, f"target {t:.0%}", "small", "middle")
    for i, w in enumerate(windows):
        fig.text(x0 - 10, y0 + ch * i + ch / 2 + 4, f"{w} days", "small", "end")
        for j, t in enumerate(targets):
            c = next(c for c in cells if c["window"] == w and c["target"] == t)
            x, y = x0 + cw * j, y0 + ch * i
            share = (c["excess_sharpe"] - lo) / (hi - lo) if hi > lo else 0.5
            fig.shaded([(x + 1, y + 1), (x + cw - 1, y + 1), (x + cw - 1, y + ch - 1),
                        (x + 1, y + ch - 1)], "fc1", 0.08 + 0.5 * share)  # fmt: skip
            if c["registered"]:
                fig.path([(x + 1, y + 1), (x + cw - 1, y + 1), (x + cw - 1, y + ch - 1),
                          (x + 1, y + ch - 1)], "curve", close=True)  # fmt: skip
            fig.text(x + cw / 2, y + 19, f"{c['excess_sharpe']:.2f}", "head", "middle")
            fig.text(x + cw / 2, y + 35, f"DD {c['max_dd']:.0%}", "small", "middle")
    fig.text(x0 - 10, y0 - 8, "window", "small", "end")
    fig.bottom = y0 + ch * len(windows) + 16
    return fig.render()


FIGURES = {
    CRYPTOVOL / "media" / f"{fn.__name__}.svg": fn for fn in (wealth, compare, quarters, grid)
}
