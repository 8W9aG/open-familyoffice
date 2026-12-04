"""The figures of the paper on ``crypto-mayer-multiple`` (#2011), from its recorded results.

``scripts/mayer_multiple_study.py`` writes the results. ``scripts/paper_figures.py``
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

PAPER = Path(__file__).resolve().parents[1] / "papers" / "crypto-mayer-multiple"
CYCLE = "10s"  # the animated figure's loop
COINS = (("BTC-USD", "c1", "bitcoin"), ("ETH-USD", "c2", "ether"))  # key, colour, name
# The growth figure's runs: key, line class, name in the legend, end label.
RUNS = (("rule", "line sc1", "fc1", "the rule"),
        ("no-cap", "line sc2", "fc2", "the rule with no cap"),
        ("equal-quarterly", "line sc3", "fc3", "50/50, reset each quarter"),
        ("equal-daily", "line sneutral", "fneutral",
         "the harness's 1/N, reset each day"))  # fmt: skip
STEPS = {"rule": ("the cap", "rule over no cap"),
         "no-cap": ("the 200-day warm-up", "no cap over 50/50 quarterly"),
         "equal-quarterly": ("a quarterly reset", "50/50 quarterly over 1/N daily")}  # fmt: skip
ENDS = {
    "rule": "rule",
    "no-cap": "no cap",
    "equal-quarterly": "50/50 quarterly",
    "equal-daily": "1/N daily",
}  # each growth line's end label


def _year(day: str) -> float:
    """A day as a decimal year, for an x axis.

    Args:
        day: The day, as "YYYY-MM-DD".

    Returns:
        The year plus the share of it that has passed.
    """
    d = date.fromisoformat(day)
    return d.year + (d.timetuple().tm_yday - 0.5) / 365.25


def _first(lines: list[dict], kind: str) -> dict:
    """The first line of one experiment.

    Args:
        lines: The paper's results.
        kind: The experiment's name.

    Returns:
        The line.
    """
    return next(x for x in lines if x["experiment"] == kind)


def multiples(lines: list[dict]) -> str:  # long-function: one animated figure, its text first
    """Figure 1, animated: each coin's multiple, one year at a time, against the cap.

    Each year's stretch of both lines, and its quarter starts, appear in turn. A counter names
    the year. The last frame shows every year.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    mult = _first(lines, "multiples")
    quarters = [x for x in lines if x["experiment"] == "quarter"]
    cap = float(mult["cap"])
    closed = [(q["quarter"], t) for q in quarters for t in q["out"]]
    top_btc = max((q["multiple"]["BTC-USD"] or 0.0, q["quarter"]) for q in quarters)
    days = {k: sum(v.values()) for k, v in mult["above"].items()}
    fig = Figure(
        [f"The coins spent {days['BTC-USD'] + days['ETH-USD']} coin-days at {cap} times their "
         f"200-day mean or above, but only {len(closed)} quarter",
         f"starts, both ether's in 2017. Bitcoin's highest at a start was {top_btc[0]:.2f} "
         f"({top_btc[1]})"],
        ["Each coin's close over the mean of its last 200 daily closes, each week. Dots: the "
         "multiple that the rule reads",
         "at each quarter's first day. Rings: the quarter starts at or above the cap"],
        "Two lines of the multiple from 2016 to 2026, with a level line at 2.4. Ether's line "
        "rises to nearly 7 in June 2017, and two of its quarter-start dots there are ringed. "
        "Bitcoin's line passes 2.4 in late 2017 and early 2021, but between quarter starts. "
        "After 2018 most dots are between 0.4 and 2.2.",
    )  # fmt: skip
    (panel,) = columns(fig, 1, 50, fig.body_top + 24, 300, (2016.2, 2027.0), (0.0, 7.2),
                       right=70)  # fmt: skip
    panel.grid_y([0, 1, 2, 3, 4, 5, 6, 7], 0)
    panel.grid_x(list(range(2017, 2027, 1)), 0)
    panel.head("multiple: close over the 200-day mean")
    panel.horizontal(cap, "dip")
    fig.text(panel.x(2027.0) + 4, panel.y(cap) + 4, f"cap {cap}", "small")
    years = list(range(2016, 2027))
    starts = [70.0 * k / (len(years) - 1) for k in range(len(years))]
    styles = [reveal(f"my{k}", at, CYCLE) for k, at in enumerate(starts)]
    for k, year in enumerate(years):
        fig.marks.append(f'<g class="my{k}">')
        for key, cls, _ in COINS:
            rows = [r for r in mult[key] if r[0] >= "2016-04-01" and (int(r[0][:4]) == year
                    or (int(r[0][:4]) == year + 1 and r[0][5:] <= "01-07"))]  # fmt: skip
            if len(rows) > 1:
                panel.curve([_year(r[0]) for r in rows], [r[1] for r in rows], f"line s{cls}")
        for q in (q for q in quarters if int(q["quarter"][:4]) == year):
            for key, cls, _ in COINS:
                value = q["multiple"][key]
                if value is None:
                    continue
                x, y = panel.x(_year(q["start"])), panel.y(value)
                if (q["quarter"], key) in closed:
                    fig.dot(x, y, 7, "open sc2")
                    fig.text(x + 9, y - 6, f"{q['quarter']}: {value:.2f}", "small")
                fig.dot(x, y, 3.2, f"f{cls} ring")
        fig.marks.append("</g>")
    below = panel.top + panel.height
    for (cls, css), year in zip(counter("yr", starts, CYCLE), years, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left, below + 40, f"up to the end of {year}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.legend(below + 66, [(f"f{c}", n) for _, c, n in COINS])
    fig.bottom += 60
    return fig.render()


def _log_axis(panel: Panel, ticks: list[float]) -> None:
    """A y axis in log10 units, labelled with the plain values.

    Args:
        panel: The panel, whose y range is in log10 units.
        ticks: The values to label.
    """
    panel.grid_y([math.log10(t) for t in ticks], labels=False)
    for t in ticks:
        panel.figure.text(panel.left - 7, panel.y(math.log10(t)) + 4, f"{t:g}", "small", "end")


def growth(lines: list[dict]) -> str:
    """Figure 2: the growth of 1 in the rule, its no-cap twin and two 1/N books, log scale.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    curves = _first(lines, "curves")
    end = {k: curves[k][-1][1] for k, *_ in RUNS}
    fig = Figure(
        [f"The cap cost the rule money: it ends at {end['rule']:.0f} times its start, the same "
         f"rule with no cap at {end['no-cap']:.0f}",
         f"Both beat the harness's 1/N ({end['equal-daily']:.0f}) because they reset each "
         "quarter, not each day"],
        ["The growth of 1, net of costs, before tax, each week, on a log scale. The rule with no "
         "cap keeps the rule's",
         "200-day warm-up and quarterly reset. The two 1/N books hold each coin from its "
         "listing"],
        "Four rising lines on a log scale from April 2016 to December 2026. The lines split in "
        "2016 and 2017 and then move together. The rule with no cap ends highest, then the "
        "quarterly 50/50 book, then the rule, and the daily 1/N book ends lowest, about a third "
        "of the others.",
    )  # fmt: skip
    (panel,) = columns(fig, 1, 50, fig.body_top + 24, 300, (2016.2, 2027.0),
                       (math.log10(0.5), math.log10(2000)), right=120)  # fmt: skip
    _log_axis(panel, [1, 10, 100, 1000])
    panel.grid_x(list(range(2017, 2027, 1)), 0)
    panel.head("growth of 1, log scale")
    for key, line, _, _ in RUNS:
        rows = curves[key]
        panel.curve([_year(r[0]) for r in rows], [math.log10(r[1]) for r in rows], line)
    labels = sorted(((math.log10(end[k]), k) for k, *_ in RUNS), reverse=True)
    last_y = -1e9
    for value, key in labels:
        y = max(panel.y(value) + 4, last_y + 13)
        fig.text(panel.x(2027.0) + 6, y, f"{ENDS[key]} {end[key]:.0f}", "small")
        last_y = y
    below = panel.top + panel.height
    fig.legend(below + 40, [(f, n) for _, _, f, n in RUNS[:2]])
    fig.legend(below + 60, [(f, n) for _, _, f, n in RUNS[2:]])
    fig.bottom += 40
    return fig.render()


def attribution(lines: list[dict]) -> str:
    """Figure 3: the rule's wealth over the harness's 1/N, split into its three steps.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    att = _first(lines, "attribution")
    steps = att["steps"]
    total = math.exp(att["total_log_gap"])
    product = " × ".join(f"{s['wealth_ratio']:.2f}" for s in steps)
    fig = Figure(
        [f"The rule ends {total:.1f} times the harness's 1/N: a quarterly reset gives "
         f"{steps[2]['wealth_ratio']:.1f}, the warm-up",
         f"{steps[1]['wealth_ratio']:.2f}, and the cap "
         f"{steps[0]['wealth_ratio']:.2f}"],
        ["Each step's ratio of ending wealth, net of costs, before tax, on a log scale. The "
         "ratios multiply to the whole:",
         f"{product} = {total:.2f}"],
        "Three horizontal bars on a log scale centred on 1. The quarterly reset's bar reaches "
        "about 3.2 to the right, the warm-up's about 1.2 to the right, and the cap's bar about "
        "0.7, to the left of 1.",
    )  # fmt: skip
    (panel,) = columns(fig, 1, 230, fig.body_top + 24, 150, (math.log10(0.5), math.log10(4)),
                       (-0.5, len(steps) - 0.5), right=60)  # fmt: skip
    for t in (0.5, 1, 2, 4):
        panel.figure.line(panel.x(math.log10(t)), panel.top, panel.x(math.log10(t)),
                          panel.top + panel.height, "grid")  # fmt: skip
        fig.text(panel.x(math.log10(t)), panel.top + panel.height + 15, f"{t:g}×", "small",
                 "middle")  # fmt: skip
    panel.vertical(0.0, "dip")
    panel.head("ending wealth of the first run over the second")
    for k, s in enumerate(reversed(steps)):
        value = math.log10(s["wealth_ratio"])
        y = panel.y(k) - 14
        left, right = sorted((panel.x(0.0), panel.x(value)))
        fig.bar(left, y, right - left, 28, "fc2" if value < 0 else "fc1")
        name, pair = STEPS[s["from"]]
        fig.text(panel.left - 10, y + 12, name, "head", "end")
        fig.text(panel.left - 10, y + 26, pair, "small", "end")
        anchor, dx = ("end", -6) if value < 0 else ("start", 6)
        fig.text(panel.x(value) + dx, y + 18, f"{s['wealth_ratio']:.2f}×", "small", anchor)
    panel.x_title("ratio of ending wealth, log scale")
    fig.bottom += 20
    return fig.render()


def grid(lines: list[dict]) -> str:  # long-function: one figure, its text first
    """Figure 4: the cap's effect over each cap and window, against no cap at that window.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    cells = [x for x in lines if x["experiment"] == "grid"]
    caps = sorted({c["cap"] for c in cells})
    windows = sorted({c["window"] for c in cells})
    better = sum(c["log_gap"] > 1e-9 for c in cells)
    worse = sum(c["log_gap"] < -1e-9 for c in cells)
    fig = Figure(
        [f"Over {len(cells)} caps and windows, a cap beat no cap in {better}, lost in {worse}, "
         "and closed nothing",
         f"in {len(cells) - better - worse}: the sign turns on which few quarters it closes"],
        ["Each cell: the ending wealth of the rule with that cap and window over the same "
         "window with no cap, net of",
         "costs, before tax, and how many coin-quarters the cap closed. The registered cell is "
         "outlined. Not trials"],
        "A grid of 5 windows by 7 caps. Most cells show a ratio below 1, from 0.15 to 0.75. "
        "Four cells at caps of 2.0 to 2.6 and windows of 200 to 300 show ratios above 1, up to "
        "1.93, where the cap also closed bitcoin or ether in 2018 Q1 and 2021. Caps of 2.8 and "
        "above at short windows close nothing.",
    )  # fmt: skip
    (panel,) = columns(fig, 1, 110, fig.body_top + 30, 230, (-0.5, len(caps) - 0.5),
                       (-0.5, len(windows) - 0.5), right=30)  # fmt: skip
    width = panel.x(1) - panel.x(0)
    height = panel.y(0) - panel.y(1)
    panel.head("window (days) by cap")
    for i, cap in enumerate(caps):
        fig.text(panel.x(i), panel.top + panel.height + 15, f"{cap:g}", "small", "middle")
    for j, w in enumerate(windows):
        fig.text(panel.left - 8, panel.y(j) + 4, str(w), "small", "end")
    for c in cells:
        i, j = caps.index(c["cap"]), windows.index(c["window"])
        ratio = math.exp(c["log_gap"])
        x, y = panel.x(i) - width / 2 + 1, panel.y(j) - height / 2 + 1
        shade = "fwash" if not c["closed"] else ("fc1" if ratio > 1 else "fc2")
        strength = 0.35 if not c["closed"] else min(0.85, 0.2 + abs(math.log(ratio)))
        fig.shaded([(x, y), (x + width - 2, y), (x + width - 2, y + height - 2),
                    (x, y + height - 2)], shade, strength)  # fmt: skip
        if c["registered"]:
            fig.path([(x, y), (x + width - 2, y), (x + width - 2, y + height - 2),
                      (x, y + height - 2)], "line sneutral", close=True)  # fmt: skip
        fig.text(panel.x(i), panel.y(j) + 1, f"{ratio:.2f}×", "ink", "middle")
        fig.text(panel.x(i), panel.y(j) + 15, f"{len(c['closed'])} closed", "small", "middle")
    panel.x_title("cap on the multiple")
    fig.legend(panel.top + panel.height + 56, [("fc1", "beat no cap"), ("fc2", "lost to no cap"),
                                               ("fwash", "closed nothing")])  # fmt: skip
    fig.bottom += 40
    return fig.render()
