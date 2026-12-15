"""The figures of the paper on ``crypto-dollar-falling`` (#2961), from its recorded results.

``scripts/dollar_falling_study.py`` writes the results. ``scripts/paper_figures.py``
registers each figure here, so ``tests/test_paper_figures.py`` redraws them and fails if any
file differs from the recorded results.
"""

from __future__ import annotations

import math
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel, columns  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "crypto-dollar-falling"
CYCLE = "10s"  # the animated figure's loop
# Growth chart lines: (key, stroke class, dash, legend fill, legend label, short end label).
GROWTH_RUNS = (
    ("rule", "line sc1", "", "fc1", "the rule (0% after rise, 46% exp.)", "rule"),
    ("benchmark", "line sc3", "", "fc3", "benchmark (quarterly reset, 100%)", "benchmark"),
    ("vol-control", "line sc2", "5 3", "fc2", "vol-matched control (69% flat, dashed)", "vol ctrl"),
    ("control", "line sc2", "", "fc2", "exposure control (46% flat, solid)", "exp ctrl"),
    (
        "inverted",
        "line sneutral",
        "3 3",
        "fneutral",
        "inverted gate (100% after rise, dashed)",
        "inverted",
    ),
)
BINS = 30


def _first(lines: list[dict], kind: str, **match: object) -> dict:
    """Return the first result line matching ``kind`` and all key-value pairs.

    Args:
        lines: The paper's results.
        kind: Experiment name.
        **match: Key-value constraints.

    Returns:
        Matching result dict.
    """
    return next(
        x for x in lines if x["experiment"] == kind and all(x.get(k) == v for k, v in match.items())
    )


def _year(day: str) -> float:
    """Convert ``YYYY-MM-DD`` to decimal year for an x axis.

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
        value: Return fraction.

    Returns:
        Formatted string such as ``"+58%"`` or ``"−9%"``.
    """
    return f"{value:+.0%}".replace("-", "−")


def _log_axis(panel: Panel, ticks: list[float], fmt: str = "{:g}") -> None:
    """Draw log10 grid lines labelled with plain numeric tick values.

    Args:
        panel: Target panel in log10 y units.
        ticks: Positive tick values.
        fmt: Label format string.
    """
    panel.grid_y([math.log10(t) for t in ticks], labels=False)
    for t in ticks:
        panel.figure.text(panel.left - 7, panel.y(math.log10(t)) + 4, fmt.format(t), "small", "end")


def quarters(lines: list[dict]) -> str:  # long-function: animated figure with layout and motion
    """Figure 1, animated: each quarter's full-size return by dollar state, built year by year.

    Args:
        lines: The paper's results.

    Returns:
        SVG text.
    """
    rows = [x for x in lines if x["experiment"] == "quarter"]
    sp = _first(lines, "split", span="all")
    fig = Figure(
        [
            f"In the {sp['n_fell']} quarters after the dollar fell, the coins averaged "
            f"{_pct(sp['mean_fell'])}. In the {sp['n_rose']} after it rose, "
            f"{_pct(sp['mean_rose'])}",
            f"Medians are {_pct(sp['median_fell'])} and {_pct(sp['median_rose'])} "
            f"(Welch t = {sp['welch_t']:.2f}, shift p = {sp['shift_p']:.3f})",
        ],
        [
            "Quarterly return of the full-size BTC and ETH book, net of costs, on a log scale "
            "of growth.",
            "Filled dots: after a dollar fall (rule held coins). Rings: after a rise (held bills). "
            "2018Q4 flipped under #2321",
        ],
        f"Forty-five quarterly returns from late 2015 to late 2026 on a log scale from −70% to "
        f"+300%. Filled dots after a dollar fall sit mostly above zero "
        f"(mean {_pct(sp['mean_fell'])}). Rings after a dollar rise sit mostly below or near zero "
        f"(mean {_pct(sp['mean_rose'])}), with one ring at +261% in 2017Q1 and the borderline "
        "2018Q4 crash at −41% labelled.",
    )
    lo, hi = math.log10(0.28), math.log10(4.2)
    (panel,) = columns(fig, 1, 60, fig.body_top + 24, 300, (2015.6, 2027.2), (lo, hi), right=125)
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
    q18_pos = None
    for k, year in enumerate(years):
        fig.marks.append(f'<g class="qy{k}">')
        for r in (r for r in rows if int(r["quarter"][:4]) == year):
            x = panel.x(_year(r["start"]) + 0.125)
            y = panel.y(math.log10(1 + r["returns"]["full"]))
            if r["rose"]:
                fig.dot(x, y, 4.5, "open sc2")
            else:
                fig.dot(x, y, 4.0, "fc1")
            if r["quarter"] == "2018Q4":
                q18_pos = (x, y)
        fig.marks.append("</g>")
    styles.append(reveal("qmean", 76.0, CYCLE))
    fig.marks.append('<g class="qmean">')
    for key, cls, name in (("mean_fell", "line sc1", "after fall"),
                           ("mean_rose", "line sc2", "after rise")):  # fmt: skip
        y = panel.y(math.log10(1 + sp[key]))
        fig.line(panel.left, y, panel.left + panel.width, y, cls)
        fig.text(panel.left + panel.width + 6, y + 4, f"{name} {_pct(sp[key])}", "small")
    if q18_pos is not None:
        qx, qy = q18_pos
        fig.line(qx + 6, qy + 2, qx + 26, qy + 14, "dip")
        fig.text(qx + 29, qy + 17, "2018Q4 (−41%, #2321)", "small")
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
            ("fc1", "after dollar fell: held coins (100%)"),
            ("fc2", "after dollar rose: held bills (0%)"),
        ],
    )
    fig.bottom += 60
    return fig.render()


def growth(lines: list[dict]) -> str:  # long-function: one figure, its text and curves first
    """Figure 2: weekly log-scale growth of 1 for the rule, controls, benchmark, and inverted gate.

    Args:
        lines: The paper's results.

    Returns:
        SVG text.
    """
    curves = _first(lines, "curves")
    end = {k: curves[k][-1][1] for k, *_ in GROWTH_RUNS}
    fig = Figure(
        [
            f"At 46% exposure, the rule ends at {end['rule']:,.0f}× against {end['control']:.0f}× "
            f"for the exposure control",
            f"The vol-matched control ends at {end['vol-control']:.0f}×, the benchmark at "
            f"{end['benchmark']:.0f}×, and inverted at {end['inverted']:.1f}×",
        ],
        [
            "Weekly growth of 1, net of costs, before tax, on a log scale from October 2015 to "
            "December 2026.",
            "Controls hold the rule's quarterly book at constant 46.4% (exposure) or 68.9% "
            "(volatility) with no gate",
        ],
        "Five lines on a log scale from 0.1 to 3,000 across October 2015 to December 2026. "
        "The rule finishes highest at 1,428×, above the quarterly-reset benchmark at 445×, "
        "the volatility-matched control at 259×, and the exposure-matched control at 84×. "
        "The inverted binary gate falls below 1 and ends at 0.2×.",
    )
    (panel,) = columns(
        fig,
        1,
        55,
        fig.body_top + 24,
        300,
        (2015.7, 2027.0),
        (math.log10(0.1), math.log10(6000)),
        right=125,
    )
    _log_axis(panel, [0.1, 1, 10, 100, 1000])
    panel.grid_x(list(range(2016, 2027, 2)), 0)
    panel.head("growth of 1, log scale")
    # Plot each curve with distinct line style so the chart works without colour.
    for key, line_cls, dash, *_ in GROWTH_RUNS:
        rows = curves[key]
        pts = "L".join(
            f"{panel.x(_year(r[0])):.1f} {panel.y(math.log10(max(r[1], 1e-4))):.1f}" for r in rows
        )
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        fig.marks.append(f'<path class="{line_cls}"{extra} d="M{pts}"/>')
    last_y = -1e9
    for value, key in sorted(((math.log10(end[k]), k) for k, *_ in GROWTH_RUNS), reverse=True):
        y = max(panel.y(value) + 4, last_y + 14)
        label = next(r[5] for r in GROWTH_RUNS if r[0] == key)
        val_txt = f"{end[key]:,.0f}×" if end[key] >= 10 else f"{end[key]:.1f}×"
        fig.text(panel.x(2027.0) + 6, y, f"{label} {val_txt}", "small")
        last_y = y
    below = panel.top + panel.height
    fig.legend(below + 40, [(r[3], r[4]) for r in GROWTH_RUNS[:2]])
    fig.legend(below + 60, [(r[3], r[4]) for r in GROWTH_RUNS[2:4]])
    fig.legend(below + 80, [(r[3], r[4]) for r in GROWTH_RUNS[4:]])
    fig.bottom += 60
    return fig.render()


def placebo(lines: list[dict]) -> str:  # long-function: histogram plus shifted ticks and markers
    """Figure 3: the rule and pre-#2321 gate among 2,000 random and 44 shifted binary gates.

    Args:
        lines: The paper's results.

    Returns:
        SVG text.
    """
    pl = _first(lines, "placebo")
    values = [v[0] for v in pl["values"]]
    shifted = pl["shifted_values"]
    share, rule = pl["sharpes"]["share_at_or_above"], pl["sharpe"]
    pre, pre_share = pl["pre_2321_sharpe"], pl["pre_2321_sharpes"]["share_at_or_above"]
    lo = math.floor(min(values + shifted) * 10) / 10
    hi = max(math.ceil(max(values + shifted + [rule]) * 5) / 5, 1.7)
    width = (hi - lo) / BINS
    counts = [0] * BINS
    for v in values:
        counts[min(BINS - 1, max(0, int((v - lo) / width)))] += 1
    top = max(counts)
    fig = Figure(
        [
            f"Of {pl['draws']:,} random binary gates, {share:.1%} reach the rule's {rule:.2f} "
            f"Sharpe ratio",
            f"With 2018Q4 open (pre-#2321, {pre:.2f}), {pre_share:.1%} reach it; "
            f"0 of {len(shifted)} shifted gates do",
        ],
        [
            "Bars: IID Sharpe ratio over bills of 2,000 random orders of the 24 bill quarters "
            "(median 0.70, 95th percentile 1.17).",
            "Ticks below: 44 circular shifts keeping the runs. Lines: rule (solid) and "
            "pre-#2321 gate (dashed)",
        ],
        f"A histogram of {pl['draws']:,} random binary-gate Sharpe ratios centred near "
        f"{pl['sharpes']['p50']:.2f}. A solid vertical line at {rule:.2f} marks the rule and a "
        f"dashed vertical line at {pre:.2f} marks the pre-#2321 gate, both far into the right "
        f"tail. All {len(shifted)} circular-shifted ticks sit to the left of both lines.",
    )
    (panel,) = columns(fig, 1, 60, fig.body_top + 24, 240, (lo, hi), (0, top * 1.15), right=55)
    step = 0.2
    x_ticks = [round(lo + k * step, 1) for k in range(int(math.floor((hi - lo) / step + 1e-9)) + 1)]
    panel.grid_x(x_ticks, 1)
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
    # Dashed line for pre-#2321, solid line for rule
    fig.marks.append(
        f'<path class="line sc3" stroke-dasharray="4 3" '
        f'd="M{panel.x(pre):.1f} {panel.top:.1f}L{panel.x(pre):.1f} {base + 8:.1f}"/>'
    )
    fig.text(panel.x(pre) - 6, panel.top + 22, f"pre-#2321 {pre:.2f}", "small", "end")
    fig.line(panel.x(rule), panel.top, panel.x(rule), base + 8, "line sc1")
    fig.text(panel.x(rule) + 6, panel.top + 14, f"rule {rule:.2f}", "small", "start")
    fig.text(
        panel.x((lo + hi) / 2),
        base + 30,
        "IID Sharpe ratio over bills, net of costs",
        "small",
        "middle",
    )
    fig.bottom += 50
    return fig.render()


def sizes(lines: list[dict]) -> str:  # long-function: two-panel figure, its text first
    """Figure 4: two-panel off-state size diagnostic (Sharpe ratio and maximum drawdown).

    Args:
        lines: The paper's results.

    Returns:
        SVG text.
    """
    rows = sorted((x for x in lines if x["experiment"] == "size"), key=lambda x: x["low"])
    s0 = rows[0]
    s5 = next(r for r in rows if abs(r["low"] - 0.5) < 1e-6)
    fig = Figure(
        [
            f"Going to 0% after a rise hits a {s0['excess_sharpe']:.2f} Sharpe ratio, "
            f"but deepens drawdown vs a flat 46% book",
            f"At 0.5 (rising-half, SR {s5['excess_sharpe']:.2f}), drawdown stays "
            f"{s5['max_dd']:.0%} against {s5['flat_max_dd']:.0%} for its flat control",
        ],
        [
            "Size after a dollar rise (0 = this rule, 0.5 = rising-half, 1 = no gate) vs flat "
            "books at the same mean exposure.",
            "Left: IID Sharpe ratio over bills. Right: maximum drawdown (%). Diagnostic only, "
            "not trials",
        ],
        "Two side-by-side line charts over the off-state size from 0 to 1. On the left, the "
        "gated Sharpe ratio stays near 1.48 to 1.49 at sizes 0 and 0.25, then falls to 1.39 "
        "at 0.5 and 1.11 at 1.0, always above the flat book near 1.11 to 1.17. On the right, "
        "gated maximum drawdown is 67.5% at size 0 (above the flat 46% book's 56.7%), drops "
        "below the flat book from size 0.25 to 0.75, and meets it at 88.0% at size 1.0.",
    )
    p_sr, p_dd = columns(
        fig, 2, 55, fig.body_top + 24, 230, (-0.05, 1.05), (1.0, 1.55), gap=70, right=30
    )
    p_dd = Panel(fig, (p_dd.left, p_dd.top, p_dd.width, p_dd.height), (-0.05, 1.05), (50.0, 95.0))
    xs = [r["low"] for r in rows]

    # Left panel shows Sharpe ratio, and right panel shows drawdown for the same sizes.
    p_sr.grid_x([0.0, 0.25, 0.5, 0.75, 1.0], 2)
    p_sr.grid_y([1.0, 1.1, 1.2, 1.3, 1.4, 1.5], 1)
    p_sr.head("IID Sharpe ratio over bills")
    p_sr.curve(xs, [r["excess_sharpe"] for r in rows], "line sc1")
    p_sr.curve(xs, [r["flat_sharpe"] for r in rows], "line sc2")
    for r in rows:
        rad = 4.5 if r["registered"] else 3.0
        p_sr.figure.dot(p_sr.x(r["low"]), p_sr.y(r["excess_sharpe"]), rad, "fc1 ring")
        p_sr.figure.dot(p_sr.x(r["low"]), p_sr.y(r["flat_sharpe"]), 3.0, "fc2 ring")
    p_sr.x_title("size after dollar rose")

    p_dd.grid_x([0.0, 0.25, 0.5, 0.75, 1.0], 2)
    p_dd.grid_y([50.0, 60.0, 70.0, 80.0, 90.0], 0)
    p_dd.head("maximum drawdown (%)")
    p_dd.curve(xs, [r["max_dd"] * 100.0 for r in rows], "line sc1")
    p_dd.curve(xs, [r["flat_max_dd"] * 100.0 for r in rows], "line sc2")
    for r in rows:
        rad = 4.5 if r["registered"] else 3.0
        p_dd.figure.dot(p_dd.x(r["low"]), p_dd.y(r["max_dd"] * 100.0), rad, "fc1 ring")
        p_dd.figure.dot(p_dd.x(r["low"]), p_dd.y(r["flat_max_dd"] * 100.0), 3.0, "fc2 ring")
    p_dd.x_title("size after dollar rose")

    below = p_sr.top + p_sr.height
    fig.legend(
        below + 52,
        [("fc1", "gated (larger dot: this rule, 0.0)"), ("fc2", "flat at the same mean exposure")],
    )
    fig.bottom += 45
    return fig.render()


FIGURES = {
    PAPER / "media" / "quarters.svg": quarters,
    PAPER / "media" / "growth.svg": growth,
    PAPER / "media" / "placebo.svg": placebo,
    PAPER / "media" / "sizes.svg": sizes,
}
