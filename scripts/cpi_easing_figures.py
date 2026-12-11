"""The figures of the paper on the strategy ``vwehx-cpi-easing`` (#2685).

The wealth, cycle and timing figures draw with ``scripts/lending_figures.py``'s functions, and
only their words differ. ``scripts/paper_figures.py`` registers each figure, so
``tests/test_paper_figures.py`` checks that every SVG matches
``papers/vwehx-cpi-easing/results.jsonl``.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cryptovol_figures import _curves, _runs  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402
from lending_figures import draw_cycles, draw_timing, draw_wealth  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "vwehx-cpi-easing"
STEP = 0.05  # the step of the years figure's axis, as a return


def _series(lines: list[dict[str, Any]]) -> tuple[tuple[str, str, str], ...]:
    """The three runs that the figures compare, with the matched run's exposure in its label.

    Args:
        lines: The paper's results.

    Returns:
        Each run's key, colour and label.
    """
    matched = _runs(lines)["matched"]["mean_gross"]
    return (("rule-net", "c1", "Rule"), ("hold", "c2", "VWEHX held"),
            ("matched", "neutral", f"VWEHX at {matched:.0%}"))  # fmt: skip


def wealth(lines: list[dict[str, Any]]) -> str:
    """Figure 1, animated: wealth and drawdown of the rule, the fund and the matched fund.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    runs, series = _runs(lines), _series(lines)
    rule, hold = runs["rule-net"], runs["hold"]
    fig = Figure(
        [f"The rule ends below the fund's wealth, with a worst fall of {rule['max_dd']:.0%}",
         f"against {hold['max_dd']:.0%}: it held bills in the falls of 2008, 2020 and 2022"],
        ["Wealth of 1 (top) and the fall from its last peak (bottom), net of costs, for the",
         f"rule, VWEHX held, and {series[2][2]}; 1980 to 2026, every 10 trading days"],
        "Two stacked line charts over 1980 to 2026, built up one year at a time. The top shows "
        "the wealth of the rule, of VWEHX held and of VWEHX at the rule's mean exposure. The "
        "bottom shows each one's drawdown, with the quarters in which the rule holds bills "
        "shaded. The fund's falls of 2008, 2020 and 2022 fall mostly in shaded quarters. Its "
        "falls of 1990 and 2000 to 2002 do not, and the rule misses much of the rises of the "
        "early 1980s and of 2009.",
    )  # fmt: skip
    return draw_wealth(fig, _curves(lines), series)


def cycles(lines: list[dict[str, Any]]) -> str:
    """Figure 2: the maximum drawdown in each fall of high yield, of the rule and two nulls.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = [x for x in lines if x["experiment"] == "cycle"]
    series = _series(lines)
    by = {r["window"]: r for r in rows}
    early = [w for w in by if by[w]["rule-net"]["max_dd"] > by[w]["matched"]["max_dd"]]
    count = ("no", "one", "two", "three", "four", "five", "six")[len(early)]
    fig = Figure(
        ["The rule fell less than the fund at its mean exposure in 2008, 2020 and 2022,",
         f"but more in the {count} falls before them"],
        ["Maximum drawdown in each fall of high yield, net of costs, %: the rule, VWEHX held,",
         f"and {series[2][2]}"],
        f"A grouped bar chart over {len(rows)} falls of high yield from 1980 to 2023. In "
        f"{', '.join(early)} the rule falls more than the fund at its mean exposure. In "
        f"2007 to 2009 it falls {by['2007-2009']['rule-net']['max_dd']:.1%} against the fund's "
        f"{by['2007-2009']['hold']['max_dd']:.1%}, in 2020 "
        f"{by['2020']['rule-net']['max_dd']:.1%} against "
        f"{by['2020']['hold']['max_dd']:.1%}, and in 2022 to 2023 "
        f"{by['2022-2023']['rule-net']['max_dd']:.1%} against "
        f"{by['2022-2023']['hold']['max_dd']:.1%}.",
    )  # fmt: skip
    return draw_cycles(fig, rows, series)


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
    fig = Figure(
        [f"{shift['p_value']:.1%} of the {shift['size']} shifted timings reach the rule's Sharpe",
         f"ratio of {rule:.2f}, and {perm['p_value']:.1%} of {perm['size']:,} random ones"],
        ["Left: the Sharpe ratio over bills, before costs, of each circular shift of the rule's",
         "quarters. Right: the fund's mean excess return over bills in a quarter, %"],
        f"Left, a histogram of {shift['size']} Sharpe ratios from {min(values):.2f} to "
        f"{max(values):.2f}, with a line at the rule's {rule:.2f}. Right, two bars: the fund "
        f"earns {q['in']['mean']:.2%} over bills in a mean quarter that the rule holds it, and "
        f"{q['out']['mean']:.2%} in a mean quarter that it does not.",
    )  # fmt: skip
    return draw_timing(fig, lines, tick=0.2, right_label=True)


def years(lines: list[dict[str, Any]]) -> str:
    """Figure 3: each year's return of the rule less the fund's.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = [x for x in lines if x["experiment"] == "year"]
    gaps = [(r["year"], r["rule-net"] - r["hold"]) for r in rows]
    best = sorted(gaps, key=lambda g: -g[1])[:3]
    worst = min(gaps, key=lambda g: g[1])
    low = math.floor(min(g for _, g in gaps) / STEP) * STEP
    high = math.ceil(max(g for _, g in gaps) / STEP) * STEP
    fig = Figure(
        [f"The rule beat the fund by most in {', '.join(str(y) for y, _ in best)},",
         f"and trailed it by {-worst[1]:.0%} in {worst[0]}, when it stayed out of the recovery"],
        ["Each calendar year's compound return of the rule, net of costs, less that of",
         f"VWEHX held, %; {rows[0]['year']} (from April) to {rows[-1]['year']} (to December 9)"],
        f"A bar chart of {len(rows)} years. Most bars are small. The largest positive bars "
        + ", ".join(f"are {y} at {g:+.1%}" if i == 0 else f"{y} at {g:+.1%}"
                    for i, (y, g) in enumerate(best))  # fmt: skip
        + f". The largest negative bar is {worst[0]} at {worst[1]:+.1%}.",
    )  # fmt: skip
    first, last = rows[0]["year"], rows[-1]["year"]
    panel = Panel(fig, (68, fig.body_top + 28, 590, 220), (first - 0.5, last + 0.5), (low, high))
    ticks = [round(low + STEP * i, 2) for i in range(round((high - low) / STEP) + 1)]
    panel.grid_y(ticks, 1, labels=False)
    for v in ticks:
        fig.text(panel.left - 8, panel.y(v) + 4, f"{v * 100:+.0f}", "small", "end")
    panel.head("Rule less VWEHX held, percentage points")
    width = panel.x(1) - panel.x(0) - 2
    for year, gap in gaps:
        cls = "fc1" if gap >= 0 else "fc2"
        top = panel.y(max(gap, 0.0))
        fig.bar(panel.x(year) - width / 2, top, width, abs(panel.y(gap) - panel.y(0.0)), cls)
    for year, gap in [*best, worst]:
        y = panel.y(gap) - 4 if gap >= 0 else panel.y(gap) + 12
        fig.text(panel.x(year), y, str(year), "small", "middle")
    for year in range(first + (5 - first % 5) % 5, last + 1, 5):
        fig.text(panel.x(year), panel.top + panel.height + 16, str(year), "small", "middle")
    fig.legend(panel.top + panel.height + 40, [("fc1", "Rule ahead"), ("fc2", "Fund ahead")])
    fig.bottom = panel.top + panel.height + 50
    return fig.render()
