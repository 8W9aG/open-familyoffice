"""The figures of the paper on ``futures-weekly-three-sources-invvol`` (#3324).

``scripts/futures_three_sources_study.py`` writes ``results.jsonl``.
``scripts/paper_figures.py`` registers each figure here, so ``tests/test_paper_figures.py``
redraws them and fails if stale.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402
from futures_three_sources_study import ES, EURO, PAPER, RP  # noqa: E402

CYCLE = "10s"  # the loop of Figure 1's build-up
WEALTH_SERIES = (
    ("eq", "line sc1", "fc1", "inverse-volatility book"),
    ("rp", "line sc2", "fc2", "risk-parity sleeve alone"),
    ("thirds", "line sc3", "fc3", "fixed thirds of the three"),
    ("bh", "line sneutral", "fneutral", "buy and hold"),
)
ERA_BOUNDS = (2000.0, 2008.0, 2013.0, 2022.0, 2023.0, 2027.0)
ERA_NAMES = ("2000-2007", "2008-2012", "2013-2021", "2022 (stocks and bonds fall)", "2023-2026")
BOOT_ROWS = (
    ("daily", "full", "daily, 2000-2026"),
    ("daily", "after sources", "daily, 2013-2026"),
    ("monthly", "full", "monthly, 2000-2026"),
    ("monthly", "after sources", "monthly, 2013-2026"),
)
SLUMP_BARS = (
    ("eq", "fc1", "inverse-volatility book"),
    ("thirds", "fc3", "fixed thirds"),
    (RP, "fc2", "risk-parity sleeve"),
    (ES, "fneutral", "ES sentiment sleeve"),
    (EURO, "fneutral", "euro extremes sleeve"),
    ("bh", "fneutral", "buy and hold"),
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
    """Figure 1, animated: growth of 1 and drawdown over the whole record.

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
            f"The book grew 1 to {end['eq']:.2f}, below its risk-parity sleeve's "
            f"{end['rp']:.2f}, and both",
            f"fell about 30% in 2022 ({dd['eq']:.1f}% and {dd['rp']:.1f}% at month ends)",
        ],
        [
            "Month-end growth of 1 (top) and fall from peak in percent (bottom), net of costs "
            "and before UK tax, August 2000",
            "to December 2026. Fixed thirds is the equal-capital mix of the three sleeves. "
            "The eras build up in turn.",
        ],
        f"Two stacked line charts from August 2000 to December 2026. Wealth ends at "
        f"{end['eq']:.2f} for the inverse-volatility book, {end['rp']:.2f} for the risk-parity "
        f"sleeve alone, {end['thirds']:.2f} for fixed thirds of the three sleeves and "
        f"{end['bh']:.2f} for buy and hold. The largest monthly falls are {dd['eq']:.1f}%, "
        f"{dd['rp']:.1f}%, {dd['thirds']:.1f}% and {dd['bh']:.1f}%. The book and the "
        "risk-parity sleeve set their largest falls together in 2022.",
    )
    first, last = xs[0] - 0.3, xs[-1] + 0.3
    top = max(max(m[k] for m in months) for k, *_ in WEALTH_SERIES)
    p_top = Panel(fig, (64, fig.body_top + 22, 600, 175), (first, last), (0, top * 1.08))
    p_bot = Panel(fig, (64, p_top.top + p_top.height + 44, 600, 125), (first, last), (-54, 2))
    for panel in (p_top, p_bot):
        panel.grid_x([2000, 2005, 2010, 2015, 2020, 2025], 0)
        for year in ERA_BOUNDS[1:-1]:
            panel.vertical(year, "dip")
    p_top.grid_y([1, 3, 5, 7, 9], 0)
    p_top.head("growth of 1")
    p_top.horizontal(1.0, "dip")
    p_bot.grid_y([-50, -40, -30, -20, -10, 0], 0)
    p_bot.head("fall from peak, %")
    n_eras = len(ERA_NAMES)
    starts = [100.0 * k / n_eras * 0.8 for k in range(n_eras)]
    styles = [reveal(f"fw{k}", at, CYCLE) for k, at in enumerate(starts)]
    for k, (lo, hi) in enumerate(zip(ERA_BOUNDS, ERA_BOUNDS[1:], strict=False)):
        # Start each era at the month before, so that the curves join.
        idx = [i for i, x in enumerate(xs) if lo <= x < hi]
        idx = ([idx[0] - 1] if idx[0] > 0 else []) + idx
        fig.marks.append(f'<g class="fw{k}">')
        for key, cls, _, _ in WEALTH_SERIES:
            p_top.curve([xs[i] for i in idx], [months[i][key] for i in idx], cls)
            p_bot.curve([xs[i] for i in idx], [months[i][f"{key}_dd"] * 100 for i in idx], cls)
        fig.marks.append("</g>")
    below = p_bot.top + p_bot.height
    for (cls, css), name in zip(counter("fwn", starts, CYCLE), ERA_NAMES, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(p_bot.left, below + 36, f"era: {name}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.legend(below + 60, [(c, n) for _, _, c, n in WEALTH_SERIES])
    fig.bottom = below + 80
    return fig.render()


def _intervals(fig: Figure, panel: Panel, vs: dict, ref: str, mark: str) -> None:
    """Draw one panel of bootstrap intervals for the book less a reference.

    Args:
        fig: The figure.
        panel: The panel to draw in.
        vs: The ``versus`` rows by (reference, frequency, span).
        ref: The reference series.
        mark: The class of the interval lines.
    """
    panel.grid_x([-0.4, -0.2, 0.0, 0.2, 0.4], 1)
    panel.vertical(0.0, "dip")
    for i, (freq, span, label) in enumerate(BOOT_ROWS):
        b = vs[(ref, freq, span)]["boot"]
        y = panel.y(len(BOOT_ROWS) - 1 - i)
        fig.line(panel.x(b["ci_lo"]), y, panel.x(b["ci_hi"]), y, f"line {mark}")
        fig.dot(panel.x(b["sr_diff"]), y, 3.5, "fc1")
        fig.text(panel.left - 8, y + 4, label, "small", "end")
        fig.text(panel.x(b["sr_diff"]), y - 8, f"{b['sr_diff']:+.2f}", "small", "middle")


def versus(lines: list[dict]) -> str:
    """Figure 2: the book's Sharpe ratio less its risk-parity sleeve's and less fixed thirds'.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    vs = {(r["ref"], r["freq"], r["span"]): r for r in lines if r["kind"] == "versus"}
    rp, th = vs[(RP, "daily", "full")]["boot"], vs[("thirds", "daily", "full")]["boot"]
    fig = Figure(
        [
            "The book's Sharpe ratio differs from its risk-parity sleeve's by "
            f"{rp['sr_diff']:+.2f} and from fixed",
            f"thirds' by {th['sr_diff']:+.2f}; every interval crosses zero",
        ],
        [
            "The book's Sharpe ratio over bills less the reference's, with paired circular block "
            "bootstrap 95%",
            "intervals (5,000 draws; blocks of 63 days or 6 months). 2013-2026 is after the "
            "members' sources.",
        ],
        "Two panels of four horizontal 95% intervals each, on daily and monthly returns over "
        "2000-2026 and 2013-2026. The left panel is the book less the risk-parity sleeve alone, "
        "the right panel the book less fixed thirds of the three sleeves. Every interval "
        "crosses zero. "
        + "; ".join(
            f"{name} {label}: {vs[(ref, f, s)]['boot']['sr_diff']:+.2f} "
            f"({vs[(ref, f, s)]['boot']['ci_lo']:+.2f} to {vs[(ref, f, s)]['boot']['ci_hi']:+.2f})"
            for ref, name in ((RP, "less risk parity"), ("thirds", "less fixed thirds"))
            for f, s, label in BOOT_ROWS
        )
        + ".",
    )
    # Both panels share one scale, so that a reader can compare the two references by eye.
    box = (-0.45, 0.45), (-0.5, len(BOOT_ROWS) - 0.5)
    p_left = Panel(fig, (160, fig.body_top + 40, 220, 150), *box)
    p_right = Panel(fig, (530, fig.body_top + 40, 220, 150), *box)
    p_left.head("book less risk-parity sleeve")
    p_right.head("book less fixed thirds")
    _intervals(fig, p_left, vs, RP, "sc2")
    _intervals(fig, p_right, vs, "thirds", "sc3")
    fig.bottom = p_left.top + p_left.height + 40
    return fig.render()


def slump(lines: list[dict]) -> str:
    """Figure 3: each series' return over the book's deepest fall, from December 2021.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    row = next(r for r in lines if r["kind"] == "slump")
    weights = next(r for r in lines if r["kind"] == "record")["weights"]
    fig = Figure(
        [f"From {row['peak']} to {row['trough']}, the book fell {abs(row['eq']) * 100:.1f}%, "
         f"as much as its risk-parity", f"sleeve ({abs(row[RP]) * 100:.1f}%), and twice as "
         f"much as fixed thirds ({abs(row['thirds']) * 100:.1f}%)"],
        ["Net return from the book's peak to its trough, in percent. The label right of each "
         "sleeve gives its mean weight", "in the book over the whole record."],
        "Horizontal bar chart of the net return from "
        f"{row['peak']} to {row['trough']}: "
        + "; ".join(f"{label} {row[k] * 100:+.1f}%" for k, _, label in SLUMP_BARS)
        + ". Mean weights in the book: "
        + ", ".join(f"{label} {weights[k] * 100:.0f}%" for k, _, label in SLUMP_BARS
                    if k in weights)
        + ".",
    )  # fmt: skip
    panel = Panel(fig, (190, fig.body_top + 24, 420, 26 * len(SLUMP_BARS)), (-35, 2), (0, 1))
    panel.grid_x([-30, -20, -10, 0], 0)
    panel.vertical(0.0, "dip")
    panel.x_title("return over the fall, %")
    for i, (key, cls, label) in enumerate(SLUMP_BARS):
        y = panel.top + 26 * i
        value = row[key] * 100
        fig.text(panel.left - 8, y + 16, label, "small", "end")
        fig.bar(panel.x(value), y + 5, panel.x(0.0) - panel.x(value), 15, cls)
        note = f"{value:+.1f}" + (f"  (weight {weights[key] * 100:.0f}%)" if key in weights else "")
        fig.text(panel.x(0.0) + 6, y + 16, note, "small")
    fig.bottom = panel.top + panel.height + 30
    return fig.render()


FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (wealth, versus, slump)}
