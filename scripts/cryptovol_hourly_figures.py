"""The figures of the paper on ``crypto-vol-managed-hourly`` (#2404), from its results.

``scripts/cryptovol_hourly_experiments.py`` writes the results. ``scripts/paper_figures.py``
registers each figure here, so its test draws them again and fails if a file differs from
the results.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cryptovol_trend_figures import _gap_marks, _one  # noqa: E402
from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "crypto-vol-managed-hourly"
CYCLE = "10s"  # the animated figure's loop
HOLD = 80.0  # the share of the loop, in percent, when the last year shows; the rest holds it
HORIZONS = ("hourly", "daily", "weekly", "monthly", "quarterly")  # the grid's columns
WINDOWS = {24: "1 day", 168: "1 week", 720: "30 days", 2160: "90 days"}  # its windows, in hours
TONES = ("c1", "c2", "c3", "neutral")  # the colour of each window, in the order of WINDOWS
COINS = {"BTC-USD": "Bitcoin", "ETH-USD": "Ether"}


def gap(lines: list[dict[str, Any]]) -> str:
    """Figure 1, animated: the gap in log wealth to the parent, quarter by quarter.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    got = _one(lines, "gaps")
    rows, sides = got["rows"], got["sides"]
    fig = Figure(
        [f"The hourly rule fell behind its quarterly parent in {got['behind']} of "
         f"{len(rows)} quarters, by {-got['total']:.2f} of log wealth,",
         f"{-sides['after']:.2f} of it after 2017, in rising and in falling quarters alike"],
        ["Top: each quarter's log return of the hourly rule less its parent's, net of costs; up "
         "is a quarter it won.",
         "Bottom: their running sum, from 2016 to December 2026"],
        f"Bars for {len(rows)} quarters and a line of their running sum, built up one year at a "
        "time. Most bars point down, and the largest is in the first quarter of 2017. The "
        f"running sum falls to {sides['before']:.2f} by the end of 2017 and goes on falling, to "
        f"{got['total']:.2f}.",
    )  # fmt: skip
    span = (0.0, float(len(rows)))
    bars = Panel(fig, (60, fig.body_top + 24, 620, 190), span, (-0.45, 0.2))
    bars.grid_y([-0.4, -0.2, 0.0, 0.2], 1)
    bars.head("Gap in the quarter, log wealth")
    path = Panel(fig, (60, bars.top + bars.height + 40, 620, 120), span, (-2.0, 0.1))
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
    keys = [("fc1", "the hourly rule ahead (up)"), ("fc2", "the parent ahead (down)")]
    fig.legend(path.top + path.height + 42, keys)
    fig.bottom = path.top + path.height + 52
    return fig.render()


def _cell(lines: list[dict[str, Any]], horizon: str, window: int, kind: str) -> float:
    """The Sharpe ratio of one cell of the grid.

    Args:
        lines: The paper's results.
        horizon: How often the version acts.
        window: Its window, in hours.
        kind: "net" or "gross".

    Returns:
        The Sharpe ratio over bills. The registered cell is the rule itself.
    """
    if (horizon, window) == ("hourly", 168):
        if kind == "net":
            return _one(lines, "version", name="rule-net")["excess_sharpe"]
        return _one(lines, "run", name="rule-gross")["excess_sharpe"]
    return _one(lines, "version", name=f"grid-{horizon}-{window}-{kind}")["excess_sharpe"]


def grid(lines: list[dict[str, Any]]) -> str:  # long-function: one figure, two panels
    """Figure 2: the Sharpe ratio by how often the rule acts, its window and its buffer.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    parent = _one(lines, "run", name="parent-net")["excess_sharpe"]
    rule = _one(lines, "version", name="rule-net")["excess_sharpe"]
    slow = _one(lines, "version", name="grid-hourly-2160-net")["excess_sharpe"]
    buffers = [(0.25, rule)] + [(float(x["name"].split("-")[1]), x["excess_sharpe"])
                                for x in lines if x["experiment"] == "version"
                                and x["name"].startswith("buffer-")]  # fmt: skip
    buffers.sort()
    fig = Figure(
        [f"Acting each hour on a 90-day window, the rule nearly matches its parent ({slow:.2f} "
         f"against {parent:.2f}).",
         f"On the registered one-week window it falls to {rule:.2f}; on a one-day window it "
         "loses money"],
        ["Net Sharpe ratio over bills, 2016 to 2026. Left: four windows (dots) by how often the "
         "rule acts; open rings are",
         "before costs. Right: the registered rule with four buffers. A diagnostic, not "
         "trials"],
        "Two panels of Sharpe ratios. Left: for hourly, daily, weekly, monthly and quarterly "
        "trading, a dot for each window from one day to 90 days, net of costs, and a ring before "
        "costs, with a thin line at the parent. Right: the rule with buffers of 0, 0.1, 0.25 "
        "and 0.5.",
    )  # fmt: skip
    left = Panel(fig, (50, fig.body_top + 28, 420, 250), (-0.5, len(HORIZONS) - 0.5),
                 (-1.0, 1.4))  # fmt: skip
    right = Panel(fig, (512, left.top, 168, left.height), (-0.5, len(buffers) - 0.5), (-1.0, 1.4))
    for panel, name in ((left, "By how often it acts"), (right, "By buffer, hourly")):
        panel.grid_y([-1.0, -0.5, 0.0, 0.5, 1.0], 1)
        panel.horizontal(parent, "dip")
        panel.head(name)
    fig.text(right.x(len(buffers) - 0.5), right.y(parent) - 5, "parent", "small", "end")
    for x, horizon in enumerate(HORIZONS):
        fig.text(left.x(x), left.top + left.height + 16, horizon, "small", "middle")
        for k, window in enumerate(WINDOWS):
            at = left.x(x + (k - 1.5) * 0.2)
            net, gross = (_cell(lines, horizon, window, kind) for kind in ("net", "gross"))
            mine = (horizon, window) == ("hourly", 168)
            fig.dot(at, left.y(gross), 3.2, f"open s{TONES[k]}")
            fig.dot(at, left.y(max(net, -1.0)), 5.5 if mine else 3.6, f"f{TONES[k]}")
    for x, (b, value) in enumerate(buffers):
        fig.text(right.x(x), right.top + right.height + 16, f"{b:g}", "small", "middle")
        fig.dot(right.x(x), right.y(value), 5.5 if b == 0.25 else 3.6, "fc2")
        fig.text(right.x(x), right.y(value) - 9, f"{value:.2f}", "small", "middle")
    keys = [(f"f{t}", label) for t, label in zip(TONES, WINDOWS.values(), strict=True)]
    fig.legend(left.top + left.height + 42, keys)
    fig.bottom = left.top + left.height + 52
    return fig.render()


def forecasts(lines: list[dict[str, Any]]) -> str:
    """Figure 3: a week of hourly bars and 90 daily bars as forecasts of variance.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    cells = [(coin, target, _one(lines, "forecast", coin=coin, span="all", target=target))
             for coin in COINS for target in ("week", "quarter")]  # fmt: skip
    week = [c for _, t, c in cells if t == "week"]
    fig = Figure(
        ["A week of hourly bars explains more of the next week's variance, but its loss is",
         "no smaller, and over the next 90 days, the parent's horizon, it is far worse"],
        ["Mean QLIKE loss of each forecast of a coin's variance (lower is better), one forecast "
         "a week, against the",
         "summed squared hourly returns of the next week or the next 90 days. Labels: the R² "
         "of log on log"],
        "Grouped bars for Bitcoin and Ether, for the next week and the next 90 days. In each "
        "group the hourly forecast's bar and the daily forecast's bar are about the same height "
        "for the next week. For the next 90 days the hourly bar is two to three times as high. "
        f"The labels give R² values; for the next week they are {week[0]['hourly']['r2']:.2f} "
        f"and {week[1]['hourly']['r2']:.2f} for the hourly forecast.",
    )  # fmt: skip
    top = 1.2
    panel = Panel(fig, (60, fig.body_top + 28, 620, 230), (-0.5, len(cells) - 0.5), (0.0, top))
    panel.grid_y([0.0, 0.3, 0.6, 0.9, 1.2], 1)
    panel.head("Mean QLIKE loss")
    for x, (coin, target, c) in enumerate(cells):
        label = f"{COINS[coin]}, next {'week' if target == 'week' else '90 days'}"
        fig.text(panel.x(x), panel.top + panel.height + 16, label, "small", "middle")
        for k, (name, cls) in enumerate((("hourly", "fc1"), ("daily", "fc2"))):
            value = c[name]["qlike"]
            x0 = panel.x(x - 0.3 + 0.3 * k)
            fig.bar(x0, panel.y(value), panel.x(x) - panel.x(x - 0.28), panel.y(0) - panel.y(value),
                    cls)  # fmt: skip
            fig.text(x0 + (panel.x(x) - panel.x(x - 0.28)) / 2, panel.y(value) - 6,
                     f"R² {c[name]['r2']:.2f}", "small", "middle")  # fmt: skip
    fig.legend(panel.top + panel.height + 42,
               [("fc1", "a week of hourly bars (the rule)"),
                ("fc2", "90 daily bars (the parent)")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 52
    return fig.render()
