"""The figures of the paper on ``gold-real-yield-shock-exit`` (#2659), from its recorded results.

``scripts/gold_shock_study.py`` writes the results. ``scripts/paper_figures.py`` registers
each figure here, so its test draws them again and fails if a file differs from the results.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel, columns  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "gold-real-yield-shock-exit"
CYCLE = "9s"  # the animated figure's loop
# The years at which Figure 1's animation adds the next part of the line. Each part ends
# after one cluster of spells, so each step adds one cluster's gain or loss.
STEPS = (2004, 2009, 2011, 2014, 2021, 2023, 2027)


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
    for (cls, css), label in zip(counter("gc", starts, CYCLE), labels, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(x, y, f"showing: {label}", "head")
        fig.marks.append("</g>")
    return styles


def ratio(lines: list[dict]) -> str:
    """Figure 1, animated: the rule's wealth over GLD's, built up one cluster of spells at a time.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    months = [r for r in lines if r["kind"] == "path"]
    xs = [_year(m["month"]) for m in months]
    ys = [m["rule"] / m["gld"] for m in months]
    fig = Figure(
        [f"The rule ends {100 * (ys[-1] - 1):.0f}% ahead of GLD, and the line moves only in "
         "the nine spells out of gold"],
        ["The rule's wealth over GLD's at each month end, before tax, net of costs. Each "
         "mark under the line is a spell",
         "in bills. The line is flat between spells, except for the small cost of each "
         "trade"],
        "A line that starts at 1 in late 2004 and is flat to late 2008, where it jumps to "
        "about 1.13. It rises again in 2013 in three steps, falls a little in March 2020, "
        "rises in 2022, and ends near 1.35 in late 2026.",
    )  # fmt: skip
    (panel,) = columns(fig, 1, 60, fig.body_top + 24, 260, (2004.5, 2027.2), (0.95, 1.45),
                       right=40)  # fmt: skip
    panel.grid_y([1.0, 1.1, 1.2, 1.3, 1.4], 1)
    panel.grid_x([2005, 2008, 2011, 2014, 2017, 2020, 2023, 2026], 0)
    panel.head("the rule's wealth over GLD's")
    panel.horizontal(1.0, "dip")
    bottom = panel.top + panel.height
    for x in (panel.x(_year(r["start"][:7])) for r in lines if r["kind"] == "spell"):
        fig.line(x, bottom - 4, x, bottom - 16, "line sc1")
    starts = [100 * k / (len(STEPS) - 1) * 0.8 for k in range(len(STEPS) - 1)]
    styles = [reveal(f"g{k}", at, CYCLE) for k, at in enumerate(starts)]
    for k, (low, high) in enumerate(zip(STEPS, STEPS[1:], strict=False)):
        # Each part starts at the last month of the part before, so the line has no gap.
        idx = [i for i, x in enumerate(xs) if low <= x < high]
        idx = ([idx[0] - 1] if idx[0] else []) + idx
        fig.marks.append(f'<g class="g{k}">')
        panel.curve([xs[i] for i in idx], [ys[i] for i in idx], "line sc1")
        if high == STEPS[-1]:
            fig.text(panel.x(xs[-1]) + 4, panel.y(ys[-1]) - 6, f"{ys[-1]:.2f}", "small")
        fig.marks.append("</g>")
    styles += _steps(fig, panel.left, bottom + 40, starts)
    fig.motion = "".join(styles)
    fig.legend(bottom + 64, [("fc1", "the rule over GLD; ticks: the start of each spell")])
    fig.bottom += 60
    return fig.render()


def spells(lines: list[dict]) -> str:
    """Figure 2: GLD's return and the rule's in each spell out of gold.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = [r for r in lines if r["kind"] == "spell"]
    falls = sum(r["gld"] < 0 for r in rows)
    fig = Figure(
        [f"GLD fell in {falls} of the {len(rows)} spells out of gold, by "
         f"{-100 * min(r['gld'] for r in rows):.1f}% at most, in October 2008"],
        ["The return over each spell of GLD and of the rule, net of costs, before tax. The "
         "rule's return includes",
         "the days of each switch, on which it still held, or already held, GLD"],
        "Nine pairs of bars, one per spell. GLD's bar is below zero in seven spells, most "
        "in October 2008 and in June to September 2013. The rule's bar is near zero in most "
        "spells. In March 2020 GLD rose and the rule lost.",
    )  # fmt: skip
    (panel,) = columns(fig, 1, 60, fig.body_top + 24, 240, (-0.5, len(rows) - 0.5), (-16, 4))
    panel.grid_y([-15, -10, -5, 0], 0)
    panel.horizontal(0, "dip")
    panel.head("% over the spell")
    width = 0.36
    for x, r in enumerate(rows):
        fig.text(panel.x(x), panel.top + panel.height + 15, r["start"][:7], "small", "middle")
        fig.text(panel.x(x), panel.top + panel.height + 28, f"{r['days']} days", "small",
                 "middle")  # fmt: skip
        for k, (key, cls) in enumerate((("gld", "c2"), ("rule", "c1"))):
            left = panel.x(x + (k - 1) * width)
            value = 100 * r[key]
            fig.bar(left, panel.y(max(value, 0)), panel.x(width) - panel.x(0) - 2,
                    abs(panel.y(value) - panel.y(0)), f"f{cls}")  # fmt: skip
            fig.text(left + (panel.x(width) - panel.x(0)) / 2,
                     panel.y(value) + (11 if value < 0 else -4), f"{value:+.1f}", "small",
                     "middle")  # fmt: skip
    fig.legend(panel.top + panel.height + 52, [("fc2", "GLD"), ("fc1", "the rule, net")])
    fig.bottom += 40
    return fig.render()


def _leave_out(fig: Figure, bars: Panel, lines: list[dict]) -> None:
    """Draw Figure 3's right panel: the edge left when spells go back in gold.

    Args:
        fig: The figure.
        bars: The panel.
        lines: The paper's results.
    """
    names = {"none": "recorded", "2008": "2008", "2013": "2013", "2022": "2022",
             "2008 and 2013": "2008, 2013"}  # fmt: skip
    left_out = [r for r in lines if r["kind"] == "leave out" and r["spells"] in names]
    step = (bars.x(0.14) - bars.x(-0.12)) / len(left_out)
    scale = 0.1 / (0.9 * bars.height)  # a difference of 0.1 is 90% of the panel's height
    base = bars.top + bars.height
    for k, r in enumerate(left_out):
        left = bars.left + k * step + 6
        height = r["difference"] / scale
        fig.bar(left, base - height, step - 12, height, "fc1")
        fig.text(left + (step - 12) / 2, base - height - 4, f"{r['difference']:+.3f}", "small",
                 "middle")  # fmt: skip
        fig.text(left + (step - 12) / 2, base + 14, names[r["spells"]], "small", "middle")
    fig.text(bars.left, bars.top - 8, "Sharpe ratio less GLD's, net", "head")
    bars.x_title("spells put back in gold")


def tests(lines: list[dict]) -> str:
    """Figure 3: random spells against the rule's, and the edge left when spells go back in gold.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    t = next(r for r in lines if r["kind"] == "timing")
    fig = Figure(
        [f"Spells placed at random match the rule in {100 * t['at or above']:.2f}% of "
         "draws, but with 2008 and 2013",
         "back in gold the rule's edge over GLD is near zero"],
        [f"Left: the Sharpe ratio less GLD's, before costs, of {t['draws']:,} paths that "
         "hold bills in spells of the rule's lengths,",
         "placed at random; the line is the rule's own spells. Right: the rule's Sharpe "
         "ratio less GLD's, net of costs, as recorded",
         "and with the named spells' days given GLD's returns"],
        "Left, a histogram centred just below zero, with the rule's line far in its right "
        "tail. Right, five bars: about 0.085 as recorded, about 0.05 with 2008 or 2013 put "
        "back, 0.06 with 2022, and near 0.01 with both 2008 and 2013.",
    )  # fmt: skip
    top = max(n for _, n in t["bins"])
    hist, bars = columns(fig, 2, 50, fig.body_top + 24, 220, (-0.12, 0.14), (0, top * 1.1),
                         gap=40)  # fmt: skip
    hist.grid_x([-0.1, 0.0, 0.1], 1)
    hist.head(f"{t['spells']} spells, {t['days out']} days in bills")
    for low, n in t["bins"]:
        left, right = hist.x(low), hist.x(low + t["bin"])
        fig.bar(left, hist.y(n), right - left - 1, hist.y(0) - hist.y(n), "fneutral")
    x = hist.x(t["rule, no costs"])
    fig.line(x, hist.top, x, hist.top + hist.height, "line sc1")
    fig.text(x - 4, hist.top + 12, f"the rule {t['rule, no costs']:+.3f}", "small", "end")
    hist.x_title("Sharpe ratio less GLD's, a year")
    _leave_out(fig, bars, lines)
    fig.legend(hist.top + hist.height + 56,
               [("fneutral", "random spells"), ("fc1", "the rule's spells")])  # fmt: skip
    fig.bottom += 40
    return fig.render()


FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (ratio, spells, tests)}
