"""The figures of the paper on ``pre-fomc-drift-hourly`` (#2054).

``scripts/paper_figures.py`` registers each figure so ``tests/test_paper_figures.py`` checks
that every SVG matches ``papers/pre-fomc-drift-hourly/results.jsonl``.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cryptovol_figures import _year  # noqa: E402
from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "pre-fomc-drift-hourly"
CYCLE = "12s"
HOLD = 85.0  # percent of the cycle when the final year appears
SPLIT = "2011-03-31"
BIN_BP = 1.5  # histogram bin width in basis points
PARTS = (
    ("eve", "Eve (15:30)"),
    ("night", "Overnight + open"),
    ("morning", "Morning (10:30-12:30)"),
    ("post", "Post-statement"),
)


def _line(lines: list[dict[str, Any]], experiment: str, **match: str) -> dict[str, Any]:
    """Return the first result line matching ``experiment`` and keyword fields.

    Args:
        lines: Recorded result rows.
        experiment: Experiment name to match.
        **match: Extra field values required on the line.

    Returns:
        The first matching result dict.
    """
    return next(
        x
        for x in lines
        if x["experiment"] == experiment and all(x.get(k) == v for k, v in match.items())
    )


def summed(rows: list[list[Any]]) -> list[tuple[str, float]]:
    """Running sum of the windows' net excess returns, in percent.

    Args:
        rows: Per-window rows ``[date, bars, gross_excess, net_excess]``.

    Returns:
        ``(date, cumulative_percent)`` for each window.
    """
    out, total = [], 0.0
    for row in rows:
        total += row[3]
        out.append((row[0], total * 100.0))
    return out


def _build_up(fig: Figure, panel: Panel, pts: list[tuple[str, float]]) -> None:
    """Draw the step curve grouped by year, revealed one year at a time.

    Args:
        fig: Target figure.
        panel: Plot panel.
        pts: Cumulative ``(date, percent)`` points from :func:`summed`.
    """
    years = list(range(int(pts[0][0][:4]), int(pts[-1][0][:4]) + 1))
    starts = [HOLD * i / len(years) for i in range(len(years))]
    styles = [reveal(f"y{i}", at, CYCLE) for i, at in enumerate(starts)]
    prev = (_year(pts[0][0]), 0.0)
    for i, year in enumerate(years):
        fig.marks.append(f'<g class="y{i}">')
        step = [prev]
        for day, total in (p for p in pts if int(p[0][:4]) == year):
            step += [(_year(day), prev[1]), (_year(day), total)]
            prev = (_year(day), total)
        fig.path([(panel.x(x), panel.y(y)) for x, y in step], "line sc1")
        fig.marks.append("</g>")
    for (cls, css), year in zip(counter("n", starts, CYCLE), years, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left + 8, panel.top + 14, f"to the end of {year}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)


def windows(lines: list[dict[str, Any]]) -> str:
    """Figure 1, animated: cumulative net excess over bills across 215 FOMC windows.

    Args:
        lines: The paper's results.

    Returns:
        The SVG string.
    """
    rows = _line(lines, "window_days")["rows"]
    pts = summed(rows)
    pre = _line(lines, "span", window="2000-2011")["net"]["mean"] * 1e4
    post = _line(lines, "span", window="2011-2026")["net"]["mean"] * 1e4
    late = _line(lines, "span", window="2021-2026")["net"]["mean"] * 1e4
    fig = Figure(
        [
            f"The pre-statement window earned {pre:.0f} bp a meeting to March 2011,",
            f"and {post:.0f} bp after ({late:.0f} bp since 2021)",
        ],
        [
            "Summed net excess return over bills across all 215 FOMC windows, %, 2000 to 2026;",
            "one step per meeting, built up one year at a time",
        ],
        f"A rising step line over 2000 to 2026, built up one year at a time. It climbs steeply "
        f"before 31 March 2011, marked by a vertical line, then rises at roughly a third of its "
        f"earlier slope and ends at {pts[-1][1]:.1f}%.",
    )
    # Round y-axis bounds to multiples of 10% so the step curve stays clear of the grid edges.
    top = math.ceil(max(p[1] for p in pts) / 10) * 10
    low = math.floor(min(0.0, *(p[1] for p in pts)) / 10) * 10
    panel = Panel(fig, (68, fig.body_top + 28, 590, 240), (2000.0, 2027.0), (low, top))
    panel.grid_y(list(range(low, top + 1, 10)), 0)
    panel.head("Summed net excess return over bills, %")
    panel.vertical(_year(SPLIT), "line sneutral")
    fig.text(panel.x(_year(SPLIT)) + 4, panel.top + 28, "Source's sample ends", "small")
    for x in range(2000, 2027, 5):
        fig.text(panel.x(x), panel.top + panel.height + 16, str(x), "small", "middle")
    _build_up(fig, panel, pts)
    fig.bottom = panel.top + panel.height + 30
    return fig.render()


def parts(lines: list[dict[str, Any]]) -> str:
    """Figure 2: gross excess return by intraday part, before vs after March 2011.

    Args:
        lines: The paper's results.

    Returns:
        The SVG string.
    """
    pre = _line(lines, "parts", window="2000-2011")
    post = _line(lines, "parts", window="2011-2026")
    vals = [(lbl, pre[k]["mean"] * 1e4, post[k]["mean"] * 1e4) for k, lbl in PARTS]
    fig = Figure(
        [
            f"After March 2011, morning drift vanished ({vals[2][1]:.1f} to {vals[2][2]:.1f} bp)",
            f"while overnight plus open held up ({vals[1][1]:.1f} to {vals[1][2]:.1f} bp)",
        ],
        [
            "Mean gross SPY excess return over bills by intraday part, bp, for full 5-bar FOMC",
            "windows before (n = 90) and after (n = 124) March 2011; right group is post-statement",
        ],
        "Grouped bar chart of four intraday parts before and after March 2011. Overnight plus "
        "open stays positive, morning drops from +14.2 bp to -2.2 bp, and post-statement is "
        "negative in both spans.",
    )
    panel = Panel(fig, (68, fig.body_top + 28, 590, 230), (-0.5, len(vals) - 0.5), (-10.0, 26.0))
    panel.grid_y([-10, -5, 0, 5, 10, 15, 20, 25], 0)
    panel.horizontal(0.0, "line sneutral")
    panel.head("Mean gross excess over bills, bp")
    # Separate the held legs on the left from the unheld post-statement group on the right.
    sep_x = panel.x(2.5)
    fig.line(sep_x, panel.top, sep_x, panel.top + panel.height, "line sneutral")
    fig.text(sep_x - 6, panel.top + 12, "Held by rule", "small", "end")
    fig.text(sep_x + 6, panel.top + 12, "Outside rule", "small", "start")
    y0 = panel.y(0.0)
    for x, (label, v_pre, v_post) in enumerate(vals):
        for n, (val, cls) in enumerate(((v_pre, "fc1"), (v_post, "fc2"))):
            left, y_val = panel.x(x) - 34 + 36 * n, panel.y(val)
            top_y, h = (y_val, y0 - y_val) if val >= 0 else (y0, y_val - y0)
            fig.bar(left, top_y, 32, h, cls)
            fig.text(left + 16, top_y - 4 if val >= 0 else top_y + h + 11, f"{val:+.1f}",
                     "small", "middle")  # fmt: skip
        fig.text(panel.x(x), panel.top + panel.height + 16, label, "small", "middle")
    keys = [("fc1", "2000 to March 2011 (n = 90)"), ("fc2", "April 2011 to 2026 (n = 124)")]
    fig.legend(panel.top + panel.height + 40, keys)
    fig.bottom = panel.top + panel.height + 52
    return fig.render()


def _hist_counts(values: list[float], x_min: float, x_max: float) -> list[int]:
    """Bin placebo values in basis points across ``[x_min, x_max)``.

    Args:
        values: Random placebo means in basis points.
        x_min: Lower axis limit in basis points.
        x_max: Upper axis limit in basis points.

    Returns:
        Bar counts per bin.
    """
    bins = int(math.ceil((x_max - x_min) / BIN_BP))
    counts = [0] * bins
    for v in values:
        idx = int((v - x_min) // BIN_BP)
        if 0 <= idx < bins:
            counts[idx] += 1
    return counts


def _draw_placebo_panel(
    fig: Figure,
    panel: Panel,
    counts: list[int],
    row: dict[str, Any],
    x_bounds: tuple[float, float],
    top: int,
    head: str,
) -> None:
    """Draw one placebo histogram panel with FOMC and neighbour reference lines.

    Args:
        fig: Target figure.
        panel: Histogram panel.
        counts: Binned counts from :func:`_hist_counts`.
        row: Placebo result line.
        x_bounds: ``(x_min, x_max)`` axis limits in basis points.
        top: Upper y-axis count limit.
        head: Panel heading text.
    """
    x_min, x_max = x_bounds
    step = 400 if top >= 1200 else 200
    panel.grid_y(list(range(0, top + 1, step)), 0)
    panel.head(head)
    for i, c in enumerate(counts):
        if not c:
            continue
        x0 = panel.x(x_min + i * BIN_BP)
        x1 = panel.x(x_min + (i + 1) * BIN_BP)
        fig.bar(x0 + 0.5, panel.y(c), max(1.0, x1 - x0 - 1.0), panel.y(0) - panel.y(c), "fneutral")
    obs = row["fomc_mean"] * 1e4
    prev_d, next_d = row["neighbours"]["-1"] * 1e4, row["neighbours"]["1"] * 1e4
    p_val = row["random"]["p_value"]
    p_txt = f"p = {p_val:.4f}" if p_val < 0.01 else f"p = {p_val:.3f}"
    # Flip labels left when a vertical line sits near the right edge or close to the FOMC line.
    marks = (
        (obs, "sc1", f"FOMC {obs:+.1f} bp ({p_txt})", obs > x_max - 11.0),
        (prev_d, "sc2", f"Day before ({prev_d:+.1f})", abs(obs - prev_d) < 12.0),
        (next_d, "sc3", f"Day after ({next_d:+.1f})", False),
    )
    for n, (val, cls, label, align_left) in enumerate(marks):
        panel.vertical(val, f"line {cls}")
        dx, anchor = (-4, "end") if align_left else (4, "start")
        fig.text(panel.x(val) + dx, panel.top + 14 + 13 * n, label, "small", anchor)


def _panel_head(label: str, row: dict[str, Any]) -> str:
    """Header string for one placebo panel.

    Args:
        label: Span label.
        row: Placebo result line.

    Returns:
        Formatted panel heading string.
    """
    n_f, n_o = row["fomc_count"], row["other_count"]
    return f"{label} ({n_f} FOMC vs {n_o:,} others; null {row['other_mean'] * 1e4:+.1f} bp)"


def placebo(lines: list[dict[str, Any]]) -> str:
    """Figure 3: two-panel overnight-controlled random placebo histograms (all vs post-2011).

    Args:
        lines: The paper's results.

    Returns:
        The SVG string.
    """
    full = _line(lines, "placebo", window="2000-2026")
    post = _line(lines, "placebo", window="2011-2026")
    # Share one horizontal scale across both stacked panels so pre- and post-2011 compare directly.
    x_min, x_max = -24.0, 30.0
    c_full = _hist_counts(full["values"], x_min, x_max)
    c_post = _hist_counts(post["values"], x_min, x_max)
    top_full = math.ceil((max(c_full) + 350) / 200) * 200
    top_post = math.ceil((max(c_post) + 350) / 200) * 200
    p_all, p_after = full["random"]["p_value"], post["random"]["p_value"]
    fig = Figure(
        [
            f"FOMC windows beat random non-FOMC nights overall (p = {p_all:.4f}),",
            f"but fall inside the placebo null after March 2011 (p = {p_after:.3f})",
        ],
        [
            "10,000 random draws of non-FOMC 5-bar windows (15:30 eve to 12:30), mean gross",
            "excess over bills in bp; vertical lines mark FOMC windows and adjacent days",
        ],
        f"Two stacked histograms on the same scale from -24 to +30 bp. Over 2000 to 2026, "
        f"the FOMC mean of {full['fomc_mean'] * 1e4:.1f} bp sits in the far right tail "
        f"(p = {p_all:.4f}). Over April 2011 to 2026, the FOMC mean of "
        f"{post['fomc_mean'] * 1e4:.1f} bp falls inside the non-FOMC null "
        f"(mean {post['other_mean'] * 1e4:.1f} bp, p = {p_after:.3f}).",
    )
    p1 = Panel(fig, (68, fig.body_top + 28, 590, 150), (x_min, x_max), (0.0, float(top_full)))
    _draw_placebo_panel(
        fig, p1, c_full, full, (x_min, x_max), top_full, _panel_head("2000 to 2026", full)
    )
    p2 = Panel(fig, (68, p1.top + p1.height + 44, 590, 150), (x_min, x_max), (0.0, float(top_post)))
    _draw_placebo_panel(
        fig, p2, c_post, post, (x_min, x_max), top_post, _panel_head("April 2011 to 2026", post)
    )
    for x in range(-20, 31, 5):
        fig.text(p2.x(x), p2.top + p2.height + 16, f"{x:+d}" if x else "0", "small", "middle")
    p2.x_title("Mean 5-bar window gross excess return over bills, bp")
    fig.bottom = p2.top + p2.height + 44
    return fig.render()
