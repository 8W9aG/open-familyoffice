"""The figures of the paper on ``platinum-cheap-against-gold`` (#2909), from its recorded results.

``scripts/platinum_gold_study.py`` writes the results. ``scripts/paper_figures.py`` registers
each figure here, so its test draws them again and fails if a file differs from the results.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel, columns  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "platinum-cheap-against-gold"
CYCLE = "9s"  # the animated figure's loop
# Each series: its key in the results, its line's class, its legend's class and its name.
SERIES = (("rule", "line sc1", "fc1", "the rule, net"),
          ("platinum", "line sc2", "fc2", "platinum held"))  # fmt: skip
# The years at which Figure 1's animation adds the next part of the lines.
STEPS = (2004, 2010, 2020, 2027)
NAMES = ("2004-2009", "2010-2019", "2020-2026")  # each step's period
EPISODES = "without 2008, 2025 and 2026"  # the name of the tests' span without the episodes


def _year(month: str) -> float:
    """The middle of a month, as a year with a fraction, such as 2008.79 for 2008-10.

    Args:
        month: The month, as ``YYYY-MM``.
    """
    return int(month[:4]) + (int(month[5:]) - 0.5) / 12


def _shade(fig: Figure, panel: Panel, months: list[dict]) -> None:
    """Shade each month at whose end the rule held platinum.

    Args:
        fig: The figure.
        panel: The panel, with years on its x axis.
        months: The ``path`` lines of the results.
    """
    top, bottom = panel.top, panel.top + panel.height
    for m in months:
        if m["held"]:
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
    end = months[-1]
    mark = {m["month"]: m for m in months}
    before, after = mark["2007-12"], mark["2008-12"]
    fig = Figure(
        [f"The rule grew 1 to {end['rule']:.2f} against platinum's {end['platinum']:.2f}, "
         "and most of the gap opened in 2008,",
         "2021 and 2026, when it was out of platinum before a fall"],
        ["The growth of 1 from January 2004 at each month end. The rule is net of costs. "
         "Shaded: the months at",
         "whose end the rule held platinum. In the other months it held Treasury bills"],
        f"Two lines from 2004 to late 2026. In 2008 platinum falls from "
        f"{before['platinum']:.2f} to {after['platinum']:.2f} while the rule, out of "
        f"platinum, goes from {before['rule']:.2f} to {after['rule']:.2f}. From 2010 to 2020 "
        "the two lines fall and rise together. In 2025 platinum rises faster than the rule, "
        "and in 2026 it falls back while the rule holds bills.",
    )  # fmt: skip
    first, last = xs[0] - 0.25, xs[-1] + 0.25
    top = max(max(m[k] for m in months) for k, _, _, _ in SERIES)
    (panel,) = columns(fig, 1, 60, fig.body_top + 24, 280, (first, last), (0, top * 1.08),
                       right=120)  # fmt: skip
    panel.grid_y([1, 2, 4, 6, 8], 0)
    panel.grid_x([2004, 2008, 2012, 2016, 2020, 2024], 0)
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
    fig.legend(below + 66, [(c, n) for _, _, c, n in SERIES] + [("fneutral", "in platinum")])
    fig.bottom += 60
    return fig.render()


def years(lines: list[dict]) -> str:
    """Figure 2: the rule's return less platinum's in each calendar year.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = [r for r in lines if r["kind"] == "year"]
    gaps = [100 * (r["rule"] - r["platinum"]) for r in rows]
    big = [r["year"] for r, g in zip(rows, gaps, strict=True) if abs(g) > 30]
    fig = Figure(
        [f"Four years hold the large gaps: {', '.join(map(str, big[:-1]))} and {big[-1]}. In "
         "most other years the rule",
         "held platinum all year and earned what platinum earned"],
        ["The rule's return less platinum's in each calendar year, net of costs, in "
         "percentage points. Under each bar:",
         "the share of the year's days in which the rule held platinum"],
        "Twenty-three bars, one a year from 2004 to 2026. 2008 and 2026 are near +51, 2021 "
        "is near +33 and 2025 is near −52. 2005 is near −12, and 2014 and 2023 are near "
        "+13. From 2010 to 2020 most bars are at zero.",
    )  # fmt: skip
    low, high = min(gaps) - 6, max(gaps) + 8
    (panel,) = columns(fig, 1, 60, fig.body_top + 24, 240, (-0.5, len(rows) - 0.5), (low, high))
    panel.grid_y([-40, -20, 0, 20, 40], 0)
    panel.horizontal(0, "dip")
    panel.head("percentage points")
    width = panel.x(0.7) - panel.x(0)
    for k, (r, gap) in enumerate(zip(rows, gaps, strict=True)):
        left = panel.x(k) - width / 2
        fig.bar(left, panel.y(max(gap, 0)), width, abs(panel.y(gap) - panel.y(0)), "fc1")
        if abs(gap) >= 1:
            fig.text(panel.x(k), panel.y(gap) + (11 if gap < 0 else -4), f"{gap:+.0f}", "small",
                     "middle")  # fmt: skip
        bottom = panel.top + panel.height
        fig.text(panel.x(k), bottom + 15, f"'{r['year'] % 100:02d}", "small", "middle")
        fig.text(panel.x(k), bottom + 28, f"{100 * r['held share']:.0f}", "small", "middle")
    fig.text(panel.left - 8, panel.top + panel.height + 28, "% held", "small", "end")
    fig.bottom += 20
    return fig.render()


def _leave_out(fig: Figure, bars: Panel, lines: list[dict]) -> None:
    """Draw Figure 3's right panel: the lead left when years take platinum's returns.

    Args:
        fig: The figure.
        bars: The panel.
        lines: The paper's results.
    """
    names = {"none": "none", "2008": "2008", "2021": "2021", "2025 and 2026": "2025–26",
             "2008, 2025 and 2026": "+2008", "2008, 2021, 2025 and 2026": "+2021"}  # fmt: skip
    rows = [r for r in lines if r["kind"] == "leave out" and r["years"] in names]
    step = bars.width / len(rows)
    scale = 0.3 / (0.9 * bars.height)  # a difference of 0.3 is 90% of the panel's height
    base = bars.top + bars.height
    for k, r in enumerate(rows):
        left = bars.left + k * step + 5
        height = r["difference"] / scale
        fig.bar(left, base - height, step - 10, height, "fc1")
        fig.text(left + (step - 10) / 2, base - height - 4, f"{r['difference']:+.2f}", "small",
                 "middle")  # fmt: skip
        fig.text(left + (step - 10) / 2, base + 14, names[r["years"]], "small", "middle")
    fig.text(bars.left, bars.top - 8, "Sharpe ratio less platinum's", "head")
    bars.x_title("years given platinum's returns")


def tests(lines: list[dict]) -> str:
    """Figure 3: random months in platinum against the rule's, with and without the episodes.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    every = next(r for r in lines if r["kind"] == "timing" and r["period"] == "all")
    t = next(r for r in lines if r["kind"] == "timing" and r["period"] == EPISODES)
    fig = Figure(
        [f"Without 2008, 2025 and 2026, random months match the rule's timing in "
         f"{100 * t['at or above']:.0f}% of draws,",
         f"against {100 * every['at or above']:.0f}% with them, and without four years the "
         "rule's lead over platinum is near zero"],
        [f"Left: the Sharpe ratio, before costs, of {t['draws']:,} paths that hold platinum in "
         f"{t['held months']} of the {t['months']} months outside 2008, 2025 and 2026,",
         "chosen at random, and bills in the rest; the line is the rule's own months. Right: "
         "the rule's Sharpe ratio less",
         "platinum's, net of costs, as recorded and with the named years given platinum's "
         "returns; + adds a year to the bar before"],
        f"Left, a histogram centred near {t['mean']:.2f} with the rule's line at about "
        f"{t['rule, no costs']:.2f}, well inside it. Right, six bars that fall from about "
        "0.25 as recorded to 0.07 with 2008, 2025 and 2026, and 0.01 with 2021 as well.",
    )  # fmt: skip
    top = max(n for _, n in t["bins"])
    hist, bars = columns(fig, 2, 50, fig.body_top + 24, 220, (-0.3, 0.7), (0, top * 1.1),
                         gap=40)  # fmt: skip
    hist.grid_x([-0.2, 0.0, 0.2, 0.4, 0.6], 1)
    hist.head(f"{t['held months']} of {t['months']} months in platinum")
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
