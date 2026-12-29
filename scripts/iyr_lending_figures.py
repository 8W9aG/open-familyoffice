"""The figures of the paper on ``iyr-ief-lending-standards`` (#4891), from its results.

``scripts/iyr_lending_study.py`` writes the results. ``scripts/paper_figures.py`` registers
each figure, so ``tests/test_paper_figures.py`` checks that every SVG matches them.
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
from lending_figures import _out_spans  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "iyr-ief-lending-standards"
CYCLE = "10s"  # the animated figure's loop
HOLD = 82.0  # the share of the loop, in percent, when the last year shows; the rest holds it
SERIES = (("rule", "c1", "Rule"), ("iyr", "c2", "IYR held"),
          ("equal", "c3", "Equal shares"))  # fmt: skip
GROWTH = (0.5, 1, 2, 5, 10, 20)  # the labels of the wealth axis, which is logarithmic
FALLS = (-0.75, -0.5, -0.25, 0.0)  # the labels of the drawdown axis
EPISODES = ("2007-10-02", "2020-01-03")  # the first days of the two spells that carry the rule
BIN = 0.05  # the width of the null histograms' bins, in Sharpe-ratio units


def _of(lines: list[dict[str, Any]], experiment: str) -> list[dict[str, Any]]:
    """The lines of one experiment, in order.

    Args:
        lines: The paper's results.
        experiment: Its name.
    """
    return [x for x in lines if x["experiment"] == experiment]


def _panels(fig: Figure, curves: dict[str, Any]) -> tuple[Panel, Panel]:
    """The wealth panel on a log scale, and the drawdown panel under it.

    Args:
        fig: The figure.
        curves: The recorded curves, with the rule's states.
    """
    first, last = _year(curves["rule"][0][0]), _year(curves["rule"][-1][0])
    top = Panel(fig, (60, fig.body_top + 20, 580, 190), (first, last),
                (math.log10(0.4), math.log10(27)))  # fmt: skip
    low = Panel(fig, (60, top.top + top.height + 36, 580, 120), (first, last), (-0.8, 0.0))
    # The quarters in Treasuries lie behind the curves of both panels.
    for start, end in _out_spans({"states": curves["states"], "rule-net": curves["rule"]}):
        x0, x1 = low.x(_year(start)), low.x(_year(end))
        for panel in (top, low):
            fig.bar(x0, panel.top, x1 - x0, panel.height, "fwash")
    top.grid_y([math.log10(g) for g in GROWTH], labels=False)
    for g in GROWTH:
        fig.text(top.left - 8, top.y(math.log10(g)) + 4, f"{g}×", "small", "end")
    top.head("Wealth of 1, log scale; shaded: the rule holds IEF")
    low.grid_y(FALLS, labels=False)
    for v in FALLS:
        fig.text(low.left - 8, low.y(v) + 4, f"{v:.0%}", "small", "end")
    low.head("Fall from the last peak")
    for x in range(2004, int(last) + 1, 4):
        fig.text(low.x(x), low.top + low.height + 16, str(x), "small", "middle")
    return top, low


def wealth(lines: list[dict[str, Any]]) -> str:  # long-function: two animated panels
    """Figure 1, animated: wealth and drawdown of the rule, ``IYR`` and the equal shares.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    curves, runs = _curves(lines), _runs(lines)
    ends = {k: 1 + runs[k]["total"] for k, _, _ in SERIES}
    fig = Figure(
        [f"The rule grew 1 to {ends['rule']:.0f}, against {ends['iyr']:.1f} for IYR held, and "
         f"its worst fall was {runs['rule']['max_dd']:.0%},",
         f"not {runs['iyr']['max_dd']:.0%}: it left property shares before 2008 and 2020"],
        ["Net of costs, before UK tax, October 2002 to December 2026, every fifth day.",
         "The figure builds up one year at a time"],
        "Two stacked line charts from 2002 to 2026, built up one year at a time, with the "
        "quarters in which the rule holds Treasuries shaded. Wealth ends at "
        + ", ".join(f"{ends[k]:.1f} for {label}" for k, _, label in SERIES)
        + ". IYR falls most in 2008 and 2009, inside a shaded span, and the rule does not.",
    )  # fmt: skip
    top, low = _panels(fig, curves)
    years = list(range(2002, int(curves["rule"][-1][0][:4]) + 1))
    starts = [HOLD * i / len(years) for i in range(len(years))]
    styles = [reveal(f"y{i}", at, CYCLE) for i, at in enumerate(starts)]
    for i, year in enumerate(years):
        fig.marks.append(f'<g class="y{i}">')
        for key, cls, _ in SERIES:
            pts = curves[key]
            # Each piece starts at the last point of the year before, so the pieces join.
            piece = [p for j, p in enumerate(pts) if int(p[0][:4]) == year
                     or (j + 1 < len(pts) and int(pts[j + 1][0][:4]) == year)]  # fmt: skip
            xs = [_year(p[0]) for p in piece]
            top.curve(xs, [math.log10(p[1]) for p in piece], f"line s{cls}")
            low.curve(xs, [p[2] for p in piece], f"line s{cls}")
        fig.marks.append("</g>")
    # The end labels name each curve, so no reading rests on colour alone.
    fig.marks.append(f'<g class="y{len(years) - 1}">')
    above = -math.inf
    for value, label in sorted(((ends[k], label) for k, _, label in SERIES), reverse=True):
        above = max(top.y(math.log10(value)) + 4, above + 13)
        fig.text(top.left + top.width + 6, above, f"{label} {value:.1f}×", "small")
    fig.marks.append("</g>")
    for (cls, css), year in zip(counter("n", starts, CYCLE), years, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(top.left + 8, top.top + 14, f"to the end of {year}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.legend(low.top + low.height + 42, [(f"f{c}", lbl) for _, c, lbl in SERIES])
    fig.bottom = low.top + low.height + 10
    return fig.render()


def spells(lines: list[dict[str, Any]]) -> str:
    """Figure 2: what each spell in Treasuries gained over ``IYR``, in log points.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = _of(lines, "spell")
    big = [r["log gap"] * 100 for r in rows if r["start"] in EPISODES]
    rest = [r["log gap"] * 100 for r in rows if r["start"] not in EPISODES]
    fig = Figure(
        [f"Two of the {len(rows)} spells in Treasuries gained {sum(big):.0f} log points over IYR;",
         f"the other {len(rest)} lost {-sum(rest):.0f} together"],
        ["Log growth of IEF less that of IYR over each spell, in points of 100, before costs.",
         "Each label gives the spell's first month and its quarters"],
        "A bar chart of the spells in which the rule held Treasuries. "
        + " ".join(f"{r['start'][:7]}, {r['quarters']} quarters: {r['log gap'] * 100:.0f}."
                   for r in rows),
    )  # fmt: skip
    panel = Panel(fig, (60, fig.body_top + 28, 670, 220), (-0.5, len(rows) - 0.5), (-20, 140))
    panel.grid_y(list(range(-20, 141, 20)), 0)
    panel.head("IEF less IYR, log points")
    for x, row in enumerate(rows):
        gap = row["log gap"] * 100
        cls = "fc1" if row["start"] in EPISODES else "fneutral"
        fig.bar(panel.x(x) - 20, panel.y(max(gap, 0)), 40, abs(panel.y(gap) - panel.y(0)), cls)
        fig.text(panel.x(x), panel.y(max(gap, 0)) - 5, f"{gap:+.0f}".replace("-", "−"), "small",
                 "middle")  # fmt: skip
        below = panel.top + panel.height
        fig.text(panel.x(x), below + 16, row["start"][:7], "small", "middle")
        fig.text(panel.x(x), below + 30, f"{row['quarters']} q", "small", "middle")
    panel.horizontal(0, "dip")
    keys = [("fc1", "The crisis and the pandemic"), ("fneutral", "Every other spell")]
    fig.legend(panel.top + panel.height + 54, keys)
    fig.bottom = panel.top + panel.height + 22
    return fig.render()


def states(lines: list[dict[str, Any]]) -> str:
    """Figure 3: each fund's mean quarter in each state, with and without the two episodes.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    whole, quiet = _of(lines, "states")
    fig = Figure(
        [f"Outside the two episodes, IYR earned {quiet['squeeze']['iyr']['mean']:.1%} a quarter "
         "over bills while banks squeezed,",
         f"close to what it earned while they did not ({quiet['calm']['iyr']['mean']:.1%})"],
        ["Mean return over bills in a quarter, %, before costs, with one standard error;",
         "the count of quarters is under each pair"],
        "Two panels of bars. "
        + " ".join(f"{name}: IYR earns {s['calm']['iyr']['mean']:.1%} outside a squeeze and "
                   f"{s['squeeze']['iyr']['mean']:.1%} in one; IEF earns "
                   f"{s['calm']['ief']['mean']:.1%} and {s['squeeze']['ief']['mean']:.1%}."
                   for name, s in (("All quarters", whole), ("Without the episodes", quiet))),
    )  # fmt: skip
    panels = columns(fig, 2, 60, fig.body_top + 28, 210, (-0.5, 1.5), (-7, 6), gap=40)
    for panel, line, head in zip(panels, (whole, quiet),
                                 ("All 97 quarters", "Without the crisis and 2020Q1"),
                                 strict=True):  # fmt: skip
        panel.grid_y(list(range(-6, 7, 2)), 0)
        panel.head(head)
        for x, (key, label) in enumerate((("calm", "No squeeze"), ("squeeze", "Squeeze"))):
            for side, fund, cls in ((-1, "iyr", "c2"), (1, "ief", "neutral")):
                mean, se = (line[key][fund][k] * 100 for k in ("mean", "se"))
                at = panel.x(x) + side * 27
                fig.bar(at - 22, panel.y(max(mean, 0)), 44, abs(panel.y(mean) - panel.y(0)),
                        f"f{cls}")  # fmt: skip
                fig.line(at, panel.y(mean - se), at, panel.y(mean + se), "dip")
                # A negative bar's label goes under its error line, clear of the zero line.
                y = panel.y(mean + se) - 4 if mean > -1 else panel.y(mean - se) + 13
                fig.text(at + 4, y, f"{mean:+.1f}".replace("-", "−"), "small",
                         "middle")  # fmt: skip
            fig.text(panel.x(x), panel.top + panel.height + 16,
                     f"{label} ({line[key]['iyr']['quarters']})", "small", "middle")  # fmt: skip
        panel.horizontal(0, "dip")
    fig.legend(fig.bottom + 42, [("fc2", "IYR"), ("fneutral", "IEF")])
    fig.bottom += 10
    return fig.render()


def timing(lines: list[dict[str, Any]]) -> str:  # long-function: two histograms
    """Figure 4: the rule among its shifted timings, with and without the two episodes.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    whole, quiet = (x for x in _of(lines, "null") if x["null"] == "shift")
    values = whole["values"] + quiet["values"]
    low = math.floor(min(values) / BIN) * BIN
    bins = math.ceil((max(*values, whole["rule"]) - low) / BIN) + 1

    def counts(line: dict[str, Any]) -> list[int]:
        """The shifts in each bin.

        Args:
            line: A shift null's line.
        """
        out = [0] * bins
        for v in line["values"]:
            out[int((v - low) // BIN)] += 1
        return out

    tall = max(max(counts(whole)), max(counts(quiet)))
    fig = Figure(
        [f"No shifted timing of {whole['size']} matches the rule, but without the two episodes",
         f"{quiet['p_value']:.0%} of {quiet['size']} do"],
        ["The Sharpe ratio over bills, before costs, of each circular shift of the rule's",
         "quarters. The line marks the rule"],
        f"Two histograms. Over all quarters the {whole['size']} shifts have a mean of "
        f"{whole['mean']:.2f} and the rule has {whole['rule']:.2f}. Without the crisis and the "
        f"first quarter of 2020, the {quiet['size']} shifts have a mean of {quiet['mean']:.2f} "
        f"and the rule has {quiet['rule']:.2f}.",
    )  # fmt: skip
    panels = columns(fig, 2, 60, fig.body_top + 28, 200, (low, low + bins * BIN), (0, tall + 3),
                     gap=40)  # fmt: skip
    heads = ("All quarters", "Without the two episodes")
    for panel, line, head in zip(panels, (whole, quiet), heads, strict=True):
        panel.grid_y(list(range(0, tall + 3, 5)), 0)
        panel.head(f"{head}: shifts, count")
        for i, c in enumerate(counts(line)):
            left = panel.x(low + i * BIN)
            if c:
                fig.bar(left + 1, panel.y(c), panel.x(low + (i + 1) * BIN) - left - 2,
                        panel.y(0) - panel.y(c), "fneutral")  # fmt: skip
        panel.vertical(line["rule"], "line sc1")
        fig.text(panel.x(line["rule"]) - 5, panel.top + 12, f"Rule {line['rule']:.2f}", "small",
                 "end")  # fmt: skip
        # A tick at each fifth of a unit, counted in bins, so that no float error drops one.
        per = round(0.2 / BIN)
        for i in range(math.ceil(low / 0.2), math.floor((low + bins * BIN) / 0.2) + 1):
            fig.text(panel.x(i * per * BIN), panel.top + panel.height + 16, f"{i * 0.2:.1f}",
                     "small", "middle")  # fmt: skip
        panel.x_title("Sharpe ratio over bills")
    return fig.render()


# This paper's figures, by file: each file is named after the function that draws it.
FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (wealth, spells, states, timing)}
