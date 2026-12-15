"""The figures of the paper on ``btc-halving-cycle`` (#2960), from its recorded results.

``scripts/halving_cycle_study.py`` writes the results. ``scripts/paper_figures.py`` registers
each figure here, so its test draws them again and fails if a file differs from the results.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from dollar_rising_half_figures import _first, _log_axis, _pct, _year  # noqa: E402
from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, columns  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "btc-halving-cycle"
CYCLE = "10s"  # the animated figure's loop
WINDOW = 18  # the rule's window, in months
# The growth figure's runs: key, line class, legend dot class, legend name, end label.
RUNS = (("rule", "line sc1", "fc1", "the rule: BTC for 18 months after a halving", "rule"),
        ("control", "line sc2", "fc2", "the control: BTC at 40% each month", "control"),
        ("btc", "line sneutral", "fneutral", "BTC bought and held", "BTC"),
        ("inverted", "line sc3", "fc3", "the inverted gate: BTC outside the window",
         "inverted"))  # fmt: skip


def cycle(lines: list[dict]) -> str:  # long-function: one animated figure, its text first
    """Figure 1, animated: each month's BTC return by the months since the last halving.

    Each cycle's months appear in turn, and a counter names the halving. Then the mean of
    each six-month bin appears as a step. The last frame shows every month and the steps.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    months = [x for x in lines if x["experiment"] == "month"]
    sp = _first(lines, "split", span="all")
    prof = _first(lines, "profile")
    fig = Figure(
        [f"In the {sp['n_fell']} months up to 18 after a halving, BTC returned "
         f"{_pct(sp['mean_fell'])} a month on average.",
         f"In the {sp['n_rose']} other months, {_pct(sp['mean_rose'])}. The medians are "
         f"{_pct(sp['median_fell'])} and {_pct(sp['median_rose'])}"],
        ["Each month's return on BTC-USD, net of costs, by the whole months since the last "
         "halving, on a log scale of growth.",
         "Shaded: the rule's window. Steps: each six-month bin's mean. Colours: the halving "
         "that the month follows"],
        f"{len(months)} dots over the months 0 to 47 since a halving, on a log scale from −40% "
        "to +80%. The shaded window covers months 0 to 17. Most dots in it are above zero, and "
        "the steps there are near +8% to +15% a month. From month 18 to 29 the steps fall "
        "below zero, and then rise to between +5% and +10%.",
    )  # fmt: skip
    lo, hi = math.log10(0.58), math.log10(1.9)
    (panel,) = columns(fig, 1, 60, fig.body_top + 24, 300, (-1, 48), (lo, hi),
                       right=30)  # fmt: skip
    fig.shaded([(panel.x(-0.5), panel.top), (panel.x(WINDOW - 0.5), panel.top),
                (panel.x(WINDOW - 0.5), panel.top + panel.height),
                (panel.x(-0.5), panel.top + panel.height)], "fwash", 0.6)  # fmt: skip
    ticks = [-0.4, -0.2, 0.0, 0.2, 0.4, 0.8]
    panel.grid_y([math.log10(1 + t) for t in ticks], labels=False)
    for t in ticks:
        fig.text(panel.left - 7, panel.y(math.log10(1 + t)) + 4, "0%" if t == 0 else _pct(t),
                 "small", "end")  # fmt: skip
    panel.grid_x([0, 6, 12, 18, 24, 30, 36, 42, 48], 0)
    panel.head("BTC-USD's return in the month, log scale of growth")
    panel.horizontal(0.0, "dip")
    halvings = sorted({m["halving"] for m in months})
    classes = ("fneutral", "fc1", "fc2", "fc3")
    starts = [70.0 * k / len(halvings) for k in range(len(halvings))]
    styles = [reveal(f"hc{k}", at, CYCLE) for k, at in enumerate(starts)]
    for k, h in enumerate(halvings):
        fig.marks.append(f'<g class="hc{k}">')
        for m in (m for m in months if m["halving"] == h):
            x = panel.x(m["since"] + (k - 1.5) * 0.15)
            fig.dot(x, panel.y(math.log10(1 + m["returns"]["btc"])), 3.5, f"{classes[k]} ring")
        fig.marks.append("</g>")
    styles.append(reveal("hmean", 76.0, CYCLE))
    fig.marks.append('<g class="hmean">')
    for row in prof["rows"]:
        y = panel.y(math.log10(1 + row["mean"]))
        fig.line(panel.x(row["from"] - 0.5), y, panel.x(row["to"] + 0.5), y, "line sneutral")
    fig.marks.append("</g>")
    panel.x_title("whole months since the last halving")
    below = panel.top + panel.height
    for (cls, css), h in zip(counter("hk", starts, CYCLE), halvings, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left, below + 52, f"up to the cycle of the halving of {h}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.legend(below + 78, [(c, f"after the halving of {h[:4]}")
                            for c, h in zip(classes, halvings, strict=True)])  # fmt: skip
    fig.bottom += 72
    return fig.render()


def growth(lines: list[dict]) -> str:
    """Figure 2: the growth of 1 in the rule, the control, BTC and the inverted gate.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    curves = _first(lines, "curves")
    end = {k: curves[k][-1][1] for k, *_ in RUNS}
    fig = Figure(
        [f"At the same mean size, the rule ends at {end['rule']:.0f} times its start and the "
         f"control at {end['control']:.0f}.",
         f"BTC bought and held ends at {end['btc']:.0f}, and BTC outside the window at "
         f"{end['inverted']:.2f}"],
        ["The growth of 1, net of costs, before tax, each week, on a log scale. The control "
         "holds BTC-USD at the rule's",
         "mean exposure each month, with no gate. The inverted gate holds BTC-USD only "
         "outside the rule's window"],
        "Four lines on a log scale from August 2015 to December 2026. The rule's line climbs "
        "in steps in 2016 to 2017, 2020 to 2021 and 2024 to 2025, and stays flat between them. "
        "BTC's line ends near the rule's, after deep falls in 2018, 2022 and 2026. The "
        "control's line ends far lower, and the inverted gate's ends near 1.",
    )  # fmt: skip
    (panel,) = columns(fig, 1, 50, fig.body_top + 24, 300, (2015.5, 2027.0),
                       (math.log10(0.3), math.log10(600)), right=120)  # fmt: skip
    _log_axis(panel, [0.3, 1, 3, 10, 30, 100, 300])
    panel.grid_x(list(range(2016, 2027, 2)), 0)
    panel.head("growth of 1, log scale")
    for key, line, *_ in RUNS:
        rows = curves[key]
        panel.curve([_year(r[0]) for r in rows], [math.log10(r[1]) for r in rows], line)
    last_y = -1e9
    for value, key in sorted(((math.log10(end[k]), k) for k, *_ in RUNS), reverse=True):
        y = max(panel.y(value) + 4, last_y + 13)
        label = next(r[4] for r in RUNS if r[0] == key)
        fig.text(panel.x(2027.0) + 6, y, f"{label} {end[key]:.3g}", "small")
        last_y = y
    below = panel.top + panel.height
    fig.legend(below + 40, [(r[2], r[3]) for r in RUNS[:2]])
    fig.legend(below + 60, [(r[2], r[3]) for r in RUNS[2:]])
    fig.bottom += 40
    return fig.render()


def shifts(lines: list[dict]) -> str:  # long-function: one figure, its text first
    """Figure 3: the Sharpe ratio of the rule's window shifted in time, and of random gates.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    pl = _first(lines, "placebo")
    shifted = pl["shifted_values"]
    rule, share = pl["sharpe"], pl["shifted"]["share_at_or_above"]
    n = len(shifted) + 1
    values = [rule, *shifted]
    fig = Figure(
        ["Shifted in time, the window keeps its Sharpe ratio only near the halvings' phase:",
         f"{share:.0%} of {len(shifted)} shifts reach the rule's {rule:.2f}, and "
         f"{pl['sharpes']['share_at_or_above']:.1%} of {pl['draws']:,} random gates do"],
        ["Line: the Sharpe ratio over bills, net of costs, of the rule's months in the market "
         "shifted by 0 to",
         f"{n - 1} months, wrapping round the record. Band: the middle 90% of the random "
         "gates. Dot: the rule"],
        f"A line over shifts of 0 to {n - 1} months that rises and falls about every four "
        f"years, from near −0.3 to near 1.4. Its peaks are near shifts of 0, about 45, about "
        f"90 and about 135 months. A band from {pl['sharpes']['p05']:.2f} to "
        f"{pl['sharpes']['p95']:.2f} marks the random gates.",
    )  # fmt: skip
    (panel,) = columns(fig, 1, 60, fig.body_top + 24, 240, (0, n), (-0.5, 1.6),
                       right=40)  # fmt: skip
    lo_y, hi_y = panel.y(pl["sharpes"]["p05"]), panel.y(pl["sharpes"]["p95"])
    fig.shaded([(panel.left, hi_y), (panel.left + panel.width, hi_y),
                (panel.left + panel.width, lo_y), (panel.left, lo_y)], "fc2", 0.18)  # fmt: skip
    panel.grid_x([0, 24, 48, 72, 96, 120], 0)
    panel.grid_y([-0.5, 0.0, 0.5, 1.0, 1.5], 1)
    panel.head("Sharpe ratio over bills, net of costs")
    panel.horizontal(rule, "line sneutral")
    panel.curve(list(range(n)), values, "line sc1")
    fig.dot(panel.x(0), panel.y(rule), 5, "fc1 ring")
    fig.text(panel.x(2), panel.y(rule) - 8, f"the rule {rule:.2f}", "small")
    panel.x_title("shift of the window, in months")
    fig.bottom += 30
    return fig.render()


def windows(lines: list[dict]) -> str:
    """Figure 4: the Sharpe ratio of each window, and of a flat size at its mean exposure.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = sorted((x for x in lines if x["experiment"] == "window"), key=lambda x: x["months"])
    beat = [r["months"] for r in rows if r["excess_sharpe"] > r["flat_sharpe"]]
    fig = Figure(
        ["Of the windows from 6 to 36 months, only those of "
         + " and ".join(str(b) for b in beat) + " months beat a flat",
         "book of BTC at the same mean size, and 18 months, the rule's, is the peak"],
        ["The Sharpe ratio over bills, net of costs, of BTC-USD held for the given months "
         "after each halving,",
         "and of BTC-USD at that run's mean size each month, with no gate. The rule is 18 "
         "months. Not trials"],
        "Two lines over the window, from 6 to 36 months. The gated line rises from about 0.65 "
        "at 6 months to a peak near 1.19 at 18 months, then falls to about 0.64 at 30 months "
        "and 0.82 at 36. The flat line stays near 0.97 throughout.",
    )  # fmt: skip
    (panel,) = columns(fig, 1, 60, fig.body_top + 24, 240, (4, 38), (0.5, 1.3),
                       right=60)  # fmt: skip
    panel.grid_x([6, 12, 18, 24, 30, 36], 0)
    panel.grid_y([0.5, 0.7, 0.9, 1.1, 1.3], 1)
    panel.head("Sharpe ratio over bills")
    xs = [r["months"] for r in rows]
    panel.curve(xs, [r["excess_sharpe"] for r in rows], "line sc1")
    panel.curve(xs, [r["flat_sharpe"] for r in rows], "line sc2")
    for r in rows:
        fig.dot(panel.x(r["months"]), panel.y(r["excess_sharpe"]),
                4.5 if r["registered"] else 3, "fc1 ring")  # fmt: skip
        fig.dot(panel.x(r["months"]), panel.y(r["flat_sharpe"]), 3, "fc2 ring")
    panel.x_title("months in the market after each halving")
    below = panel.top + panel.height
    fig.legend(below + 50, [("fc1", "gated"), ("fc2", "flat at the same mean size")])
    fig.bottom += 40
    return fig.render()


FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (cycle, growth, shifts, windows)}
