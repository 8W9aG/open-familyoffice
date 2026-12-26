"""Figures for the paper on ``crypto-dollar-rising-year`` (#2962), from its results.

``scripts/dollar_rising_year_study.py`` writes ``papers/crypto-dollar-rising-year/results.jsonl``.
``scripts/paper_figures.py`` imports :data:`FIGURES` so ``tests/test_paper_figures.py``
rebuilds each SVG from the recorded results and fails if any file is stale.
"""

from __future__ import annotations

import math
import statistics
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel, columns  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "crypto-dollar-rising-year"
CYCLE = "10s"
BINS = 30
# Growth chart series: key, stroke class, legend class, legend label, end label.
RUNS = (
    ("parent", "line sc3", "fc3", "63-day parent (crypto-dollar-falling)", "parent"),
    ("rule", "line sc1", "fc1", "the rule (63-day or 252-day dollar fell)", "rule"),
    ("full", "line sneutral", "fneutral", "full-size quarterly book (100%)", "full size"),
    ("control", "line sc2", "fc2", "exposure-matched control (60% each quarter)", "control"),
)


def _first(lines: list[dict], kind: str, **match: object) -> dict:
    """Return the first line of an experiment whose fields match ``match``.

    Args:
        lines: Recorded lines from ``results.jsonl``.
        kind: Value of ``experiment``.
        **match: Extra key/value constraints.

    Returns:
        The matching record.
    """
    return next(
        x for x in lines if x["experiment"] == kind and all(x.get(k) == v for k, v in match.items())
    )


def _year(day: str) -> float:
    """Convert an ISO date string ``YYYY-MM-DD`` to a decimal year.

    Args:
        day: ISO date string.

    Returns:
        Decimal year.
    """
    d = date.fromisoformat(day)
    return d.year + (d.timetuple().tm_yday - 0.5) / 365.25


def _pct(value: float) -> str:
    """Format a signed whole percentage with a Unicode minus sign.

    Args:
        value: Return fraction (for example, ``-0.10``).

    Returns:
        Formatted string such as ``"+58%"`` or ``"−10%"``.
    """
    return f"{value:+.0%}".replace("-", "−")


def _diamond(fig: Figure, x: float, y: float, r: float, cls: str) -> None:
    """Append a diamond polygon centred at ``(x, y)`` with radius ``r``.

    Args:
        fig: Target figure.
        x: Horizontal pixel coordinate.
        y: Vertical pixel coordinate.
        r: Half-diagonal in pixels.
        cls: SVG CSS class string.
    """
    pts = f"{x:.1f},{y - r:.1f} {x + r:.1f},{y:.1f} {x:.1f},{y + r:.1f} {x - r:.1f},{y:.1f}"
    fig.marks.append(f'<polygon points="{pts}" class="{cls}"/>')


def _log_axis(panel: Panel, ticks: list[float], fmt: str = "{:,g}") -> None:
    """Draw horizontal log10 grid lines labelled with untransformed tick values.

    Args:
        panel: Panel whose y-axis is in log10 units.
        ticks: Positive tick values.
        fmt: Label format string.
    """
    panel.grid_y([math.log10(t) for t in ticks], labels=False)
    for t in ticks:
        panel.figure.text(panel.left - 7, panel.y(math.log10(t)) + 4, fmt.format(t), "small", "end")


def quarters(lines: list[dict]) -> str:  # long-function: animated figure with text and legend
    """Figure 1, animated: quarterly full-size returns across the three gate groups.

    Quarters appear one year at a time, then the three group mean lines appear at 76% of the
    10-second loop. Distinct shapes (filled circle, diamond, hollow ring) separate the groups
    without relying on colour alone.

    Args:
        lines: Recorded lines from ``results.jsonl``.

    Returns:
        SVG markup.
    """
    rows = [x for x in lines if x["experiment"] == "quarter"]
    fs = _first(lines, "four_states")
    parent_vals = [r["returns"]["full"] for r in rows if r["q_fell"]]
    added_mean = fs["states"]["q_rose_y_fell"]["mean"]
    added_n = fs["states"]["q_rose_y_fell"]["n"]
    exited_mean = fs["states"]["both_rose"]["mean"]
    exited_n = fs["states"]["both_rose"]["n"]
    parent_mean = statistics.fmean(parent_vals)
    fig = Figure(
        [
            f"The {added_n} quarters added back by the year window averaged {_pct(added_mean)},",
            f"while the parent's {len(parent_vals)} averaged {_pct(parent_mean)} and the "
            f"{exited_n} exited quarters {_pct(exited_mean)}",
        ],
        [
            "Full-size quarterly return on BTC and ETH, net of costs, log scale of growth.",
            "Circles: held by 63-day parent. Diamonds: added back by 252-day window. Rings: bills",
        ],
        f"Forty-five quarterly full-size returns from late 2015 to late 2026 on a log scale from "
        f"−70% to +300%. The {len(parent_vals)} filled circles held by the 63-day parent average "
        f"{_pct(parent_mean)}. The {added_n} diamonds added back by the 252-day window sit mostly "
        f"below zero and average {_pct(added_mean)}. The {exited_n} hollow rings in bills average "
        f"{_pct(exited_mean)}.",
    )
    lo, hi = math.log10(0.3), math.log10(4.2)
    (panel,) = columns(fig, 1, 60, fig.body_top + 24, 300, (2015.6, 2027.2), (lo, hi), right=128)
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
            if r["state"] == "q_rose_y_fell":
                _diamond(fig, x, y, 5.2, "fc2 ring")
            elif r["both_rose"]:
                fig.dot(x, y, 4.3, "open sneutral")
            else:
                fig.dot(x, y, 4.0, "fc1")
        fig.marks.append("</g>")
    styles.append(reveal("qmean", 76.0, CYCLE))
    fig.marks.append('<g class="qmean">')
    means = (
        (parent_mean, "line sc1", None, f"parent held {_pct(parent_mean)}"),
        (exited_mean, "line sneutral", "3 3", f"bills {_pct(exited_mean)}"),
        (added_mean, "line sc2", "6 3", f"added back {_pct(added_mean)}"),
    )
    for val, cls, dash, text in means:
        y = panel.y(math.log10(1 + val))
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        fig.marks.append(
            f'<line x1="{panel.left:.1f}" y1="{y:.1f}" '
            f'x2="{panel.left + panel.width:.1f}" y2="{y:.1f}" class="{cls}"{extra}/>'
        )
        fig.text(panel.left + panel.width + 6, y + 4, text, "small")
    fig.marks.append("</g>")
    below = panel.top + panel.height
    for (cls, css), year in zip(counter("qc", starts, CYCLE), years, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left, below + 40, f"up to the end of {year}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.legend(
        below + 66,
        [
            ("fc1", "held by 63-day parent (circle)"),
            ("fc2", "added back by year window (diamond)"),
            ("fneutral", "bills: both rose (ring)"),
        ],
    )
    fig.bottom += 60
    return fig.render()


def growth(lines: list[dict]) -> str:  # long-function: one figure, its text first
    """Figure 2: weekly log growth of 1 for the rule, parent, benchmark and control.

    Args:
        lines: Recorded lines from ``results.jsonl``.

    Returns:
        SVG markup.
    """
    curves = _first(lines, "curves")
    end = {k: curves[k][-1][1] for k, *_ in RUNS}
    fig = Figure(
        [
            f"The rule ends at {end['rule']:,.0f} against {end['control']:,.0f} for the control,",
            f"while the 63-day parent ends at {end['parent']:,.0f} and full size at "
            f"{end['full']:,.0f}",
        ],
        [
            "Weekly growth of 1, net of costs, before tax, on a log scale, October 2015 to "
            "December 2026.",
            "The control holds the same quarterly book at the rule's 60% mean exposure with no "
            "gate",
        ],
        "Four rising lines on a log scale from October 2015 to December 2026. The 63-day parent "
        "ends highest, followed by the rule and the full-size quarterly book, with the constant "
        "60% control lowest. The rule gives back ground against its parent in 2018 and in "
        "2025 to 2026.",
    )
    (panel,) = columns(
        fig,
        1,
        54,
        fig.body_top + 24,
        300,
        (2015.7, 2027.0),
        (math.log10(0.5), math.log10(5000)),
        right=124,
    )
    _log_axis(panel, [1, 10, 100, 1000])
    panel.grid_x(list(range(2016, 2027, 2)), 0)
    panel.head("growth of 1, log scale")
    for key, line, *_ in RUNS:
        rows = curves[key]
        panel.curve([_year(r[0]) for r in rows], [math.log10(r[1]) for r in rows], line)
    last_y = -1e9
    for value, key in sorted(((math.log10(end[k]), k) for k, *_ in RUNS), reverse=True):
        y = max(panel.y(value) + 4, last_y + 14)
        label = next(r[4] for r in RUNS if r[0] == key)
        fig.text(panel.x(2027.0) + 6, y, f"{label} {end[key]:,.0f}", "small")
        last_y = y
    below = panel.top + panel.height
    fig.legend(below + 40, [(r[2], r[3]) for r in RUNS[:2]])
    fig.legend(below + 60, [(r[2], r[3]) for r in RUNS[2:]])
    fig.bottom += 40
    return fig.render()


def placebo(lines: list[dict]) -> str:  # long-function: histogram plus shifted-gate rug
    """Figure 3: rule Sharpe ratio among 2,000 random gates and 44 shifted gates.

    Args:
        lines: Recorded lines from ``results.jsonl``.

    Returns:
        SVG markup.
    """
    pl = _first(lines, "placebo")
    ctrl = _first(lines, "run", name="control", span="all")
    values = [v[0] for v in pl["values"]]
    shifted = pl["shifted_values"]
    share, rule = pl["sharpes"]["share_at_or_above"], pl["sharpe"]
    ctrl_sr = ctrl["excess_sharpe"]
    n_shift_hit = sum(s >= rule for s in shifted)
    lo = math.floor(min(values + shifted) * 10) / 10
    hi = max(math.ceil(max(values + shifted + [rule]) * 10) / 10, rule + 0.12)
    width = (hi - lo) / BINS
    counts = [0] * BINS
    for v in values:
        counts[min(BINS - 1, int((v - lo) / width))] += 1
    top = max(counts)
    fig = Figure(
        [
            f"Of {pl['draws']:,} random gates with {pl['closed_quarters']} bill quarters, "
            f"{share:.1%} reach the rule's",
            f"Sharpe ratio of {rule:.2f}; {n_shift_hit} of {len(shifted)} shifted gates exceeds "
            f"it (max {max(shifted):.2f})",
        ],
        [
            "Bars: Sharpe ratio over bills of 2,000 random 18-exit gates on the same quarterly "
            "book.",
            "Ticks below: 44 circularly shifted gates. Solid line: the rule. Dashed line: "
            "exposure-matched control",
        ],
        f"Histogram of {pl['draws']:,} random-gate Sharpe ratios centred near "
        f"{pl['sharpes']['p50']:.2f}. A solid vertical line marks the rule at {rule:.2f}, "
        f"just above the dashed line for the exposure-matched control at {ctrl_sr:.2f}. "
        f"{n_shift_hit} of {len(shifted)} shifted-gate ticks below the axis lies to the right "
        f"of the rule.",
    )
    (panel,) = columns(fig, 1, 60, fig.body_top + 24, 240, (lo, hi), (0, top * 1.12), right=44)
    step = 0.2
    x_ticks = [round(lo + k * step, 1) for k in range(int(round((hi - lo) / step)) + 1)]
    panel.grid_x([t for t in x_ticks if lo <= t <= hi], 1)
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
    cx = panel.x(ctrl_sr)
    fig.marks.append(
        f'<line x1="{cx:.1f}" y1="{panel.top:.1f}" x2="{cx:.1f}" y2="{base + 8:.1f}" '
        f'class="line sneutral" stroke-dasharray="4 3"/>'
    )
    fig.text(cx - 5, panel.top + 28, f"control {ctrl_sr:.2f}", "small", "end")
    rx = panel.x(rule)
    fig.line(rx, panel.top, rx, base + 8, "line sc1")
    fig.text(rx + 5, panel.top + 14, f"rule {rule:.2f}", "small", "start")
    fig.text(
        panel.x((lo + hi) / 2),
        base + 30,
        "Sharpe ratio over bills, net of costs",
        "small",
        "middle",
    )
    fig.bottom += 50
    return fig.render()


def windows(lines: list[dict]) -> str:  # long-function: one figure, its text first
    """Figure 4: diagnostic slower-window sweep beside flat exposure-matched controls.

    Args:
        lines: Recorded lines from ``results.jsonl``.

    Returns:
        SVG markup.
    """
    rows = sorted((x for x in lines if x["experiment"] == "window"), key=lambda x: x["window"])
    parent = next(r for r in rows if r["window"] == 63)
    reg = next(r for r in rows if r["registered"])
    slower = [r for r in rows if r["window"] > 63]
    fig = Figure(
        [
            f"Every slower window lowers the Sharpe ratio below the 63-day parent's "
            f"{parent['excess_sharpe']:.2f},",
            f"from {reg['excess_sharpe']:.2f} at 252 days down to "
            f"{min(r['excess_sharpe'] for r in slower):.2f} at 378 days",
        ],
        [
            "Sharpe ratio over bills of the two-window gate (63-day or W-day dollar fell) beside "
            "a flat book at each",
            "run's mean exposure. W = 63 is the parent alone; W = 252 (large dot) is the "
            "registered rule. Diagnostic only",
        ],
        "Two curves over the slower dollar window from 63 to 504 business days. The gated curve "
        "starts at 1.48 for the 63-day parent, drops to 1.21–1.27 at 126 to 252 days, and falls "
        "below the flat exposure-matched control (near 1.16) at 378 and 504 days.",
    )
    (panel,) = columns(fig, 1, 60, fig.body_top + 24, 240, (40, 530), (1.0, 1.55), right=50)
    xs = [r["window"] for r in rows]
    panel.grid_x(xs, 0)
    panel.grid_y([1.0, 1.1, 1.2, 1.3, 1.4, 1.5], 1)
    panel.head("Sharpe ratio over bills")
    panel.curve(xs, [r["excess_sharpe"] for r in rows], "line sc1")
    panel.curve(xs, [r["flat_sharpe"] for r in rows], "line sc2")
    for r in rows:
        fig.dot(
            panel.x(r["window"]),
            panel.y(r["excess_sharpe"]),
            5.0 if r["registered"] else 3.5,
            "fc1 ring",
        )
        fig.dot(panel.x(r["window"]), panel.y(r["flat_sharpe"]), 3.8, "open sc2")
    panel.x_title("slower dollar window W (daily values)")
    below = panel.top + panel.height
    fig.legend(
        below + 50,
        [
            ("fc1", "two-window gate (63-day or W-day fell)"),
            ("fc2", "flat book at each run's mean exposure (rings)"),
        ],
    )
    fig.bottom += 40
    return fig.render()


FIGURES = {
    PAPER / "media" / "quarters.svg": quarters,
    PAPER / "media" / "growth.svg": growth,
    PAPER / "media" / "placebo.svg": placebo,
    PAPER / "media" / "windows.svg": windows,
}
