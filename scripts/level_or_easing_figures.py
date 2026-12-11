"""The figures of the paper on ``vwehx-lending-standards-level-or-easing`` (#2711).

The wealth, cycle and timing figures draw with ``scripts/lending_figures.py``'s functions, and
only their words and their runs differ. ``scripts/paper_figures.py`` registers each figure, so
``tests/test_paper_figures.py`` checks that every SVG matches
``papers/vwehx-lending-standards-level-or-easing/results.jsonl``.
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

PAPER = Path(__file__).resolve().parents[1] / "papers" / "vwehx-lending-standards-level-or-easing"
# The runs of the wealth figure: the rule, the change rule and the fund, each with its colour.
WEALTH = (("rule-net", "c1", "Rule"), ("change-net", "c3", "Change rule"),
          ("hold", "c2", "VWEHX held"))  # fmt: skip
# The runs of the cycles figure: the wealth figure's, and the level rule between them.
CYCLES = (("rule-net", "c1", "Rule"), ("change-net", "c3", "Change rule"),
          ("level-net", "neutral", "Level rule"), ("hold", "c2", "VWEHX held"))  # fmt: skip
# Each class of quarter: its key in the results and its label on the axis.
CLASSES = (("both", "Both rules"), ("change", "Change rule only"),
           ("level", "Level rule only"), ("neither", "Neither"))  # fmt: skip
STEP = 0.5  # the step of the classes figure's axis, in percent


def wealth(lines: list[dict[str, Any]]) -> str:
    """Figure 1, animated: wealth and drawdown of the rule, the change rule and the fund.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    runs = _runs(lines)
    rule, change = runs["rule-net"], runs["change-net"]
    fig = Figure(
        [f"The rule ends with more wealth than the change rule, but its worst fall is "
         f"{rule['max_dd']:.0%},",
         f"not {change['max_dd']:.0%}: it held the fund through 2022, when the change rule "
         "held bills"],
        ["Wealth of 1 (top) and the fall from its last peak (bottom), net of costs, for the",
         "rule, the change rule and VWEHX held; 1990 to 2026, weekly"],
        "Two stacked line charts over 1990 to 2026, built up one year at a time. The top shows "
        "the wealth of the rule, of the change rule and of VWEHX held. The bottom shows each "
        "one's drawdown, with the quarters in which the rule holds bills shaded. The rule and "
        "the change rule track each other through 2008. The rule then holds the fund in more "
        "quarters, and it falls with the fund in 2022 while the change rule does not.",
    )  # fmt: skip
    return draw_wealth(fig, _curves(lines), WEALTH)


def cycles(lines: list[dict[str, Any]]) -> str:
    """Figure 2: the maximum drawdown in each credit cycle, of the rule and three others.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = [x for x in lines if x["experiment"] == "cycle"]
    by = {r["window"]: r for r in rows}
    worse = [w for w in by
             if by[w]["rule-net"]["max_dd"] > by[w]["change-net"]["max_dd"] + 1e-9]  # fmt: skip
    fig = Figure(
        ["In each credit cycle the rule falls as far as the worse of the two rules it joins:",
         f"no less than the change rule anywhere, and more in {' and '.join(worse)}"],
        ["Maximum drawdown in each cycle, net of costs, %: the rule, the change rule, the",
         "level rule and VWEHX held"],
        f"A grouped bar chart over {len(rows)} credit cycles, with four bars each. In 1990 to "
        f"1992 and 1998 to 2002 the rule falls as far as the change rule, "
        f"{by['1990-1992']['rule-net']['max_dd']:.1%} and "
        f"{by['1998-2002']['rule-net']['max_dd']:.1%}, and more than the level rule. In 2007 "
        f"to 2009 it falls {by['2007-2009']['rule-net']['max_dd']:.1%}, as the level rule "
        f"does, against the change rule's {by['2007-2009']['change-net']['max_dd']:.1%}. In "
        f"2022 to 2023 it falls {by['2022-2023']['rule-net']['max_dd']:.1%}, as the fund "
        f"does, against the change rule's {by['2022-2023']['change-net']['max_dd']:.1%}.",
    )  # fmt: skip
    return draw_cycles(fig, rows, CYCLES)


def classes(lines: list[dict[str, Any]]) -> str:
    """Figure 3: the fund's mean excess return over bills in each class of quarter.

    The rule holds the fund in the first three classes and bills in the fourth. It differs
    from the change rule only in the quarters that the level rule alone holds.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    line = next(x for x in lines if x["experiment"] == "classes")
    level, change = line["level"], line["change"]
    means = [line[k]["mean"] * 100 for k, _ in CLASSES]
    errors = [line[k]["sd"] / math.sqrt(line[k]["quarters"]) * 100 for k, _ in CLASSES]
    low = math.floor(min(m - e for m, e in zip(means, errors, strict=True)) / STEP) * STEP
    high = math.ceil(max(m + e for m, e in zip(means, errors, strict=True)) / STEP) * STEP
    fig = Figure(
        [f"In the {level['quarters']} quarters that only the level rule adds, the fund earned "
         f"{level['mean']:.2%}",
         f"over bills a quarter, against {change['mean']:.2%} in the change rule's own "
         "quarters"],
        ["The fund's mean return over bills in a quarter, %, by which earlier rule holds it,",
         "with one standard error; the count of quarters under each bar"],
        "A bar chart of four classes of quarter, each with its error bar. "
        + " ".join(f"{label}: {line[k]['quarters']} quarters, mean {line[k]['mean']:.2%}, "
                   f"t {line[k]['t']:.2f}." for k, label in CLASSES)  # fmt: skip
        + " The rule holds the fund in the first three classes and bills in the last, so it "
        "differs from the change rule only in the level rule's quarters.",
    )  # fmt: skip
    panel = Panel(fig, (68, fig.body_top + 28, 590, 220), (-0.5, len(CLASSES) - 0.5),
                  (low, high))  # fmt: skip
    ticks = [round(low + STEP * i, 2) for i in range(round((high - low) / STEP) + 1)]
    panel.grid_y(ticks, 1)
    panel.head("Fund over bills, a quarter, %")
    for x, ((key, label), mean, err) in enumerate(zip(CLASSES, means, errors, strict=True)):
        cls = "fc1" if key == "level" else "fneutral"  # the quarters that the rule adds
        fig.bar(panel.x(x) - 30, panel.y(max(mean, 0.0)), 60,
                abs(panel.y(mean) - panel.y(0.0)), cls)  # fmt: skip
        fig.path([(panel.x(x), panel.y(mean - err)), (panel.x(x), panel.y(mean + err))],
                 "line sneutral")  # fmt: skip
        fig.text(panel.x(x) + 34, panel.y(mean) + 4, f"{mean:.2f}", "small")
        fig.text(panel.x(x), panel.top + panel.height + 16,
                 f"{label} ({line[key]['quarters']})", "small", "middle")  # fmt: skip
    fig.legend(panel.top + panel.height + 40, [("fc1", "Only the rule holds the fund"),
                                               ("fneutral", "The rule and the change rule agree")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 50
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
