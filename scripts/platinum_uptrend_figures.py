"""The figures of the paper on ``platinum-cheap-against-gold-uptrend`` (#3074), from its results.

``scripts/platinum_uptrend_study.py`` writes the results. ``scripts/paper_figures.py``
registers each figure here, so its test draws them again and fails if a file differs from the
results.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel, columns  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "platinum-cheap-against-gold-uptrend"
CYCLE = "9s"  # the animated figure's loop
# Each series: its key in the results, its line's class, its legend's class and its name.
SERIES = (("rule", "line sc1", "fc1", "the rule (trial 2), net"),
          ("trial 1", "line sc3", "fc3", "trial 1, net"),
          ("platinum", "line sc2", "fc2", "platinum held"))  # fmt: skip
# The years at which Figure 1's animation adds the next part of the lines.
STEPS = (2004, 2010, 2020, 2027)
NAMES = ("2004-2009", "2010-2019", "2020-2026")  # each step's period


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
        if m["rule held"]:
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
    """Figure 1, animated: the growth of 1 of the rule, trial 1 and platinum, by period.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    months = [r for r in lines if r["kind"] == "path"]
    xs = [_year(m["month"]) for m in months]
    end = months[-1]
    mark = {m["month"]: m for m in months}
    before, after = mark["2019-12"], end
    fig = Figure(
        ["The trend gate put the rule ahead of trial 1 through the 2010s, and behind it "
         "from 2020;",
         f"the rule ends at {end['rule']:.2f}, trial 1 at {end['trial 1']:.2f} and platinum "
         f"at {end['platinum']:.2f}"],
        ["The growth of 1 from January 2004 at each month end. Both rules are net of costs. "
         "Shaded: the months at",
         "whose end the rule held platinum. In the other months it held Treasury bills"],
        f"Three lines from 2004 to late 2026. At the end of 2019 the rule is at "
        f"{before['rule']:.2f}, trial 1 at {before['trial 1']:.2f} and platinum at "
        f"{before['platinum']:.2f}. From 2020 the rule falls in the crash of March 2020 and "
        f"rises less than trial 1 in 2025, and it ends at {after['rule']:.2f} against "
        f"{after['trial 1']:.2f} and {after['platinum']:.2f}.",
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
    fig.legend(below + 66, [(c, n) for _, _, c, n in SERIES] + [("fneutral", "rule in platinum")])
    fig.bottom += 60
    return fig.render()


def years(lines: list[dict]) -> str:  # long-function: one figure, its text first
    """Figure 2: the rule's return less platinum's and less trial 1's, in each calendar year.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = [r for r in lines if r["kind"] == "year"]
    gaps = {key: [100 * (r["rule"] - r[key]) for r in rows] for key in ("platinum", "trial 1")}
    years_of = [r["year"] for r in rows]
    best = max(rows, key=lambda r: r["rule"] - r["trial 1"])
    worst = min(rows, key=lambda r: r["rule"] - r["trial 1"])
    fig = Figure(
        [f"Against trial 1, the trend gate gained most in {best['year']} and lost most in "
         f"{worst['year']}; against platinum,",
         "the rule's largest gains came in 2008 and 2026, and its largest loss in 2025"],
        ["Each calendar year: the rule's return less platinum's, and less trial 1's, net of "
         "costs, in percentage points.",
         "Under each pair: the share of the year's days in which the rule, and trial 1, "
         "held platinum"],
        f"Twenty-three pairs of bars, one pair a year from 2004 to 2026. Against trial 1 the "
        f"largest bar is {best['year']}, near "
        f"{100 * (best['rule'] - best['trial 1']):+.0f}, and the lowest is {worst['year']}, "
        f"near {100 * (worst['rule'] - worst['trial 1']):+.0f}. Against platinum, 2008 is "
        f"near {gaps['platinum'][years_of.index(2008)]:+.0f}, 2026 near "
        f"{gaps['platinum'][years_of.index(2026)]:+.0f} and 2025 near "
        f"{gaps['platinum'][years_of.index(2025)]:+.0f}.",
    )  # fmt: skip
    every = gaps["platinum"] + gaps["trial 1"]
    low, high = min(every) - 6, max(every) + 8
    (panel,) = columns(fig, 1, 60, fig.body_top + 24, 260, (-0.5, len(rows) - 0.5), (low, high))
    panel.grid_y([-60, -40, -20, 0, 20, 40, 60], 0)
    panel.horizontal(0, "dip")
    panel.head("percentage points")
    width = (panel.x(0.8) - panel.x(0)) / 2
    bottom = panel.top + panel.height
    for k, r in enumerate(rows):
        for j, (key, cls) in enumerate((("platinum", "fc2"), ("trial 1", "fc3"))):
            gap = gaps[key][k]
            left = panel.x(k) - width + j * width
            fig.bar(left, panel.y(max(gap, 0)), width, abs(panel.y(gap) - panel.y(0)), cls)
        fig.text(panel.x(k), bottom + 15, f"'{r['year'] % 100:02d}", "small", "middle")
        fig.text(panel.x(k), bottom + 28, f"{100 * r['rule held']:.0f}", "small", "middle")
        fig.text(panel.x(k), bottom + 41, f"{100 * r['trial 1 held']:.0f}", "small", "middle")
    fig.text(panel.left - 8, bottom + 28, "% rule", "small", "end")
    fig.text(panel.left - 8, bottom + 41, "% trial 1", "small", "end")
    fig.legend(bottom + 66, [("fc2", "rule less platinum"), ("fc3", "rule less trial 1")])
    fig.bottom += 50
    return fig.render()


def _leave_out(fig: Figure, bars: Panel, lines: list[dict]) -> None:
    """Draw Figure 3's right panel: the lead left when years take platinum's returns.

    Args:
        fig: The figure.
        bars: The panel.
        lines: The paper's results.
    """
    names = {"none": "none", "2008": "2008", "2025 and 2026": "2025–26",
             "2008, 2025 and 2026": "+2008", "2020": "2020"}  # fmt: skip
    rows = [r for r in lines if r["kind"] == "leave out" and r["years"] in names]
    step = bars.width / len(rows)
    scale = 0.4 / (0.45 * bars.height)  # a difference of 0.4 is 45% of the panel's height
    base = bars.top + bars.height / 2
    fig.line(bars.left, base, bars.left + bars.width, base, "dip")
    for k, r in enumerate(rows):
        left = bars.left + k * step + 5
        height = r["difference"] / scale
        fig.bar(left, base - max(height, 0), step - 10, abs(height), "fc1")
        label_y = base - height - 4 if height >= 0 else base - height + 12
        fig.text(left + (step - 10) / 2, label_y, f"{r['difference']:+.2f}", "small", "middle")
        fig.text(left + (step - 10) / 2, bars.top + bars.height + 14, names[r["years"]],
                 "small", "middle")  # fmt: skip
    fig.text(bars.left, bars.top - 8, "Sharpe ratio less platinum's", "head")
    bars.x_title("years given platinum's returns")


def tests(lines: list[dict]) -> str:
    """Figure 3: random trend gates inside trial 1's months, and the leave-out test.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    t = next(r for r in lines if r["kind"] == "gate timing")
    out = {r["years"]: r["difference"] for r in lines if r["kind"] == "leave out"}
    rest = next(r for r in lines if r["kind"] == "leave out" and r["years"] == "2008")
    fig = Figure(
        [f"Random gates that keep {t['held months']} of trial 1's {t['months']} months match "
         f"the trend gate in {100 * t['at or above']:.0f}% of draws, and",
         f"with platinum's returns in 2008 alone the rule's lead over platinum falls to "
         f"{rest['difference']:.2f}"],
        [f"Left: the Sharpe ratio, before costs, of {t['draws']:,} paths that hold platinum in "
         f"{t['held months']} of the {t['months']} months in which trial 1 held it,",
         "chosen at random, and bills in the rest; the line is the trend gate's own months. "
         "Right: the rule's Sharpe ratio less",
         "platinum's, net of costs, as recorded and with the named years given platinum's "
         "returns; +2008 adds 2008 to 2025–26"],
        f"Left, a histogram centred near {t['mean']:.2f} with the rule's line at about "
        f"{t['rule, no costs']:.2f}, inside its upper tail. Right, five bars: "
        f"{out['none']:.2f} as recorded, {out['2008']:.2f} with 2008, "
        f"{out['2025 and 2026']:.2f} with 2025 and 2026, {out['2008, 2025 and 2026']:.2f} "
        f"with all three, and {out['2020']:.2f} with 2020.",
    )  # fmt: skip
    top = max(n for _, n in t["bins"])
    hist, bars = columns(fig, 2, 50, fig.body_top + 24, 220, (-0.4, 1.0), (0, top * 1.1),
                         gap=40)  # fmt: skip
    hist.grid_x([-0.2, 0.0, 0.2, 0.4, 0.6, 0.8], 1)
    hist.head(f"{t['held months']} of {t['months']} months in platinum")
    for low, n in t["bins"]:
        left, right = hist.x(low), hist.x(low + t["bin"])
        fig.bar(left, hist.y(n), right - left - 1, hist.y(0) - hist.y(n), "fneutral")
    x = hist.x(t["rule, no costs"])
    fig.line(x, hist.top, x, hist.top + hist.height, "line sc1")
    fig.text(x + 4, hist.top + 12, f"the gate {t['rule, no costs']:.2f}", "small")
    hist.x_title("Sharpe ratio over bills, a year")
    _leave_out(fig, bars, lines)
    fig.legend(hist.top + hist.height + 56,
               [("fneutral", "random gates"), ("fc1", "the rule")])  # fmt: skip
    fig.bottom += 40
    return fig.render()


FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (growth, years, tests)}
