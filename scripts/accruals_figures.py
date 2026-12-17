"""The figures of the paper on ``accruals-sp100`` (#2392), from its recorded results.

``scripts/accruals_study.py`` writes the results. ``scripts/paper_figures.py`` registers each
figure here, so its test draws them again and fails if a file differs from the results.
"""

from __future__ import annotations

import math
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, columns  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "accruals-sp100"
CYCLE = "10s"  # the animated figure's loop
# The growth figure's runs: key, line class, legend dot class, legend name, end label.
RUNS = (("rule", "line sc1", "fc1", "the rule", "rule"),
        ("depreciation", "line sc3", "fc3", "depreciation added back", "depreciation"),
        ("noncash", "line sc3 dash", "fc3", "pay in shares also added back, dashed",
         "both charges"),
        ("without", "line sc2", "fc2", "never AMZN or META", "no AMZN, META"),
        ("buy-and-hold", "line sneutral", "fneutral", "buy-and-hold of the universe",
         "buy-and-hold"))  # fmt: skip
# The placebo figure's marked runs: key, label, line class.
MARKS = (("rule", "the rule", "line sc1"), ("depreciation", "depreciation", "line sc3"),
         ("noncash", "both charges", "line sc3 dash"),
         ("without", "no AMZN, META", "line sc2"), ("scored", "all scored", "line sneutral"),
         ("high", "high accruals", "line sneutral"))  # fmt: skip
BINS = 30  # the placebo histogram's bins
DASH = ".dash{stroke-dasharray:6 3}"  # the style of the score with both charges added back


def _first(lines: list[dict], kind: str, **match: object) -> dict:
    """The first line of one experiment whose keys match.

    Args:
        lines: The paper's results.
        kind: The experiment's name.
        **match: Keys and the values that the line must have.

    Returns:
        The line.
    """
    return next(x for x in lines if x["experiment"] == kind
                and all(x.get(k) == v for k, v in match.items()))  # fmt: skip


def _year(day: str) -> float:
    """A day as a decimal year, for an x axis.

    Args:
        day: The day, as "YYYY-MM-DD".

    Returns:
        The year plus the share of it that has passed.
    """
    d = date.fromisoformat(day)
    return d.year + (d.timetuple().tm_yday - 0.5) / 365.25


def held(lines: list[dict]) -> str:  # long-function: one animated figure, its text first
    """Figure 1, animated: which of eight names the rule held in each quarter.

    Each year's quarters appear in turn, and a counter names the year. The count of quarters
    for each name appears at the end. The last frame shows every quarter.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    fr = _first(lines, "frames")
    names, rows = fr["names"], fr["rows"]
    total = rows[-1]["counts"]
    n = len(rows)
    fig = Figure(
        [f"The rule held AMZN in {total['AMZN']} of its {n} quarters, more than any other "
         f"name. META, in {total['META']},",
         f"came third, after COP in {total['COP']}"],
        ["The eight names that the rule held most. A filled square: the name was in the "
         "quarter's book of ten.",
         "The number at the right counts the quarters"],
        f"A grid of eight rows, one for each name, and {n} columns, one for each quarter from "
        f"late 2009 to late 2026. AMZN's row is filled in almost every quarter to 2021, and "
        f"again from 2023 to 2025. META's row has short runs from 2014, and is filled from "
        f"mid-2022. COP fills most quarters from 2015 to 2018 and from 2023, and OXY most "
        f"quarters from 2011 to 2018. The counts at the right are "
        + ", ".join(f"{k} {total[k]}" for k in names) + ".",
    )  # fmt: skip
    top = fig.body_top + 30
    left, cell = 70.0, (760 - 70 - 70) / n
    row_h = 24.0
    for j, name in enumerate(names):
        y = top + j * row_h
        fig.text(left - 8, y + row_h / 2 + 4, name, "head", "end")
        fig.line(left, y + row_h - 2, left + n * cell, y + row_h - 2, "grid")
    years = sorted({r["quarter"][:4] for r in rows})
    for year in years[1::2]:
        k = next(i for i, r in enumerate(rows) if r["quarter"][:4] == year)
        fig.text(left + k * cell, top - 8, year, "small")
    starts = [76.0 * k / len(years) for k in range(len(years))]
    styles = [reveal(f"hy{k}", at, CYCLE) for k, at in enumerate(starts)]
    for k, year in enumerate(years):
        fig.marks.append(f'<g class="hy{k}">')
        for i, r in enumerate(rows):
            if r["quarter"][:4] != year:
                continue
            for j, name in enumerate(names):
                if name in r["held"]:
                    cls = "fc1" if name in ("AMZN", "META") else "fc3"
                    fig.bar(left + i * cell + 0.6, top + j * row_h + 3, cell - 1.2,
                            row_h - 8, cls)  # fmt: skip
        fig.marks.append("</g>")
    styles.append(reveal("hcount", 80.0, CYCLE))
    fig.marks.append('<g class="hcount">')
    for j, name in enumerate(names):
        y = top + j * row_h + row_h / 2 + 4
        fig.text(left + n * cell + 10, y, f"{total[name]}", "ink")
    fig.marks.append("</g>")
    below = top + len(names) * row_h
    for (cls, css), year in zip(counter("hc", starts, CYCLE), years, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(left, below + 28, f"up to the end of {year}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.legend(below + 54, [("fc1", "large technology: AMZN, META"),
                            ("fc3", "the other six names")])  # fmt: skip
    fig.bottom = below + 40
    return fig.render()


def growth(lines: list[dict]) -> str:
    """Figure 2: the growth of 1 in the rule, its three diagnostics and buy-and-hold.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    curves = _first(lines, "curves")
    end = {k: curves[k][-1][1] for k, *_ in RUNS}
    fig = Figure(
        [f"With depreciation added back, the book ends at {end['depreciation']:.0f} times its "
         f"start, near the rule's {end['rule']:.0f}.",
         f"Without AMZN and META it ends at {end['without']:.0f}, and buy-and-hold at "
         f"{end['buy-and-hold']:.0f}"],
        ["The growth of 1, net of costs, before tax, each week, on a log scale. Each "
         "diagnostic changes one thing in the rule",
         "and is not a trial. In late 2009 the book without AMZN and META held cash"],
        "Five rising lines on a log scale from October 2009 to December 2026. The rule's line "
        "and the line with depreciation added back end highest, and the line with pay in "
        "shares also added back ends a little below them. The line that never holds AMZN or "
        "META and buy-and-hold's line end close together, below them.",
    )  # fmt: skip
    (panel,) = columns(fig, 1, 50, fig.body_top + 24, 300, (2009.6, 2027.0),
                       (math.log10(0.6), math.log10(40)), right=120)  # fmt: skip
    for t in (1, 2, 5, 10, 20):
        panel.grid_y([math.log10(t)], labels=False)
        fig.text(panel.left - 7, panel.y(math.log10(t)) + 4, f"{t}", "small", "end")
    panel.grid_x(list(range(2010, 2027, 2)), 0)
    panel.head("growth of 1, log scale")
    for key, line, *_ in RUNS:
        rows = curves[key]
        panel.curve([_year(r[0]) for r in rows], [math.log10(r[1]) for r in rows], line)
    last_y = -1e9
    for value, key in sorted(((math.log10(end[k]), k) for k, *_ in RUNS), reverse=True):
        y = max(panel.y(value) + 4, last_y + 13)
        label = next(r[4] for r in RUNS if r[0] == key)
        fig.text(panel.x(2027.0) + 6, y, f"{label} {end[key]:.0f}", "small")
        last_y = y
    below = panel.top + panel.height
    fig.motion = DASH
    fig.legend(below + 40, [(r[2], r[3]) for r in RUNS[:3]])
    fig.legend(below + 60, [(r[2], r[3]) for r in RUNS[3:]])
    fig.bottom += 40
    return fig.render()


def placebo(lines: list[dict]) -> str:  # long-function: one figure, its text first
    """Figure 3: the rule's Sharpe ratio among random books of ten from the same members.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    pl = _first(lines, "placebo")
    values = [v[0] for v in pl["values"]]
    own = {k: _first(lines, "run", name=k, span="all")["excess_sharpe"] for k, *_ in MARKS}
    share = pl["sharpes"]["rule"]["share_at_or_above"]
    lo = math.floor(min(values + list(own.values())) * 10) / 10
    hi = math.ceil(max(values + list(own.values())) * 10) / 10
    width = (hi - lo) / BINS
    counts = [0] * BINS
    for v in values:
        counts[min(BINS - 1, int((v - lo) / width))] += 1
    top = max(counts)
    fig = Figure(
        [f"Of {pl['draws']:,} random books of ten from the same scored members, "
         f"{share:.1%} reach the rule's",
         f"Sharpe ratio of {own['rule']:.2f}. Without AMZN and META it is {own['without']:.2f}, "
         f"which {pl['sharpes']['without']['share_at_or_above']:.1%} reach"],
        ["Bars: the Sharpe ratio over bills, net of costs, of a book of ten names drawn at "
         "random each quarter from the",
         "members with a score. Lines: the rule and its diagnostics, which are not trials"],
        f"A histogram of {pl['draws']:,} Sharpe ratios, centred near "
        f"{pl['sharpes']['rule']['p50']:.2f}, from about {lo:.1f} to {hi:.1f}. Vertical "
        f"lines mark the rule at {own['rule']:.2f}, depreciation added back at "
        f"{own['depreciation']:.2f} and both charges added back at {own['noncash']:.2f}, all "
        f"at the right tail; the book without AMZN and META at "
        f"{own['without']:.2f}; every scored member at {own['scored']:.2f}; and the highest "
        f"accruals at {own['high']:.2f}, near the middle.",
    )  # fmt: skip
    (panel,) = columns(fig, 1, 60, fig.body_top + 24, 240, (lo, hi), (0, top * 1.6),
                       right=40)  # fmt: skip
    panel.grid_x([round(lo + k * 0.1, 1) for k in range(int(round((hi - lo) / 0.1)) + 1)], 1)
    panel.grid_y([0, top // 2, top], 0)
    panel.head("random books in each bin")
    for k, c in enumerate(counts):
        if c:
            x0, x1 = panel.x(lo + k * width), panel.x(lo + (k + 1) * width)
            fig.bar(x0 + 0.5, panel.y(c), x1 - x0 - 1, panel.y(0) - panel.y(c), "fwash")
    # The leftmost line's label is on top, and each line starts at its own label, so no
    # label crosses a line to its right.
    for k, (key, label, cls) in enumerate(sorted(MARKS, key=lambda m: own[m[0]])):
        x, y = panel.x(own[key]), panel.top + 12 + 14 * k
        fig.line(x, y - 10, x, panel.y(0), cls)
        fig.text(x + 4, y, f"{label} {own[key]:.2f}", "small")
    fig.motion = DASH
    fig.text(panel.x((lo + hi) / 2), panel.y(0) + 36, "Sharpe ratio over bills, net of costs",
             "small", "middle")  # fmt: skip
    fig.bottom += 50
    return fig.render()
