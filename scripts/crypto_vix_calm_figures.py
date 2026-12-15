"""Figures for the paper on ``crypto-vix-calm`` (#2965 / OFO-1427)."""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parent.parent / "papers" / "crypto-vix-calm"
CYCLE = "10s"

WEALTH_LINES = (
    ("strat_w", "line sc1", "fc1", "VIX gate (53.0% exp., +66.3%/yr)"),
    ("ctrl_w", "line sc3 dash", "fc3", "control 53.0% 1/N (+41.4%/yr)"),
    ("bench_w", "line sc2", "fc2", "1/N monthly reset (+65.7%/yr)"),
)
ERA_BOUNDS = (2015.5, 2020.0, 2022.03, 2027.2)
ERA_NAMES = (
    "2015-2019 (2017 boom & 2018 exit)",
    "2020-2021 (Covid crash & missed rally)",
    "2022-2026 (post-Iyer OOS)",
)


def _date_year(iso: str) -> float:
    """Convert a YYYY-MM-DD string to a decimal year.

    Args:
        iso: ISO calendar date string.
    """
    return int(iso[:4]) + (int(iso[5:7]) - 1) / 12.0 + (int(iso[8:10]) - 1) / 365.25


def wealth(lines: list[dict[str, Any]]) -> str:  # long-function: two-panel animated wealth chart
    """Draw Figure 1 (animated): cumulative wealth and drawdown, 2015 to 2026.

    Args:
        lines: Recorded rows from results.jsonl.
    """
    pts = [r for r in lines if r["kind"] == "wealth_point"]
    xs = [_date_year(p["date"]) for p in pts]
    end = pts[-1]
    fig = Figure(
        [
            f"VIX gate ends at {end['strat_w']:.0f}x vs 1/N's {end['bench_w']:.0f}x "
            f"with a -53% max drawdown",
            f"and 6.3x the {end['ctrl_w']:.0f}x wealth of a 53.0% constant-exposure control",
        ],
        [
            "Weekly growth of 1 on a log10 scale (top) and drawdown in % (bottom),",
            "net of Coinbase costs before tax, 2015-2026. Lines mark 2020 and Iyer (2022).",
        ],
        f"Two stacked charts from 2015 to 2026. Wealth ends at {end['strat_w']:.1f}x for the "
        f"VIX gate, {end['ctrl_w']:.1f}x for the 53.0% matched-exposure control, and "
        f"{end['bench_w']:.1f}x for the monthly-reset 1/N benchmark.",
    )
    first, last = xs[0] - 0.25, xs[-1] + 0.95
    p_top = Panel(
        fig,
        (58, fig.body_top + 22, 622, 182),
        (first, last),
        (math.log10(0.45), math.log10(1400.0)),
    )
    p_bot = Panel(fig, (58, p_top.top + p_top.height + 44, 622, 124), (first, last), (-94.0, 2.0))

    for lv, lbl in (
        (0.0, "1x"),
        (1.0, "10x"),
        (2.0, "100x"),
        (3.0, "1,000x"),
    ):
        p_top.horizontal(lv, "grid")
        fig.text(p_top.left - 8, p_top.y(lv) + 3.5, lbl, "small", "end")
    ticks_x = [2016, 2018, 2020, 2022, 2024, 2026]
    p_top.grid_x(ticks_x, 0)
    p_top.head("growth of 1 (log scale)")
    p_top.horizontal(0.0, "dip")
    p_bot.grid_y([-80, -60, -40, -20, 0], 0)
    p_bot.grid_x(ticks_x, 0)
    p_bot.head("drawdown from peak, %")
    p_bot.horizontal(0.0, "dip")
    for xv, lbl, dy in ((2020.0, "2020 Covid", 12), (2022.03, "Iyer (2022)", 24)):
        p_top.vertical(xv, "dip")
        p_bot.vertical(xv, "dip")
        fig.text(p_top.x(xv) + 4, p_top.top + dy, lbl, "small")

    # Reveal each macro era sequentially so 2018 and 2020-2021 stand out.
    n_eras = len(ERA_BOUNDS) - 1
    starts = [100.0 * k / n_eras * 0.78 for k in range(n_eras)]
    styles = [reveal(f"cv{k}", at, CYCLE) for k, at in enumerate(starts)]
    for k in range(n_eras):
        lo, hi = ERA_BOUNDS[k], ERA_BOUNDS[k + 1]
        idxs = [i for i, x in enumerate(xs) if lo <= x <= hi]
        if idxs and idxs[0] > 0:
            idxs = [idxs[0] - 1, *idxs]
        fig.marks.append(f'<g class="cv{k}">')
        for key, cls, _, _ in WEALTH_LINES:
            p_top.curve(
                [xs[i] for i in idxs],
                [math.log10(max(pts[i][key], 0.45)) for i in idxs],
                cls,
            )
        for key, cls in (
            ("bench_dd", "line sc2"),
            ("ctrl_dd", "line sc3 dash"),
            ("strat_dd", "line sc1"),
        ):
            p_bot.curve([xs[i] for i in idxs], [pts[i][key] * 100.0 for i in idxs], cls)
        fig.marks.append("</g>")

    ex = p_top.x(xs[-1]) + 4
    fig.marks.append(f'<g class="cv{n_eras - 1}">')
    fig.text(ex, p_top.y(math.log10(end["strat_w"])) - 4, f"{end['strat_w']:.0f}x", "small fc1")
    fig.text(ex, p_top.y(math.log10(end["bench_w"])) + 9, f"{end['bench_w']:.0f}x", "small fc2")
    fig.text(ex, p_top.y(math.log10(end["ctrl_w"])) + 4, f"{end['ctrl_w']:.0f}x", "small fc3")
    fig.marks.append("</g>")

    below = p_bot.top + p_bot.height
    for (cls, css), name in zip(counter("cve", starts, CYCLE), ERA_NAMES, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(p_bot.left, below + 32, f"era: {name}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.legend(below + 56, [(fc, lbl) for _, _, fc, lbl in WEALTH_LINES])
    fig.bottom = below + 84
    return fig.render()


def placebo_and_regimes(  # long-function: two-panel placebo histogram and regime Sharpe chart
    lines: list[dict[str, Any]],
) -> str:
    """Draw Figure 2 (static): monthly placebo test and sub-period Sharpe comparison.

    Args:
        lines: Recorded rows from results.jsonl.
    """
    ps = next(r for r in lines if r["kind"] == "placebo_summary")
    hist = [r for r in lines if r["kind"] == "placebo_hist"]
    perf = {(r["window"], r["run"]): r for r in lines if r["kind"] == "performance"}
    fig = Figure(
        [
            "Only 1.8% of random monthly gates match the rule's Sharpe,",
            "but the entire Sharpe lead came before 2020 — it turns negative in 2020-2026",
        ],
        [
            "Left: 2,000 random 72-of-137-month gates (bars) and 136 circular shifts (ticks).",
            "Right: annualized excess Sharpe of the VIX gate vs its matched-exposure control.",
        ],
        "Left panel shows the histogram of 2,000 random monthly gates with median Sharpe "
        f"{ps['rand_median']:.2f} vs observed {ps['obs_monthly_sharpe']:.2f}. Right panel "
        "compares VIX gate and matched-exposure control Sharpe ratios across five windows.",
    )
    # Left panel: random monthly gates and circular-shift ticks.
    p_l = Panel(fig, (52, fig.body_top + 24, 300, 232), (0.28, 1.48), (0.0, 360.0))
    p_l.grid_y([0, 100, 200, 300], 0)
    p_l.grid_x([0.4, 0.6, 0.8, 1.0, 1.2, 1.4], 1)
    p_l.head("random monthly gates (2,000 draws)")
    for b in hist:
        if b["count"] <= 0 or b["x1"] > 1.48:
            continue
        x0, x1 = p_l.x(b["x0"]) + 0.5, p_l.x(b["x1"]) - 0.5
        y0, y1 = p_l.y(b["count"]), p_l.y(0.0)
        fig.marks.append(
            f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{max(1.0, x1 - x0):.1f}" '
            f'height="{y1 - y0:.1f}" class="fc3" opacity="0.55"/>'
        )
    obs = ps["obs_monthly_sharpe"]
    p_l.vertical(obs, "line sc1")
    fig.text(p_l.x(obs) + 5, p_l.top + 16, f"rule: {obs:.2f}", "small fc1")
    fig.text(
        p_l.x(obs) + 5,
        p_l.top + 29,
        f"rand p={ps['rand_p_ge_obs']:.3f}",
        "small fc1",
    )
    fig.text(
        p_l.x(obs) + 5,
        p_l.top + 42,
        f"shift {ps['shift_ge_obs']}/{ps['shift_count']}",
        "small fc1",
    )
    tick_y = p_l.top + p_l.height + 20
    for sv in ps["shift_values"]:
        if 0.28 <= sv <= 1.48:
            sx = p_l.x(sv)
            fig.line(sx, tick_y, sx, tick_y + 6, "sc2")
    fig.text(p_l.left, tick_y + 18, "orange ticks: 136 circular shifts", "small fc2")

    windows = [
        ("pre_2020", "Pre-2020"),
        ("post_2020", "Post-2020"),
        ("pre_iyer", "Pre-Iyer"),
        ("post_iyer", "Post-Iyer"),
        ("full", "Full"),
    ]
    p_r = Panel(fig, (412, fig.body_top + 24, 286, 232), (-0.5, 4.5), (0.0, 2.05))
    p_r.grid_y([0.0, 0.5, 1.0, 1.5, 2.0], 1)
    p_r.head("annualized excess Sharpe by window")
    bw = 16.0
    for i, (wk, lbl) in enumerate(windows):
        cx = p_r.x(float(i))
        s_val = perf[(wk, "strategy")]["sharpe_naive"]
        c_val = perf[(wk, "control_exp")]["sharpe_naive"]
        for dx, val, cls, tcls in (
            (-bw - 1.5, s_val, "fc1", "fc1"),
            (1.5, c_val, "fc3", "fc3"),
        ):
            y_top = p_r.y(val)
            y_base = p_r.y(0.0)
            fig.marks.append(
                f'<rect x="{cx + dx:.1f}" y="{y_top:.1f}" width="{bw:.1f}" '
                f'height="{max(1.0, y_base - y_top):.1f}" class="{cls}" opacity="0.82"/>'
            )
            fig.text(
                cx + dx + bw / 2.0,
                y_top - 4,
                f"{val:.2f}",
                f"small {tcls}",
                "middle",
            )
        fig.text(cx, p_r.top + p_r.height + 14, lbl, "small", "middle")

    fig.legend(
        p_l.top + p_l.height + 54,
        [("fc1", "VIX gate"), ("fc3", "matched-exposure control"), ("fc2", "circular shifts")],
    )
    fig.bottom = p_l.top + p_l.height + 80
    return fig.render()


def loyo_and_dsr(lines: list[dict[str, Any]]) -> str:  # long-function: LOYO bars and DSR curves
    """Draw Figure 3 (static): leave-one-year-out Sharpe diff and DSR across trials.

    Args:
        lines: Recorded rows from results.jsonl.
    """
    loyo = [r for r in lines if r["kind"] == "leave_one_year_out"]
    dsr_full = [r for r in lines if r["kind"] == "dsr_sensitivity" and r["window"] == "full"]
    dsr_post = [r for r in lines if r["kind"] == "dsr_sensitivity" and r["window"] == "post_iyer"]
    fig = Figure(
        [
            "Dropping 2017 or 2018 erases the Sharpe lead over the matched-exposure control;",
            "post-Iyer DSR falls below 0.95 even at N = 1 trial",
        ],
        [
            "Left: full-sample Sharpe diff (VIX gate minus control) when each year is dropped.",
            "Right: Deflated Sharpe Ratio across N = 1 to 50 trials (peer Sharpe std = 0.356).",
        ],
        "Left panel shows leave-one-year-out Sharpe differences ranging from -0.02 without 2018 "
        "to +0.27 without 2021. Right panel shows DSR vs trial count N for full and post-Iyer.",
    )
    # Left panel: leave-one-year-out Sharpe difference vs control.
    p_l = Panel(fig, (54, fig.body_top + 24, 304, 232), (-0.6, 11.6), (-0.06, 0.32))
    p_l.grid_y([0.0, 0.1, 0.2, 0.3], 2)
    p_l.horizontal(0.0, "dip")
    p_l.horizontal(0.1516, "sc3 dash")
    fig.text(p_l.x(7.45), p_l.y(0.1516) - 5, "full: +0.15", "small fc3", "middle")
    p_l.head("Sharpe diff (gate - control) dropping 1 year")
    bw = 15.0
    for i, row in enumerate(loyo):
        cx = p_l.x(float(i))
        val = row["sharpe_diff"]
        y0, y1 = p_l.y(max(0.0, val)), p_l.y(min(0.0, val))
        cls = "fc2" if val <= 0.02 else "fc1"
        fig.marks.append(
            f'<rect x="{cx - bw / 2.0:.1f}" y="{y0:.1f}" width="{bw:.1f}" '
            f'height="{max(1.5, y1 - y0):.1f}" class="{cls}" opacity="0.82"/>'
        )
        fig.text(cx, p_l.top + p_l.height + 14, row["dropped_year"][2:], "small", "middle")
    fig.text(p_l.x(2.0), p_l.y(0.006) - 7, "+0.01", "small fc2", "middle")
    fig.text(p_l.x(3.0), p_l.y(-0.023) + 11, "-0.02", "small fc2", "middle")
    fig.text(p_l.x(6.0), p_l.y(0.266) - 5, "+0.27", "small fc1", "middle")
    fig.text(p_l.left, p_l.top + p_l.height + 28, "dropped calendar year (2015-2026)", "small")

    p_r = Panel(fig, (414, fig.body_top + 24, 284, 232), (0.0, math.log10(60.0)), (0.0, 1.05))
    p_r.grid_y([0.0, 0.25, 0.5, 0.75, 1.0], 2)
    for nt in (1, 2, 5, 10, 20, 50):
        lx = math.log10(nt)
        p_r.vertical(lx, "grid")
        fig.text(p_r.x(lx), p_r.top + p_r.height + 14, str(nt), "small", "middle")
    p_r.horizontal(0.95, "sc3 dash")
    fig.text(p_r.left + p_r.width - 2, p_r.y(0.95) - 5, "0.95 bar", "small fc3", "end")
    p_r.head("Deflated Sharpe Ratio vs trials N (log)")
    for rows, lcls, fcls in (
        (dsr_full, "line sc1", "fc1"),
        (dsr_post, "line sc2", "fc2"),
    ):
        xs = [math.log10(r["n_trials"]) for r in rows]
        ys = [r["dsr"] for r in rows]
        p_r.curve(xs, ys, lcls)
        for x, y in zip(xs, ys, strict=True):
            fig.marks.append(
                f'<circle cx="{p_r.x(x):.1f}" cy="{p_r.y(y):.1f}" r="3" class="{fcls}"/>'
            )
    fig.text(p_r.x(math.log10(2.0)), p_r.y(0.84), "full sample (2015-26)", "small fc1")
    fig.text(p_r.x(math.log10(3.5)), p_r.y(0.60), "post-Iyer (2022-26)", "small fc2")
    fig.text(p_r.x(math.log10(50)) - 4, p_r.y(dsr_full[-1]["dsr"]) + 13, "0.90", "small fc1", "end")
    fig.text(p_r.x(math.log10(1)) + 5, p_r.y(dsr_post[0]["dsr"]) - 4, "0.76", "small fc2")
    fig.text(p_r.left, p_r.top + p_r.height + 28, "effective number of trials N", "small")
    fig.bottom = p_l.top + p_l.height + 54
    return fig.render()


FIGURES = {
    PAPER / "media" / "wealth.svg": wealth,
    PAPER / "media" / "placebo_and_regimes.svg": placebo_and_regimes,
    PAPER / "media" / "loyo_and_dsr.svg": loyo_and_dsr,
}
