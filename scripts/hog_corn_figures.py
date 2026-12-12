"""The figures of the paper on ``hog-corn-ratio-low`` (#2820), from its recorded results.

``scripts/hog_corn_study.py`` writes the results. ``scripts/paper_figures.py`` registers
each figure here, so its test draws them again and fails if a file differs from the results.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel, columns  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "hog-corn-ratio-low"
CYCLE = "9s"  # the animated figure's loop
# The years at which Figure 1's animation adds the next part of each line.
STEPS = (2004, 2008, 2012, 2016, 2020, 2024, 2027)
GROWTH_TICKS = (0.25, 0.5, 1, 2, 4, 8, 16)  # Figure 1's growth of 1, on a log scale
MONTHS = {2: "Feb", 4: "Apr", 5: "May", 6: "Jun", 7: "Jul", 8: "Aug", 10: "Oct", 12: "Dec"}


def _year(month: str) -> float:
    """The middle of a month, as a year with a fraction, such as 2008.79 for 2008-10.

    Args:
        month: The month, as ``YYYY-MM``.
    """
    return int(month[:4]) + (int(month[5:]) - 0.5) / 12


def _steps(fig: Figure, x: float, y: float, starts: list[float]) -> list[str]:
    """Name the last year that each step of Figure 1's animation shows.

    Args:
        fig: The figure.
        x: The left of the label.
        y: Its baseline.
        starts: The share of the cycle, in percent, at which each step starts.

    Returns:
        The CSS of each label.
    """
    styles = []
    labels = [f"to {high - 1}" for high in STEPS[1:]]
    for (cls, css), label in zip(counter("hc", starts, CYCLE), labels, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(x, y, f"showing: {label}", "head")
        fig.marks.append("</g>")
    return styles


def _log_axis(panel: Panel, labels: bool) -> None:
    """Draw Figure 1's log-scale grid, with the growth of 1 at each line.

    Args:
        panel: The panel.
        labels: Whether to write the values left of the panel.
    """
    panel.grid_y([math.log10(t) for t in GROWTH_TICKS], 0, labels=False)
    if labels:
        for t in GROWTH_TICKS:
            panel.figure.text(panel.left - 7, panel.y(math.log10(t)) + 4, f"{t:g}", "small",
                              "end")  # fmt: skip
    panel.grid_x([2005, 2010, 2015, 2020, 2025], 0)


def growth(lines: list[dict]) -> str:  # long-function: two panels, each built up in steps
    """Figure 1, animated: the growth of 1 on Yahoo's prices and with the roll gaps taken out.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    months = [r for r in lines if r["kind"] == "path"]
    xs = [_year(m["month"]) for m in months]
    raw = next(r for r in lines if r["kind"] == "variant" and r["name"] == "raw")
    adj = next(r for r in lines if r["kind"] == "variant" and r["name"] == "returns adjusted")
    fig = Figure(
        [f"On Yahoo's prices the rule turns 1 into {1 + raw['rule']['total']:.1f}; with the "
         f"roll gaps taken out, into {1 + adj['rule']['total']:.1f}"],
        ["The growth of 1 at each month end, net of costs, before tax, on a log scale. Left: "
         "Yahoo's continuous front month.",
         "Right: the same positions, with each roll day's gap between two contracts taken "
         "out of HE's return"],
        "Two panels from 2004 to 2026 on a log scale. Left, the rule's line climbs to about "
        "14 while HE held ends near 0.5. Right, with the roll gaps out, the rule's line ends "
        "near 2.2 and HE held near 0.6.",
    )  # fmt: skip
    low, high = math.log10(0.2), math.log10(20)
    left, right = columns(fig, 2, 50, fig.body_top + 24, 250, (2004, 2027.2), (low, high),
                          gap=40, right=50)  # fmt: skip
    pairs = (
        (left, "rule", "hogs", True, "Yahoo's prices"),
        (right, "returns adjusted", "hogs adjusted", False, "roll gaps taken out"),
    )
    starts = [100 * k / (len(STEPS) - 1) * 0.8 for k in range(len(STEPS) - 1)]
    styles = [reveal(f"h{k}", at, CYCLE) for k, at in enumerate(starts)]
    for panel, rule, hogs, labels, head in pairs:
        _log_axis(panel, labels)
        panel.head(head)
        panel.horizontal(0.0, "dip")
        for k, (lo, hi) in enumerate(zip(STEPS, STEPS[1:], strict=False)):
            idx = [i for i, x in enumerate(xs) if lo <= x < hi]
            idx = ([idx[0] - 1] if idx[0] else []) + idx  # each part joins the part before
            fig.marks.append(f'<g class="h{k}">')
            for key, cls in ((hogs, "line sc2"), (rule, "line sc1")):
                panel.curve([xs[i] for i in idx], [math.log10(months[i][key]) for i in idx], cls)
                if hi == STEPS[-1]:
                    end = months[-1][key]
                    fig.text(panel.x(xs[-1]) + 4, panel.y(math.log10(end)) + 4, f"{end:.1f}",
                             "small")  # fmt: skip
            fig.marks.append("</g>")
    bottom = left.top + left.height
    styles += _steps(fig, left.left, bottom + 40, starts)
    fig.motion = "".join(styles)
    fig.legend(bottom + 64, [("fc1", "the rule, net of costs"), ("fc2", "HE bought and held")])
    fig.bottom += 60
    return fig.render()


def _bars(fig: Figure, panel: Panel, x: float, width: float, value: float, fill: str) -> None:
    """Draw one bar from zero with its value, in percent.

    Args:
        fig: The figure.
        panel: The panel.
        x: The bar's left, in data units.
        width: Its width, in data units.
        value: Its height, in percent.
        fill: Its fill class.
    """
    left, w = panel.x(x), panel.x(width) - panel.x(0) - 2
    fig.bar(left, panel.y(max(value, 0)), w, abs(panel.y(value) - panel.y(0)), fill)
    fig.text(left + w / 2, panel.y(value) + (11 if value < 0 else -4), f"{value:+.0f}",
             "small", "middle")  # fmt: skip


def season(lines: list[dict]) -> str:  # long-function: two panels of labelled bars
    """Figure 2: Yahoo's roll gaps by contract month, and HE's quarter by calendar quarter.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    gaps = [r for r in lines if r["kind"] == "roll month"]
    quarters = [r for r in lines if r["kind"] == "season"]
    q2 = quarters[1]
    fig = Figure(
        ["Yahoo's hog series jumps up at the rolls of February to June, and down in",
         f"August and October: its second quarter gains {100 * q2['raw mean']:.0f}% on average, "
         f"and {100 * q2['adjusted mean']:+.1f}%",
         "with the gaps taken out"],
        ["Left: the mean gap from the last close of the old contract to the open of the new "
         "one, by the month of the roll,",
         "2001 to 2026. Right: HE's mean return in each calendar quarter from 2005, on Yahoo's "
         "prices and with the gaps out,",
         "and how many of those quarters the rule held"],
        "Left, eight bars: about +6% in February, +8% in April, +4% in May and +2% in June, "
        "near zero in July, about -14% in August, -7% in October and +5% in December. Right, "
        "four pairs of bars: the raw first and second quarters gain, the third loses, and "
        "with the gaps out all four are near zero.",
    )  # fmt: skip
    left, right = columns(fig, 2, 50, fig.body_top + 24, 220, (-0.5, len(gaps) - 0.5), (-16, 16),
                          gap=40)  # fmt: skip
    for panel in (left, right):
        panel.grid_y([-15, -10, -5, 0, 5, 10, 15], 0)
        panel.horizontal(0, "dip")
    left.head("mean roll gap, %")
    for x, r in enumerate(gaps):
        _bars(fig, left, x - 0.36, 0.72, 100 * r["mean gap"], "fc2")
        fig.text(left.x(x), left.top + left.height + 15, MONTHS[r["month"]], "small", "middle")
    right.head("HE's mean quarter, %")
    scale = len(gaps) / len(quarters)  # the right panel's data units a quarter
    for k, r in enumerate(quarters):
        centre = (k + 0.5) * scale - 0.5
        _bars(fig, right, centre - 0.8, 0.8, 100 * r["raw mean"], "fc2")
        _bars(fig, right, centre, 0.8, 100 * r["adjusted mean"], "fneutral")
        fig.text(right.x(centre), right.top + right.height + 15, f"Q{r['quarter']}", "small",
                 "middle")  # fmt: skip
        fig.text(right.x(centre), right.top + right.height + 28,
                 f"held {r['held']} of {r['quarters']}", "small", "middle")  # fmt: skip
    fig.legend(left.top + left.height + 52,
               [("fc2", "Yahoo's prices"), ("fneutral", "roll gaps taken out")])  # fmt: skip
    fig.bottom += 40
    return fig.render()


def nulls(lines: list[dict]) -> str:
    """Figure 3: the rule's quarters against random quarters of the same seasons.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = {r["series"]: r for r in lines if r["kind"] == "null" and r["draws"] == "season"}
    raw, adj = rows["raw"], rows["adjusted"]
    fig = Figure(
        ["Against random quarters of the same seasons, the rule's timing stands out on",
         f"Yahoo's prices ({100 * raw['at or above']:.2f}% of draws match it), but not with "
         f"the gaps",
         f"taken out ({100 * adj['at or above']:.1f}% of draws match it)"],
        [f"The Sharpe ratio over bills, before costs, of {raw['count']:,} paths that each "
         f"hold HE in {raw['held']} of {raw['quarters']} quarters, as many",
         "of each calendar quarter as the rule held. The line is the rule's own quarters"],
        "Two histograms. Left, on Yahoo's prices, the draws centre near 0.17 and the rule's "
        "line is near 0.48, in the far right tail. Right, with the gaps out, the draws centre "
        "near zero and the rule's line is near 0.21, inside the right tail.",
    )  # fmt: skip
    values = [low for r in (raw, adj) for low, _ in r["bins"]]
    span = (min(values), max(values) + raw["bin"])
    top = max(n for r in (raw, adj) for _, n in r["bins"])
    panels = columns(fig, 2, 50, fig.body_top + 24, 220, span, (0, top * 1.15), gap=40)
    for panel, r, head in zip(panels, (raw, adj), ("Yahoo's prices", "roll gaps taken out"),
                              strict=True):  # fmt: skip
        panel.grid_x([-0.4, -0.2, 0.0, 0.2, 0.4, 0.6], 1)
        panel.head(head)
        for low, n in r["bins"]:
            a, b = panel.x(low), panel.x(low + r["bin"])
            fig.bar(a, panel.y(n), b - a - 1, panel.y(0) - panel.y(n), "fneutral")
        x = panel.x(r["rule"])
        fig.line(x, panel.top, x, panel.top + panel.height, "line sc1")
        fig.text(x - 4, panel.top + 12, f"the rule {r['rule']:.2f}", "small", "end")
        panel.x_title("Sharpe ratio over bills, a year")
    entries = [("fneutral", "random quarters, same seasons"), ("fc1", "the rule's quarters")]
    fig.legend(panels[0].top + panels[0].height + 56, entries)
    fig.bottom += 40
    return fig.render()


FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (growth, season, nulls)}
