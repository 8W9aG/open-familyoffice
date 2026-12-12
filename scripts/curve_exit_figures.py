"""The figures of the paper on the strategy ``vwehx-curve-inversion-exit`` (#2570).

``scripts/paper_figures.py`` registers each figure, so ``tests/test_paper_figures.py``
checks that every SVG matches ``papers/vwehx-curve-inversion-exit/results.jsonl``.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cryptovol_figures import _curves, _runs, _year, _year_pieces  # noqa: E402
from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel, columns  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "vwehx-curve-inversion-exit"
CYCLE = "12s"  # the animated figure's loop
HOLD = 85.0  # the share of the loop, in percent, when the last year shows; the rest holds it
BIN = 0.1  # the width of the null histogram's bins, in Sharpe-ratio units
WEALTH_TICKS = (1, 2, 4, 8, 16)  # the wealth axis's ticks, on a log scale
LABEL_GAP = 32  # the pixels between two exits' labels below which the second moves down


def _series(lines: list[dict[str, Any]]) -> tuple[tuple[str, str, str], ...]:
    """Each curve of the wealth figure: its key in the results, its colour and its label.

    Args:
        lines: The paper's results.

    Returns:
        The rule, the fund held, and the fund at the rule's mean exposure.
    """
    share = _runs(lines)["rule-net"]["mean_gross"]
    return (("rule-net", "c1", "Rule"), ("hold", "c2", "VWEHX held"),
            ("matched", "neutral", f"VWEHX at {share:.0%}"))  # fmt: skip


def _exits(lines: list[dict[str, Any]]) -> dict[str, Any]:
    """The exits' line of the results.

    Args:
        lines: The paper's results.

    Returns:
        The line.
    """
    return next(x for x in lines if x["experiment"] == "exits")


def _label(row: dict[str, Any]) -> str:
    """An exit's name: the years of its first and last days.

    Args:
        row: The exit's row.

    Returns:
        "1989–1991", or "2017–2018".
    """
    first, last = row["first"][:4], row["last"][:4]
    return first if first == last else f"{first}–{last[2:]}"


def spread(lines: list[dict[str, Any]]) -> str:
    """Figure 1: the spread, its inverted days, and the rule's exits with each one's gain.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    curves, ex = _curves(lines), _exits(lines)
    pts = curves["spread"]
    rows = ex["rows"]
    low, high = math.floor(min(p[1] for p in pts)), math.ceil(max(p[1] for p in pts))
    fig = Figure(
        [f"The rule left high yield {ex['count']} times in 44 years; {ex['wins']} of the exits",
         "beat the fund, and the two that lost both began in 2019 or later"],
        ["The 10-year less three-month Treasury spread (FRED T10Y3M), %, weekly; shaded: the",
         "quarters in bills, labelled with bills' growth over the fund's, less 1"],
        f"A line chart of the spread from {pts[0][0][:4]} to {pts[-1][0][:4]}, with the days at "
        f"or below zero marked. {ex['count']} shaded spans show the rule's exits: "
        + "; ".join(f"{_label(r)}, {r['gain']:+.1%}" for r in rows)
        + ". The 2017 exit follows one day at exactly zero.",
    )  # fmt: skip
    first, last = _year(pts[0][0]), _year(pts[-1][0])
    panel = Panel(fig, (52, fig.body_top + 36, 620, 230), (first, last), (low, high))
    before, row = -math.inf, 0
    for r in rows:  # the exits, behind the line, each labelled inside its top
        x0, x1 = panel.x(_year(r["first"])), panel.x(_year(r["last"]))
        fig.bar(x0, panel.top, x1 - x0, panel.height, "fwash")
        row = 1 - row if (x0 + x1) / 2 - before < LABEL_GAP else 0
        before = (x0 + x1) / 2
        fig.text(before, panel.top + 12 + 13 * row, f"{r['gain']:+.0%}", "small", "middle")
    panel.grid_y(list(range(low, high + 1)), 0)
    panel.horizontal(0, "axis")
    fig.path([(panel.x(_year(d)), panel.y(v)) for d, v in pts], "line sneutral")
    for d, v in pts:
        if v <= 0:
            fig.dot(panel.x(_year(d)), panel.y(v), 2.2, "fc2")
    panel.head("Spread, %; the label over each exit is its gain against the fund")
    for x in range(int(first) - int(first) % 5 + 5, int(last) + 1, 5):
        fig.text(panel.x(x), panel.top + panel.height + 16, str(x), "small", "middle")
    fig.legend(panel.top + panel.height + 36, [("fneutral", "Spread"),
                                               ("fc2", "At or below zero"),
                                               ("fwash", "Rule in bills")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 46
    return fig.render()


def _wealth_panels(fig: Figure, curves: dict[str, Any],
                   rows: list[dict[str, Any]]) -> tuple[Panel, Panel]:  # fmt: skip
    """The log wealth panel, and the drawdown panel under it, with their axes and exits.

    Each exit is one shaded box, not one box a quarter, so no seams show between quarters.

    Args:
        fig: The figure.
        curves: The recorded curves.
        rows: The exits' rows.

    Returns:
        The top and the lower panel.
    """
    first, last = _year(curves["rule-net"][0][0]), _year(curves["rule-net"][-1][0])
    top = Panel(fig, (52, fig.body_top + 20, 560, 190), (first, last),
                (0.0, math.log10(WEALTH_TICKS[-1])))  # fmt: skip
    top.grid_y([math.log10(t) for t in WEALTH_TICKS], 0, labels=False)
    for t in WEALTH_TICKS:
        fig.text(top.left - 8, top.y(math.log10(t)) + 4, f"{t}×", "small", "end")
    top.head("Wealth of 1, log scale")
    low = Panel(fig, (52, top.top + top.height + 36, 560, 110), (first, last), (-0.35, 0.0))
    for r in rows:  # the exits, behind the curves
        x0, x1 = low.x(_year(r["first"])), low.x(_year(r["last"]))
        fig.bar(x0, low.top, x1 - x0, low.height, "fwash")
    low.grid_y([-0.3, -0.2, -0.1, 0.0], 1, labels=False)
    for v in (-0.3, -0.2, -0.1, 0.0):
        fig.text(low.left - 8, low.y(v) + 4, f"{v:.0%}", "small", "end")
    low.head("Fall from the last peak; shaded: the rule holds bills")
    for x in range(int(first) - int(first) % 5 + 5, int(last) + 1, 5):
        fig.text(low.x(x), low.top + low.height + 16, str(x), "small", "middle")
    return top, low


def wealth(lines: list[dict[str, Any]]) -> str:
    """Figure 2, animated: wealth and drawdown of the rule, the fund and the matched fund.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    curves, runs, series = _curves(lines), _runs(lines), _series(lines)
    rule, hold = runs["rule-net"], runs["hold"]
    fig = Figure(
        [f"The rule ends with {1 + rule['total']:.1f} times its capital, against the fund's",
         f"{1 + hold['total']:.1f}, and its worst fall is {rule['max_dd']:.0%}, not "
         f"{hold['max_dd']:.0%}"],
        ["Wealth of 1 (top) and the fall from its last peak (bottom), net of costs, for the",
         f"rule, VWEHX held, and VWEHX at the rule's mean exposure; {rule['start'][:4]} to "
         f"{rule['end'][:4]}, weekly"],
        f"Two stacked line charts over {rule['start'][:4]} to {rule['end'][:4]}, built up one "
        "year at a time. The top shows the wealth of the rule, of VWEHX held and of VWEHX at "
        "the rule's mean exposure, on a log scale. The bottom shows each one's drawdown, with "
        "the quarters in which the rule holds bills shaded. The fund's falls of 1990, 2000 to "
        "2001 and early 2008 come in shaded quarters. Its worst fall, late in 2008, and its "
        "gains of 2019 and 2023 to 2025 do not.",
    )  # fmt: skip
    top, low = _wealth_panels(fig, curves, _exits(lines)["rows"])
    years = list(range(int(curves["rule-net"][0][0][:4]), int(curves["rule-net"][-1][0][:4]) + 1))
    starts = [HOLD * i / len(years) for i in range(len(years))]
    styles = [reveal(f"y{i}", at, CYCLE) for i, at in enumerate(starts)]
    _year_pieces(fig, curves, top, low, years, series)
    for (cls, css), year in zip(counter("n", starts, CYCLE), years, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(top.left + 8, top.top + 14, f"to the end of {year}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.legend(low.top + low.height + 42, [(f"f{c}", lbl) for _, c, lbl in series])
    fig.bottom = low.top + low.height + 52
    return fig.render()


def _gain_bars(fig: Figure, box: Panel, rows: list[dict[str, Any]]) -> None:
    """Draw each exit's gain as a bar, up for a gain and down for a loss.

    Args:
        fig: The figure.
        box: The panel's place.
        rows: The exits' rows.
    """
    top = math.ceil(max(r["gain"] for r in rows) * 20) * 5
    bottom = math.floor(min(r["gain"] for r in rows) * 20) * 5
    gains = Panel(fig, (box.left, box.top, box.width, box.height), (-0.5, len(rows) - 0.5),
                  (bottom, top))  # fmt: skip
    gains.grid_y(list(range(bottom, top + 1, 5)), 0)
    gains.horizontal(0, "axis")
    gains.head("Gain of the exit, %")
    for i, r in enumerate(rows):
        g = r["gain"] * 100
        y0, y1 = gains.y(max(g, 0)), gains.y(min(g, 0))
        fig.bar(gains.x(i) - 11, y0, 22, y1 - y0, "fc1" if g > 0 else "fc2")
        fig.text(gains.x(i), gains.top + gains.height + 16, _label(r), "small", "middle")


def _without_dots(fig: Figure, box: Panel, rows: list[dict[str, Any]],
                  without: dict[str, Any], fund: float) -> None:  # fmt: skip
    """Draw the rule's Sharpe ratio with each exit filled in, against the rule and the fund.

    Args:
        fig: The figure.
        box: The panel's place.
        rows: The exits' rows.
        without: The results' line of the ratios with one exit filled in.
        fund: The fund's Sharpe ratio over bills.
    """
    gross = without["gross"]
    lo = math.floor(min(*(w["excess_sharpe"] for w in without["rows"]), fund) * 10) / 10
    hi = math.ceil(gross * 10) / 10
    sharpe = Panel(fig, (box.left, box.top, box.width, box.height), (-0.5, len(rows) - 0.5),
                   (lo, hi))  # fmt: skip
    sharpe.grid_y([round(lo + k / 10, 1) for k in range(round((hi - lo) * 10) + 1)], 1)
    sharpe.head("Sharpe ratio with the exit filled in")
    sharpe.horizontal(gross, "line sc1")
    sharpe.horizontal(fund, "line sc2")
    right = sharpe.left + sharpe.width
    fig.text(right, sharpe.y(gross) - 4, f"Rule {gross:.2f}", "small", "end")
    fig.text(right, sharpe.y(fund) - 4, f"VWEHX held {fund:.2f}", "small", "end")
    for i, (r, w) in enumerate(zip(rows, without["rows"], strict=True)):
        fig.dot(sharpe.x(i), sharpe.y(w["excess_sharpe"]), 4, "fneutral")
        fig.text(sharpe.x(i), sharpe.top + sharpe.height + 16, _label(r)[:4], "small", "middle")


def exits(lines: list[dict[str, Any]]) -> str:
    """Figure 3: each exit's gain, and the rule's Sharpe ratio with that exit filled in.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = _exits(lines)["rows"]
    without = next(x for x in lines if x["experiment"] == "without")
    fund, gross = _runs(lines)["hold"]["excess_sharpe"], without["gross"]
    pairs = zip(rows, without["rows"], strict=True)
    (a, ra), (b, rb) = sorted(((w["excess_sharpe"], r) for r, w in pairs), key=lambda p: p[0])[:2]
    fig = Figure(
        [f"Two exits, {_label(ra)} and {_label(rb)}, carry most of the edge: with one of them",
         f"filled in, the rule's Sharpe ratio falls from {gross:.2f} to {a:.2f} or {b:.2f}"],
        ["Left: each exit's gain, bills' growth over the fund's less 1, %. Right: the rule's",
         "Sharpe ratio over bills, before costs, when it holds the fund through that exit"],
        "Left, a bar for each of the rule's exits: "
        + "; ".join(f"{_label(r)} {r['gain']:+.1%}" for r in rows)
        + f". Right, a dot for each exit: the rule's Sharpe ratio before costs with that exit "
        f"filled in, against lines at the rule's {gross:.2f} and the fund's {fund:.2f}. "
        + "; ".join(f"{_label(r)} {w['excess_sharpe']:.2f}"
                    for r, w in zip(rows, without["rows"], strict=True))  # fmt: skip
        + ".",
    )  # fmt: skip
    left, right = columns(fig, 2, 52, fig.body_top + 28, 210, (0, 1), (0, 1), gap=40)
    _gain_bars(fig, left, rows)
    _without_dots(fig, right, rows, without, fund)
    fig.bottom += 24
    return fig.render()


def timing(lines: list[dict[str, Any]]) -> str:
    """Figure 4: the rule's Sharpe ratio before costs among the shifted timings.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    nulls = {x["null"]: x for x in lines if x["experiment"] == "null"}
    shift, perm = nulls["shift"], nulls["permutation"]
    q = next(x for x in lines if x["experiment"] == "quarters")
    values, rule = shift["values"], shift["rule"]
    low = math.floor(min(values) / BIN) * BIN
    bins = int(math.ceil((max(*values, rule) - low) / BIN)) + 1
    counts = [0] * bins
    for v in values:
        counts[int((v - low) // BIN)] += 1
    fig = Figure(
        [f"Only {shift['p_value']:.1%} of the {shift['size']} shifted timings beat the rule's",
         f"Sharpe ratio of {rule:.2f}, and {perm['p_value']:.1%} of {perm['size']:,} random ones"],
        ["Left: the Sharpe ratio over bills, before costs, of each circular shift of the rule's",
         "quarters. Right: the fund's mean excess return over bills in a quarter, %"],
        f"Left, a histogram of {shift['size']} Sharpe ratios from {min(values):.2f} to "
        f"{max(values):.2f}, with a line at the rule's {rule:.2f}. Right, two bars: the fund "
        f"earns {q['in']['mean']:.2%} over bills in a mean quarter that the rule holds it, and "
        f"{q['out']['mean']:.2%} in a mean quarter that it holds bills.",
    )  # fmt: skip
    left, right = columns(fig, 2, 52, fig.body_top + 28, 200, (low, low + bins * BIN),
                          (0, max(counts) + 2), gap=40)  # fmt: skip
    left.grid_y(list(range(0, max(counts) + 3, 10)), 0)
    left.head("Shifted timings, count")
    for i, c in enumerate(counts):
        x0 = left.x(low + i * BIN)
        fig.bar(x0 + 1, left.y(c), left.x(low + (i + 1) * BIN) - x0 - 2, left.y(0) - left.y(c),
                "fneutral")  # fmt: skip
    left.vertical(rule, "line sc1")
    fig.text(left.x(rule) - 4, left.top + 12, f"Rule {rule:.2f}", "small", "end")
    for k in range(math.ceil(low * 2), math.floor((low + bins * BIN) * 2) + 1):
        fig.text(left.x(k / 2), left.top + left.height + 16, f"{k / 2:.1f}", "small", "middle")
    left.x_title("Sharpe ratio over bills")
    _quarter_bars(fig, right, q)
    fig.bottom += 30
    return fig.render()


def _quarter_bars(fig: Figure, right: Panel, q: dict[str, Any]) -> None:
    """Draw the fund's mean excess return in the quarters in and out of the fund.

    A mean below zero draws down from zero, with its label under the bar.

    Args:
        fig: The figure.
        right: The panel's place.
        q: The quarters' line of the results.
    """
    means = [q["in"]["mean"] * 100, q["out"]["mean"] * 100]
    top = math.ceil(max(*means, 0) * 2) / 2 + 0.5
    bottom = min(math.floor(min(*means, 0) * 2) / 2 - 0.5, 0)
    bars = Panel(fig, (right.left, right.top, right.width, right.height), (-0.5, 1.5),
                 (bottom, top))  # fmt: skip
    bars.grid_y([k / 2 for k in range(int(bottom * 2), int(top * 2) + 1)], 1)
    bars.horizontal(0, "axis")
    bars.head("Fund over bills, a quarter, %")
    for x, (key, cls, label) in enumerate((("in", "fc1", "Rule holds it"),
                                           ("out", "fc2", "Rule holds bills"))):  # fmt: skip
        mean = q[key]["mean"] * 100
        y0, y1 = bars.y(max(mean, 0)), bars.y(min(mean, 0))
        fig.bar(bars.x(x) - 25, y0, 50, y1 - y0, cls)
        fig.text(bars.x(x), y0 - 4 if mean >= 0 else y1 + 13, f"{mean:.2f}", "small", "middle")
        fig.text(bars.x(x), bars.top + bars.height + 16, f"{label} ({q[key]['quarters']})",
                 "small", "middle")  # fmt: skip


# This paper's figures, by file: each file is named after the function that draws it.
FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (spread, wealth, exits, timing)}
