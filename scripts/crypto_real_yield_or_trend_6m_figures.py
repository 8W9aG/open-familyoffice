"""Figures for the paper on ``crypto-real-yield-or-trend-6m`` (#2964 / OFO-1426)."""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parent.parent / "papers" / "crypto-real-yield-or-trend-6m"
CYCLE = "10s"

WEALTH_LINES = (
    ("strat_w", "line sc1", "fc1", "6m gate (69.3% exp., +78.6%/yr)"),
    ("ctrl_w", "line sc3 dash", "fc3", "control 69.3% 1/N (+51.4%/yr)"),
    ("bench_w", "line sc2", "fc2", "1/N monthly reset (+65.4%/yr)"),
)
ERA_BOUNDS = (2016.0, 2020.0, 2021.88, 2027.2)
ERA_NAMES = (
    "2016-2019 (ETH warm-up & 2018 exit)",
    "2020-2021 (bull run to Karau 2021)",
    "2022-2026 (2022 exit, 2023 lag, 2026 drop)",
)


def _date_year(iso: str) -> float:
    """Convert a YYYY-MM-DD string to a decimal year.

    Args:
        iso: ISO calendar date string.
    """
    return int(iso[:4]) + (int(iso[5:7]) - 1) / 12.0 + (int(iso[8:10]) - 1) / 365.25


def wealth(lines: list[dict[str, Any]]) -> str:  # long-function: two-panel animated wealth chart
    """Draw Figure 1 (animated): cumulative wealth and drawdown, 2016 to 2026.

    Args:
        lines: Recorded rows from results.jsonl.
    """
    pts = [r for r in lines if r["kind"] == "curve"]
    xs = [_date_year(p["date"]) for p in pts]
    end = pts[-1]
    fig = Figure(
        [
            f"Real-yield + 6m trend gate ends at {end['strat_w']:.0f}x "
            f"vs 1/N's {end['bench_w']:.0f}x",
            f"and 6.0x the {end['ctrl_w']:.0f}x wealth of a 69.3% constant-exposure control",
        ],
        [
            "Weekly growth of 1 on a log10 scale (top) and drawdown in % (bottom),",
            "net of Coinbase costs before tax, 2016-2026. Lines mark 2017-04 and Karau (2021).",
        ],
        f"Two stacked charts from 2016 to 2026. Wealth ends at {end['strat_w']:.1f}x for the "
        f"real-yield and six-month trend gate, {end['ctrl_w']:.1f}x for the 69.3% matched-exposure "
        f"control, and {end['bench_w']:.1f}x for the monthly-reset 1/N benchmark.",
    )
    first, last = xs[0] - 0.25, xs[-1] + 0.95
    p_top = Panel(
        fig,
        (58, fig.body_top + 22, 622, 182),
        (first, last),
        (math.log10(0.45), math.log10(2600.0)),
    )
    p_bot = Panel(fig, (58, p_top.top + p_top.height + 44, 622, 124), (first, last), (-94.0, 2.0))

    for lv, lbl in ((0.0, "1x"), (1.0, "10x"), (2.0, "100x"), (3.0, "1,000x")):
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
    for xv, lbl, dy in ((2017.25, "2017-04 common", 12), (2021.88, "Karau (2021)", 12)):
        p_top.vertical(xv, "dip")
        p_bot.vertical(xv, "dip")
        fig.text(p_top.x(xv) + 4, p_top.top + dy, lbl, "small")

    # Reveal each macro era sequentially so 2018, 2022, and 2025-2026 stand out.
    n_eras = len(ERA_BOUNDS) - 1
    starts = [100.0 * k / n_eras * 0.78 for k in range(n_eras)]
    styles = [reveal(f"ry{k}", at, CYCLE) for k, at in enumerate(starts)]
    for k in range(n_eras):
        lo, hi = ERA_BOUNDS[k], ERA_BOUNDS[k + 1]
        idxs = [i for i, x in enumerate(xs) if lo <= x <= hi]
        if idxs and idxs[0] > 0:
            idxs = [idxs[0] - 1, *idxs]
        fig.marks.append(f'<g class="ry{k}">')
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
    fig.marks.append(f'<g class="ry{n_eras - 1}">')
    fig.text(ex, p_top.y(math.log10(end["strat_w"])) - 2, f"{end['strat_w']:.0f}x", "small fc1")
    fig.text(ex, p_top.y(math.log10(end["bench_w"])) + 4, f"{end['bench_w']:.0f}x", "small fc2")
    fig.text(ex, p_top.y(math.log10(end["ctrl_w"])) + 8, f"{end['ctrl_w']:.0f}x", "small fc3")
    fig.marks.append("</g>")

    counter_y = p_top.top - 10
    for (cls, css), name in zip(counter("rye", starts, CYCLE), ERA_NAMES, strict=True):
        styles.append(css)
        fig.text(p_top.left + p_top.width, counter_y, name, f"small {cls}", "end")

    fig.motion = "".join(styles)
    leg_y = p_bot.top + p_bot.height + 34
    fig.legend(leg_y, [(cls, lbl) for _, cls, _, lbl in WEALTH_LINES])
    fig.bottom = leg_y + 24
    return fig.render()


def placebo_and_regimes(  # long-function: two-panel placebo histogram and subwindow Sharpe chart
    lines: list[dict[str, Any]],
) -> str:
    """Draw Figure 2: monthly timing placebos (left) and subwindow Sharpe ratios (right).

    Args:
        lines: Recorded rows from results.jsonl.
    """
    hist = [r for r in lines if r["kind"] == "placebo_hist"]
    ps = next(r for r in lines if r["kind"] == "placebo_summary")
    perfs = {(r["window"], r["run"]): r for r in lines if r["kind"] == "performance"}
    fig = Figure(
        [
            "The gate beats 97.1% of random monthly gates, yet 16 of 130 circular shifts match it",
            "and its Sharpe ratio turns negative after Karau (2021)",
        ],
        [
            "Left: 2,000 random 100-of-131 monthly gates (bars) and 130 circular shifts (ticks).",
            "Right: naive annualized Sharpe of the gate vs its 69.3% matched-exposure control.",
        ],
        "Two side-by-side panels. Left shows a histogram of 2,000 random monthly gates "
        "peaking near 0.80 Sharpe against the observed 1.05 (permutation p=0.029, "
        "shift p=0.130). Right shows subwindow Sharpe ratios dropping from +1.92 pre-Karau "
        "to -0.09 post-Karau.",
    )
    max_cnt = max(int(h["count"]) for h in hist)
    y_hi = max(320.0, math.ceil(max_cnt / 50.0) * 50.0 + 40.0)
    p_l = Panel(fig, (52, fig.body_top + 24, 300, 224), (0.48, 1.48), (0.0, y_hi))
    p_r = Panel(fig, (430, fig.body_top + 24, 252, 224), (-0.45, 2.20), (-0.6, 5.6))

    p_l.grid_y([0, 100, 200, 300], 0)
    p_l.grid_x([0.6, 0.8, 1.0, 1.2, 1.4], 1)
    p_l.head("2,000 random monthly gates")
    for h in hist:
        x0, x1 = p_l.x(h["x0"]), p_l.x(h["x1"])
        y1 = p_l.y(h["count"])
        y0 = p_l.y(0.0)
        fig.marks.append(
            f'<rect class="fc3" opacity="0.45" x="{x0:.1f}" y="{y1:.1f}" '
            f'width="{max(1.0, x1 - x0 - 1.0):.1f}" height="{y0 - y1:.1f}"/>'
        )
    # Draw circular-shift tick marks along a rail just above the x-axis.
    rail_y = p_l.y(0.0) - 8.0
    for sv in ps["shift_values"]:
        if 0.48 <= sv <= 1.48:
            sx = p_l.x(sv)
            fig.marks.append(
                f'<line class="sc2" opacity="0.55" x1="{sx:.1f}" y1="{rail_y - 4:.1f}" '
                f'x2="{sx:.1f}" y2="{rail_y + 4:.1f}"/>'
            )
    obs_x = p_l.x(ps["obs_monthly_sharpe"])
    p_l.vertical(ps["obs_monthly_sharpe"], "line sc1")
    fig.text(
        obs_x + 4,
        p_l.top + 16,
        f"obs {ps['obs_monthly_sharpe']:.2f} (p={ps['rand_p_ge_obs']:.3f})",
        "small fc1",
    )
    fig.text(
        obs_x + 4,
        p_l.top + 30,
        f"shifts >= obs: {ps['shift_ge_obs']}/{ps['shift_count']}",
        "small fc2",
    )

    p_r.grid_x([0.0, 0.5, 1.0, 1.5, 2.0], 1)
    p_r.vertical(0.0, "dip")
    p_r.head("naive Sharpe by subwindow")
    win_specs = [
        ("full", "Full 2016-26"),
        ("common_17_04", "2017-04+"),
        ("pre_2020", "Pre-2020"),
        ("post_2020", "2020-2026"),
        ("pre_karau", "Pre-Karau"),
        ("post_karau", "Post-Karau"),
    ]
    for idx, (wk, wlbl) in enumerate(win_specs):
        yv = 5.0 - idx
        ys = p_r.y(yv)
        s_sr = perfs[(wk, "strategy")]["sharpe_naive"]
        c_sr = perfs[(wk, "control_exp")]["sharpe_naive"]
        fig.text(p_r.left - 6, ys + 3.5, wlbl, "small", "end")
        x0 = p_r.x(0.0)
        xs_v = p_r.x(s_sr)
        xc_v = p_r.x(c_sr)
        fig.marks.append(
            f'<rect class="fc1" x="{min(x0, xs_v):.1f}" y="{ys - 9:.1f}" '
            f'width="{max(1.5, abs(xs_v - x0)):.1f}" height="8"/>'
        )
        fig.marks.append(
            f'<rect class="fc3" opacity="0.65" x="{min(x0, xc_v):.1f}" y="{ys + 1:.1f}" '
            f'width="{max(1.5, abs(xc_v - x0)):.1f}" height="8"/>'
        )
        anchor = "start" if s_sr >= 0 else "end"
        dx = 4 if s_sr >= 0 else -4
        fig.text(xs_v + dx, ys - 2, f"{s_sr:+.2f}", "small fc1", anchor)

    leg_y = p_l.top + p_l.height + 34
    fig.legend(
        leg_y,
        [
            ("line sc1", "6m gate"),
            ("line sc3 dash", "69.3% control / random gates"),
            ("line sc2", "circular shifts"),
        ],
    )
    fig.bottom = leg_y + 24
    return fig.render()


def loyo_and_dsr(lines: list[dict[str, Any]]) -> str:  # long-function: two-panel LOYO & DSR chart
    """Draw Figure 3: leave-one-year-out Sharpe lead (left) and DSR sensitivity (right).

    Args:
        lines: Recorded rows from results.jsonl.
    """
    loyo = [r for r in lines if r["kind"] == "loyo"]
    dsr_rows = [r for r in lines if r["kind"] == "dsr_curve" and r["pool"] == "peers_22"]
    full_diff = next(
        r["diff"]
        for r in lines
        if r["kind"] == "comparison" and r["window"] == "full" and r["vs"] == "control_exp"
    )
    fig = Figure(
        [
            "No single year breaks the full-sample Sharpe lead, "
            "while 2018 and 2022 carry half of it",
            "and DSR drops below 0.95 past 29 trials (or to 0.42 post-Karau)",
        ],
        [
            "Left: paired Sharpe lead vs 69.3% control when dropping each calendar year.",
            "Right: Deflated Sharpe Ratio vs trial count N (22-peer Sharpe std = 0.346).",
        ],
        "Two side-by-side panels. Left shows leave-one-year-out Sharpe differences ranging from "
        "+0.096 (dropping 2022) to +0.281 (dropping 2023). Right shows DSR curves against trial "
        "count N for full sample, 2017-04 common sample, and post-Karau.",
    )
    p_l = Panel(fig, (54, fig.body_top + 24, 294, 224), (0.0, 0.34), (-0.6, len(loyo) - 0.4))
    p_r = Panel(fig, (426, fig.body_top + 24, 256, 224), (0.0, 52.0), (0.0, 1.06))

    p_l.grid_x([0.0, 0.1, 0.2, 0.3], 1)
    p_l.vertical(full_diff, "dip")
    p_l.head("Sharpe lead when dropping year")
    for idx, row in enumerate(loyo):
        yv = len(loyo) - 1 - idx
        ys = p_l.y(yv)
        dv = float(row["sharpe_diff"])
        x0, xv = p_l.x(0.0), p_l.x(dv)
        cls = "fc2" if row["dropped_year"] in (2018, 2022) else "fc1"
        fig.text(p_l.left - 6, ys + 3.5, str(row["dropped_year"]), "small", "end")
        fig.marks.append(
            f'<rect class="{cls}" x="{x0:.1f}" y="{ys - 5.5:.1f}" '
            f'width="{max(1.5, xv - x0):.1f}" height="11"/>'
        )
        fig.text(xv + 4, ys + 3.5, f"{dv:+.3f}", f"small {cls}")

    p_r.grid_y([0.0, 0.25, 0.50, 0.75, 1.0], 2)
    p_r.grid_x([1, 10, 20, 30, 40, 50], 0)
    p_r.horizontal(0.95, "dip")
    p_r.head("DSR vs effective trials N")
    fig.text(p_r.left + p_r.width - 2, p_r.y(0.95) - 5, "0.95 bar", "small", "end")
    # Plot DSR curves for full sample, common 2017-04+ sample, and post-Karau window.
    for wname, cls, fc, lbl, ly_off in (
        ("full", "line sc1", "fc1", "Full", 11),
        ("common_17_04", "line sc3 dash", "fc3", "2017-04+", 12),
        ("post_karau", "line sc2", "fc2", "Post-Karau", -6),
    ):
        pts = sorted(
            [r for r in dsr_rows if r["window"] == wname], key=lambda item: item["n_trials"]
        )
        p_r.curve([p["n_trials"] for p in pts], [p["dsr"] for p in pts], cls)
        last = pts[-1]
        fig.text(
            p_r.x(last["n_trials"]) - 2,
            p_r.y(last["dsr"]) + ly_off,
            f"{lbl} ({last['dsr']:.2f})",
            f"small {fc}",
            "end",
        )

    leg_y = p_l.top + p_l.height + 34
    fig.legend(
        leg_y,
        [
            ("line sc1", "Full / standard year drop"),
            ("line sc2", "2018 or 2022 drop / post-Karau"),
            ("line sc3 dash", "2017-04+ common sample"),
        ],
    )
    fig.bottom = leg_y + 24
    return fig.render()


FIGURES = {
    PAPER / "media" / "wealth.svg": wealth,
    PAPER / "media" / "placebo_and_regimes.svg": placebo_and_regimes,
    PAPER / "media" / "loyo_and_dsr.svg": loyo_and_dsr,
}
