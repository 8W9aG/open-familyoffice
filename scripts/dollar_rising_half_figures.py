"""The figures of the paper on ``crypto-dollar-rising-half`` (#2344), from its recorded results.

``scripts/dollar_rising_half_study.py`` writes the results. ``scripts/paper_figures.py``
registers each figure here, so its test draws them again and fails if a file differs from
the results.
"""

from __future__ import annotations

import math
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel, columns  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "crypto-dollar-rising-half"
CYCLE = "10s"  # the animated figure's loop
# The growth figure's runs: key, line class, legend dot class, legend name, end label.
RUNS = (("rule", "line sc1", "fc1", "the rule", "rule"),
        ("control", "line sc2", "fc2", "the control: 74% each quarter, no gate", "control"),
        ("full", "line sc3", "fc3", "the same book at full size", "full size"),
        ("btc", "line sneutral", "fneutral", "bitcoin bought and held", "bitcoin"))  # fmt: skip
BINS = 30  # the placebo histogram's bins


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


def _pct(value: float) -> str:
    """A signed whole percentage, with a true minus sign.

    Args:
        value: The share.

    Returns:
        The text, such as "+53%" or "−6%".
    """
    return f"{value:+.0%}".replace("-", "−")


def _log_axis(panel: Panel, ticks: list[float], fmt: str = "{:g}") -> None:
    """A y axis in log10 units, labelled with the plain values.

    Args:
        panel: The panel, whose y range is in log10 units.
        ticks: The values to label.
        fmt: The labels' format.
    """
    panel.grid_y([math.log10(t) for t in ticks], labels=False)
    for t in ticks:
        panel.figure.text(panel.left - 7, panel.y(math.log10(t)) + 4, fmt.format(t), "small",
                          "end")  # fmt: skip


def quarters(lines: list[dict]) -> str:  # long-function: one animated figure, its text first
    """Figure 1, animated: each quarter's full-size return, by the gate's state, year by year.

    Each year's quarters appear in turn, and a counter names the year. Then the mean of each
    state appears as a level line. The last frame shows every quarter and both means.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = [x for x in lines if x["experiment"] == "quarter"]
    sp = _first(lines, "split", span="all")
    fig = Figure(
        [f"In the {sp['n_fell']} quarters after the dollar fell, the coins returned "
         f"{_pct(sp['mean_fell'])} on average. In the {sp['n_rose']}",
         f"after it rose, {_pct(sp['mean_rose'])}. The medians are "
         f"{_pct(sp['median_fell'])} and {_pct(sp['median_rose'])}"],
        ["Each quarter's return on the rule's book of BTC and ETH at full size, net of costs, "
         "on a log scale of growth.",
         "Filled dots: after the dollar fell (the rule held full size). Rings: after it rose "
         "(half size). Lines: each group's mean"],
        f"Forty-five dots from late 2015 to late 2026 on a log scale from −70% to +300%. "
        f"Filled dots, after the dollar fell, sit mostly above zero. Rings, after the dollar "
        f"rose, are spread on both sides of zero, with one ring at +261% in early 2017. Two "
        f"level lines give the means: {_pct(sp['mean_fell'])} for the filled dots and "
        f"{_pct(sp['mean_rose'])} for the rings.",
    )  # fmt: skip
    lo, hi = math.log10(0.3), math.log10(4.2)
    (panel,) = columns(fig, 1, 60, fig.body_top + 24, 300, (2015.6, 2027.2), (lo, hi),
                       right=115)  # fmt: skip
    ticks = [-0.6, -0.4, 0.0, 0.5, 1.0, 2.0, 3.0]
    panel.grid_y([math.log10(1 + t) for t in ticks], labels=False)
    for t in ticks:
        label = "0%" if t == 0 else _pct(t)
        fig.text(panel.left - 7, panel.y(math.log10(1 + t)) + 4, label, "small", "end")
    panel.grid_x(list(range(2016, 2027, 2)), 0)
    panel.head("quarter's return at full size, log scale of growth")
    panel.horizontal(0.0, "dip")
    years = sorted({int(r["quarter"][:4]) for r in rows})
    starts = [70.0 * k / len(years) for k in range(len(years))]
    styles = [reveal(f"qy{k}", at, CYCLE) for k, at in enumerate(starts)]
    for k, year in enumerate(years):
        fig.marks.append(f'<g class="qy{k}">')
        for r in (r for r in rows if int(r["quarter"][:4]) == year):
            x = panel.x(_year(r["start"]) + 0.125)
            y = panel.y(math.log10(1 + r["returns"]["full"]))
            if r["rose"]:
                fig.dot(x, y, 4.5, "open sc2")
            else:
                fig.dot(x, y, 4.0, "fc1")
        fig.marks.append("</g>")
    styles.append(reveal("qmean", 76.0, CYCLE))
    fig.marks.append('<g class="qmean">')
    for key, cls, name in (("mean_fell", "line sc1", "after a fall"),
                           ("mean_rose", "line sc2", "after a rise")):  # fmt: skip
        y = panel.y(math.log10(1 + sp[key]))
        fig.line(panel.left, y, panel.left + panel.width, y, cls)
        fig.text(panel.left + panel.width + 6, y + 4, f"{name} {_pct(sp[key])}", "small")
    fig.marks.append("</g>")
    below = panel.top + panel.height
    for (cls, css), year in zip(counter("qc", starts, CYCLE), years, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left, below + 40, f"up to the end of {year}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.legend(below + 66, [("fc1", "after the dollar fell: full size"),
                            ("fc2", "after the dollar rose: half size")])  # fmt: skip
    fig.bottom += 60
    return fig.render()


def growth(lines: list[dict]) -> str:
    """Figure 2: the growth of 1 in the rule, the control, the full-size book and bitcoin.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    curves = _first(lines, "curves")
    end = {k: curves[k][-1][1] for k, *_ in RUNS}
    fig = Figure(
        [f"At the same mean size, the gate ends at {end['rule']:.0f} times its start and the "
         f"control at {end['control']:.0f}.",
         f"The same book at full size ends at {end['full']:.0f}, and bitcoin at "
         f"{end['btc']:.0f}"],
        ["The growth of 1, net of costs, before tax, each week, on a log scale. The control "
         "holds the rule's book at the",
         "rule's mean exposure each quarter, with no gate. The full-size book holds it at 100%"],
        "Four rising lines on a log scale from October 2015 to December 2026. The rule's line "
        "pulls away from the control's in 2017 and 2018, and again from 2022. The full-size "
        "book's line ends between them, and bitcoin's ends lowest.",
    )  # fmt: skip
    (panel,) = columns(fig, 1, 50, fig.body_top + 24, 300, (2015.7, 2027.0),
                       (math.log10(0.5), math.log10(3000)), right=120)  # fmt: skip
    _log_axis(panel, [1, 10, 100, 1000])
    panel.grid_x(list(range(2016, 2027, 2)), 0)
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
    fig.legend(below + 40, [(r[2], r[3]) for r in RUNS[:2]])
    fig.legend(below + 60, [(r[2], r[3]) for r in RUNS[2:]])
    fig.bottom += 40
    return fig.render()


def placebo(lines: list[dict]) -> str:  # long-function: one figure, its text first
    """Figure 3: the rule's Sharpe ratio among random gates and gates shifted in time.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    pl = _first(lines, "placebo")
    values = [v[0] for v in pl["values"]]
    shifted = pl["shifted_values"]
    share, rule = pl["sharpes"]["share_at_or_above"], pl["sharpe"]
    lo = math.floor(min(values + shifted) * 10) / 10
    hi = max(math.ceil(max(values + shifted + [rule]) * 10) / 10, rule + 0.1)
    width = (hi - lo) / BINS
    counts = [0] * BINS
    for v in values:
        counts[min(BINS - 1, int((v - lo) / width))] += 1
    top = max(counts)
    fig = Figure(
        [f"Of {pl['draws']:,} random gates with the same count of half-size quarters, "
         f"{share:.1%} reach the rule's",
         f"Sharpe ratio of {rule:.2f}. None of the {len(shifted)} gates shifted in time "
         "reaches it" if pl["shifted"]["share_at_or_above"] == 0 else
         f"Sharpe ratio of {rule:.2f}, and {pl['shifted']['share_at_or_above']:.0%} of the "
         f"{len(shifted)} gates shifted in time"],
        ["Bars: the Sharpe ratio over bills, net of costs, of the rule's book with its half-size "
         "quarters in a random order.",
         "Ticks below: the same with the rule's own gate shifted by 1 to 44 quarters. Line: "
         "the rule"],
        f"A histogram of {pl['draws']:,} Sharpe ratios, centred near "
        f"{pl['sharpes']['p50']:.2f}, from about {lo:.1f} to {hi:.1f}. A vertical line at "
        f"{rule:.2f} marks the rule, at the right tail. A row of {len(shifted)} ticks under the "
        "axis marks the shifted gates, all to the left of the line.",
    )  # fmt: skip
    (panel,) = columns(fig, 1, 60, fig.body_top + 24, 240, (lo, hi), (0, top * 1.1),
                       right=40)  # fmt: skip
    panel.grid_x([round(lo + k * 0.1, 1) for k in range(int(round((hi - lo) / 0.1)) + 1)
                  if k % 2 == 0], 1)  # fmt: skip
    panel.grid_y([0, top // 2, top], 0)
    panel.head("random gates in each bin")
    for k, c in enumerate(counts):
        if c:
            x0, x1 = panel.x(lo + k * width), panel.x(lo + (k + 1) * width)
            fig.bar(x0 + 0.5, panel.y(c), x1 - x0 - 1, panel.y(0) - panel.y(c), "fc2")
    base = panel.top + panel.height + 28
    for v in shifted:
        fig.line(panel.x(v), base - 6, panel.x(v), base + 6, "line sneutral")
    fig.text(panel.left - 7, base + 4, "shifted", "small", "end")
    fig.line(panel.x(rule), panel.top, panel.x(rule), base + 8, "line sc1")
    fig.text(panel.x(rule) - 6, panel.top + 14, f"the rule {rule:.2f}", "small", "end")
    fig.text(panel.x((lo + hi) / 2), base + 30, "Sharpe ratio over bills, net of costs", "small",
             "middle")  # fmt: skip
    fig.bottom += 50
    return fig.render()


def sizes(lines: list[dict]) -> str:
    """Figure 4: the Sharpe ratio of the gate and of a flat size, over the size after a rise.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = sorted((x for x in lines if x["experiment"] == "size"), key=lambda x: x["low"])
    gaps = [r["excess_sharpe"] - r["flat_sharpe"] for r in rows if r["low"] < 1.0]
    fig = Figure(
        ["At each size below full, the gate's Sharpe ratio is above that of a flat book",
         f"of the same mean size, by {min(gaps):.2f} to {max(gaps):.2f}"],
        ["The Sharpe ratio over bills, net of costs, of the rule's book with the given size "
         "after a rise of the dollar,",
         "and of the same book at its mean size each quarter, with no gate. A size of 0 is the "
         "parent; 0.5 is the rule. Not trials"],
        "Two lines over the size after a rise, from 0 to 1. The gated line falls from about "
        "1.35 at 0 and 1.39 at 0.25 to 1.10 at 1. The flat line stays near 1.10 to 1.17. The "
        "two meet at a size of 1, where there is no gate.",
    )  # fmt: skip
    (panel,) = columns(fig, 1, 60, fig.body_top + 24, 240, (-0.05, 1.05), (1.0, 1.45),
                       right=60)  # fmt: skip
    panel.grid_x([0.0, 0.25, 0.5, 0.75, 1.0], 2)
    panel.grid_y([1.0, 1.1, 1.2, 1.3, 1.4], 1)
    panel.head("Sharpe ratio over bills")
    xs = [r["low"] for r in rows]
    panel.curve(xs, [r["excess_sharpe"] for r in rows], "line sc1")
    panel.curve(xs, [r["flat_sharpe"] for r in rows], "line sc2")
    for r in rows:
        fig.dot(panel.x(r["low"]), panel.y(r["excess_sharpe"]), 4.5 if r["registered"] else 3,
                "fc1 ring")  # fmt: skip
        fig.dot(panel.x(r["low"]), panel.y(r["flat_sharpe"]), 3, "fc2 ring")
    panel.x_title("size after the dollar rose")
    below = panel.top + panel.height
    fig.legend(below + 50, [("fc1", "gated"), ("fc2", "flat at the same mean size")])
    fig.bottom += 40
    return fig.render()


FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (quarters, growth, placebo, sizes)}
