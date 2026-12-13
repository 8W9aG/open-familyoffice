"""The figures of the paper on ``hyg-ief-relative-momentum`` (#2877), from its recorded results.

``scripts/hyg_ief_study.py`` writes the results. ``scripts/paper_figures.py`` registers
each figure here, so its test draws them again and fails if a file differs from the results.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel, columns  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "hyg-ief-relative-momentum"
CYCLE = "9s"  # the animated figure's loop
# Each series: its key in the results, its line's class, its legend's class and its name.
SERIES = (("rule", "line sc1", "fc1", "the rule, net"),
          ("benchmark", "line sc2", "fc2", "HYG and IEF in equal shares"),
          ("hyg", "line sc3", "fc3", "HYG"), ("ief", "curve", "ink", "IEF"))  # fmt: skip
# The years at which Figure 1's animation adds the next part of the lines: the crisis, the
# 2010s and the 2020s.
STEPS = (2007, 2010, 2020, 2027)
NAMES = ("2007-2009", "2010-2019", "2020-2026")  # each step's period


def _year(month: str) -> float:
    """The middle of a month, as a year with a fraction, such as 2008.79 for 2008-10.

    Args:
        month: The month, as ``YYYY-MM``.
    """
    return int(month[:4]) + (int(month[5:]) - 0.5) / 12


def _shade(fig: Figure, panel: Panel, months: list[dict]) -> None:
    """Shade each month in which the rule held HYG.

    Args:
        fig: The figure.
        panel: The panel, with years on its x axis.
        months: The ``path`` lines of the results.
    """
    top, bottom = panel.top, panel.top + panel.height
    for m in months:
        if m["hyg held"]:
            left, right = panel.x(_year(m["month"]) - 1 / 24), panel.x(_year(m["month"]) + 1 / 24)
            fig.shaded([(left, top), (right, top), (right, bottom), (left, bottom)],
                       "fneutral", 0.18)  # fmt: skip


def _steps(fig: Figure, x: float, y: float, starts: list[float]) -> list[str]:
    """Name the period that each step of Figure 1's animation adds.

    Args:
        fig: The figure.
        x: The left of the label.
        y: Its baseline.
        starts: The share of the cycle, in percent, at which each step starts.

    Returns:
        The CSS of each label.
    """
    styles = []
    for (cls, css), name in zip(counter("gc", starts, CYCLE), NAMES, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(x, y, f"adding: {name}", "head")
        fig.marks.append("</g>")
    return styles


def growth(lines: list[dict]) -> str:  # long-function: one figure, its text first
    """Figure 1, animated: the growth of 1, built up one period at a time.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    months = [r for r in lines if r["kind"] == "path"]
    xs = [_year(m["month"]) for m in months]
    cut = next(m for m in months if m["month"] == "2009-12")
    end = months[-1]
    fig = Figure(
        [f"The rule grew 1 to {end['rule']:.2f} against the benchmark's "
         f"{end['benchmark']:.2f}, and it was",
         f"already {100 * (cut['rule'] / cut['benchmark'] - 1):.0f}% ahead by the end of "
         "2009"],
        ["The growth of 1 from November 2007, the rule's first choice, at each month end. "
         "The rule is net of costs.",
         "Shaded: the months in which the rule held HYG. In the other months it held IEF"],
        "Four lines from late 2007 to late 2026. In 2008 HYG falls by about a third, IEF "
        "rises, and the rule, in IEF, rises with it. From 2010 the rule and the benchmark "
        "rise at a similar pace. In 2022 the rule falls more than the benchmark. The rule "
        "ends highest, then HYG, then the benchmark, then IEF.",
    )  # fmt: skip
    first, last = xs[0] - 0.25, xs[-1] + 0.25
    (panel,) = columns(fig, 1, 60, fig.body_top + 24, 280, (first, last), (0.6, 2.9),
                       right=120)  # fmt: skip
    panel.grid_y([1.0, 1.5, 2.0, 2.5], 1)
    panel.grid_x([2008, 2011, 2014, 2017, 2020, 2023, 2026], 0)
    panel.head("growth of 1")
    panel.horizontal(1.0, "dip")
    _shade(fig, panel, months)
    starts = [100 * k / (len(STEPS) - 1) * 0.8 for k in range(len(STEPS) - 1)]
    styles = [reveal(f"g{k}", at, CYCLE) for k, at in enumerate(starts)]
    for k, (low, high) in enumerate(zip(STEPS, STEPS[1:], strict=False)):
        # Each part starts at the last month of the part before, so the lines have no gap.
        idx = [i for i, x in enumerate(xs) if low <= x < high]
        idx = ([idx[0] - 1] if idx[0] else []) + idx
        fig.marks.append(f'<g class="g{k}">')
        for key, cls, _, _ in SERIES:
            panel.curve([xs[i] for i in idx], [months[i][key] for i in idx], cls)
            if high == STEPS[-1]:
                fig.text(panel.x(last) + 6, panel.y(end[key]) + 4, f"{key} {end[key]:.2f}",
                         "small")  # fmt: skip
        fig.marks.append("</g>")
    below = panel.top + panel.height
    styles += _steps(fig, panel.left, below + 40, starts)
    fig.motion = "".join(styles)
    fig.legend(below + 66, [(c, n) for _, _, c, n in SERIES] + [("fneutral", "in HYG")])
    fig.bottom += 60
    return fig.render()


def years(lines: list[dict]) -> str:
    """Figure 2: the rule's return less the benchmark's in each calendar year.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = [r for r in lines if r["kind"] == "year"]
    gaps = [100 * (r["rule"] - r["benchmark"]) for r in rows]
    best = max(range(len(rows)), key=lambda k: gaps[k])
    worst = min(range(len(rows)), key=lambda k: gaps[k])
    fig = Figure(
        [f"{rows[best]['year']} gave the rule its largest lead, {gaps[best]:+.1f} points, "
         f"and {rows[worst]['year']} its largest loss, {gaps[worst]:+.1f} points"],
        ["The rule's return less the benchmark's in each calendar year, net of costs, in "
         "percentage points. 2007 starts in",
         "November. Under each bar: the share of the year's days in which the rule held "
         "HYG"],
        "Twenty bars, one a year from 2007 to 2026. The bar for 2008 is far the tallest, "
        "near +19. 2009 is about +8. Later bars are mostly within 5 points of zero, in "
        "both directions. 2022 is the lowest, near −7.",
    )  # fmt: skip
    low, high = min(gaps) - 2, max(gaps) + 3
    (panel,) = columns(fig, 1, 60, fig.body_top + 24, 240, (-0.5, len(rows) - 0.5), (low, high))
    panel.grid_y([-5, 0, 5, 10, 15], 0)
    panel.horizontal(0, "dip")
    panel.head("percentage points")
    width = panel.x(0.7) - panel.x(0)
    for k, (r, gap) in enumerate(zip(rows, gaps, strict=True)):
        left = panel.x(k) - width / 2
        fig.bar(left, panel.y(max(gap, 0)), width, abs(panel.y(gap) - panel.y(0)), "fc1")
        fig.text(panel.x(k), panel.y(gap) + (11 if gap < 0 else -4), f"{gap:+.1f}", "small",
                 "middle")  # fmt: skip
        bottom = panel.top + panel.height
        fig.text(panel.x(k), bottom + 15, f"'{r['year'] % 100:02d}", "small", "middle")
        fig.text(panel.x(k), bottom + 28, f"{100 * r['hyg share']:.0f}", "small", "middle")
    fig.text(panel.left - 8, panel.top + panel.height + 28, "% HYG", "small", "end")
    fig.bottom += 20
    return fig.render()


def _leave_out(fig: Figure, bars: Panel, lines: list[dict]) -> None:
    """Draw Figure 3's right panel: the lead left when years take the benchmark's returns.

    Args:
        fig: The figure.
        bars: The panel.
        lines: The paper's results.
    """
    names = {"none": "none", "2008": "2008", "2007-2009": "2007–09", "2020": "2020",
             "2022": "2022"}  # fmt: skip
    rows = [r for r in lines if r["kind"] == "leave out" and r["years"] in names]
    step = bars.width / len(rows)
    scale = 0.3 / (0.9 * bars.height)  # a difference of 0.3 is 90% of the panel's height
    base = bars.top + bars.height
    for k, r in enumerate(rows):
        left = bars.left + k * step + 6
        height = r["difference"] / scale
        fig.bar(left, base - height, step - 12, height, "fc1")
        fig.text(left + (step - 12) / 2, base - height - 4, f"{r['difference']:+.2f}", "small",
                 "middle")  # fmt: skip
        fig.text(left + (step - 12) / 2, base + 14, names[r["years"]], "small", "middle")
    fig.text(bars.left, bars.top - 8, "Sharpe ratio less the benchmark's", "head")
    bars.x_title("years given the benchmark's returns")


def tests(lines: list[dict]) -> str:
    """Figure 3: random months in HYG against the rule's from 2010, and the leave-out test.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    t = next(r for r in lines if r["kind"] == "timing" and r["period"] == "2010-2026")
    fig = Figure(
        [f"From 2010, random months in HYG match the rule's Sharpe ratio in "
         f"{100 * t['at or above']:.0f}% of draws, and",
         "without 2007–2009 the rule's lead over the benchmark is near zero"],
        [f"Left: the Sharpe ratio, before costs, of {t['draws']:,} paths that hold HYG in "
         f"{t['hyg months']} of the {t['months']} months from 2010, chosen at random,",
         "and IEF in the rest; the line is the rule's own months. Right: the rule's Sharpe "
         "ratio less the benchmark's,",
         "net of costs, from November 2007, as recorded and with the named years given the "
         "benchmark's returns"],
        "Left, a histogram centred near 0.37 with the rule's line at about 0.54, inside its "
        "right tail. Right, five bars: about 0.22 as recorded, 0.08 with 2008 left out, near "
        "0.02 with 2007 to 2009 left out, 0.18 with 2020 and 0.30 with 2022.",
    )  # fmt: skip
    top = max(n for _, n in t["bins"])
    hist, bars = columns(fig, 2, 50, fig.body_top + 24, 220, (-0.1, 0.9), (0, top * 1.1),
                         gap=40)  # fmt: skip
    hist.grid_x([0.0, 0.2, 0.4, 0.6, 0.8], 1)
    hist.head(f"{t['hyg months']} of {t['months']} months in HYG")
    for low, n in t["bins"]:
        left, right = hist.x(low), hist.x(low + t["bin"])
        fig.bar(left, hist.y(n), right - left - 1, hist.y(0) - hist.y(n), "fneutral")
    x = hist.x(t["rule, no costs"])
    fig.line(x, hist.top, x, hist.top + hist.height, "line sc1")
    fig.text(x + 4, hist.top + 12, f"the rule {t['rule, no costs']:.2f}", "small")
    hist.x_title("Sharpe ratio over bills, a year")
    _leave_out(fig, bars, lines)
    fig.legend(hist.top + hist.height + 56,
               [("fneutral", "random months"), ("fc1", "the rule")])  # fmt: skip
    fig.bottom += 40
    return fig.render()


FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (growth, years, tests)}
