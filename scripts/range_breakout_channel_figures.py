"""Figures for the paper on ``crypto-range-breakout-channel`` (#2963), from recorded results.

``scripts/range_breakout_channel_study.py`` writes ``results.jsonl``. ``scripts/paper_figures.py``
registers ``FIGURES`` here so ``tests/test_paper_figures.py`` checks every SVG against the data.
"""

from __future__ import annotations

import math
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel, columns  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "crypto-range-breakout-channel"
CYCLE = "10s"
BINS = 30
SPLIT_YEAR = 2023 + (date(2023, 4, 18).timetuple().tm_yday - 0.5) / 365.25

GROWTH_RUNS = (
    ("no-drift", "line sc3 dash", "fc3", "same signals, no daily drift rebalance", "no-drift"),
    ("bh", "line sneutral dot", "fneutral", "buy and hold (BTC & ETH)", "buy & hold"),
    ("rule", "line sc1", "fc1", "the rule (60/15 channel, 50% cap)", "the rule"),
    ("control-qtr", "line sc2", "fc2", "quarterly 52% passive control", "52% quarterly"),
)

DECOMP_ORDER = (
    ("parent", "Parent (10d hold)"),
    ("no-cap", "Channel, no cap"),
    ("rule", "Registered rule"),
    ("no-drift", "No daily drift"),
    ("control-qtr", "52% quarterly"),
)


def _first(lines: list[dict], kind: str, **match: object) -> dict:
    """Return the first line of ``kind`` matching all keyword fields.

    Args:
        lines: Recorded rows from ``results.jsonl``.
        kind: Value required for ``experiment``.
        **match: Extra key-value filters.

    Returns:
        First matching result dictionary.
    """
    return next(
        x for x in lines if x["experiment"] == kind and all(x.get(k) == v for k, v in match.items())
    )


def _year(day: str) -> float:
    """Convert an ISO date ``YYYY-MM-DD`` to a decimal year.

    Args:
        day: ISO 8601 date or timestamp string.

    Returns:
        Decimal year.
    """
    d = date.fromisoformat(day[:10])
    return d.year + (d.timetuple().tm_yday - 0.5) / 365.25


def _log_axis(panel: Panel, ticks: list[float], fmt: str = "{:g}") -> None:
    """Draw a base-10 log y-axis with plain numeric tick labels.

    Args:
        panel: Target panel in log10 y coordinates.
        ticks: Positive tick values in linear space.
        fmt: Format string for each tick label.
    """
    panel.grid_y([math.log10(t) for t in ticks], labels=False)
    for t in ticks:
        panel.figure.text(panel.left - 7, panel.y(math.log10(t)) + 4, fmt.format(t), "small", "end")


def growth(lines: list[dict]) -> str:  # long-function: one animated figure with year build-up
    """Figure 1 (animated): weekly growth of 1 for rule, no-drift, quarterly control, and B&H.

    Args:
        lines: Recorded rows from ``results.jsonl``.

    Returns:
        Rendered SVG string.
    """
    curves = _first(lines, "curves")
    end = {k: curves[k][-1][1] for k, *_ in GROWTH_RUNS}
    fig = Figure(
        [
            f"The rule grew 1 to {end['rule']:.0f} (vs {end['control-qtr']:.0f} for 52% quarterly "
            f"and {end['bh']:.0f} for buy & hold).",
            f"Dropping daily drift rebalancing lifts ending wealth to {end['no-drift']:.0f}",
        ],
        [
            "Weekly growth of 1, net of costs, before tax, on a log scale (Oct 2015 to Dec 2026).",
            "Vertical line marks Carver's (2023) publication date (2023-04-18). Animation builds "
            "year by year",
        ],
        f"Four weekly wealth curves on a log scale from October 2015 to December 2026. The "
        f"no-drift variant ends highest at {end['no-drift']:.0f}, followed by buy and hold at "
        f"{end['bh']:.0f}, the registered rule at {end['rule']:.0f}, and the 52% quarterly "
        f"passive control at {end['control-qtr']:.0f}. A vertical marker at April 2023 separates "
        f"the pre-source and post-source periods.",
    )
    (panel,) = columns(
        fig,
        1,
        52,
        fig.body_top + 24,
        290,
        (2015.7, 2027.1),
        (math.log10(0.6), math.log10(750)),
        right=122,
    )
    _log_axis(panel, [1, 3, 10, 30, 100, 300])
    panel.grid_x(list(range(2016, 2027, 2)), 0)
    panel.head("growth of 1, log scale")

    # Carver (2023) publication split marker (labelled in open space near panel bottom).
    sx = panel.x(SPLIT_YEAR)
    fig.line(sx, panel.top, sx, panel.top + panel.height, "dip dash")
    fig.text(sx - 6, panel.top + panel.height - 10, "Carver (2023)", "small", "end")

    # Build year-by-year overlapping polyline segments so the curves animate smoothly across years.
    years = sorted({int(r[0][:4]) for r in curves["rule"]})
    starts = [72.0 * k / len(years) for k in range(len(years))]
    styles = [
        ".dash{stroke-dasharray:6 3}.dot{stroke-dasharray:2 3}",
        *(reveal(f"gy{k}", at, CYCLE) for k, at in enumerate(starts)),
    ]
    for k, yr in enumerate(years):
        fig.marks.append(f'<g class="gy{k}">')
        for key, cls, *_ in GROWTH_RUNS:
            rows = curves[key]
            idx = [i for i, r in enumerate(rows) if int(r[0][:4]) == yr]
            i0 = max(0, idx[0] - 1)
            seg = rows[i0 : idx[-1] + 1]
            panel.curve([_year(r[0]) for r in seg], [math.log10(r[1]) for r in seg], cls)
        fig.marks.append("</g>")

    styles.append(reveal("gend", 76.0, CYCLE))
    fig.marks.append('<g class="gend">')
    last_y = -1e9
    for value, key in sorted(((math.log10(end[k]), k) for k, *_ in GROWTH_RUNS), reverse=True):
        y = max(panel.y(value) + 4, last_y + 14)
        label = next(r[4] for r in GROWTH_RUNS if r[0] == key)
        fig.text(panel.x(2027.1) + 5, y, f"{label} ({end[key]:.0f})", "small")
        last_y = y
    fig.marks.append("</g>")

    below = panel.top + panel.height
    for (cls, css), yr in zip(counter("gc", starts, CYCLE), years, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left, below + 38, f"up to the end of {yr}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)

    fig.legend(below + 62, [(r[2], r[3]) for r in GROWTH_RUNS[:2]])
    fig.legend(below + 82, [(r[2], r[3]) for r in GROWTH_RUNS[2:]])
    fig.bottom += 76
    return fig.render()


def placebo(lines: list[dict]) -> str:  # long-function: histogram plus shifts and two references
    """Figure 2: net Sharpe of rule among 1,000 spell-preserving random gates and 100 shifts.

    Args:
        lines: Recorded rows from ``results.jsonl``.

    Returns:
        Rendered SVG string.
    """
    pl = _first(lines, "placebo")
    qtr = _first(lines, "run", name="control-qtr", span="all")["excess_sharpe"]
    bh = _first(lines, "run", name="bh", span="all")["excess_sharpe"]
    values = [v[0] for v in pl["values"]]
    shifted = pl["shifted_values"]
    share = pl["sharpes"]["share_at_or_above"]
    sh_share = pl["shifted"]["share_at_or_above"]
    rule = pl["sharpe"]

    lo = math.floor(min(values + shifted) * 10) / 10
    hi = max(math.ceil(max(values + [rule, qtr]) * 10) / 10, qtr + 0.25)
    off_right = [v for v in shifted if v > hi]
    width = (hi - lo) / BINS
    counts = [0] * BINS
    for v in values:
        counts[min(BINS - 1, max(0, int((v - lo) / width)))] += 1
    top = max(counts)

    fig = Figure(
        [
            f"Only {share:.1%} of {pl['draws']:,} spell-preserving random gates reach the rule's "
            f"Sharpe ({rule:.2f}),",
            f"and {sh_share:.1%} of {pl['shifts']} circular shifts — yet the 52% quarterly control "
            f"reaches {qtr:.2f}",
        ],
        [
            "Bars: net Sharpe over bills for random shuffles of ON/OFF spells per coin (same "
            "exposure and flips).",
            "Ticks below: synchronous circular time-shifts. Vertical lines: buy & hold, rule, "
            "and 52% quarterly control",
        ],
        f"Histogram of {pl['draws']:,} spell-preserving random gates centred near "
        f"{pl['sharpes']['p50']:.2f}. The rule at {rule:.2f} sits in the right tail "
        f"({share:.1%} at or above), above buy and hold ({bh:.2f}), while the 52% quarterly "
        f"passive control sits slightly further right at {qtr:.2f}.",
    )
    (panel,) = columns(fig, 1, 60, fig.body_top + 24, 235, (lo, hi), (0, top * 1.15), right=52)
    xticks = [round(lo + k * 0.2, 1) for k in range(int((hi - lo) / 0.2) + 2) if lo + k * 0.2 <= hi]
    panel.grid_x(xticks, 1)
    panel.grid_y([0, top // 2, top], 0)
    panel.head("random gates per bin")

    for k, c in enumerate(counts):
        if c:
            x0, x1 = panel.x(lo + k * width), panel.x(lo + (k + 1) * width)
            fig.bar(x0 + 0.5, panel.y(c), max(1.0, x1 - x0 - 1), panel.y(0) - panel.y(c), "fc2")

    base = panel.top + panel.height + 28
    for v in shifted:
        if v <= hi:
            fig.line(panel.x(v), base - 6, panel.x(v), base + 6, "line sneutral")
    if off_right:
        fig.text(
            panel.left + panel.width,
            base + 4,
            f"+{len(off_right)} at {max(off_right):.2f} →",
            "small",
            "end",
        )
    fig.text(panel.left - 7, base + 4, "shifts", "small", "end")

    fig.motion = ".dash{stroke-dasharray:5 3}"
    # Buy & hold reference.
    fig.line(panel.x(bh), panel.top + 30, panel.x(bh), base + 8, "line sneutral dash")
    fig.text(panel.x(bh) - 5, panel.top + 42, f"B&H {bh:.2f}", "small", "end")
    # Registered rule.
    fig.line(panel.x(rule), panel.top, panel.x(rule), base + 8, "line sc1")
    fig.text(panel.x(rule) - 5, panel.top + 14, f"rule {rule:.2f}", "small", "end")
    # Quarterly passive control.
    fig.line(panel.x(qtr), panel.top + 16, panel.x(qtr), base + 8, "line sc3 dash")
    fig.text(panel.x(qtr) + 5, panel.top + 28, f"52% qtr {qtr:.2f}", "small", "start")

    fig.text(
        panel.x((lo + hi) / 2),
        base + 32,
        "Sharpe ratio over bills, net of costs",
        "small",
        "middle",
    )
    fig.bottom += 54
    return fig.render()


def decomposition(lines: list[dict]) -> str:  # long-function: two-panel cost & turnover figure
    """Figure 3: gross vs net Sharpe drag and daily turnover across the revision steps.

    Args:
        lines: Recorded rows from ``results.jsonl``.

    Returns:
        Rendered SVG string.
    """
    by_name = {x["name"]: x for x in lines if x["experiment"] == "costs"}
    r_par, r_rule, r_nd = by_name["parent"], by_name["rule"], by_name["no-drift"]
    fig = Figure(
        [
            f"The parent had higher gross Sharpe ({r_par['gross_excess_sharpe']:.2f} vs "
            f"{r_rule['gross_excess_sharpe']:.2f}), but 4.9%/d turnover sank it;",
            f"cutting daily drift rebalancing lifts net Sharpe from "
            f"{r_rule['net_excess_sharpe']:.2f} to {r_nd['net_excess_sharpe']:.2f}",
        ],
        [
            "Left: gross (open rings) vs net (filled dots) Sharpe ratio over bills; segment shows "
            "cost drag.",
            "Right: mean daily turnover (% of book a day). Same Coinbase data, 2015-10-03 to "
            "2026-12-12",
        ],
        "Two side-by-side panels over five variants from parent to 52% quarterly control. On the "
        "left, cost drag shrinks from 0.55 Sharpe for the parent to 0.23 for the registered rule, "
        "0.16 for no-drift, and 0.01 for the quarterly control. On the right, daily turnover falls "
        "from 4.87% to 2.02%, 1.44%, and 0.15%.",
    )
    n = len(DECOMP_ORDER)
    left_p = Panel(fig, (128, fig.body_top + 28, 300, 220), (0.85, 1.60), (-0.5, n - 0.5))
    right_p = Panel(fig, (472, fig.body_top + 28, 250, 220), (0.0, 5.5), (-0.5, n - 0.5))

    left_p.grid_x([0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6], 1)
    left_p.head("gross vs net Sharpe ratio over bills")
    right_p.grid_x([0, 1, 2, 3, 4, 5], 0)
    right_p.head("daily turnover (% of book)")

    # Pair each variant's gross-to-net Sharpe drag (left) beside its daily turnover bar (right).
    for i, (key, label) in enumerate(DECOMP_ORDER):
        row = by_name[key]
        y_val = n - 1 - i
        py = left_p.y(y_val)
        fig.text(left_p.left - 8, py + 4, label, "small", "end")
        xg = left_p.x(row["gross_excess_sharpe"])
        xn = left_p.x(row["net_excess_sharpe"])
        cls_s = "sc1" if key == "rule" else ("sc3" if key == "no-drift" else "sneutral")
        cls_f = "fc1" if key == "rule" else ("fc3" if key == "no-drift" else "fneutral")
        fig.line(xn, py, xg, py, f"range {cls_s}")
        fig.dot(xg, py, 4.5, f"open {cls_s}")
        fig.dot(xn, py, 4.5, f"{cls_f} ring")
        fig.text(xn - 8, py + 4, f"{row['net_excess_sharpe']:.2f}", "small", "end")
        fig.text(xg + 8, py + 4, f"{row['gross_excess_sharpe']:.2f}", "small", "start")

        to_pct = row["turnover"] * 100.0
        bx0, bx1 = right_p.x(0.0), right_p.x(to_pct)
        bar_cls = "fc1" if key == "rule" else ("fc3" if key == "no-drift" else "fc2")
        fig.bar(bx0, py - 9, max(2.0, bx1 - bx0), 18, bar_cls)
        fig.text(bx1 + 6, py + 4, f"{to_pct:.2f}%", "small", "start")

    below = left_p.top + left_p.height
    fig.legend(
        below + 42,
        [("fc1", "net Sharpe (filled)"), ("fc2", "daily turnover"), ("fc3", "no-drift variant")],
    )
    fig.bottom += 36
    return fig.render()


def windows(lines: list[dict]) -> str:  # long-function: two-panel diagnostic parameter plateau
    """Figure 4: diagnostic channel-length and smoothing-length sensitivity (not trials).

    Args:
        lines: Recorded rows from ``results.jsonl``.

    Returns:
        Rendered SVG string.
    """
    ch_rows = sorted(
        (x for x in lines if x["experiment"] == "grid" and x["kind"] == "channel_sweep"),
        key=lambda x: x["channel"],
    )
    sm_rows = sorted(
        (x for x in lines if x["experiment"] == "grid" and x["kind"] == "smooth_sweep"),
        key=lambda x: x["smooth"],
    )
    bh = _first(lines, "run", name="bh", span="all")["excess_sharpe"]
    qtr = _first(lines, "run", name="control-qtr", span="all")["excess_sharpe"]
    mid_nets = [r["net_sharpe"] for r in ch_rows if r["channel"] >= 40]

    fig = Figure(
        [
            "Across 40 to 120-day channels at N/4 smoothing, net Sharpe stays",
            f"on a flat plateau ({min(mid_nets):.2f} to {max(mid_nets):.2f}), while S = 1 loses "
            "0.54 to churn",
        ],
        [
            "Diagnostic sweeps (not trials). Open dots: gross Sharpe; filled dots: net Sharpe "
            "after Coinbase fees and spreads.",
            f"Large dot: registered (60, 15). Dashed lines: 52% quarterly control ({qtr:.2f}) "
            f"and buy & hold ({bh:.2f})",
        ],
        "Two side-by-side line charts of gross and net Sharpe ratios. Left: channel lengths 20 to "
        "120 days at N/4 smoothing, showing net Sharpe rising from 0.94 at N=20 to a plateau near "
        "1.06–1.10 for N=40–120. Right: smoothing lengths 1 to 30 days at N=60, showing net Sharpe "
        "rising from 0.97 at S=1 to 1.23 at S=30.",
    )
    left_p, right_p = columns(
        fig, 2, 56, fig.body_top + 26, 230, (12, 128), (0.85, 1.62), gap=52, right=28
    )
    right_p.x_range = (-1, 32)
    fig.motion = ".dash{stroke-dasharray:5 3}"

    for p, rows, xkey, xticks, xlbl, title in (
        (
            left_p,
            ch_rows,
            "channel",
            [20, 40, 60, 90, 120],
            "channel window N (days, S = N/4)",
            "channel length sweep",
        ),
        (
            right_p,
            sm_rows,
            "smooth",
            [1, 5, 10, 15, 20, 30],
            "smoothing window S (days, N = 60)",
            "smoothing length sweep",
        ),
    ):
        p.grid_x(xticks, 0)
        p.grid_y([0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6], 1)
        p.head(title)
        p.x_title(xlbl)
        # Reference horizontal lines for B&H and 52% quarterly control.
        fig.line(p.left, p.y(bh), p.left + p.width, p.y(bh), "dip dash")
        fig.line(p.left, p.y(qtr), p.left + p.width, p.y(qtr), "line sc3 dash")
        xs = [r[xkey] for r in rows]
        p.curve(xs, [r["gross_sharpe"] for r in rows], "line sc2")
        p.curve(xs, [r["net_sharpe"] for r in rows], "line sc1")
        for r in rows:
            rad = 5.0 if r["registered"] else 3.2
            fig.dot(p.x(r[xkey]), p.y(r["gross_sharpe"]), rad, "open sc2")
            fig.dot(p.x(r[xkey]), p.y(r["net_sharpe"]), rad, "fc1 ring")

    fig.text(right_p.left + right_p.width - 2, right_p.y(bh) - 5, "B&H", "small", "end")
    fig.text(right_p.left + right_p.width - 2, right_p.y(qtr) - 5, "52% qtr", "small", "end")
    below = left_p.top + left_p.height
    fig.legend(
        below + 50,
        [("fc1", "net Sharpe"), ("fc2", "gross Sharpe"), ("fc3", "52% quarterly control")],
    )
    fig.bottom += 42
    return fig.render()


FIGURES = {
    PAPER / "media" / "growth.svg": growth,
    PAPER / "media" / "placebo.svg": placebo,
    PAPER / "media" / "decomposition.svg": decomposition,
    PAPER / "media" / "windows.svg": windows,
}
