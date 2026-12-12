"""The figures of the paper on the strategy ``vwehx-lending-standards`` (#1855).

``scripts/paper_figures.py`` registers each figure, so ``tests/test_paper_figures.py``
checks that every SVG matches ``papers/vwehx-lending-standards/results.jsonl``.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cryptovol_figures import _curves, _runs, _year  # noqa: E402
from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel, columns  # noqa: E402

LENDING = Path(__file__).resolve().parents[1] / "papers" / "vwehx-lending-standards"
CYCLE = "12s"  # the animated figure's loop
HOLD = 85.0  # the share of the loop, in percent, when the last year shows; the rest holds it
# Each series of the wealth figure: its key in the results, its colour and its label.
SERIES = (("rule-net", "c1", "Rule"), ("hold", "c2", "VWEHX held"),
          ("matched", "neutral", "VWEHX at 52%"))  # fmt: skip
LABELS = 10  # the most labels on the wealth axis
BIN = 0.1  # the width of the null histogram's bins, in Sharpe-ratio units


def _out_spans(curves: dict[str, Any]) -> list[tuple[str, str]]:
    """The spans in which the rule holds bills, from the first day of each to the next state.

    Args:
        curves: The recorded curves, with the rule's states.

    Returns:
        (first day, the next state's first day or the last day) for each span in bills.
    """
    states, last = curves["states"], curves["rule-net"][-1][0]
    ends = [s[0] for s in states[1:]] + [last]
    return [(day, end) for (day, held), end in zip(states, ends, strict=True) if not held]


Series = tuple[tuple[str, str, str], ...]  # each curve's key, colour and label


def _wealth_panels(fig: Figure, curves: dict[str, Any],
                   series: Series = SERIES) -> tuple[Panel, Panel]:  # fmt: skip
    """The wealth panel, and the drawdown panel under it, with their axes and bill spans.

    Args:
        fig: The figure.
        curves: The recorded curves.
        series: The curves to draw.

    Returns:
        The top and the lower panel.
    """
    first, last = _year(curves["rule-net"][0][0]), _year(curves["rule-net"][-1][0])
    top_max = math.ceil(max(p[1] for k, _, _ in series for p in curves[k]))
    top = Panel(fig, (68, fig.body_top + 20, 590, 190), (first, last), (1.0, top_max))
    step = max(1, math.ceil(top_max / LABELS))  # so that no more than LABELS labels show
    top.grid_y(list(range(1, top_max + 1, step)), 0, labels=False)
    for k in range(1, top_max + 1, step):
        fig.text(top.left - 8, top.y(k) + 4, f"{k}×", "small", "end")
    top.head("Wealth of 1")
    low = Panel(fig, (68, top.top + top.height + 36, 590, 110), (first, last), (-0.35, 0.0))
    for start, end in _out_spans(curves):  # the quarters in bills, behind the curves
        x0, x1 = low.x(_year(start)), low.x(_year(end))
        fig.bar(x0, low.top, x1 - x0, low.height, "fwash")
    low.grid_y([-0.3, -0.2, -0.1, 0.0], 1, labels=False)
    for v in (-0.3, -0.2, -0.1, 0.0):
        fig.text(low.left - 8, low.y(v) + 4, f"{v:.0%}", "small", "end")
    low.head("Fall from the last peak; shaded: the rule holds bills")
    for x in range(int(first) + 1, int(last) + 1, 5):
        fig.text(low.x(x), low.top + low.height + 16, str(x), "small", "middle")
    return top, low


def _year_pieces(fig: Figure, curves: dict[str, Any], top: Panel, low: Panel,
                 years: list[int], series: Series = SERIES) -> None:  # fmt: skip
    """Draw each year's piece of each curve in its own group, which the motion reveals.

    Each piece starts at the last point of the year before, so the pieces join.

    Args:
        fig: The figure.
        curves: The recorded curves.
        top: The wealth panel.
        low: The drawdown panel.
        years: The years, in order.
        series: The curves to draw.
    """
    for i, year in enumerate(years):
        fig.marks.append(f'<g class="y{i}">')
        for key, cls, _ in series:
            pts = curves[key]
            piece = [p for j, p in enumerate(pts) if int(p[0][:4]) == year
                     or (j + 1 < len(pts) and int(pts[j + 1][0][:4]) == year)]  # fmt: skip
            fig.path([(top.x(_year(p[0])), top.y(p[1])) for p in piece], f"line s{cls}")
            fig.path([(low.x(_year(p[0])), low.y(p[2])) for p in piece], f"line s{cls}")
        fig.marks.append("</g>")
    # The end labels name each curve, so no reading rests on colour alone.
    fig.marks.append(f'<g class="y{len(years) - 1}">')
    ends = sorted(((curves[k][-1][1], label) for k, _, label in series), reverse=True)
    for n, (w, label) in enumerate(ends):
        y = max(top.y(w) + 4, top.y(ends[0][0]) + 4 + 13 * n)
        fig.text(top.left + top.width + 6, y, f"{label} {w:.1f}×", "small")
    fig.marks.append("</g>")


def wealth(lines: list[dict[str, Any]]) -> str:
    """Figure 1, animated: wealth and drawdown of the rule, the fund and the matched fund.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    curves, runs = _curves(lines), _runs(lines)
    rule, hold = runs["rule-net"], runs["hold"]
    fig = Figure(
        [f"The rule ends near the fund's wealth, but its worst fall is {rule['max_dd']:.0%},",
         f"not {hold['max_dd']:.0%}: it held bills in the falls of 2008, 2020 and 2022"],
        ["Wealth of 1 (top) and the fall from its last peak (bottom), net of costs, for the",
         "rule, VWEHX held, and VWEHX at the rule's mean exposure; 1990 to 2026, weekly"],
        "Two stacked line charts over 1990 to 2026, built up one year at a time. The top shows "
        "the wealth of the rule, of VWEHX held and of VWEHX at 52% exposure. The bottom shows "
        "each one's drawdown, with the quarters in which the rule holds bills shaded. The "
        "fund's drawdowns of 2008, 2020 and 2022 fall in shaded quarters; those of 1990 and "
        "2000 to 2002 do not.",
    )  # fmt: skip
    return draw_wealth(fig, curves)


def draw_wealth(fig: Figure, curves: dict[str, Any], series: Series = SERIES) -> str:
    """Draw the animated wealth and drawdown panels on a figure, and render it.

    ``scripts/cpi_easing_figures.py`` draws its figure with this function too.

    Args:
        fig: The figure, with its title, subtitle and description.
        curves: The recorded curves.
        series: The curves to draw.

    Returns:
        The SVG.
    """
    top, low = _wealth_panels(fig, curves, series)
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


def cycles(lines: list[dict[str, Any]]) -> str:
    """Figure 2: the maximum drawdown in each credit cycle, of the rule and two nulls.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = [x for x in lines if x["experiment"] == "cycle"]
    by = {r["window"]: r for r in rows}
    fig = Figure(
        ["The rule cut the fund's drawdown in the last three credit cycles,",
         "but not in the cycles of 1990 and 1998 to 2002"],
        ["Maximum drawdown in each cycle, net of costs, %: the rule, VWEHX held, and VWEHX",
         "at the rule's mean exposure of 52%"],
        "A grouped bar chart over five credit cycles. In 1990 to 1992 the rule and the fund "
        f"both fall {by['1990-1992']['rule-net']['max_dd']:.1%}. In 1998 to 2002 the rule falls "
        f"{by['1998-2002']['rule-net']['max_dd']:.1%} against "
        f"{by['1998-2002']['hold']['max_dd']:.1%}. In 2007 to 2009, 2020 and 2022 to 2023 the "
        "rule falls far less than the fund, and less than the fund at 52%.",
    )  # fmt: skip
    return draw_cycles(fig, rows)


def draw_cycles(fig: Figure, rows: list[dict[str, Any]], series: Series = SERIES) -> str:
    """Draw the bars of each cycle's maximum drawdown on a figure, and render it.

    Args:
        fig: The figure, with its title, subtitle and description.
        rows: The cycles' lines of the results.
        series: The runs to draw.

    Returns:
        The SVG.
    """
    top = math.ceil(max(r[k]["max_dd"] for r in rows for k, _, _ in series) * 10) * 10
    panel = Panel(fig, (68, fig.body_top + 28, 590, 220), (-0.5, len(rows) - 0.5), (0, top))
    panel.grid_y(list(range(0, top + 1, 10)), 0)
    panel.head("Maximum drawdown, %")
    for x, row in enumerate(rows):
        for n, (key, cls, _) in enumerate(series):
            dd = row[key]["max_dd"] * 100
            left = panel.x(x) - 11 * len(series) + 22 * n  # the group centred on its cycle
            fig.bar(left, panel.y(dd), 20, panel.y(0) - panel.y(dd), f"f{cls}")
            fig.text(left + 10, panel.y(dd) - 4, f"{dd:.0f}", "small", "middle")
        fig.text(panel.x(x), panel.top + panel.height + 16, row["window"], "small", "middle")
    fig.legend(panel.top + panel.height + 40, [(f"f{c}", lbl) for _, c, lbl in series])
    fig.bottom = panel.top + panel.height + 50
    return fig.render()


def timing(lines: list[dict[str, Any]]) -> str:
    """Figure 3: the rule's Sharpe ratio before costs among the shifted timings.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    nulls = {x["null"]: x for x in lines if x["experiment"] == "null"}
    shift, perm = nulls["shift"], nulls["permutation"]
    q = next(x for x in lines if x["experiment"] == "quarters")
    values, rule = shift["values"], shift["rule"]
    fig = Figure(
        [f"Only {shift['p_value']:.1%} of the {shift['size']} shifted timings beat the rule's",
         f"Sharpe ratio of {rule:.2f}, and {perm['p_value']:.1%} of {perm['size']:,} random ones"],
        ["Left: the Sharpe ratio over bills, before costs, of each circular shift of the rule's",
         "quarters. Right: the fund's mean excess return over bills in a quarter, %"],
        f"Left, a histogram of {shift['size']} Sharpe ratios from {min(values):.2f} to "
        f"{max(values):.2f}, with a line at the rule's {rule:.2f}. Right, two bars: the fund "
        f"earns {q['in']['mean']:.2%} over bills in a mean quarter that the rule holds it, and "
        f"{q['out']['mean']:.2%} in a mean quarter that it does not.",
    )  # fmt: skip
    return draw_timing(fig, lines)


def draw_timing(fig: Figure, lines: list[dict[str, Any]], tick: float = 1.0,
                right_label: bool = False) -> str:  # fmt: skip
    """Draw the shifted timings' histogram and the quarters' bars on a figure, and render it.

    Args:
        fig: The figure, with its title, subtitle and description.
        lines: The paper's results.
        tick: The step between the labels of the histogram's axis, a multiple of ``BIN``.
        right_label: Whether to put the rule's label right of its line, clear of tall bars.

    Returns:
        The SVG.
    """
    shift = next(x for x in lines if x.get("null") == "shift")
    q = next(x for x in lines if x["experiment"] == "quarters")
    values, rule = shift["values"], shift["rule"]
    low = math.floor(min(values) / BIN) * BIN
    bins = int(math.ceil((max(*values, rule) - low) / BIN)) + 1
    counts = [0] * bins
    for v in values:
        counts[int((v - low) // BIN)] += 1
    left, right = columns(fig, 2, 68, fig.body_top + 28, 200, (low, low + bins * BIN),
                          (0, max(counts) + 2))  # fmt: skip
    left.grid_y(list(range(0, max(counts) + 3, 5)), 0)
    left.head("Shifted timings, count")
    for i, c in enumerate(counts):
        x0 = left.x(low + i * BIN)
        fig.bar(x0 + 1, left.y(c), left.x(low + (i + 1) * BIN) - x0 - 2, left.y(0) - left.y(c),
                "fneutral")  # fmt: skip
    left.vertical(rule, "line sc1")
    if right_label:
        fig.text(left.x(rule) + 4, left.top + 12, f"Rule {rule:.2f}", "small")
    else:
        fig.text(left.x(rule) - 4, left.top + 12, f"Rule {rule:.2f}", "small", "end")
    # A tick at each multiple of ``tick``, counted in bins, so that no float error drops one.
    per = round(tick / BIN)
    for i in range(math.ceil(low / tick) * per, math.floor((low + bins * BIN) / tick) * per + 1,
                   per):  # fmt: skip
        fig.text(left.x(i * BIN), left.top + left.height + 16, f"{i * BIN:.1f}", "small",
                 "middle")  # fmt: skip
    left.x_title("Sharpe ratio over bills")
    _quarter_bars(fig, right, q)
    fig.bottom += 30
    return fig.render()


def _quarter_bars(fig: Figure, right: Panel, q: dict[str, Any]) -> None:
    """Draw the fund's mean excess return in the quarters in and out of the fund.

    Args:
        fig: The figure.
        right: The panel's place.
        q: The quarters' line of the results.
    """
    top = math.ceil(max(q["in"]["mean"], q["out"]["mean"]) * 100 / 0.5) * 0.5 + 0.5
    bars = Panel(fig, (right.left, right.top, right.width, right.height), (-0.5, 1.5), (0, top))
    bars.grid_y([v / 2 for v in range(int(top * 2) + 1)], 1)
    bars.head("Fund over bills, a quarter, %")
    for x, (key, cls, label) in enumerate((("in", "fc1", "Rule holds it"),
                                           ("out", "fneutral", "Rule holds bills"))):  # fmt: skip
        mean = q[key]["mean"] * 100
        fig.bar(bars.x(x) - 25, bars.y(mean), 50, bars.y(0) - bars.y(mean), cls)
        fig.text(bars.x(x), bars.y(mean) - 4, f"{mean:.2f}", "small", "middle")
        fig.text(bars.x(x), bars.top + bars.height + 16, f"{label} ({q[key]['quarters']})",
                 "small", "middle")  # fmt: skip


# This paper's figures, by file: each file is named after the function that draws it.
FIGURES = {LENDING / "media" / f"{d.__name__}.svg": d for d in (wealth, cycles, timing)}
