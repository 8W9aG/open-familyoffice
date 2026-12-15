"""Figures for the paper on ``crypto-macro-signal-mix`` (#2982).

``scripts/crypto_macro_signal_mix_study.py`` writes ``results.jsonl``.
``scripts/paper_figures.py`` registers each figure here so
``tests/test_paper_figures.py`` redraws them and fails if stale.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parent.parent / "papers" / "crypto-macro-signal-mix"
CYCLE = "10s"

WEALTH_LINES = (
    ("port", "line sc1", "fc1", "mix (net)"),
    ("bench", "line sc2", "fc2", "1/N weekly reset"),
    ("dollar", "line sc3", "fc3", "dollar-falling"),
    ("bench_exp", "line sneutral dash", "fneutral", "1/N at 63% exposure"),
)
ERA_BOUNDS = (2015.5, 2018.0, 2020.0, 2022.03, 2027.0)
ERA_NAMES = (
    "2015-2017 (boom)",
    "2018-2019 (crypto bust)",
    "2020-2021 (rally)",
    "2022-2026 (post-Iyer)",
)


def _dec_year(iso: str) -> float:
    """Convert ``YYYY-MM-DD`` to a decimal year.

    Args:
        iso: ISO date string ``YYYY-MM-DD``.

    Returns:
        Approximate decimal year.
    """
    return int(iso[:4]) + (int(iso[5:7]) - 1 + (int(iso[8:10]) - 1) / 30.5) / 12.0


def _drawdown(vals: list[float]) -> list[float]:
    """Compute percentage drawdown from peak along a wealth path.

    Args:
        vals: Wealth multiple sequence starting near 1.

    Returns:
        Drawdown percentages in ``[-100, 0]``.
    """
    peak = 0.0
    out: list[float] = []
    for v in vals:
        peak = max(peak, v)
        out.append((v / peak - 1.0) * 100.0 if peak > 0 else 0.0)
    return out


def _era_labels(fig: Figure, x: float, y: float, starts: list[float]) -> list[str]:
    """Attach animated era counter labels to the wealth chart.

    Args:
        fig: Target figure instance.
        x: Left x-coordinate.
        y: Baseline y-coordinate.
        starts: Start percentages for each era.

    Returns:
        CSS animation rules for the era labels.
    """
    styles: list[str] = []
    for (cls, css), name in zip(counter("cmix", starts, CYCLE), ERA_NAMES, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(x, y, f"era: {name}", "head")
        fig.marks.append("</g>")
    return styles


def wealth(lines: list[dict[str, Any]]) -> str:  # long-function: two-panel animated wealth chart
    """Figure 1, animated: log10 wealth and drawdown from peak, 2015 to 2026.

    Args:
        lines: Recorded rows from ``results.jsonl``.

    Returns:
        Rendered SVG markup.
    """
    pts = [r for r in lines if r["kind"] == "wealth_path"]
    xs = [_dec_year(p["date"]) for p in pts]
    end = pts[-1]
    dd_p = _drawdown([p["port"] for p in pts])
    dd_b = _drawdown([p["bench"] for p in pts])
    dd_be = _drawdown([p["bench_exp"] for p in pts])
    fig = Figure(
        [
            f"The mix ended at {end['port']:.0f}x vs 1/N's {end['bench']:.0f}x and "
            f"dollar-falling's {end['dollar']:.0f}x,",
            "beating scaled-down 1/N (72x) while cutting worst drawdowns",
        ],
        [
            "Weekly-sampled growth of 1 on a log10 scale (top) and drawdown from peak in %",
            "(bottom), net of costs before tax, 2015-2026. Vertical line marks Iyer (2022).",
        ],
        f"Two stacked line charts from 2015 to 2026. Wealth ends at {end['port']:.1f}x for mix, "
        f"{end['bench']:.1f}x for weekly-reset 1/N, {end['bench_exp']:.1f}x for 63%-exposure 1/N, "
        f"{end['dollar']:.1f}x for crypto-dollar-falling, and {end['pred']:.1f}x for predecessor "
        f"crypto-signal-mix. Worst weekly drawdowns are {min(dd_p):.1f}% for the mix and "
        f"{min(dd_b):.1f}% for 1/N.",
    )
    first, last = xs[0] - 0.15, xs[-1] + 0.25
    p_top = Panel(fig, (64, fig.body_top + 22, 610, 178), (first, last), (-0.3, 3.35))
    p_bot = Panel(fig, (64, p_top.top + p_top.height + 44, 610, 122), (first, last), (-94, 5))
    for lv, lbl in ((0.0, "1"), (1.0, "10"), (2.0, "100"), (3.0, "1000")):
        p_top.horizontal(lv, "grid")
        fig.text(p_top.left - 8, p_top.y(lv) + 3.5, lbl, "small", "end")
    p_top.grid_x([2016, 2018, 2020, 2022, 2024, 2026], 0)
    p_top.head("growth of 1 (log scale)")
    p_top.horizontal(0.0, "dip")
    p_bot.grid_y([-80, -60, -40, -20, 0], 0)
    p_bot.grid_x([2016, 2018, 2020, 2022, 2024, 2026], 0)
    p_bot.head("drawdown from peak, %")
    p_bot.horizontal(0.0, "dip")
    p_top.vertical(2022.03, "dip")
    p_bot.vertical(2022.03, "dip")
    fig.text(p_top.x(2022.03) + 4, p_top.top + 12, "Iyer (2022)", "small")

    n_eras = len(ERA_BOUNDS) - 1
    starts = [100.0 * k / n_eras * 0.8 for k in range(n_eras)]
    styles = [reveal(f"cm{k}", at, CYCLE) for k, at in enumerate(starts)]
    # Draw each era in its own reveal group so paths animate chronologically.
    for k in range(n_eras):
        lo, hi = ERA_BOUNDS[k], ERA_BOUNDS[k + 1]
        idxs = [i for i, x in enumerate(xs) if lo <= x <= hi]
        if idxs and idxs[0] > 0:
            idxs = [idxs[0] - 1, *idxs]
        fig.marks.append(f'<g class="cm{k}">')
        for key, cls, _, _ in WEALTH_LINES:
            p_top.curve(
                [xs[i] for i in idxs], [math.log10(max(pts[i][key], 0.1)) for i in idxs], cls
            )
        for dd_arr, cls in ((dd_p, "line sc1"), (dd_b, "line sc2"), (dd_be, "line sneutral dash")):
            p_bot.curve([xs[i] for i in idxs], [dd_arr[i] for i in idxs], cls)
        fig.marks.append("</g>")
    below = p_bot.top + p_bot.height
    styles.extend(_era_labels(fig, p_bot.left, below + 34, starts))
    fig.motion = "".join(styles)
    fig.legend(below + 58, [(fc, lbl) for _, _, fc, lbl in WEALTH_LINES])
    fig.bottom = below + 86
    return fig.render()


def matched_risk(lines: list[dict[str, Any]]) -> str:  # long-function: two-panel chart
    """Figure 2: risk-return frontier and Sharpe ratio comparison at matched exposure.

    Args:
        lines: Recorded rows from ``results.jsonl``.

    Returns:
        Rendered SVG markup.
    """
    matched = {r["variant"]: r for r in lines if r["kind"] == "matched_exposure"}
    summ = {r["series"]: r for r in lines if r["kind"] == "summary"}
    boot_d = next(
        r
        for r in lines
        if r["kind"] == "paired_bootstrap" and r["comparison"] == "portfolio_vs_benchmark_daily"
    )
    fig = Figure(
        [
            "The mix's +0.10 pre-tax Sharpe edge lies inside its 95% interval [-0.14, +0.35],",
            "and UK tax cuts the edge by 75% to +0.024 a year",
        ],
        [
            "Left: annualized Sharpe over bills (blue band: 95% paired CI around 1/N). Right:",
            "CAGR vs annualized volatility against the 1/N-plus-bills line (orange).",
        ],
        "Two-panel comparison of crypto-macro-signal-mix against weekly-reset 1/N at matched risk. "
        "Left panel shows Sharpe from 0.53 (predecessor) to 1.47 (dollar-falling), with mix at "
        "1.10 vs 1/N at 1.00. Right panel plots CAGR against volatility relative to the 1/N line.",
    )
    p_l = Panel(fig, (148, fig.body_top + 18, 215, 232), (0.0, 1.65), (-0.5, 7.5))
    p_r = Panel(fig, (430, fig.body_top + 18, 245, 232), (35.0, 88.0), (10.0, 98.0))
    p_l.grid_x([0.0, 0.5, 1.0, 1.5], 1)
    p_l.head("Sharpe over bills (annualized)")
    p_l.vertical(matched["benchmark_100"]["sr_ex_ann"], "dip")
    # Shaded 95% paired bootstrap band around benchmark Sharpe.
    b_sr = matched["benchmark_100"]["sr_ex_ann"]
    x_lo = p_l.x(max(0.0, b_sr + boot_d["ci_low"]))
    x_hi = p_l.x(min(1.65, b_sr + boot_d["ci_high"]))
    fig.marks.append(
        f'<rect x="{x_lo:.1f}" y="{p_l.top:.1f}" width="{x_hi - x_lo:.1f}" '
        f'height="{p_l.height:.1f}" fill="var(--c1)" opacity="0.12"/>'
    )
    bars = [
        ("dollar-falling", summ["crypto-dollar-falling"]["sr_ex_ann"], "fc3"),
        ("standalone EW (4)", summ["ew_standalone_members"]["sr_ex_ann"], "fc3"),
        ("vix-calm", summ["crypto-vix-calm"]["sr_ex_ann"], "fc3"),
        ("mix net (pre-tax)", matched["portfolio_net"]["sr_ex_ann"], "fc1"),
        ("mix @ 100% (150bp)", matched["port_scaled_exposure_150bp"]["sr_ex_ann"], "fc1"),
        ("mix @ 100% (500bp)", matched["port_scaled_exposure_500bp"]["sr_ex_ann"], "fc1"),
        ("1/N (all scales)", b_sr, "fc2"),
        ("crypto-signal-mix", summ["crypto-signal-mix"]["sr_ex_ann"], "fneutral"),
    ]
    for idx, (lbl, val, cls) in enumerate(reversed(bars)):
        y_px = p_l.y(idx)
        w = p_l.x(val) - p_l.x(0.0)
        x0 = p_l.x(0.0)
        fig.marks.append(
            f'<rect x="{x0:.1f}" y="{y_px - 7:.1f}" width="{w:.1f}" height="14" class="{cls}"/>'
        )
        fig.text(p_l.left - 8, y_px + 3.5, lbl, "small", "end")
        fig.text(p_l.x(val) + 4, y_px + 3.5, f"{val:.2f}", "small")

    # Right panel: CAGR vs annualized volatility with 1/N-plus-bills curve.
    p_r.grid_x([40, 50, 60, 70, 80], 0)
    p_r.grid_y([20, 40, 60, 80], 0)
    p_r.head("CAGR (%) vs annualized volatility (%)")
    cal_pts = [
        (matched[k]["ann_vol"] * 100, matched[k]["cagr"] * 100)
        for k in (
            "bench_matched_exposure",
            "bench_matched_beta",
            "bench_matched_vol",
            "benchmark_100",
        )
    ]
    p_r.curve([pt[0] for pt in cal_pts], [pt[1] for pt in cal_pts], "line sc2 dash")
    dots = [
        (
            matched["bench_matched_exposure"]["ann_vol"] * 100,
            matched["bench_matched_exposure"]["cagr"] * 100,
            "fc2",
            "1/N 63%",
            (-4, 14),
            "start",
        ),
        (
            matched["benchmark_100"]["ann_vol"] * 100,
            matched["benchmark_100"]["cagr"] * 100,
            "fc2",
            "1/N 100%",
            (0, 14),
            "middle",
        ),
        (
            matched["portfolio_net"]["ann_vol"] * 100,
            matched["portfolio_net"]["cagr"] * 100,
            "fc1",
            "mix net",
            (8, 4),
            "start",
        ),
        (
            matched["port_scaled_vol_150bp"]["ann_vol"] * 100,
            matched["port_scaled_vol_150bp"]["cagr"] * 100,
            "fc1",
            "mix 1.43x",
            (0, -8),
            "middle",
        ),
        (
            summ["ew_standalone_members"]["ann_vol"] * 100,
            summ["ew_standalone_members"]["cagr"] * 100,
            "fc3",
            "EW(4)",
            (8, 3),
            "start",
        ),
        (
            summ["crypto-dollar-falling"]["ann_vol"] * 100,
            summ["crypto-dollar-falling"]["cagr"] * 100,
            "fc3",
            "dollar",
            (8, 3),
            "start",
        ),
        (
            summ["crypto-signal-mix"]["ann_vol"] * 100,
            summ["crypto-signal-mix"]["cagr"] * 100,
            "fneutral",
            "old mix",
            (8, 3),
            "start",
        ),
    ]
    for vx, cy, cls, lbl, (dx, dy), anc in dots:
        fig.marks.append(
            f'<circle cx="{p_r.x(vx):.1f}" cy="{p_r.y(cy):.1f}" r="4.5" class="{cls}"/>'
        )
        fig.text(p_r.x(vx) + dx, p_r.y(cy) + dy, lbl, "small", anc)
    fig.bottom = p_l.top + p_l.height + 36
    return fig.render()


def members_and_stepm(lines: list[dict[str, Any]]) -> str:  # long-function: two-panel chart
    """Figure 3: member leave-one-out combinations and StepM leave-one-year-out stability.

    Args:
        lines: Recorded rows from ``results.jsonl``.

    Returns:
        Rendered SVG markup.
    """
    combos = {r["combo"]: r for r in lines if r["kind"] == "member_combo"}
    summ = {r["series"]: r for r in lines if r["kind"] == "summary"}
    loyo = [r for r in lines if r["kind"] == "stepm_loyo"]
    splits = {f"{r['split']}_{r['side']}": r for r in lines if r["kind"] == "regime_split"}
    base = next(r for r in lines if r["kind"] == "stepm_baseline" and r["label"] == "high_prec_10k")
    fig = Figure(
        [
            "Weekly cadence costs 0.22 Sharpe vs standalone sleeves, and StepM",
            "depends on four single years (2016, 2017, 2018, and 2022)",
        ],
        [
            "Left: annualized Sharpe of member sleeves and equal-weight subsets vs combined mix.",
            "Right: StepM CAPM-alpha t-statistic when omitting one year or splitting at 2020/2022.",
        ],
        "Two-panel diagnostic. Left panel shows that dollar+vix (1.49), drop-m2 (1.39), drop-mom "
        "(1.37), and standalone EW of all four (1.32) all beat the combined weekly mix (1.10). "
        "Right panel shows StepM t-statistics failing the 10% cutoff when dropping 2016, 2017, "
        "2018, or 2022, and on both sides of the 2020 and 2022 splits.",
    )
    p_l = Panel(fig, (142, fig.body_top + 18, 205, 240), (0.8, 1.6), (-0.5, 6.5))
    p_r = Panel(fig, (452, fig.body_top + 18, 222, 240), (0.3, 2.35), (-0.5, 10.5))
    p_l.grid_x([0.8, 1.0, 1.2, 1.4, 1.6], 1)
    p_l.head("Sharpe over bills (annualized)")
    p_l.vertical(summ["crypto-macro-signal-mix"]["sr_ex_ann"], "dip")
    left_rows = [
        ("dollar + vix (2)", combos["dollar_plus_vix"]["sr_ex_ann"], "fc3"),
        ("drop m2 (3)", combos["drop_crypto-m2-liquidity"]["sr_ex_ann"], "fc3"),
        ("drop mom-180d (3)", combos["drop_crypto-momentum-180d"]["sr_ex_ann"], "fc3"),
        ("standalone EW (4)", combos["ew_all_4_standalone"]["sr_ex_ann"], "fc3"),
        ("drop dollar (3)", combos["drop_crypto-dollar-falling"]["sr_ex_ann"], "fc3"),
        ("combined mix (net)", summ["crypto-macro-signal-mix"]["sr_ex_ann"], "fc1"),
        ("1/N benchmark", summ["buy_and_hold_weekly_reset"]["sr_ex_ann"], "fc2"),
    ]
    for idx, (lbl, val, cls) in enumerate(reversed(left_rows)):
        y_px = p_l.y(idx)
        w = p_l.x(val) - p_l.x(0.8)
        x0 = p_l.x(0.8)
        fig.marks.append(
            f'<rect x="{x0:.1f}" y="{y_px - 7:.1f}" width="{w:.1f}" height="14" class="{cls}"/>'
        )
        fig.text(p_l.left - 8, y_px + 3.5, lbl, "small", "end")
        fig.text(p_l.x(val) + 4, y_px + 3.5, f"{val:.2f}", "small")

    # Right panel: StepM t-statistics across LOYO and regime splits.
    p_r.grid_x([0.5, 1.0, 1.5, 2.0], 1)
    p_r.head("StepM CAPM-alpha t-statistic")
    p_r.vertical(base["crit_10"], "dip")
    p_r.vertical(base["crit_05"], "line sc2 dash")
    fig.text(p_r.x(base["crit_10"]) - 3, p_r.top + p_r.height - 6, "10%", "small", "end")
    fig.text(p_r.x(base["crit_05"]) + 4, p_r.top + p_r.height - 6, "5%", "small", "start")
    loyo_map = {r["dropped_year"]: r for r in loyo}
    right_rows = [
        ("full sample", base["t_stat"], base["reject_10"]),
        ("drop 2019", loyo_map["2019"]["t_stat"], loyo_map["2019"]["reject_10"]),
        ("drop 2021", loyo_map["2021"]["t_stat"], loyo_map["2021"]["reject_10"]),
        ("drop 2015", loyo_map["2015"]["t_stat"], loyo_map["2015"]["reject_10"]),
        ("drop 2023", loyo_map["2023"]["t_stat"], loyo_map["2023"]["reject_10"]),
        ("drop 2016", loyo_map["2016"]["t_stat"], loyo_map["2016"]["reject_10"]),
        ("drop 2022", loyo_map["2022"]["t_stat"], loyo_map["2022"]["reject_10"]),
        ("drop 2018", loyo_map["2018"]["t_stat"], loyo_map["2018"]["reject_10"]),
        ("drop 2017", loyo_map["2017"]["t_stat"], loyo_map["2017"]["reject_10"]),
        ("pre-Iyer (2015-22)", splits["iyer_2022_pre"]["t_stat"], False),
        ("post-Iyer (2022-26)", splits["iyer_2022_post"]["t_stat"], False),
    ]
    for idx, (lbl, tv, passed) in enumerate(reversed(right_rows)):
        y_px = p_r.y(idx)
        cls = "fc1" if passed else "fneutral"
        x0, x1 = p_r.x(0.3), p_r.x(tv)
        fig.marks.append(
            f'<line x1="{x0:.1f}" y1="{y_px:.1f}" x2="{x1:.1f}" y2="{y_px:.1f}" class="grid"/>'
        )
        fig.marks.append(f'<circle cx="{p_r.x(tv):.1f}" cy="{y_px:.1f}" r="4.2" class="{cls}"/>')
        fig.text(p_r.left - 8, y_px + 3.5, lbl, "small", "end")
        fig.text(p_r.x(tv) + 6, y_px + 3.5, f"{tv:.2f}", "small")
    fig.bottom = p_l.top + p_l.height + 36
    return fig.render()


FIGURES = {
    PAPER / "media" / "wealth.svg": wealth,
    PAPER / "media" / "matched_risk.svg": matched_risk,
    PAPER / "media" / "members_and_stepm.svg": members_and_stepm,
}
