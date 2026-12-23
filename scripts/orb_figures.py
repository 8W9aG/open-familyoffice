"""Figures for the Opening Range Breakout paper, drawn from its results.jsonl.

Registered in ``scripts/paper_figures.py`` so ``tests/test_paper_figures.py`` checks that
every SVG matches the recorded numbers.
"""

from __future__ import annotations

import sys
from itertools import pairwise
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "opening-range-breakout"
CYCLE = "8s"
HOLD = 75.0


def _of(lines: list[dict[str, Any]], kind: str) -> list[dict[str, Any]]:
    """Filter result rows by kind.

    Args:
        lines: Recorded rows from results.jsonl.
        kind: Row kind string to keep.
    """
    return [row for row in lines if row["kind"] == kind]


def exec_and_decay(  # long-function: one figure, its text first
    lines: list[dict[str, Any]],
) -> str:
    """Figure 1 (animated): Execution-model sensitivity across opening windows (5m to 60m).

    Args:
        lines: Recorded rows from results.jsonl.
    """
    audits = _of(lines, "exec_audit")
    by_key = {
        (r["window_min"], r["direction"], r["exec_mode"]): r["ew_full"]["sharpe"] for r in audits
    }
    windows = [5, 15, 30, 60]
    x_pos = {5: 0.0, 15: 1.0, 30: 2.0, 60: 3.0}

    series = [
        ("symmetric", "stop_censored", "fc2", "sc2", "Symmetric: censored stop (biased)"),
        ("symmetric", "stop_nearest", "fc1", "sc1", "Symmetric: causal nearest stop"),
        ("symmetric", "bar_close", "fneutral", "sneutral", "Symmetric: bar-close confirm"),
        (
            "directional_candle",
            "stop_nearest",
            "fc3",
            "sc3",
            "Directional candle: causal stop (0 ambig)",
        ),
        (
            "directional_candle",
            "bar_close",
            "fc4",
            "sc4",
            "Directional candle: bar-close confirm",
        ),
    ]

    fig = Figure(
        [
            "Skipping dual-breach bars inflates 5-minute symmetric ORB,",
            "while the directional-candle filter removes bar ambiguity",
        ],
        [
            "Full-sample (2000-2026) annualised excess Sharpe, 50/50 SPY+QQQ intraday ORB",
            "at CME E-mini costs (1.25 bps RT); curves reveal from biased to causal fills",
        ],
        "Five curves comparing full-sample excess Sharpe ratios across 5-, 15-, 30-, and "
        "60-minute opening ranges. Skipping 520 SPY and 399 QQQ dual-breach bars inflates "
        "5-minute symmetric Sharpe from +0.627 to +0.838, while bar-close confirmation "
        "drops to -0.087. The directional-candle filter has zero dual-breach bars, "
        "earning +0.635 on causal stops and +0.447 on bar-close confirmation at 5 minutes.",
    )
    top = fig.body_top + 18
    panel = Panel(fig, (88, top, 630, 285), (-0.25, 3.25), (-0.25, 1.0))

    for w in windows:
        px = panel.x(x_pos[w])
        fig.line(px, panel.top, px, panel.top + panel.height, "grid")
        fig.text(px, panel.top + panel.height + 16, f"{w} min", "small", "middle")
    panel.grid_y([-0.2, 0.0, 0.2, 0.4, 0.6, 0.8, 1.0], 1)

    y0 = panel.y(0.0)
    fig.line(panel.left, y0, panel.left + panel.width, y0, "dash sneutral")

    # Reveal curves from biased censored fills to strictly causal fills.
    starts = [HOLD * i / len(series) for i in range(len(series))]
    fig.motion = "".join(reveal(f"s{i}", at, CYCLE) for i, at in enumerate(starts))

    for i, (dmode, emode, fcls, scls, _lbl) in enumerate(series):
        fig.marks.append(f'<g class="s{i}">')
        coords = [(panel.x(x_pos[w]), panel.y(by_key[(w, dmode, emode)])) for w in windows]
        for (x1, y1), (x2, y2) in pairwise(coords):
            fig.line(x1, y1, x2, y2, f"line {scls}")
        for px, py in coords:
            fig.dot(px, py, 4.0, fcls)
        fig.marks.append("</g>")

    panel.x_title("Opening range window after 09:30 ET open")
    legend_y = panel.top + panel.height + 52
    fig.legend(
        legend_y,
        [(fcls, lbl) for _d, _e, fcls, _s, lbl in series[:3]],
    )
    fig.legend(
        legend_y + 20,
        [(fcls, lbl) for _d, _e, fcls, _s, lbl in series[3:]],
    )
    fig.bottom = legend_y + 38
    return fig.render()


def cost_sensitivity(  # long-function: one figure, its text first
    lines: list[dict[str, Any]],
) -> str:
    """Figure 2: Round-trip cost sensitivity from 0 to 10 bps for intraday ORB.

    Args:
        lines: Recorded rows from results.jsonl.
    """
    sweeps = _of(lines, "cost_sweep")
    series = [
        (5, "directional_candle", "ew_full", "fc1", "sc1", "5m dir-candle (2000-2026)"),
        (5, "directional_candle", "ew_post_2013", "fc2", "sc2", "5m dir-candle (2013-2026 OOS)"),
        (30, "directional_candle", "ew_full", "fc3", "sc3", "30m dir-candle (2000-2026)"),
        (
            30,
            "directional_candle",
            "ew_post_2013",
            "fneutral",
            "sneutral",
            "30m dir-candle (2013-2026 OOS)",
        ),
    ]
    costs = [0.0, 1.0, 2.0, 5.0, 10.0]

    fig = Figure(
        [
            "Daily turnover wipes out ORB's net edge above 3 to 5 bps",
            "round-trip cost, and post-2013 breakeven is near 2 to 3 bps",
        ],
        [
            "Annualised excess Sharpe vs round-trip cost (bps), 50/50 SPY+QQQ causal stop.",
            "Vertical marker at 1.25 bps denotes institutional CME E-mini ES/NQ all-in cost",
        ],
        "Four curves showing annualised excess Sharpe ratio as round-trip cost rises from "
        "0 to 10 basis points. For 5-minute directional-candle ORB, full-sample Sharpe "
        "drops from +0.829 gross to +0.674 at 1 bp, +0.518 at 2 bps, +0.053 at 5 bps, "
        "and -0.724 at 10 bps. Post-2013 Sharpe falls to +0.266 at 2 bps and -0.320 at 5 bps.",
    )
    top = fig.body_top + 18
    panel = Panel(fig, (88, top, 630, 285), (-0.4, 10.4), (-1.7, 1.0))

    for c in costs:
        px = panel.x(c)
        fig.line(px, panel.top, px, panel.top + panel.height, "grid")
        fig.text(px, panel.top + panel.height + 16, f"{c:.0f}", "small", "middle")
    panel.grid_y([-1.5, -1.0, -0.5, 0.0, 0.5, 1.0], 1)

    y0 = panel.y(0.0)
    fig.line(panel.left, y0, panel.left + panel.width, y0, "dash sneutral")
    # Mark the institutional CME E-mini all-in round-trip cost baseline.
    xcme = panel.x(1.25)
    fig.line(xcme, panel.top, xcme, panel.top + panel.height, "dash sc1")
    fig.text(xcme + 6, panel.top + 14, "CME E-mini (1.25 bps)", "small", "start")

    for w, dmode, field, fcls, scls, _lbl in series:
        pts = sorted(
            [r for r in sweeps if r["window_min"] == w and r["direction"] == dmode],
            key=lambda r: r["cost_bps_rt"],
        )
        coords = [(panel.x(r["cost_bps_rt"]), panel.y(r[field]["sharpe"])) for r in pts]
        for (x1, y1), (x2, y2) in pairwise(coords):
            fig.line(x1, y1, x2, y2, f"line {scls}")
        for px, py in coords:
            fig.dot(px, py, 4.0, fcls)

    panel.x_title("Round-trip execution cost (basis points)")
    legend_y = panel.top + panel.height + 52
    fig.legend(legend_y, [(fcls, lbl) for _w, _d, _f, fcls, _s, lbl in series[:2]])
    fig.legend(legend_y + 20, [(fcls, lbl) for _w, _d, _f, fcls, _s, lbl in series[2:]])
    fig.bottom = legend_y + 38
    return fig.render()


def regimes_and_placebo(  # long-function: one figure, its text first
    lines: list[dict[str, Any]],
) -> str:
    """Figure 3: Structural decay by decade, VIX regime convexity, and random-direction placebos.

    Args:
        lines: Recorded rows from results.jsonl.
    """
    regs = {(r["window_min"], r["direction"]): r for r in _of(lines, "regime_breakdown")}
    placs = {(r["window_min"], r["direction"]): r for r in _of(lines, "placebo_check")}
    r5 = regs[(5, "directional_candle")]
    p5 = placs[(5, "directional_candle")]

    items: list[tuple[str, float, float | None, float | None, float | None]] = [
        ("2000s (2000-2009)", r5["decade_2000s"]["sharpe"], None, None, None),
        ("2010s (2010-2019)", r5["decade_2010s"]["sharpe"], None, None, None),
        ("2020s (2020-2026)", r5["decade_2020s"]["sharpe"], None, None, None),
        ("Low VIX (< 15)", r5["vix_lt_15"]["sharpe"], None, None, None),
        ("Normal VIX (15-25)", r5["vix_15_25"]["sharpe"], None, None, None),
        ("High VIX (> 25)", r5["vix_gt_25"]["sharpe"], None, None, None),
        (
            "Full sample vs 500 placebos",
            p5["actual_ew_sharpe"],
            p5["placebo_p05"],
            p5["placebo_p50"],
            p5["placebo_p95"],
        ),
    ]

    fig = Figure(
        [
            "5-minute ORB decays from +1.02 in the 2000s to +0.12 in the 2020s,",
            "while concentrating its gains in high-volatility (VIX > 25) regimes",
        ],
        [
            "Annualised excess Sharpe for 5-minute directional-candle ORB (50/50 SPY+QQQ).",
            "Bottom bar: 5th-95th pct of 500 random placebos; hollow dot: always-long intraday",
        ],
        "Seven rows comparing 5-minute directional-candle ORB across decades, VIX regimes, "
        "and 500 random-direction placebos. Sharpe decays from +1.018 in the 2000s to "
        "+0.495 in the 2010s and +0.124 in the 2020s, while peaking at +0.964 when VIX "
        "exceeds 25. Full-sample Sharpe (+0.635) exceeds the 95th percentile of random "
        "placebos (+0.071) and passive intraday always-long (-0.151).",
    )
    row_h = 40.0
    top = fig.body_top + 18
    panel = Panel(fig, (225, top, 490, row_h * len(items)), (-0.70, 1.20), (0, len(items)))
    panel.grid_x([-0.6, -0.3, 0.0, 0.3, 0.6, 0.9, 1.2], 1)

    # Draw zero-Sharpe reference and compare each slice against random placebos.
    x0 = panel.x(0.0)
    fig.line(x0, panel.top, x0, panel.top + panel.height, "dash sneutral")

    for i, (label, sr, p05, p50, p95) in enumerate(items):
        y = panel.top + (i + 0.5) * row_h
        fig.text(panel.left - 10, y + 4, label, "small", "end")
        if p05 is not None and p50 is not None and p95 is not None:
            fig.line(panel.x(p05), y, panel.x(p95), y, "line sneutral")
            fig.line(panel.x(p50), y - 6, panel.x(p50), y + 6, "line sneutral")
            fig.dot(panel.x(p5["always_long_ew_sharpe"]), y, 4.2, "open sc2")
            fig.dot(panel.x(sr), y, 5.0, "fc1")
        else:
            fig.line(x0, y, panel.x(sr), y, "line sc1")
            fig.dot(panel.x(sr), y, 4.8, "fc1")
        fig.text(panel.x(sr) + 9, y + 4, f"{sr:+.2f}", "small", "start")

    panel.x_title("Annualised excess Sharpe ratio over three-month T-bills")
    legend_y = panel.top + panel.height + 52
    fig.legend(
        legend_y,
        [
            ("fc1", "5m directional-candle ORB"),
            ("fc2", "Always-long intraday (09:35-16:00)"),
            ("fneutral", "500 random-direction placebos (5-95%)"),
        ],
    )
    fig.bottom = legend_y + 10
    return fig.render()


FIGURES = {
    PAPER / "media" / "exec_and_decay.svg": exec_and_decay,
    PAPER / "media" / "cost_sensitivity.svg": cost_sensitivity,
    PAPER / "media" / "regimes_and_placebo.svg": regimes_and_placebo,
}
