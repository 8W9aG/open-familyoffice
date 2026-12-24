"""The figures of the paper on ``bonds-hourly-events-credit-minvar`` (#3564).

``scripts/bonds_minvar_study.py`` writes ``results.jsonl``. ``scripts/paper_figures.py``
registers each figure here so ``tests/test_paper_figures.py`` redraws them and fails if stale.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bonds_events_credit_figures import ERA_BOUNDS, ERA_NAMES, _year  # noqa: E402
from bonds_minvar_study import PAPER  # noqa: E402
from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

from open_familyoffice.evaluation.verdict import DSR_LEVEL  # noqa: E402

CYCLE = "10s"  # loop duration for the animated build-up in Figure 1
WEALTH_SERIES = (
    ("mv", "line sc1", "fc1", "minimum-variance book, net"),
    ("eq", "line sc3", "fc3", "equal-thirds book (the family's other trial)"),
    ("bh", "line sc2", "fc2", "buy and hold (TLT and VWEHX)"),
)
SHARPE_SPANS = (("1980-2026", "1980-2026"), ("2002-2026", "2002-2026"), ("2014-2026", "2014-2026"))
SHARPE_BARS = (("mv", "fc1", "minimum-variance book"), ("bh", "fc2", "buy and hold"),
               ("eq", "fc3", "equal-thirds book"))  # fmt: skip
DSR_BARS = (
    ("psr_1trial_bar", "per bar, 1 trial"),
    ("dsr_2trials_bar", "per bar, 2 trials"),
    ("psr_1trial_daily", "daily, 1 trial"),
    ("dsr_2trials_daily", "daily, 2 trials"),
)
MOVED = 0.001  # a year whose return changed by 0.1% or more counts as moved in Figure 2


def _era_labels(fig: Figure, x: float, y: float, starts: list[float]) -> list[str]:
    """Attach the animated era labels to Figure 1.

    Args:
        fig: The figure.
        x: The left x-coordinate.
        y: The baseline y-coordinate.
        starts: The start percentage of each era in the cycle.

    Returns:
        The CSS rules of the labels.
    """
    styles: list[str] = []
    for (cls, css), name in zip(counter("bmv", starts, CYCLE), ERA_NAMES, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(x, y, f"era: {name}", "head")
        fig.marks.append("</g>")
    return styles


def wealth(lines: list[dict]) -> str:  # long-function: two-panel animated wealth and drawdown chart
    """Figure 1, animated: growth of 1 and drawdown from peak, 1980 to 2026.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG markup.
    """
    months = [r for r in lines if r["kind"] == "path"]
    xs = [_year(m["month"]) for m in months]
    end = months[-1]
    dd = {k: min(m[f"{k}_dd"] for m in months) * 100 for k, _, _, _ in WEALTH_SERIES}
    fig = Figure(
        [
            f"Minimum variance grew 1 to {end['mv']:.2f}, against {end['eq']:.2f} for equal "
            f"thirds and {end['bh']:.2f} for buy and hold,",
            f"with a drawdown of {-dd['mv']:.1f}% against {-dd['eq']:.1f}% and {-dd['bh']:.1f}%",
        ],
        [
            "Month-end growth of 1 (top) and drawdown from peak in percent (bottom), net of costs "
            "and before tax, 1980-2026.",
            "Vertical lines mark 1990 (credit sleeve starts), 2002 (TLT event sleeves start) "
            "and 2014. Built up one era at a time.",
        ],
        f"Two stacked line charts from 1980 to 2026. Wealth ends at {end['mv']:.2f} for the "
        f"minimum-variance book, {end['eq']:.2f} for the equal-thirds book and {end['bh']:.2f} "
        f"for buy and hold. The maximum monthly drawdown is {-dd['mv']:.1f}% for the "
        f"minimum-variance book, {-dd['eq']:.1f}% for equal thirds and {-dd['bh']:.1f}% for buy "
        "and hold. The minimum-variance book's deepest fall is in 2022.",
    )
    first, last = xs[0] - 0.4, xs[-1] + 0.4
    top_w = max(max(m[k] for m in months) for k, _, _, _ in WEALTH_SERIES)
    p_top = Panel(fig, (64, fig.body_top + 22, 620, 175), (first, last), (0, top_w * 1.08))
    p_bot = Panel(fig, (64, p_top.top + p_top.height + 44, 620, 125), (first, last), (-32, 2))
    p_top.grid_y([1, 4, 8, 12], 0)
    p_top.grid_x([1980, 1990, 2000, 2010, 2020, 2026], 0)
    p_top.head("growth of 1")
    p_top.horizontal(1.0, "dip")
    p_bot.grid_y([-30, -20, -10, 0], 0)
    p_bot.grid_x([1980, 1990, 2000, 2010, 2020, 2026], 0)
    p_bot.head("drawdown from peak, %")
    p_bot.horizontal(0.0, "dip")
    for yr, lbl in ((1990.5, "1990: credit"), (2002.6, "2002: +TLT"), (2014.0, "2014")):
        p_top.vertical(yr, "dip")
        p_bot.vertical(yr, "dip")
        fig.text(p_top.x(yr) + 3, p_top.top + 12, lbl, "small")

    n_eras = len(ERA_BOUNDS) - 1
    starts = [100.0 * k / n_eras * 0.8 for k in range(n_eras)]
    styles = [reveal(f"bm{k}", at, CYCLE) for k, at in enumerate(starts)]
    for k, (lo, hi) in enumerate(zip(ERA_BOUNDS, ERA_BOUNDS[1:], strict=False)):
        # Start each era at the prior era's last month, so that the curves join.
        idx = [i for i, x in enumerate(xs) if lo <= x < hi]
        idx = ([idx[0] - 1] if idx[0] > 0 else []) + idx
        fig.marks.append(f'<g class="bm{k}">')
        for key, cls, _, _ in WEALTH_SERIES:
            p_top.curve([xs[i] for i in idx], [months[i][key] for i in idx], cls)
            p_bot.curve([xs[i] for i in idx], [months[i][f"{key}_dd"] * 100 for i in idx], cls)
        if k == n_eras - 1:
            fig.text(p_top.x(last) + 5, p_top.y(end["bh"]) + 4, f"B&H {end['bh']:.1f}", "small")
            fig.text(p_top.x(last) + 5, p_top.y(end["mv"]) - 4, f"min-var {end['mv']:.1f}", "small")
            fig.text(p_top.x(last) + 5, p_top.y(end["eq"]) + 10, f"equal {end['eq']:.1f}", "small")
        fig.marks.append("</g>")
    below = p_bot.top + p_bot.height
    styles.extend(_era_labels(fig, p_bot.left, below + 36, starts))
    fig.motion = "".join(styles)
    fig.legend(below + 60, [(c, n) for _, _, c, n in WEALTH_SERIES])
    fig.bottom = below + 88
    return fig.render()


def clock(lines: list[dict]) -> str:  # long-function: one bar a year, with labels
    """Figure 2: how much each year's return changed when the members got their own clocks.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG markup.
    """
    years = [r for r in lines if r["kind"] == "clock_year" and r["year"] >= "1990"]
    info = next(r for r in lines if r["kind"] == "clock")
    best = max(years, key=lambda r: r["diff"])
    worst = min(years, key=lambda r: r["diff"])
    moved = sum(abs(r["diff"]) >= MOVED for r in years)
    fig = Figure(
        [
            f"Giving each member its own clock moved the book's return in {moved} years, "
            "both ways:",
            f"{best['diff'] * 100:+.1f}% in {best['year']} and {worst['diff'] * 100:+.1f}% "
            f"in {worst['year']}",
        ],
        [
            "Each year's return of the book under each member's own horizon (#3552), over its "
            "return when the quarterly",
            "credit sleeve decided at every hourly bar, minus 1, in percent. Net of costs, "
            "before tax. 1990-2026.",
        ],
        f"Bar chart by year from 1990 to 2026. Of {info['bars_compared']:,} bars, "
        f"{info['bars_differ']:,} differ between the two clocks. The largest gain is "
        f"{best['diff'] * 100:+.1f}% in {best['year']}, and the largest loss is "
        f"{worst['diff'] * 100:+.1f}% in {worst['year']}. Most years do not change.",
    )
    lo = min(r["diff"] for r in years) * 100
    hi = max(r["diff"] for r in years) * 100
    first, last = int(years[0]["year"]) - 0.7, int(years[-1]["year"]) + 0.7
    panel = Panel(fig, (64, fig.body_top + 24, 640, 230), (first, last), (lo - 2, hi + 2))
    panel.grid_y([-5, 0, 5, 10], 0)
    panel.grid_x([1990, 2000, 2010, 2020, 2026], 0)
    panel.head("change in the year's return, %")
    panel.horizontal(0.0, "dip")
    width = (panel.x(1.0) - panel.x(0.0)) * 0.7
    y0 = panel.y(0.0)
    for r in years:
        val = r["diff"] * 100
        cx, yv = panel.x(int(r["year"])), panel.y(val)
        fig.bar(cx - width / 2, min(y0, yv), width, max(abs(yv - y0), 0.5),
                "fc1" if val >= 0 else "fc2")  # fmt: skip
        if abs(val) >= 2.0:
            fig.text(cx, yv - 4 if val >= 0 else yv + 11, f"{val:+.1f}", "small", "middle")
    bottom = panel.top + panel.height
    fig.legend(bottom + 30, [("fc1", "the new clock gained"), ("fc2", "the new clock lost")])
    fig.bottom = bottom + 56
    return fig.render()


def margins(lines: list[dict]) -> str:  # long-function: two panels of grouped bars
    """Figure 3: the Sharpe ratios by span and frequency, and the DSR by trial count.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG markup.
    """
    record = next(r for r in lines if r["kind"] == "record")
    monthly = {
        r["span"]: r["series"] for r in lines if r["kind"] == "span" and r["freq"] == "monthly"
    }
    full = monthly["1980-2026"]
    dsr = record["metrics"]
    fig = Figure(
        [
            f"On monthly returns the book's Sharpe ratio ({full['mv']['sharpe']:.2f}) is below buy "
            f"and hold's ({full['bh']['sharpe']:.2f}),",
            f"and over the family's two trials its DSR falls to {dsr['dsr_2trials_bar']:.2f} "
            f"per bar and {dsr['dsr_2trials_daily']:.2f} daily",
        ],
        [
            "Left: annualised Sharpe ratio over three-month bills on monthly returns, net of "
            "costs, before tax, by span.",
            "Right: the probabilistic Sharpe ratio over 1 trial and the deflated Sharpe ratio "
            f"over 2 trials, against the level {DSR_LEVEL}.",
        ],
        "Two panels. Left: grouped bars of the monthly Sharpe ratio for the minimum-variance "
        "book, buy and hold, and the equal-thirds book over 1980-2026, 2002-2026 and 2014-2026. "
        f"Over 1980-2026 they are {full['mv']['sharpe']:.2f}, {full['bh']['sharpe']:.2f} and "
        f"{full['eq']['sharpe']:.2f}. Right: four bars of the PSR and DSR, per bar and daily, "
        f"with a line at {DSR_LEVEL}. Only the per-bar value over 1 trial "
        f"({dsr['psr_1trial_bar']:.3f}) is above it.",
    )
    p_left = Panel(fig, (64, fig.body_top + 26, 360, 210), (-0.5, len(SHARPE_SPANS) - 0.5),
                   (-0.15, 0.75))  # fmt: skip
    p_left.grid_y([0.0, 0.25, 0.5], 2)
    p_left.horizontal(0.0, "dip")
    p_left.head("monthly Sharpe ratio over bills")
    width = p_left.x(0.22) - p_left.x(0.0)
    bot = p_left.top + p_left.height
    for k, (span, label) in enumerate(SHARPE_SPANS):
        for shift, (key, cls, _) in zip((-0.25, 0.0, 0.25), SHARPE_BARS, strict=True):
            val = monthly[span][key]["sharpe"]
            cx, y0, yv = p_left.x(k + shift), p_left.y(0.0), p_left.y(val)
            fig.bar(cx - width / 2, min(y0, yv), width, max(abs(yv - y0), 1.0), cls)
            fig.text(cx, yv - 4 if val >= 0 else yv + 10, f"{val:+.2f}", "small", "middle")
        fig.text(p_left.x(k), bot + 16, label, "small", "middle")

    p_right = Panel(fig, (480, fig.body_top + 26, 250, 210), (-0.5, len(DSR_BARS) - 0.5),
                    (0.80, 1.0))  # fmt: skip
    p_right.grid_y([0.8, 0.85, 0.9, 0.95, 1.0], 2)
    p_right.horizontal(DSR_LEVEL, "dip")
    p_right.head("PSR and DSR of the book")
    bw = p_right.x(0.6) - p_right.x(0.0)
    rb = p_right.top + p_right.height
    for k, (key, label) in enumerate(DSR_BARS):
        val = dsr[key]
        cx = p_right.x(k)
        fig.bar(cx - bw / 2, p_right.y(val), bw, rb - p_right.y(val),
                "fc1" if val >= DSR_LEVEL else "fneutral")  # fmt: skip
        fig.text(cx, p_right.y(val) - 4, f"{val:.3f}", "small", "middle")
        fig.text(cx, rb + 16 + 12 * (k % 2), label, "small", "middle")
    fig.legend(bot + 52, [(c, n) for _, c, n in SHARPE_BARS])
    fig.bottom = bot + 78
    return fig.render()


FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (wealth, clock, margins)}
