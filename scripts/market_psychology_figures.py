"""Figures for the market-psychology paper (#812): news emotions and stock returns.

``scripts/paper_figures.py`` registers each figure, so ``tests/test_paper_figures.py`` checks
that every SVG matches ``papers/market-psychology/results.jsonl``.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "market-psychology"
CYCLE = "9s"  # the animated figure's loop
HOLD = 80.0  # share of the loop, in percent, when the last quarter shows
ORDER = ("fear", "anger", "disgust", "sadness", "joy", "anticipation", "surprise")
LABELS = {
    "fear": "Fear",
    "anger": "Anger",
    "disgust": "Disgust",
    "sadness": "Sadness",
    "joy": "Joy",
    "anticipation": "Anticipation",
    "surprise": "Surprise",
}
BUILDUP_LINES = (
    ("ew_132", "neutral", "1/N (132 stocks)", "dash sneutral"),
    ("gross_21d", "c1", "21-day long, gross", "line sc1"),
    ("net_21d", "c3", "21-day long, net", "line sc3"),
    ("net_5d", "c2", "5-day long, net", "line sc2"),
)


def _by_exp(lines: list[dict[str, Any]], name: str) -> list[dict[str, Any]]:
    """Return every result row whose ``experiment`` equals ``name``.

    Args:
        lines: The paper's recorded results.
        name: The experiment name to filter by.

    Returns:
        The matching result rows.
    """
    return [r for r in lines if r.get("experiment") == name]


def profiles(lines: list[dict[str, Any]]) -> str:
    """Figure 1 (head figure): cross-ticker emotion spread relative to universe mean.

    Args:
        lines: The paper's recorded results.

    Returns:
        The SVG markup.
    """
    rows = {r["emotion"]: r for r in _by_exp(lines, "emotion_summary")}
    fig = Figure(
        ["General emotion dictionaries track industry vocabulary as much as investor mood"],
        [
            "Cross-ticker range across 121 well-covered S&P 100 equities (2023–2026), scaled as",
            "multiple of each emotion's mean (1.0x); labels give top and bottom stocks "
            "(words/1,000)",
        ],
        "Horizontal range plot for seven emotions scaled to each emotion's universe mean (1.0x). "
        "Netflix tops fear, disgust, joy and surprise, Lockheed Martin tops anger (2.7x mean), "
        "Meta tops sadness, and Nvidia tops anticipation.",
    )
    low, high = 0.0, 3.8
    panel = Panel(fig, (115, fig.body_top + 28, 535, 36 * len(ORDER)), (low, high), (len(ORDER), 0))
    panel.grid_x([0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5], 1)
    panel.vertical(1.0, "line sneutral")
    panel.head("Multiple of universe mean (1.0x)")
    # Scale each emotion's lowest and highest ticker by its pooled mean for direct comparison.
    for i, emo in enumerate(ORDER):
        r = rows[emo]
        mean, top, bot = r["pooled_mean"], r["top5"][0], r["bottom5"][-1]
        x_lo, x_hi, y = bot["mean"] / mean, min(high, top["mean"] / mean), panel.y(i + 0.5)
        fig.text(panel.left - 10, y + 4, LABELS[emo], "head", "end")
        fig.line(panel.x(x_lo), y, panel.x(x_hi), y, "line sc1")
        fig.dot(panel.x(x_lo), y, 4.0, "open sc1")
        fig.dot(panel.x(x_hi), y, 4.5, "fc2")
        fig.text(panel.x(x_hi) + 8, y + 4, f"{top['ticker']} ({top['mean']:.2f}/k)", "small")
        fig.text(panel.x(x_lo) + 4, y - 8, f"{bot['ticker']}", "small")
    keys = [
        ("open sc1", "Lowest ticker"),
        ("fc2", "Highest ticker"),
        ("fneutral", "Universe mean (1.0x)"),
    ]
    fig.legend(panel.top + panel.height + 30, keys)
    fig.bottom = panel.top + panel.height + 42
    return fig.render()


def trials(lines: list[dict[str, Any]]) -> str:
    """Figure 2: all 14 pre-registered strategies, gross vs net daily excess over 1/N.

    Args:
        lines: The paper's recorded results.

    Returns:
        The SVG markup.
    """
    gross = {r["strategy"]: r for r in _by_exp(lines, "strategy_gross")}
    ordered = [f"emotion-{e}-jump-{h}d" for h in (21, 5) for e in ORDER]
    fig = Figure(
        [
            "Zero of 14 pre-registered tests pass: pre-cost excess sits near zero",
            "and daily turnover drags net returns far below 1/N",
        ],
        [
            "Daily excess return over equal-weight 1/N of 132 stocks (bp/day), 2023–2026,",
            "gross (open circles) against net of IBKR costs (filled dots), with 95% HAC intervals",
        ],
        "Fourteen rows of paired dots and 95% intervals, seven 21-day strategies above and seven "
        "5-day strategies below. All 14 gross estimates sit within roughly 2 bp/day of zero; "
        "net estimates sit around -5 bp/day at 21 days and -17 bp/day at 5 days.",
    )
    low, high, n_rows = -24.0, 6.0, len(ordered)
    panel = Panel(fig, (165, fig.body_top + 28, 540, 24 * n_rows), (low, high), (n_rows, 0))
    panel.grid_x([-20.0, -15.0, -10.0, -5.0, 0.0, 5.0], 0)
    panel.vertical(0.0, "line sneutral")
    panel.horizontal(7.0, "dash sneutral")
    panel.head("Mean daily excess over 1/N (bp/day)")
    # Plot gross above net on each row so the cost wedge reads directly across all 14 trials.
    for row, sid in enumerate(ordered):
        g, y = gross[sid], panel.y(row + 0.5)
        tag = f"{LABELS[g['emotion']]} {g['hold']}d ({'S' if g['side'] == 'short' else 'L'})"
        fig.text(panel.left - 10, y + 4, tag, "small", "end")
        for dy, key, line_c, dot_c in (
            (-3, "gross_vs_ew", "line sc1", "open sc1"),
            (3, "net_vs_ew", "line sc2", "fc2"),
        ):
            m, ci = g[key]["mean"] * 10_000, [v * 10_000 for v in g[key]["ci95"]]
            fig.line(panel.x(max(low, ci[0])), y + dy, panel.x(min(high, ci[1])), y + dy, line_c)
            fig.dot(panel.x(m), y + dy, 3.8, dot_c)
    keys = [("open sc1", "Gross (zero cost)"), ("fc2", "Net of IBKR costs & spreads")]
    fig.legend(panel.top + panel.height + 30, keys)
    fig.bottom = panel.top + panel.height + 42
    return fig.render()


def _quarter_segment(
    fig: Figure, panel: Panel, pts: list[dict[str, Any]], idx: int, start: float
) -> str:
    """Draw one quarter's line segment across the four curves, revealed at ``start``%.

    Args:
        fig: Target figure object.
        panel: Coordinate panel for the curves.
        pts: Ordered quarterly buildup rows.
        idx: Zero-based quarter index.
        start: Animation reveal percentage in the loop.

    Returns:
        CSS animation rule for this quarter group.
    """
    fig.marks.append(f'<g class="q{idx}">')
    for key, _, _, style in BUILDUP_LINES:
        x0 = 0 if idx == 0 else idx
        y0 = 0.0 if idx == 0 else pts[idx - 1][key] * 100.0
        x1 = idx + 1
        y1 = pts[idx][key] * 100.0
        fig.path([(panel.x(x0), panel.y(y0)), (panel.x(x1), panel.y(y1))], style)
    fig.marks.append("</g>")
    return reveal(f"q{idx}", start, CYCLE)


def _buildup_labels(
    fig: Figure, panel: Panel, pts: list[dict[str, Any]], starts: list[float]
) -> list[str]:
    """Add quarter ticks, final-value direct labels, and the animated quarter counter.

    Args:
        fig: Target figure object.
        panel: Coordinate panel for the curves.
        pts: Ordered quarterly buildup rows.
        starts: Animation reveal percentages for each quarter.

    Returns:
        CSS animation rules for the counter frames.
    """
    n = len(pts)
    end = pts[-1]
    # Show x-axis quarter ticks at year starts plus the first and last quarters.
    for i, r in enumerate(pts):
        if r["quarter"].endswith("-Q1") or i == 0 or i == n - 1:
            fig.text(panel.x(i + 1), panel.top + panel.height + 16, r["quarter"], "small", "middle")
    # Reveal end-of-line direct labels with the final quarter so no curve rests on colour alone.
    fig.marks.append(f'<g class="q{n - 1}">')
    offsets = {"ew_132": -6, "gross_21d": 9, "net_21d": 4, "net_5d": 4}
    short_names = {
        "ew_132": "1/N",
        "gross_21d": "21d gross",
        "net_21d": "21d net",
        "net_5d": "5d net",
    }
    for key, _, _, _ in BUILDUP_LINES:
        val = end[key] * 100.0
        lbl = f"{short_names[key]} {val:+.1f}%"
        fig.text(panel.x(n) + 6, panel.y(val) + offsets[key], lbl, "small", "start")
    fig.marks.append("</g>")
    styles: list[str] = []
    for (cls, css), r in zip(counter("c", starts, CYCLE), pts, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left + 8, panel.top + 14, f"Through {r['quarter']}", "head", "start")
        fig.marks.append("</g>")
    return styles


def buildup(lines: list[dict[str, Any]]) -> str:
    """Figure 3 (animated): quarter-by-quarter gross vs net cumulative wealth (2023–2026).

    Args:
        lines: The paper's recorded results.

    Returns:
        The SVG markup.
    """
    pts = _by_exp(lines, "buildup")
    end = pts[-1]
    n = len(pts)
    fig = Figure(
        [
            f"Gross 21-day emotion baskets match 1/N ({end['gross_21d'] * 100:+.1f}% vs "
            f"{end['ew_132'] * 100:+.1f}%)",
            f"while trading costs pull net returns to {end['net_21d'] * 100:+.1f}% (21d) "
            f"and {end['net_5d'] * 100:+.1f}% (5d)",
        ],
        [
            "Cumulative return (%) across 15 quarters (April 2023 to December 2026), equal-weight",
            "average of the five long emotion rules; reveals one quarter at a time",
        ],
        f"Animated line chart over {n} quarters from {pts[0]['quarter']} to {end['quarter']}. "
        f"The 21-day gross basket tracks 1/N closely to {end['gross_21d'] * 100:+.1f}% vs "
        f"{end['ew_132'] * 100:+.1f}%. Net of costs, 21-day falls to {end['net_21d'] * 100:+.1f}% "
        f"and 5-day drops steadily to {end['net_5d'] * 100:+.1f}%.",
    )
    panel = Panel(fig, (68, fig.body_top + 28, 555, 230), (0, n), (-80.0, 100.0))
    panel.grid_y([-80.0, -40.0, 0.0, 40.0, 80.0], 0)
    panel.horizontal(0.0, "line sneutral")
    panel.head("Cumulative return (%)")
    # Space reveals evenly up to HOLD so the finished chart rests for the last 20% of the loop.
    starts = [HOLD * i / n for i in range(n)]
    styles = [_quarter_segment(fig, panel, pts, i, starts[i]) for i in range(n)]
    styles.extend(_buildup_labels(fig, panel, pts, starts))
    fig.motion = "".join(styles)
    panel.x_title("Quarter (April 2023 to December 2026)")
    fig.legend(
        panel.top + panel.height + 48,
        [(f"f{c}" if c != "neutral" else "fneutral", lbl) for _, c, lbl, _ in BUILDUP_LINES],
    )
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


def mechanisms(lines: list[dict[str, Any]]) -> str:
    """Figure 4: reverse causality — pre-jump vs post-jump 5-day abnormal return over 1/N.

    Args:
        lines: The paper's recorded results.

    Returns:
        The SVG markup.
    """
    evs = {r["emotion"]: r for r in _by_exp(lines, "event_study")}
    order = ("fear", "sadness", "anger", "disgust", "joy", "anticipation", "surprise")
    fig = Figure(
        ["Fear and sadness jumps follow stock drops rather than predicting rebounds"],
        [
            "Date-portfolio mean 5-day abnormal return over 1/N (bp), before the jump becomes",
            "public (filled) against after (open), with 95% HAC intervals (2023–2026)",
        ],
        "Seven rows comparing 5-day pre-jump and post-jump abnormal returns over 1/N. "
        "Fear (-31.9 bp) and sadness (-27.3 bp) follow statistically significant stock drops "
        "before publication; all seven post-jump intervals cross zero.",
    )
    low, high = -60.0, 50.0
    panel = Panel(fig, (115, fig.body_top + 28, 575, 34 * len(order)), (low, high), (len(order), 0))
    panel.grid_x([-60.0, -40.0, -20.0, 0.0, 20.0, 40.0], 0)
    panel.vertical(0.0, "line sneutral")
    panel.head("5-day abnormal return over 1/N (bp)")
    # Pair pre-jump (filled) above post-jump (open) to contrast reverse causality vs future returns.
    for i, emo in enumerate(order):
        r = evs[emo]
        y = panel.y(i + 0.5)
        fig.text(panel.left - 10, y + 4, LABELS[emo], "head", "end")
        pm, pci = r["pre_5d"]["mean"] * 10_000, [v * 10_000 for v in r["pre_5d"]["ci95"]]
        am, aci = r["post_5d"]["mean"] * 10_000, [v * 10_000 for v in r["post_5d"]["ci95"]]
        fig.line(panel.x(max(low, pci[0])), y - 4, panel.x(min(high, pci[1])), y - 4, "line sc2")
        fig.dot(panel.x(pm), y - 4, 4.2, "fc2")
        fig.line(panel.x(max(low, aci[0])), y + 4, panel.x(min(high, aci[1])), y + 4, "line sc1")
        fig.dot(panel.x(am), y + 4, 4.2, "open sc1")
    fig.legend(
        panel.top + panel.height + 30,
        [("fc2", "Pre-jump 5 days (before public)"), ("open sc1", "Post-jump 5 days (tradable)")],
    )
    fig.bottom = panel.top + panel.height + 42
    return fig.render()
