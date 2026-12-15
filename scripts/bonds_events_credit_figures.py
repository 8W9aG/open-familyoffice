"""The figures of the paper on ``bonds-hourly-events-credit-equal`` (#3011).

``scripts/bonds_events_credit_study.py`` writes ``results.jsonl``. ``scripts/paper_figures.py``
registers each figure here so ``tests/test_paper_figures.py`` redraws them and fails if stale.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bonds_events_credit_study import PAPER  # noqa: E402
from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel, columns  # noqa: E402

CYCLE = "10s"  # loop duration for the animated build-up in Figure 1
WEALTH_SERIES = (
    ("eq", "line sc1", "fc1", "equal-weight book, net"),
    ("bh", "line sc2", "fc2", "buy and hold (TLT and VWEHX)"),
    ("bh_dn", "line sc3 dash", "fc3", "buy and hold scaled to book volatility"),
)
ERA_BOUNDS = (1980, 1990.5, 2002.6, 2014.0, 2027.0)
ERA_NAMES = (
    "1980-1990 (bills only)",
    "1990-2002 (credit only)",
    "2002-2013 (all three)",
    "2014-2026 (post-2013)",
)
ERA_SPANS = (
    ("1990-2002", "1990-2002"),
    ("2002-2013", "2002-2013"),
    ("2014-2026", "2014-2026"),
    ("1980-2026", "1980-2026"),
)
ERA_BARS = (
    ("eq", "fc1", "equal book"),
    ("vwehx-lending-standards-level", "fc2", "credit sleeve"),
    ("fomc-window-tlt", "fc3", "FOMC sleeve"),
    ("tlt-auction-intraday-pressure", "fneutral", "auction sleeve"),
)
BOOT_SPANS = (
    ("1980-2026", "1980-2026"),
    ("1990-2026", "1990-2026"),
    ("2002-2026", "2002-2026"),
    ("2014-2026", "2014-2026"),
)


def _year(month: str) -> float:
    """Convert ``YYYY-MM`` to a decimal year at month midpoint.

    Args:
        month: Month string ``YYYY-MM``.

    Returns:
        Decimal year.
    """
    return int(month[:4]) + (int(month[5:]) - 0.5) / 12.0


def _step_labels(fig: Figure, x: float, y: float, starts: list[float]) -> list[str]:
    """Attach animated era labels to Figure 1.

    Args:
        fig: Target figure.
        x: Left x-coordinate.
        y: Baseline y-coordinate.
        starts: Start percentages for each era.

    Returns:
        CSS rules for the counter labels.
    """
    styles: list[str] = []
    for (cls, css), name in zip(counter("bec", starts, CYCLE), ERA_NAMES, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(x, y, f"era: {name}", "head")
        fig.marks.append("</g>")
    return styles


def wealth(lines: list[dict]) -> str:  # long-function: two-panel animated wealth and drawdown chart
    """Figure 1, animated: growth of 1 and drawdown from peak, 1980 to 2026.

    Args:
        lines: Recorded rows from ``results.jsonl``.

    Returns:
        The SVG markup.
    """
    months = [r for r in lines if r["kind"] == "path"]
    xs = [_year(m["month"]) for m in months]
    end = months[-1]
    min_eq_dd = min(m["eq_dd"] for m in months) * 100
    min_bh_dd = min(m["bh_dd"] for m in months) * 100
    min_dn_dd = min(m["bh_dn_dd"] for m in months) * 100
    fig = Figure(
        [
            f"The book grew 1 to {end['eq']:.2f} against buy and hold's {end['bh']:.2f}; "
            "at matched volatility,",
            f"buy and hold had a smaller drawdown ({min_dn_dd:.1f}% against {min_eq_dd:.1f}%)",
        ],
        [
            "Month-end growth of 1 (top) and drawdown from peak in percent (bottom), net of costs "
            "and before tax, 1980-2026.",
            "Vertical lines mark 1990 (credit sleeve starts), 2002 (TLT event sleeves start) "
            "and 2014. Built up one era at a time.",
        ],
        f"Two stacked line charts from 1980 to 2026. Wealth ends at {end['eq']:.2f} for the "
        f"equal-weight book, {end['bh']:.2f} for buy and hold, and {end['bh_dn']:.2f} for buy "
        f"and hold scaled to the book's monthly volatility. Maximum monthly drawdown is "
        f"{min_eq_dd:.1f}% for the book, {min_bh_dd:.1f}% for buy and hold, and {min_dn_dd:.1f}% "
        "for scaled buy and hold.",
    )
    first, last = xs[0] - 0.4, xs[-1] + 0.4
    top_w = max(max(m[k] for m in months) for k, _, _, _ in WEALTH_SERIES)
    p_top = Panel(fig, (64, fig.body_top + 22, 620, 175), (first, last), (0, top_w * 1.08))
    p_bot = Panel(fig, (64, p_top.top + p_top.height + 44, 620, 125), (first, last), (-32, 2))
    p_top.grid_y([1, 4, 8, 12, 16], 0)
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
    styles = [reveal(f"be{k}", at, CYCLE) for k, at in enumerate(starts)]
    for k, (lo, hi) in enumerate(zip(ERA_BOUNDS, ERA_BOUNDS[1:], strict=False)):
        # Start each era at the prior era's final month so curves connect seamlessly.
        idx = [i for i, x in enumerate(xs) if lo <= x < hi]
        idx = ([idx[0] - 1] if idx[0] > 0 else []) + idx
        fig.marks.append(f'<g class="be{k}">')
        for key, cls, _, _ in WEALTH_SERIES:
            p_top.curve([xs[i] for i in idx], [months[i][key] for i in idx], cls)
            p_bot.curve([xs[i] for i in idx], [months[i][f"{key}_dd"] * 100 for i in idx], cls)
        if k == n_eras - 1:
            fig.text(p_top.x(last) + 5, p_top.y(end["bh"]) + 4, f"B&H {end['bh']:.1f}", "small")
            fig.text(p_top.x(last) + 5, p_top.y(end["eq"]) - 2, f"book {end['eq']:.1f}", "small")
            fig.text(
                p_top.x(last) + 5, p_top.y(end["bh_dn"]) + 10, f"scaled {end['bh_dn']:.1f}", "small"
            )
        fig.marks.append("</g>")
    below = p_bot.top + p_bot.height
    styles.extend(_step_labels(fig, p_bot.left, below + 36, starts))
    fig.motion = "".join(styles)
    fig.legend(below + 60, [(c, n) for _, _, c, n in WEALTH_SERIES])
    fig.bottom = below + 88
    return fig.render()


def eras(lines: list[dict]) -> str:  # long-function: four-era grouped bar chart
    """Figure 2: annualised daily Sharpe ratio over bills by era for the book and each sleeve.

    Args:
        lines: Recorded rows from ``results.jsonl``.

    Returns:
        The SVG markup.
    """
    by_span = {
        r["span"]: r["series"] for r in lines if r["kind"] == "span" and r["freq"] == "daily"
    }
    s14 = by_span["2014-2026"]
    fig = Figure(
        [
            "The book never beats its best sleeve in any single era; after 2013, both",
            f"the credit ({s14['vwehx-lending-standards-level']['sharpe']:+.2f}) and auction "
            f"({s14['tlt-auction-intraday-pressure']['sharpe']:+.2f}) sleeves vanish",
        ],
        [
            "Daily annualised Sharpe ratio over three-month Treasury bills, net of costs, "
            "in three active eras and over the full record.",
            "In 1990-2002 only the credit sleeve traded; "
            "the two TLT event sleeves held bills (0.00).",
        ],
        "Grouped bar chart across four spans: 1990-2002, 2002-2013, 2014-2026, and 1980-2026. "
        "In 2002-2013 the credit sleeve leads at 0.98 and auctions earn 0.76, lifting the book "
        "to 0.88. In 2014-2026 credit is -0.03 and auctions -0.01, leaving FOMC (0.54) to carry "
        "the book at 0.21. Over 1980-2026 the book (0.42) edges past its best sleeve (0.39) "
        "only because different sleeves lead in different eras.",
    )
    (panel,) = columns(
        fig, 1, 64, fig.body_top + 24, 225, (-0.5, len(ERA_SPANS) - 0.5), (-0.15, 1.15)
    )
    panel.grid_y([0.0, 0.25, 0.5, 0.75, 1.0], 2)
    panel.horizontal(0.0, "dip")
    panel.head("daily annualised Sharpe ratio over bills")
    offsets = (-0.30, -0.10, 0.10, 0.30)
    width = panel.x(0.18) - panel.x(0.0)
    bottom = panel.top + panel.height
    for k, (span_key, label) in enumerate(ERA_SPANS):
        # Place four sleeve/book bars side by side for each historical era.
        row = by_span[span_key]
        for shift, (skey, cls, _) in zip(offsets, ERA_BARS, strict=True):
            val = row[skey]["sharpe"]
            cx = panel.x(k + shift)
            y0, yv = panel.y(0.0), panel.y(val)
            fig.bar(cx - width / 2, min(y0, yv), width, max(abs(yv - y0), 1.0), cls)
            ty = yv - 4 if val >= 0 else yv + 10
            fig.text(cx, ty, f"{val:+.2f}" if val != 0 else "0.00", "small", "middle")
        fig.text(panel.x(k), bottom + 16, label, "small", "middle")
    fig.legend(bottom + 42, [(c, n) for _, c, n in ERA_BARS])
    fig.bottom = bottom + 68
    return fig.render()


def risk_matched(lines: list[dict]) -> str:  # long-function: bootstrap CIs and drawdowns
    """Figure 3: monthly Sharpe-difference bootstrap intervals and risk-matched drawdowns.

    Args:
        lines: Recorded rows from ``results.jsonl``.

    Returns:
        The SVG markup.
    """
    rm = {r["span"]: r for r in lines if r["kind"] == "risk_matched" and r["freq"] == "monthly"}
    m_full = next(
        r
        for r in lines
        if r["kind"] == "span" and r["freq"] == "monthly" and r["span"] == "1980-2026"
    )
    eq_dd = abs(m_full["series"]["eq"]["max_drawdown"]) * 100
    bh_dd = abs(m_full["series"]["bh"]["max_drawdown"]) * 100
    dn_dd = abs(rm["1980-2026"]["bh_dn_dd"]) * 100
    up_dd = abs(rm["1980-2026"]["eq_up_dd"]) * 100
    fig = Figure(
        [
            "At matched risk, the Sharpe gap never clears zero and the drawdown",
            "advantage reverses against buy and hold",
        ],
        [
            "Left: paired circular block-bootstrap 95% intervals for monthly Sharpe difference",
            "(book minus buy and hold, 6-month blocks, 5,000 draws). Right: 1980-2026 max monthly",
            "drawdown (%) unscaled, with B&H scaled down (0.25×), "
            "and with the book scaled up (4.04×).",
        ],
        "Two-panel figure. Left panel shows four horizontal 95% bootstrap intervals for the "
        "monthly Sharpe difference (1980-2026, 1990-2026, 2002-2026, 2014-2026); every interval "
        "crosses zero, with P(<=0) between 25% and 35%. Right panel compares maximum monthly "
        f"drawdowns: unscaled {eq_dd:.1f}% vs {bh_dd:.1f}%; benchmark scaled down {eq_dd:.1f}% "
        f"vs {dn_dd:.1f}%; book scaled up {up_dd:.1f}% vs {bh_dd:.1f}%.",
    )
    p_left = Panel(
        fig, (88, fig.body_top + 26, 295, 210), (-0.6, 0.8), (-0.5, len(BOOT_SPANS) - 0.5)
    )
    p_left.grid_x([-0.5, 0.0, 0.5], 1)
    p_left.vertical(0.0, "dip")
    p_left.head("monthly Sharpe diff (book - B&H)")
    for i, (skey, label) in enumerate(BOOT_SPANS):
        # Draw each span's 95% bootstrap interval with its point estimate and p-value.
        row = rm[skey]
        y = p_left.y(len(BOOT_SPANS) - 1 - i)
        x_lo, x_pt, x_hi = p_left.x(row["ci_lo"]), p_left.x(row["sr_diff"]), p_left.x(row["ci_hi"])
        fig.marks.append(
            f'<line x1="{x_lo:.1f}" y1="{y:.1f}" x2="{x_hi:.1f}" y2="{y:.1f}" class="line sc1"/>'
        )
        fig.marks.append(f'<circle cx="{x_pt:.1f}" cy="{y:.1f}" r="3.5" class="fc1"/>')
        fig.text(p_left.left - 8, y + 4, label, "small", "end")
        fig.text(
            x_pt,
            y - 8,
            f"{row['sr_diff']:+.2f} (p={row['p_le_0']:.2f})",
            "small",
            "middle",
        )

    p_right = Panel(fig, (450, fig.body_top + 26, 290, 210), (-0.5, 2.5), (0, 38))
    p_right.grid_y([0, 10, 20, 30], 0)
    p_right.head("1980-2026 max monthly drawdown, %")
    groups = (
        ("unscaled", eq_dd, bh_dd),
        ("B&H 0.25×", eq_dd, dn_dd),
        ("book 4.04×", up_dd, bh_dd),
    )
    bw = p_right.x(0.32) - p_right.x(0.0)
    bot = p_right.top + p_right.height
    for k, (lbl, v_book, v_bh) in enumerate(groups):
        for shift, val, cls in ((-0.18, v_book, "fc1"), (0.18, v_bh, "fc2")):
            cx = p_right.x(k + shift)
            fig.bar(cx - bw / 2, p_right.y(val), bw, bot - p_right.y(val), cls)
            fig.text(cx, p_right.y(val) - 4, f"{val:.1f}%", "small", "middle")
        fig.text(p_right.x(k), bot + 16, lbl, "small", "middle")
    fig.legend(bot + 42, [("fc1", "equal-weight book"), ("fc2", "buy and hold")])
    fig.bottom = bot + 68
    return fig.render()


FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (wealth, eras, risk_matched)}
