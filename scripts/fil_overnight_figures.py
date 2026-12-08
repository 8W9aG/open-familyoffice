"""Figures for the Filecoin overnight study (#1542): crypto moves and SPY sessions.

``scripts/paper_figures.py`` registers each figure, so ``tests/test_paper_figures.py`` checks
that every SVG matches ``papers/filecoin-overnight/results.jsonl``.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel, columns  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "filecoin-overnight"
CYCLE = "8s"  # the animated figure's loop
HOLD = 82.0  # percent of loop when final year appears; the remainder holds it


def _find(lines: list[dict[str, Any]], kind: str, **match: Any) -> dict[str, Any]:
    """Return the first result line matching ``kind`` and every keyword pair.

    Args:
        lines: Recorded result lines from ``results.jsonl``.
        kind: Required ``kind`` value.
        **match: More exact key-value filters.

    Returns:
        The matching result dictionary.
    """
    return next(
        r for r in lines if r["kind"] == kind and all(r.get(k) == v for k, v in match.items())
    )


def _frac_year(day: str) -> float:
    """Convert an ISO date string to a fractional year for time axes.

    Args:
        day: Date string in ``YYYY-MM-DD`` format.

    Returns:
        Fractional calendar year.
    """
    y, m, d = (int(p) for p in day.split("-"))
    return y + ((m - 1) * 30.4 + d - 1) / 365.25


def _year_curves(
    fig: Figure,
    panel: Panel,
    pts: list[list[Any]],
    years: list[int],
    starts: list[float],
) -> list[str]:
    """Draw year-by-year segments of close-to-close and open-to-close cumulative paths.

    Args:
        fig: Target figure object.
        panel: Coordinate panel for the curves.
        pts: Ordered ``[day, oc_sum, cc_sum]`` gated-night cumulative points.
        years: Calendar years covered by the gated nights.
        starts: Animation reveal percentages for each year.

    Returns:
        CSS animation rules for each year segment and counter label.
    """
    styles = [reveal(f"y{i}", at, CYCLE) for i, at in enumerate(starts)]
    # Prepend a zero anchor at the first gated date so the first year starts cleanly at 0%.
    full = [[pts[0][0], 0.0, 0.0], *pts]
    for i, year in enumerate(years):
        fig.marks.append(f'<g class="y{i}">')
        seg = [
            p
            for j, p in enumerate(full)
            if int(p[0][:4]) == year or (j + 1 < len(full) and int(full[j + 1][0][:4]) == year)
        ]
        fig.path([(panel.x(_frac_year(p[0])), panel.y(p[2] * 100)) for p in seg], "line sc1")
        fig.path([(panel.x(_frac_year(p[0])), panel.y(p[1] * 100)) for p in seg], "line sc2")
        fig.marks.append("</g>")
    for (cls, css), year in zip(counter("n", starts, CYCLE), years, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left + 8, panel.top + 16, f"Through {year}", "head", "start")
        fig.marks.append("</g>")
    return styles


def _buildup_end_labels(
    fig: Figure,
    panel: Panel,
    last_x: float,
    years: list[int],
    cc_end: float,
    oc_end: float,
    cc_t: float,
    oc_t: float,
) -> None:
    """Attach year ticks and end-of-line direct labels revealed with the final year.

    Args:
        fig: Target figure object.
        panel: Coordinate panel for the curves.
        last_x: Fractional year of the final point.
        years: Calendar years in the animation.
        cc_end: Final close-to-close cumulative sum in percent.
        oc_end: Final open-to-close cumulative sum in percent.
        cc_t: Close-to-close HAC t-statistic.
        oc_t: Open-to-close HAC t-statistic.
    """
    for yr in range(2021, 2027):
        fig.text(panel.x(float(yr)), panel.top + panel.height + 16, str(yr), "small", "middle")
    fig.marks.append(f'<g class="y{len(years) - 1}">')
    fig.text(
        panel.x(last_x) + 6,
        panel.y(cc_end) + 4,
        f"Close-close {cc_end:+.1f}% (t={cc_t:+.2f})",
        "small",
    )
    fig.text(
        panel.x(last_x) + 6,
        panel.y(oc_end) + 4,
        f"Open-close {oc_end:+.1f}% (t={oc_t:+.2f})",
        "small",
    )
    fig.marks.append("</g>")


def buildup(lines: list[dict[str, Any]]) -> str:
    """Figure 1 (animated, head figure): close-to-close vs open-to-close cumulative sum.

    Args:
        lines: Recorded result lines from ``results.jsonl``.

    Returns:
        The SVG markup.
    """
    cum = _find(lines, "cumulative", coin="FIL-USD")
    cc = _find(lines, "close-close", coin="FIL-USD")
    oc = _find(lines, "gate", coin="FIL-USD", sample="main")
    pts = cum["points"]
    oc_end, cc_end = pts[-1][1] * 100.0, pts[-1][2] * 100.0
    fig = Figure(
        [
            f"FIL's 5% nights gain {cc_end:+.0f}% close-to-close, but lose {abs(oc_end):.0f}% "
            "from open to close",
        ],
        [
            f"Cumulative signed SPY return over {len(pts)} nights with |FIL overnight| >= 5% "
            "(2020–2026),",
            "revealed year by year. Close-to-close includes the overnight gap; open-to-close "
            "starts at 09:30",
        ],
        f"Animated line chart over {len(pts)} gated FIL nights from 2020 to 2026. The close-to-"
        f"close sum rises to {cc_end:+.1f}% (t = {cc['signed']['t']:+.2f}); the tradable open-to-"
        f"close sum falls to {oc_end:+.1f}% (t = {oc['signed']['t']:+.2f}).",
    )
    first_x, last_x = _frac_year(pts[0][0]), _frac_year(pts[-1][0])
    panel = Panel(fig, (68, fig.body_top + 28, 495, 230), (first_x, last_x), (-35.0, 120.0))
    panel.grid_y([-25.0, 0.0, 25.0, 50.0, 75.0, 100.0], 0)
    panel.horizontal(0.0, "line sneutral")
    panel.head("Cumulative signed SPY return (%)")
    # Build annual reveal segments and hold the completed chart for the last 18% of the loop.
    years = sorted({int(p[0][:4]) for p in pts})
    starts = [HOLD * i / len(years) for i in range(len(years))]
    fig.motion = "".join(_year_curves(fig, panel, pts, years, starts))
    _buildup_end_labels(
        fig, panel, last_x, years, cc_end, oc_end, cc["signed"]["t"], oc["signed"]["t"]
    )
    fig.legend(
        panel.top + panel.height + 38,
        [("fc1", "Close-to-close (includes gap)"), ("fc2", "Open-to-close (tradable at 09:30)")],
    )
    fig.bottom = panel.top + panel.height + 50
    return fig.render()


def _draw_subsamples_left(
    fig: Figure, panel: Panel, rows: list[tuple[str, dict[str, Any], str]]
) -> None:
    """Draw horizontal 95% HAC intervals for each coin and subsample on the left panel.

    Args:
        fig: Target figure object.
        panel: Left coordinate panel.
        rows: Tuples of ``(label, signed_stats_dict, style_tag)``.
    """
    panel.grid_x([-25.0, -15.0, -5.0, 0.0, 5.0, 15.0], 0)
    panel.vertical(0.0, "line sneutral")
    panel.head("Signed open-to-close mean (bp)")
    # Plot each sample's point estimate and 95% HAC interval (SE = |mean / t|).
    for i, (label, stats, tag) in enumerate(rows):
        y = panel.y(i + 0.5)
        m = stats["mean"] * 10_000.0
        se = abs(m / stats["t"]) if stats["t"] else 0.0
        lo, hi = max(-28.0, m - 1.96 * se), min(18.0, m + 1.96 * se)
        fig.text(panel.left - 8, y + 4, f"{label} ({stats['n']})", "small", "end")
        fig.line(panel.x(lo), y, panel.x(hi), y, f"line s{tag}")
        fig.dot(panel.x(m), y, 4.0, f"f{tag}")


def _draw_threshold_right(fig: Figure, panel: Panel, lines: list[dict[str, Any]]) -> None:
    """Draw the descriptive 3%/5%/7%/10% threshold curve for FIL, BTC and ETH.

    Args:
        fig: Target figure object.
        panel: Right coordinate panel.
        lines: Recorded result lines from ``results.jsonl``.
    """
    panel.grid_y([-40.0, -20.0, 0.0, 20.0], 0)
    panel.grid_x([3.0, 5.0, 7.0, 10.0], 0)
    panel.horizontal(0.0, "line sneutral")
    panel.vertical(5.0, "line sneutral")
    panel.head("Descriptive threshold curve (bp)")
    panel.x_title("Overnight |move| gate (%)")
    # Plot FIL, BTC and ETH across 3%, 5%, 7% and 10% thresholds with direct end labels.
    for coin, style, dot_cls, lbl in (
        ("FIL-USD", "line sc1", "fc1", "FIL"),
        ("BTC-USD", "line sc2", "fc2", "BTC"),
        ("ETH-USD", "line sneutral", "fneutral", "ETH"),
    ):
        trows = _find(lines, "thresholds", coin=coin)["rows"]
        pts = [(panel.x(r["gate"] * 100), panel.y(r["signed"]["mean"] * 10_000)) for r in trows]
        fig.path(pts, style)
        for px, py in pts:
            fig.dot(px, py, 3.6, dot_cls)
        fig.text(pts[-1][0] + 6, pts[-1][1] + 4, lbl, "small")
    fig.text(panel.x(5.0) + 4, panel.top + 14, "5% gate", "small")


def subsamples(lines: list[dict[str, Any]]) -> str:
    """Figure 2: 5% gate across subsamples and coins beside the descriptive threshold curve.

    Args:
        lines: Recorded result lines from ``results.jsonl``.

    Returns:
        The SVG markup.
    """
    rows = [
        ("FIL main 5%", _find(lines, "gate", coin="FIL-USD", sample="main")["signed"], "c1"),
        ("FIL 1st half", _find(lines, "gate", coin="FIL-USD", sample="first half")["signed"], "c1"),
        (
            "FIL 2nd half",
            _find(lines, "gate", coin="FIL-USD", sample="second half")["signed"],
            "c1",
        ),
        ("FIL weekday", _find(lines, "gate", coin="FIL-USD", sample="weekday")["signed"], "c1"),
        ("FIL weekend", _find(lines, "gate", coin="FIL-USD", sample="weekend")["signed"], "c1"),
        ("FIL vol-gate", _find(lines, "vol-gate", coin="FIL-USD")["signed"], "c3"),
        ("BTC main 5%", _find(lines, "gate", coin="BTC-USD", sample="main")["signed"], "c2"),
        ("ETH main 5%", _find(lines, "gate", coin="ETH-USD", sample="main")["signed"], "neutral"),
    ]
    fig = Figure(
        [
            "Open-to-close returns are negative in every FIL split, in BTC and ETH,",
            "and stay within noise across the 3% to 10% threshold curve",
        ],
        [
            "Left: mean signed SPY open-to-close return (bp) with 95% HAC intervals; counts in "
            "parentheses.",
            "Right: descriptive threshold curve (3%, 5%, 7%, 10% gates; 5% pre-registered)",
        ],
        "Two-panel chart. Left shows 95% HAC intervals for FIL main (-4.2 bp), first and second "
        "halves, weekday, weekend, vol-gate, BTC (-10.3 bp) and ETH (-8.1 bp), all crossing zero. "
        "Right shows the threshold curve from 3% to 10% for FIL, BTC and ETH.",
    )
    # Place the subsample forest plot beside the descriptive threshold panel.
    left = Panel(fig, (132, fig.body_top + 28, 260, 232), (-28.0, 18.0), (len(rows), 0))
    _draw_subsamples_left(fig, left, rows)
    right = Panel(fig, (448, fig.body_top + 28, 250, 232), (2.2, 10.8), (-40.0, 20.0))
    _draw_threshold_right(fig, right, lines)
    fig.bottom = left.top + left.height + 46
    return fig.render()


def _draw_big_days(fig: Figure, panel: Panel, big: dict[str, dict[str, Any]]) -> None:
    """Draw grouped bars of big SPY session frequency after 5% gated vs other nights.

    Args:
        fig: Target figure object.
        panel: Right coordinate panel.
        big: Big-day result dictionaries keyed by coin id.
    """
    panel.grid_y([0.0, 5.0, 10.0, 15.0], 0)
    panel.head("Sessions with |SPY open-to-close| > 1.5% (%)")
    for idx, (coin, short) in enumerate(
        (("FIL-USD", "FIL"), ("BTC-USD", "BTC"), ("ETH-USD", "ETH"))
    ):
        b = big[coin]
        cx = panel.x(idx)
        for off, val, cls in (
            (-18, b["gated_share"] * 100, "fc1"),
            (2, b["other_share"] * 100, "fneutral"),
        ):
            fig.bar(cx + off, panel.y(val), 16, panel.y(0.0) - panel.y(val), cls)
            fig.text(cx + off + 8, panel.y(val) - 5, f"{val:.1f}", "small", "middle")
        p_lbl = f"p={b['p']:.2f}" if b["p"] >= 0.01 else f"p={b['p']:.4f}"
        fig.text(cx, panel.top + panel.height + 15, f"{short} ({p_lbl})", "small", "middle")


def _draw_decile_bars(fig: Figure, panel: Panel, drows: list[dict[str, Any]]) -> None:
    """Draw the ten FIL overnight decile bars on the left panel.

    Args:
        fig: Target figure object.
        panel: Left coordinate panel.
        drows: Ten decile rows from ``results.jsonl``.
    """
    panel.grid_y([-10.0, 0.0, 10.0, 15.0], 0)
    panel.horizontal(0.0, "line sneutral")
    panel.head("SPY open-to-close by FIL decile (bp)")
    panel.x_title("FIL overnight decile (D1 = −9.3%, D10 = +10.5%)")
    # Highlight the two extreme deciles (D1 and D10) beside the eight middle deciles.
    for r in drows:
        x, yv = panel.x(r["decile"]), r["y"] * 10_000
        y0, y1 = panel.y(0.0), panel.y(yv)
        cls = "fc1" if r["decile"] in (1, 10) else "fneutral"
        fig.bar(x - 10, min(y0, y1), 20, abs(y1 - y0), cls)
        fig.text(x, panel.top + panel.height + 15, f"D{r['decile']}", "small", "middle")


def deciles(lines: list[dict[str, Any]]) -> str:
    """Figure 3: FIL overnight decile profile beside big SPY session frequency.

    Args:
        lines: Recorded result lines from ``results.jsonl``.

    Returns:
        The SVG markup.
    """
    drows = _find(lines, "deciles", coin="FIL-USD")["rows"]
    big = {c: _find(lines, "big-days", coin=c) for c in ("FIL-USD", "BTC-USD", "ETH-USD")}
    d1, d10 = drows[0]["y"] * 10_000, drows[-1]["y"] * 10_000
    fig = Figure(
        [
            f"SPY rises most after FIL's worst overnight decile ({d1:+.1f} bp vs {d10:+.1f} bp "
            "in D10),",
            "and big SPY sessions follow gated FIL nights at the baseline rate",
        ],
        [
            "Left: mean SPY open-to-close return (bp) across ten deciles of FIL's overnight move "
            "(D1 lowest, D10 highest).",
            "Right: share of sessions with |SPY open-to-close| > 1.5% after 5% gated vs other "
            "nights",
        ],
        f"Left bar chart shows ten FIL overnight deciles with no upward slope (D1 {d1:+.1f} bp, "
        f"D10 {d10:+.1f} bp). Right grouped bars compare big-day frequency: FIL 6.6% vs 6.7% "
        "(p = 1.00), BTC 11.0% vs 6.3% (p = 0.056), ETH 12.4% vs 5.8% (p = 0.0013).",
    )
    # Pair FIL's ten deciles beside the 5% gated vs non-gated big SPY session shares.
    left, right = columns(fig, 2, 66, fig.body_top + 28, 220, (0.3, 10.7), (-15.0, 18.0))
    _draw_decile_bars(fig, left, drows)
    right_p = Panel(
        fig, (right.left, right.top, right.width, right.height), (-0.5, 2.5), (0.0, 16.0)
    )
    _draw_big_days(fig, right_p, big)
    fig.legend(
        left.top + left.height + 56,
        [
            ("fc1", "Extreme deciles / 5% gated nights"),
            ("fneutral", "Middle deciles / other nights"),
        ],
    )
    fig.bottom = left.top + left.height + 68
    return fig.render()


def _draw_family_sorted(fig: Figure, panel: Panel, ordered: list[dict[str, Any]]) -> None:
    """Draw sorted 5%-gate HAC t-statistics across the Coinbase family on the left panel.

    Args:
        fig: Target figure object.
        panel: Left coordinate panel.
        ordered: Family rows sorted ascending by 5%-gate HAC t-statistic.
    """
    panel.grid_y([-3.0, -2.0, -1.0, 0.0, 1.0, 2.0], 0)
    panel.horizontal(0.0, "line sneutral")
    panel.horizontal(1.96, "line sneutral")
    panel.horizontal(-1.96, "line sneutral")
    panel.head("Sorted 5%-gate HAC t-statistic")
    panel.x_title(f"Coin rank by signed t (1 to {len(ordered)})")
    # Plot every coin in rank order, placing FIL's label in open space below the curve.
    for i, r in enumerate(ordered, 1):
        cls = (
            "fc1"
            if r["coin"] == "FIL-USD"
            else ("fc2" if r["coin"] in ("BTC-USD", "ETH-USD") else "fneutral")
        )
        rad = 4.6 if r["coin"] in ("FIL-USD", "BTC-USD", "ETH-USD") else 2.2
        fig.dot(panel.x(i), panel.y(r["t"]), rad, cls)
        if r["coin"] == "FIL-USD":
            fig.text(panel.x(i) + 6, panel.y(r["t"]) + 18, f"FIL ({r['t']:+.2f})", "head")
    fig.text(
        panel.x(4),
        panel.y(ordered[0]["t"]) - 8,
        f"{ordered[0]['coin'][:-4]} ({ordered[0]['t']:+.2f})",
        "small",
    )
    fig.text(
        panel.x(len(ordered) - 2),
        panel.y(ordered[-1]["t"]) - 8,
        f"{ordered[-1]['coin'][:-4]} ({ordered[-1]['t']:+.2f})",
        "small",
        "end",
    )


def _draw_family_scatter(fig: Figure, panel: Panel, rows: list[dict[str, Any]]) -> None:
    """Draw the scatter of 5%-gate t-statistics against volatility-scaled gate t-statistics.

    Args:
        fig: Target figure object.
        panel: Right coordinate panel.
        rows: Unsorted family rows.
    """
    panel.grid_y([-3.0, -2.0, -1.0, 0.0, 1.0, 2.0], 0)
    panel.grid_x([-3.0, -2.0, -1.0, 0.0, 1.0, 2.0], 0)
    panel.horizontal(0.0, "line sneutral")
    panel.vertical(0.0, "line sneutral")
    panel.head("Volatility-scaled gate t-statistic")
    panel.x_title("5%-gate HAC t-statistic")
    # Draw background coins first so FIL, BTC and ETH sit cleanly on top.
    for r in rows:
        if r["vol_t"] is not None and r["coin"] not in ("FIL-USD", "BTC-USD", "ETH-USD"):
            fig.dot(panel.x(r["t"]), panel.y(r["vol_t"]), 2.3, "fneutral")
    for sym, short, cls, dx, dy, anchor in (
        ("FIL-USD", "FIL", "fc1", -6, -8, "end"),
        ("ETH-USD", "ETH", "fc2", -7, -6, "end"),
        ("BTC-USD", "BTC", "fc2", 7, 10, "start"),
    ):
        r = next(x for x in rows if x["coin"] == sym)
        fig.dot(panel.x(r["t"]), panel.y(r["vol_t"]), 4.6, cls)
        fig.text(panel.x(r["t"]) + dx, panel.y(r["vol_t"]) + dy, short, "head", anchor)


def family(lines: list[dict[str, Any]]) -> str:
    """Figure 4: 118-coin Coinbase family t-statistics under 5% and volatility-scaled gates.

    Args:
        lines: Recorded result lines from ``results.jsonl``.

    Returns:
        The SVG markup.
    """
    fam = _find(lines, "family")
    rows = fam["rows"]
    ordered = sorted(rows, key=lambda r: r["t"])
    neg = sum(r["t"] < 0 for r in rows)
    fig = Figure(
        [
            f"Zero of {fam['coins']} Coinbase coins survive StepM, BH or Holm; "
            f"FIL ranks {fam['fil_rank']}st by |t|",
        ],
        [
            f"Left: sorted HAC t-statistics under the 5% gate across {fam['coins']} coins "
            f"({neg} negative, max {ordered[-1]['t']:+.2f}); rules at ±1.96.",
            "Right: 5%-gate t-statistic against volatility-scaled gate (k = 0.91σ)",
        ],
        f"Two-panel family chart for {fam['coins']} Coinbase coins. Left plots sorted 5%-gate "
        f"HAC t-statistics from {ordered[0]['t']:+.2f} to {ordered[-1]['t']:+.2f}; FIL sits at "
        f"-0.97 (rank {fam['fil_rank']} by |t|). Right compares 5% and volatility-scaled gates, "
        "clustering slightly below zero.",
    )
    # Pair the sorted family rank curve with the volatility-scaled gate comparison.
    left, right = columns(fig, 2, 66, fig.body_top + 28, 230, (0, len(ordered) + 1), (-3.5, 2.5))
    _draw_family_sorted(fig, left, ordered)
    right_p = Panel(
        fig, (right.left, right.top, right.width, right.height), (-3.5, 2.5), (-3.5, 2.5)
    )
    _draw_family_scatter(fig, right_p, rows)
    fig.legend(
        left.top + left.height + 56,
        [("fc1", "FIL-USD"), ("fc2", "BTC & ETH"), ("fneutral", "Other 115 coins")],
    )
    fig.bottom = left.top + left.height + 68
    return fig.render()
