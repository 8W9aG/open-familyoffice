"""The figures of the paper on the commodity, trend and relegation pool (#3766).

``scripts/relegation_pool_study.py`` writes ``results.jsonl``.
``scripts/unit_paper_figures.py`` registers each figure here, so ``tests/test_paper_figures.py``
redraws them and fails if stale.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402
from past_risk_figures import _month, _rows  # noqa: E402

INDEX = "commodity-futures-equal-weight-index"
TREND = "time-series-momentum-futures-slots"
PLATINUM = "platinum-cheap-against-gold"
BETS = "football-relegation-sensitive-games"
CORE = f"{TREND}+{PLATINUM}"
LABEL = {INDEX: "commodity index", TREND: "trend", PLATINUM: "platinum", BETS: "relegation bets"}
COLOUR = {INDEX: "neutral", TREND: "c2", PLATINUM: "c3", BETS: "c1"}  # each member's
PAPER = (
    Path(__file__).resolve().parents[1]
    / "papers"
    / "futures-monthly-commodity-trend-relegation-pool"
)
CYCLE = "12s"  # the loop of Figure 4's build-up
STAGES = ("2002-01", "2007-01", "2012-01", "2016-01", "2021-07", "2027-01")  # each stage's end
MIXES = (
    ((TREND, PLATINUM), "trend + platinum"),
    ((TREND,), "trend alone"),
    ((INDEX, TREND, PLATINUM), "without the bets"),
    ((TREND, PLATINUM, BETS), "without the index"),
    ((), "all four: the portfolio"),
    ((INDEX, TREND, BETS), "without platinum"),
    ((INDEX, PLATINUM, BETS), "without trend"),
    ((INDEX, BETS), "index + bets: the two drawn"),
)


def wealth(lines: list[dict]) -> str:  # long-function: two panels, growth and fall from peak
    """Figure 1: growth of 1 and fall from the peak, of the pool, its best pair and bills.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    months = _rows(lines, "path")
    end = months[-1]
    series = (
        ("pool", "line sc1", "fc1", "the pool of four"),
        (CORE, "line sc2", "fc2", "trend and platinum alone"),
        ("bills", "line sneutral", "fneutral", "bills"),
    )
    deep = {k: -min(m[f"{k} fall"] for m in months) * 100 for k in ("pool", CORE)}
    fig = Figure(
        [
            f"The pool of four grew 1 to {end['pool']:.2f}, and two of its members alone to "
            f"{end[CORE]:.2f},",
            f"with a worst month-end fall of {deep['pool']:.0f}% against {deep[CORE]:.0f}%",
        ],
        [
            "Month-end growth of 1 on a log scale (top) and fall from peak in percent (bottom), "
            "net of costs and before UK tax,",
            "November 1997 to December 2026. The pair was picked after the result was known.",
        ],
        f"Two stacked line charts. Wealth ends at {end['pool']:.2f} for the pool, "
        f"{end[CORE]:.2f} for trend and platinum alone and {end['bills']:.2f} in bills. The "
        f"largest month-end falls are {deep['pool']:.1f}% and {deep[CORE]:.1f}%.",
    )
    xs = [_month(m["month"]) / 12 for m in months]
    across = (xs[0] - 0.3, xs[-1] + 0.3)
    ceiling = math.log10(max(max(m["pool"], m[CORE]) for m in months) * 1.08)
    top = Panel(fig, (64, fig.body_top + 22, 600, 175), across, (-0.02, ceiling))
    low = Panel(fig, (64, top.top + top.height + 44, 600, 100), across, (-16, 1))
    for panel in (top, low):
        panel.grid_x([2000, 2005, 2010, 2015, 2020, 2025], 0)
    for tick in (1, 1.5, 2, 3):
        y = top.y(math.log10(tick))
        fig.line(top.left, y, top.left + top.width, y, "grid")
        fig.text(top.left - 7, y + 4, f"{tick:g}", "small", "end")
    top.head("growth of 1 (log scale)")
    low.grid_y([-15, -10, -5, 0], 0)
    low.head("fall from peak, %")
    # Bills never fall, so they have no line in the lower panel.
    for key, cls, _, _ in series:
        top.curve(xs, [math.log10(m[key]) for m in months], cls)
        if key != "bills":
            low.curve(xs, [m[f"{key} fall"] * 100 for m in months], cls)
    below = low.top + low.height
    fig.legend(below + 46, [(c, n) for _, _, c, n in series])
    fig.bottom = below + 66
    return fig.render()


def gap(lines: list[dict]) -> str:
    """Figure 2: the steps from the thesis's Sharpe ratio down to the pool's.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    row = _rows(lines, "gap", span="full")[0]
    steps = (
        ("ratios", "the members' own ratios"),
        ("volatilities", "unequal risk"),
        ("correlations", "correlations, taken as 0"),
    )
    parts, start, stop = row["parts"], row["expected"], row["result"]
    share = parts["correlations"] / (stop - start) * 100
    fig = Figure(
        [
            f"Correlations that the thesis took as zero give {share:.0f}% of the gap between",
            f"the expected Sharpe ratio, {start:.3f}, and the pool's {stop:.3f}",
        ],
        [
            "The daily Sharpe ratio over bills, full run. Each step swaps one of the thesis's "
            "assumptions for what the pool held,",
            "as the mean over the six orders in which the three can be swapped.",
        ],
        f"A waterfall of horizontal bars from {start:.3f} expected to {stop:.3f}: "
        + "; ".join(f"{said} {parts[key]:+.3f}" for key, said in steps)
        + ".",
    )
    panel = Panel(fig, (190, fig.body_top + 14, 420, 5 * 34), (0, 0.65), (0, 1))
    panel.grid_x([0, 0.2, 0.4, 0.6], 1)
    panel.x_title("Sharpe ratio over bills")
    # Each step starts where the last one ended, so the bars walk from the thesis to the pool.
    at = start
    bars = [("expected by the thesis", 0.0, start, "fneutral", f"{start:.3f}")]
    for key, said in steps:
        bars.append((said, at, at + parts[key], "fc2", f"{parts[key]:+.2f}"))
        at += parts[key]
    bars.append(("the pool", 0.0, stop, "fc1", f"{stop:.3f}"))
    for i, (said, a, b, cls, value) in enumerate(bars):
        y = panel.top + 34 * i
        fig.text(panel.left - 10, y + 21, said, "small", "end")
        fig.bar(panel.x(min(a, b)), y + 7, max(abs(panel.x(b) - panel.x(a)), 1.5), 20, cls)
        fig.text(panel.x(max(a, b)) + 7, y + 21, value, "small")
    fig.bottom = panel.top + panel.height + 44
    return fig.render()


def mixes(lines: list[dict]) -> str:
    """Figure 3: the Sharpe ratio of the pool and of smaller pools of the same members.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    series = _rows(lines, "span", freq="daily", span="full")[0]["series"]
    value = {said: series["+".join(held) or "pool"]["sharpe"] for held, said in MIXES}
    order = sorted(value, key=lambda s: -value[s])
    fig = Figure(
        [
            f"The two members that the draw suggested earn {value[MIXES[-1][1]] + 0.0:.2f} "
            "over bills, and the two",
            f"chosen for their records earn {value[MIXES[0][1]]:.2f}, more than all four "
            f"together ({value[MIXES[4][1]]:.2f})",
        ],
        [
            "The daily Sharpe ratio over bills, 1997 to 2026, net of costs and before UK tax, "
            "of pools of some of the four members.",
            "Each member keeps its own size, and the money of a member left out stays in bills.",
        ],
        "Horizontal bars: " + "; ".join(f"{s} {value[s]:.3f}" for s in order) + ".",
    )
    panel = Panel(fig, (210, fig.body_top + 14, 400, 28 * len(order)), (0, 0.7), (0, 1))
    panel.grid_x([0, 0.2, 0.4, 0.6], 1)
    panel.x_title("Sharpe ratio over bills")
    for i, said in enumerate(order):
        y = panel.top + 28 * i
        own = said == MIXES[4][1]
        fig.text(panel.left - 10, y + 18, said, "small", "end")
        fig.bar(panel.x(0), y + 5, max(panel.x(value[said]) - panel.x(0), 1.5), 18,
                "fc1" if own else "fc2")  # fmt: skip
        fig.text(panel.x(value[said]) + 7, y + 18, f"{value[said]:.2f}", "small")
    fig.bottom = panel.top + panel.height + 44
    return fig.render()


def members(lines: list[dict]) -> str:  # long-function: four curves built up by stage
    """Figure 4, animated: what each member has added to the pool, as the record grows.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    rows = _rows(lines, "path")
    change = _rows(lines, "fall")[0]["change"]
    last = {s: rows[-1]["parts"][s] * 100 for s in LABEL}
    fig = Figure(
        [
            "After June 2021 the relegation bets turned from "
            f"{change[BETS]['before'] * 100:+.1f}% to {change[BETS]['after'] * 100:+.1f}% a year,",
            f"and trend from {change[TREND]['before'] * 100:+.1f}% to "
            f"{change[TREND]['after'] * 100:+.1f}%",
        ],
        [
            "Each member's summed return over bills in the pool, in percent of the pool's "
            "capital, at each month's end.",
            "The figure builds up in six stages. The vertical line marks July 2021.",
        ],
        "Four lines that build up over time. By December 2026 the sums are "
        + "; ".join(f"{LABEL[s]} {last[s]:+.1f}%" for s in LABEL)
        + ".",
    )
    xs = [_month(r["month"]) / 12 for r in rows]
    ys = {s: [r["parts"][s] * 100 for r in rows] for s in LABEL}
    every = [v for y in ys.values() for v in y]
    panel = Panel(fig, (64, fig.body_top + 22, 480, 270), (xs[0] - 0.3, xs[-1] + 0.3),
                  (min(every) - 2, max(every) + 2))  # fmt: skip
    panel.head("summed return over bills, %")
    panel.grid_x([2000, 2005, 2010, 2015, 2020, 2025], 0)
    panel.grid_y(list(range(math.ceil(min(every) / 10) * 10, int(max(every)) + 1, 10)), 0)
    panel.vertical(_month("2021-07") / 12, "dip")
    starts = [82.0 * k / len(STAGES) for k in range(len(STAGES))]
    styles = [reveal(f"rp{k}", at, CYCLE) for k, at in enumerate(starts)]
    before = 0
    for k, stop in enumerate(STAGES):
        # Start each stage at the month before, so that the curves join.
        idx = [i for i, r in enumerate(rows) if before <= _month(r["month"]) < _month(stop)]
        before = _month(stop)
        idx = ([idx[0] - 1] if idx[0] else []) + idx
        fig.marks.append(f'<g class="rp{k}">')
        for s in LABEL:
            panel.curve([xs[i] for i in idx], [ys[s][i] for i in idx], f"line s{COLOUR[s]}")
        fig.marks.append("</g>")
    fig.marks.append(f'<g class="rp{len(STAGES) - 1}">')
    for s in LABEL:
        fig.text(panel.left + panel.width + 8, panel.y(last[s]) + 4,
                 f"{LABEL[s]} {last[s]:+.0f}%", "small")  # fmt: skip
    fig.marks.append("</g>")
    below = panel.top + panel.height
    for (cls, css), stop in zip(counter("rpn", starts, CYCLE), STAGES, strict=True):
        styles.append(css)
        year, month = int(stop[:4]), int(stop[5:])
        said = f"June {year}" if month > 1 else f"December {year - 1}"
        fig.marks.append(f'<g class="{cls}">')
        fig.text(64, below + 42, f"shown: to {said}", "head")
        fig.marks.append("</g>")
    fig.legend(below + 66, [(f"f{COLOUR[s]}", LABEL[s]) for s in LABEL])
    fig.motion = "".join(styles)
    fig.bottom = below + 84
    return fig.render()


FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (wealth, gap, mixes, members)}
