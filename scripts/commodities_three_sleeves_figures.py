"""The figures of the paper on ``commodities-weekly-three-sleeves-equal`` (#3235).

``scripts/commodities_three_sleeves_study.py`` writes ``results.jsonl``. ``scripts/paper_figures.py``
registers each figure here, so ``tests/test_paper_figures.py`` redraws them and fails if stale.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from commodities_three_sleeves_study import BASE, BROAD, GOLD, PAPER  # noqa: E402
from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

CYCLE = "10s"  # the loop of Figure 1's build-up
WEALTH_SERIES = (
    ("eq", "line sc1", "fc1", "three-sleeve book"),
    ("gold", "line sc2", "fc2", "gold sleeve alone"),
    ("gold_dn", "line sc3", "fc3", "gold sleeve at the book's risk"),
    ("bh", "line sneutral", "fneutral", "buy and hold"),
)
ERA_BOUNDS = (2008.0, 2013.0, 2016.0, 2020.0, 2027.0)
ERA_NAMES = ("2008-2012", "2013-2015 (all three fall)", "2016-2019", "2020-2026 (out of sample)")
BOOT_ROWS = (
    ("daily", "full", "daily, 2004-2026"),
    ("daily", "all three", "daily, 2008-2026"),
    ("daily", "2020-2026", "daily, 2020-2026"),
    ("monthly", "full", "monthly, 2004-2026"),
    ("monthly", "all three", "monthly, 2008-2026"),
    ("monthly", "2020-2026", "monthly, 2020-2026"),
)
MIXES = (
    ("eq", "fc1", "book (all three)"),
    ("gold+base", "fc3", "without broad"),
    ("gold+broad", "fc3", "without base metals"),
    ("others", "fc3", "without gold"),
    (GOLD, "fc2", "gold alone"),
    (BASE, "fneutral", "base metals alone"),
    (BROAD, "fneutral", "broad alone"),
)


def _year(month: str) -> float:
    """Convert ``YYYY-MM`` to a decimal year at the month's middle.

    Args:
        month: The month, ``YYYY-MM``.

    Returns:
        The decimal year.
    """
    return int(month[:4]) + (int(month[5:]) - 0.5) / 12.0


def wealth(lines: list[dict]) -> str:  # long-function: two-panel animated wealth and drawdown chart
    """Figure 1, animated: growth of 1 and drawdown, from the day all three sleeves trade.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    months = [r for r in lines if r["kind"] == "path"]
    xs = [_year(m["month"]) for m in months]
    end = months[-1]
    dd = {k: -min(m[f"{k}_dd"] for m in months) * 100 for k, *_ in WEALTH_SERIES}
    fig = Figure(
        [
            f"The book grew 1 to {end['eq']:.2f} against the gold sleeve's {end['gold']:.2f}; "
            "at the book's risk,",
            f"the gold sleeve fell less ({dd['gold_dn']:.1f}% against {dd['eq']:.1f}%)",
        ],
        [
            "Month-end growth of 1 (top) and fall from peak in percent (bottom), net of costs "
            "and UK tax,",
            "March 2008 to December 2026, with the gold sleeve also scaled to the book's monthly "
            "volatility, the rest in bills (green).",
        ],
        f"Two stacked line charts from March 2008 to December 2026. Wealth ends at "
        f"{end['eq']:.2f} for the three-sleeve book, {end['gold']:.2f} for the gold sleeve, "
        f"{end['gold_dn']:.2f} for the gold sleeve at the book's risk and {end['bh']:.2f} for "
        f"buy and hold. The largest monthly falls are {dd['eq']:.1f}%, {dd['gold']:.1f}%, "
        f"{dd['gold_dn']:.1f}% and {dd['bh']:.1f}%. All four fall together from 2013 to 2015.",
    )
    first, last = xs[0] - 0.3, xs[-1] + 0.3
    top = max(max(m[k] for m in months) for k, *_ in WEALTH_SERIES)
    p_top = Panel(fig, (64, fig.body_top + 22, 600, 175), (first, last), (0, top * 1.08))
    p_bot = Panel(fig, (64, p_top.top + p_top.height + 44, 600, 125), (first, last), (-56, 2))
    for panel in (p_top, p_bot):
        panel.grid_x([2008, 2012, 2016, 2020, 2024], 0)
        for year in ERA_BOUNDS[1:-1]:
            panel.vertical(year, "dip")
    p_top.grid_y([1, 2, 3, 4, 5], 0)
    p_top.head("growth of 1")
    p_top.horizontal(1.0, "dip")
    p_bot.grid_y([-50, -40, -30, -20, -10, 0], 0)
    p_bot.head("fall from peak, %")
    n_eras = len(ERA_NAMES)
    starts = [100.0 * k / n_eras * 0.8 for k in range(n_eras)]
    styles = [reveal(f"cw{k}", at, CYCLE) for k, at in enumerate(starts)]
    for k, (lo, hi) in enumerate(zip(ERA_BOUNDS, ERA_BOUNDS[1:], strict=False)):
        # Start each era at the month before, so that the curves join.
        idx = [i for i, x in enumerate(xs) if lo <= x < hi]
        idx = ([idx[0] - 1] if idx[0] > 0 else []) + idx
        fig.marks.append(f'<g class="cw{k}">')
        for key, cls, _, _ in WEALTH_SERIES:
            p_top.curve([xs[i] for i in idx], [months[i][key] for i in idx], cls)
            p_bot.curve([xs[i] for i in idx], [months[i][f"{key}_dd"] * 100 for i in idx], cls)
        fig.marks.append("</g>")
    below = p_bot.top + p_bot.height
    for (cls, css), name in zip(counter("cwn", starts, CYCLE), ERA_NAMES, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(p_bot.left, below + 36, f"era: {name}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.legend(below + 60, [(c, n) for _, _, c, n in WEALTH_SERIES])
    fig.bottom = below + 80
    return fig.render()


def versus_gold(lines: list[dict]) -> str:  # long-function: intervals and matched-risk falls
    """Figure 2: the Sharpe gain over the gold sleeve, and the falls at matched risk.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    vs = {(r["freq"], r["span"]): r for r in lines if r["kind"] == "versus gold"}
    full = next(r for r in lines if r["kind"] == "span" and r["freq"] == "daily"
                and r["span"] == "full")["series"]  # fmt: skip
    row = vs[("daily", "full")]
    eq_dd, gold_dd = abs(full["eq"]["max_drawdown"]) * 100, abs(full[GOLD]["max_drawdown"]) * 100
    dn_dd, up_dd = abs(row["gold_dn_dd"]) * 100, abs(row["eq_up_dd"]) * 100
    boot = row["boot_eq_minus_gold"]
    fig = Figure(
        [
            f"The book's Sharpe gain over gold is {boot['sr_diff']:+.2f}, and every interval "
            "crosses zero;",
            "at equal risk, the gold sleeve alone has the smaller fall",
        ],
        [
            "Left: the book's Sharpe ratio less the gold sleeve's, with paired circular block "
            "bootstrap 95% intervals",
            "(5,000 draws). Right: the largest daily fall, 2004-2026, as run and at "
            "matched risk.",
        ],
        "Two panels. The left panel shows six horizontal 95% intervals for the book's Sharpe "
        "ratio less the gold sleeve's, on daily and monthly returns over 2004-2026, 2008-2026 "
        "and 2020-2026. Every interval crosses zero. The right panel compares the largest "
        f"falls: as run, {eq_dd:.1f}% for the book against {gold_dd:.1f}% for gold; with gold "
        f"scaled down to the book's risk, {eq_dd:.1f}% against {dn_dd:.1f}%; with the book "
        f"scaled up to gold's risk, {up_dd:.1f}% against {gold_dd:.1f}%.",
    )
    p_left = Panel(fig, (150, fig.body_top + 26, 250, 210), (-0.4, 0.8), (-0.5, len(BOOT_ROWS) - 0.5))
    p_left.grid_x([-0.4, 0.0, 0.4, 0.8], 1)
    p_left.vertical(0.0, "dip")
    p_left.head("Sharpe ratio, book less gold")
    for i, (freq, span, label) in enumerate(BOOT_ROWS):
        b = vs[(freq, span)]["boot_eq_minus_gold"]
        y = p_left.y(len(BOOT_ROWS) - 1 - i)
        fig.line(p_left.x(b["ci_lo"]), y, p_left.x(b["ci_hi"]), y, "line sc1")
        fig.dot(p_left.x(b["sr_diff"]), y, 3.5, "fc1")
        fig.text(p_left.left - 8, y + 4, label, "small", "end")
        fig.text(p_left.x(b["sr_diff"]), y - 8, f"{b['sr_diff']:+.2f}", "small", "middle")
    p_right = Panel(fig, (460, fig.body_top + 26, 280, 210), (-0.5, 2.5), (0, 52))
    p_right.grid_y([0, 10, 20, 30, 40, 50], 0)
    p_right.head("largest daily fall, %")
    groups = (
        ("as run", eq_dd, gold_dd),
        (f"gold {1 / row['k']:.2f}×", eq_dd, dn_dd),
        (f"book {row['k']:.2f}×", up_dd, gold_dd),
    )
    width = p_right.x(0.32) - p_right.x(0.0)
    bottom = p_right.top + p_right.height
    for k, (label, v_book, v_gold) in enumerate(groups):
        for shift, value, cls in ((-0.18, v_book, "fc1"), (0.18, v_gold, "fc2")):
            cx = p_right.x(k + shift)
            fig.bar(cx - width / 2, p_right.y(value), width, bottom - p_right.y(value), cls)
            fig.text(cx, p_right.y(value) - 4, f"{value:.1f}", "small", "middle")
        fig.text(p_right.x(k), bottom + 16, label, "small", "middle")
    fig.legend(bottom + 42, [("fc1", "three-sleeve book"), ("fc2", "gold sleeve")])
    fig.bottom = bottom + 68
    return fig.render()


def sleeves(lines: list[dict]) -> str:
    """Figure 3: the Sharpe ratio of the book, of each mix that leaves one sleeve out, and alone.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    series = next(r for r in lines if r["kind"] == "span" and r["freq"] == "daily"
                  and r["span"] == "all three")["series"]  # fmt: skip
    best = max((series[k]["sharpe"], label) for k, _, label in MIXES)
    fig = Figure(
        [f"Leaving out the broad sleeve gives the best Sharpe ratio, {best[0]:+.2f}, against "
         f"the book's {series['eq']['sharpe']:+.2f}"],
        ["Daily Sharpe ratio over bills, net, 4 March 2008 to 15 December 2026. Each mix holds "
         "its sleeves in equal parts.", "The label right of each bar gives the largest fall."],
        "Horizontal bar chart of the daily Sharpe ratio over bills from 2008 to 2026: "
        + "; ".join(f"{label} {series[k]['sharpe']:+.2f}, largest fall "
                    f"{abs(series[k]['max_drawdown']) * 100:.1f}%" for k, _, label in MIXES)
        + ".",
    )  # fmt: skip
    panel = Panel(fig, (170, fig.body_top + 24, 470, 26 * len(MIXES)), (0, 0.7), (0, 1))
    panel.grid_x([0.0, 0.2, 0.4, 0.6], 1)
    panel.x_title("Sharpe ratio over bills")
    for i, (key, cls, label) in enumerate(MIXES):
        y = panel.top + 26 * i
        value = series[key]["sharpe"]
        fig.text(panel.left - 8, y + 16, label, "small", "end")
        fig.bar(panel.left, y + 5, panel.x(value) - panel.left, 15, cls)
        fig.text(panel.x(value) + 6, y + 16,
                 f"{value:+.2f}  (fall {abs(series[key]['max_drawdown']) * 100:.1f}%)", "small")  # fmt: skip
    fig.bottom = panel.top + panel.height + 30
    return fig.render()


FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (wealth, versus_gold, sleeves)}
