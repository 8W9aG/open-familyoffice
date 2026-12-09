"""The figures of the paper on ``crypto-vol-managed-trend`` (#2228), from its results.

``scripts/cryptovol_trend_experiments.py`` writes the results. ``scripts/paper_figures.py``
registers each figure here, so its test draws them again and fails if a file differs from
the results.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel, columns  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "crypto-vol-managed-trend"
CYCLE = "10s"  # the animated figure's loop
HOLD = 80.0  # the share of the loop, in percent, when the last year shows; the rest holds it
BIN = 0.05  # the placebo histogram's bin, in Sharpe-ratio units
MONTHS = ("Jan, Apr, Jul, Oct", "Feb, May, Aug, Nov", "Mar, Jun, Sep, Dec")


def _one(lines: list[dict[str, Any]], kind: str, **keys: Any) -> dict[str, Any]:
    """The first line of one experiment that has the given values.

    Args:
        lines: The paper's results.
        kind: The experiment's name.
        **keys: The values that the line must have.

    Returns:
        The line.
    """
    return next(x for x in lines if x["experiment"] == kind
                and all(x[k] == v for k, v in keys.items()))  # fmt: skip


def _gap_marks(fig: Figure, bars: Panel, path: Panel, rows: list[dict[str, Any]]) -> None:
    """Each year's bars and its piece of the running sum, in a group that the motion reveals.

    Args:
        fig: The figure.
        bars: The panel of the quarters' gaps.
        path: The panel of their running sum.
        rows: The quarters, in order.
    """
    sums = [0.0]
    for r in rows:
        sums.append(sums[-1] + r["log_gap"])
    years = sorted({r["quarter"][:4] for r in rows})
    for k, year in enumerate(years):
        fig.marks.append(f'<g class="g{k}">')
        for i, r in enumerate(rows):
            if r["quarter"][:4] != year:
                continue
            y, zero = bars.y(r["log_gap"]), bars.y(0)
            cls = "fc1" if r["log_gap"] > 0 else "fc2"
            fig.bar(bars.x(i) + 1.5, min(y, zero), bars.x(i + 1) - bars.x(i) - 3, abs(y - zero),
                    cls)  # fmt: skip
            fig.path([(path.x(i), path.y(sums[i])), (path.x(i + 1), path.y(sums[i + 1]))],
                     "line sc3")  # fmt: skip
        fig.marks.append("</g>")


def gap(lines: list[dict[str, Any]]) -> str:
    """Figure 1, animated: the gap in log wealth to the parent, quarter by quarter.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    got = _one(lines, "gaps")
    rows, before, after = got["rows"], got["sides"]["before"], got["sides"]["after"]
    fig = Figure(
        [f"The condition lost {-before['total']:.2f} of log wealth against its parent in "
         "2016 and 2017.",
         f"Since then, the losses it avoided ({after['avoided']:.2f}) and the gains it missed "
         f"({-after['missed']:.2f}) cancel"],
        ["Top: each quarter's log return of the rule less its parent's, net of costs; up is a "
         "loss avoided,",
         "down is a gain missed. Bottom: their running sum, from 2016 to December 2026"],
        f"Bars for {len(rows)} quarters and a line of their running sum, built up one year at a "
        "time. The largest bars point down, in 2016 and in the first quarter of 2017. The "
        f"running sum falls to {before['total']:.2f} by the end of 2017 and ends at "
        f"{got['total']:.2f}.",
    )  # fmt: skip
    span = (0.0, float(len(rows)))
    bars = Panel(fig, (60, fig.body_top + 24, 620, 190), span, (-1.1, 0.8))
    bars.grid_y([-1.0, -0.5, 0.0, 0.5], 1)
    bars.head("Gap in the quarter, log wealth")
    path = Panel(fig, (60, bars.top + bars.height + 40, 620, 120), span, (-2.5, 0.2))
    path.grid_y([-2.0, -1.0, 0.0], 1)
    path.head("Running sum")
    years = sorted({r["quarter"][:4] for r in rows})
    for k, year in enumerate(years):
        fig.text(path.x(4 * k + 2), path.top + path.height + 16, year, "small", "middle")
    starts = [HOLD * k / len(years) for k in range(len(years))]
    styles = [reveal(f"g{k}", at, CYCLE) for k, at in enumerate(starts)]
    _gap_marks(fig, bars, path, rows)
    for (cls, css), year in zip(counter("n", starts, CYCLE), years, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(path.left + path.width - 6, path.top + 16, f"to the end of {year}", "head", "end")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.legend(path.top + path.height + 42,
               [("fc1", "loss avoided (up)"), ("fc2", "gain missed (down)")])  # fmt: skip
    fig.bottom = path.top + path.height + 52
    return fig.render()


def placebo(lines: list[dict[str, Any]]) -> str:  # long-function: one figure, its text first
    """Figure 2: the rule's Sharpe ratio among random gates that close as often.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    got = _one(lines, "placebo")
    rule = _one(lines, "run", name="rule-net")["excess_sharpe"]
    parent = _one(lines, "run", name="parent-net")["excess_sharpe"]
    values = got["sharpes"]
    low = math.floor(min(values) / BIN) * BIN
    bins = math.floor((max(values) - low) / BIN + 1e-9) + 1
    counts = [0] * bins
    for v in values:
        counts[min(bins - 1, int((v - low) / BIN + 1e-9))] += 1
    fig = Figure(
        [f"{got['p_sharpe']:.0%} of random gates that close as often do at least as well as the "
         "trend condition,",
         f"and {got['pass_dsr']:.0%} of them reach the deflated Sharpe ratio that the verdict "
         "asks for"],
        [f"The net Sharpe ratio over bills of {got['draws']:,} rules that hold the parent's "
         "weights, with the",
         "condition's states dealt to the quarters in a random order. Lines: the rule and its "
         "parent"],
        f"A histogram of {got['draws']:,} Sharpe ratios from {min(values):.2f} to "
        f"{max(values):.2f}, with its median at {got['sharpe_points'][1]:.2f}. A line marks the "
        f"rule at {rule:.2f}, near the middle, and another the parent at {parent:.2f}, in the "
        "right tail.",
    )  # fmt: skip
    top = math.ceil((max(counts) * 1.25) / 100) * 100  # room above the bars for the labels
    panel = Panel(fig, (60, fig.body_top + 28, 610, 220), (low, low + bins * BIN), (0, top))
    panel.grid_y(list(range(0, top + 1, 100)), 0)
    panel.head("Random gates, count")
    for i, c in enumerate(counts):
        x0 = panel.x(low + i * BIN)
        fig.bar(x0 + 1, panel.y(c), panel.x(low + (i + 1) * BIN) - x0 - 2,
                panel.y(0) - panel.y(c), "fneutral")  # fmt: skip
    for value, cls, label, anchor, dx in ((rule, "sc1", "the rule", "end", -6),
                                          (parent, "sc2", "its parent", "start", 6)):  # fmt: skip
        x = panel.x(value)
        fig.line(x, panel.top, x, panel.top + panel.height, f"line {cls}")
        fig.text(x + dx, panel.top + 14, f"{label}, {value:.2f}", "head", anchor)
    for k in range(math.ceil(low * 4), math.floor((low + bins * BIN) * 4) + 1):
        fig.text(panel.x(k / 4), panel.top + panel.height + 16, f"{k / 4:.2f}", "small", "middle")
    panel.x_title("Sharpe ratio over bills, net of costs")
    fig.bottom = panel.top + panel.height + 44
    return fig.render()


def coins(lines: list[dict[str, Any]]) -> str:
    """Figure 3: a coin's trailing return says nothing about its next quarter, or its volatility.

    The window is the rule's lookback, from the results: 90 days, or 365 for the 12-month
    revision (#2446).

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    got = _one(lines, "coins")
    rows, days = got["rows"], _one(lines, "asymmetry")["past"]
    fig = Figure(
        [f"A coin's last {days} days do not predict its next quarter (rank correlation "
         f"{got['rank_next_return']:+.2f}),",
         f"and are not tied to its volatility over the same days ({got['rank_prior_vol']:+.2f})"],
        [f"Each mark is one coin at one quarter's start, {len(rows)} in all, before costs. The "
         "condition holds the",
         "coins right of the line at 0. Returns are log returns"],
        f"Two scatter plots against a coin's log return over the last {days} days. Left: its log "
        f"return over the next quarter. Right: its yearly volatility over the same {days} days. "
        "Neither cloud has a slope.",
    )  # fmt: skip
    past = [math.log1p(r["prior_return"]) for r in rows]
    ahead = [math.log1p(r["next_return"]) for r in rows]
    vol = [r["prior_vol"] for r in rows]
    span = (math.floor(min(past) * 2) / 2, math.ceil(max(past) * 2) / 2)
    y_next = (math.floor(min(ahead) * 2) / 2, math.ceil(max(ahead) * 2) / 2)
    left, right = columns(fig, 2, 56, fig.body_top + 28, 230, span, y_next, gap=44)
    vols = Panel(fig, (right.left, right.top, right.width, right.height), span,
                 (0.0, math.ceil(max(vol) * 2) / 2))  # fmt: skip
    left.grid_y([k / 2 for k in range(int(y_next[0] * 2), int(y_next[1] * 2) + 1)], 1)
    vols.grid_y([k / 2 for k in range(math.ceil(max(vol) * 2) + 1)], 1)
    left.head("Log return, next quarter")
    vols.head(f"Yearly volatility, last {days} days")
    for panel, ys in ((left, ahead), (vols, vol)):
        panel.grid_x([k / 2 for k in range(int(span[0] * 2), int(span[1] * 2) + 1)], 1)
        panel.x_title(f"log return, last {days} days")
        panel.vertical(0.0, "dip")
        for r, x, y in zip(rows, past, ys, strict=True):
            fig.dot(panel.x(x), panel.y(y), 3.6, "fc1" if r["coin"] == "BTC-USD" else "fc2")
    fig.legend(left.top + left.height + 48, [("fc1", "bitcoin"), ("fc2", "ether")])
    fig.bottom = left.top + left.height + 58
    return fig.render()


def speed(lines: list[dict[str, Any]]) -> str:  # long-function: one figure, two panels
    """Figure 4: the Sharpe ratio by how often the rule acts, its lookback and its calendar.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    cells = [x for x in lines if x["experiment"] == "grid"]
    gates = [c for c in cells if c["lookback"] is not None]
    bare = {c["horizon"]: c["excess_sharpe"] for c in cells if c["lookback"] is None}
    wins = sum(c["excess_sharpe"] > bare[c["horizon"]] for c in gates)
    free = {c["horizon"]: c["gross_sharpe"] for c in cells if c["lookback"] is None}
    early = sum(c["gross_sharpe"] > free[c["horizon"]] for c in gates)
    shifts = [x for x in lines if x["experiment"] == "calendar"]
    mine = [x["excess_sharpe"] for x in shifts if x["name"] == "rule"]
    fig = Figure(
        [f"After costs the condition beats its parent in {wins} of {len(gates)} settings, and "
         f"before costs in {early}.",
         f"Moving the quarter's start moves the rule's Sharpe ratio from {min(mine):.2f} to "
         f"{max(mine):.2f}"],
        ["Net Sharpe ratio over bills. Left: the condition at five lookbacks (dots, with days), "
         "and the parent (bar).",
         "Right: the registered rule and its parent on three quarterly calendars. A diagnostic, "
         "not trials"],
        "Two panels of Sharpe ratios. Left: for quarterly, monthly, weekly and daily trading, "
        "five dots for the lookbacks from 30 to 365 days and a bar for the parent. Right: the "
        "rule and its parent when the quarters start in January, February or March.",
    )  # fmt: skip
    horizons = list(dict.fromkeys(c["horizon"] for c in cells))
    left = Panel(fig, (50, fig.body_top + 28, 350, 240), (-0.5, len(horizons) - 0.5), (0.0, 1.3))
    right = Panel(fig, (446, left.top, 234, left.height), (-0.5, 2.5), (0.0, 1.3))
    for panel, name in ((left, "By trading frequency"), (right, "By quarterly calendar")):
        panel.grid_y([0.0, 0.25, 0.5, 0.75, 1.0, 1.25], 2)
        panel.head(name)
    for x, horizon in enumerate(horizons):
        fig.text(left.x(x), left.top + left.height + 16, horizon, "small", "middle")
        y = left.y(bare[horizon])
        fig.line(left.x(x - 0.36), y, left.x(x + 0.36), y, "line sc2")
        # The lookbacks go from left to right, and their labels alternate below and above.
        row = [c for c in gates if c["horizon"] == horizon]
        for k, c in enumerate(sorted(row, key=lambda c: c["lookback"])):
            at = left.x(x + (k - 2) * 0.17)
            fig.dot(at, left.y(c["excess_sharpe"]), 5.5 if c["registered"] else 3.6, "fc1")
            fig.text(at, left.y(c["excess_sharpe"]) + (-8 if k % 2 else 16), str(c["lookback"]),
                     "small", "middle")  # fmt: skip
    for x, months in enumerate(MONTHS):
        fig.text(right.x(x), right.top + right.height + 16, months.split(",")[0] + " …", "small",
                 "middle")  # fmt: skip
        for name in ("rule", "parent"):
            value = _one(shifts, "calendar", month=x, name=name)["excess_sharpe"]
            y = right.y(value)
            if name == "rule":
                fig.dot(right.x(x), y, 5.5 if x == 0 else 3.6, "fc1")
                over = value > _one(shifts, "calendar", month=x, name="parent")["excess_sharpe"]
                fig.text(right.x(x), y + (-9 if over else 18), f"{value:.2f}", "small", "middle")
            else:
                fig.line(right.x(x - 0.36), y, right.x(x + 0.36), y, "line sc2")
    fig.legend(left.top + left.height + 42,
               [("fc1", "with the condition (large: as registered)"),
                ("fc2", "the parent, with no condition (bar)")])  # fmt: skip
    fig.bottom = left.top + left.height + 52
    return fig.render()
