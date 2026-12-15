"""Figures for the paper on ``futures-risk-parity-commodities`` (#2967 / OFO-1429).

``scripts/futures_risk_parity_commodities_study.py`` writes ``results.jsonl``.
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

PAPER = Path(__file__).resolve().parent.parent / "papers" / "futures-risk-parity-commodities"
CYCLE = "10s"

WEALTH_LINES = (
    ("rule", "line sc1", "fc1", "unlevered rule (1.00x, 6.7% vol)"),
    ("buy_and_hold", "line sc2", "fc2", "buy & hold 1/N (1.00x, 8.8% vol)"),
    ("bh_scaled_down", "line sc3 dash", "fc3", "vol-matched 1/N (0.76x, 6.7% vol)"),
)
ERA_BOUNDS = (2001.5, 2011.0, 2020.0, 2027.2)
ERA_NAMES = (
    "2001-2010 (pre-source, GFC)",
    "2011-2019 (post-source, low rates)",
    "2020-2026 (COVID & 2022 rate shock)",
)
FAMILY_LABELS = {
    "futures-risk-parity-commodities": "commodities (1.00x)",
    "futures-risk-parity-commodities-vol-target": "commod. vol-target (1.61x)",
    "futures-risk-parity-broad-commodities": "19-contract broad (1.00x)",
    "futures-risk-parity-vol-target": "4-contract vol-target (1.67x)",
    "futures-risk-parity-unlevered": "4-contract unlevered (0.99x)",
    "futures-risk-parity-slow-weights": "4-contract slow (1.00x)",
    "futures-risk-parity-trend-filter": "4-contract trend (0.78x)",
}


def _month_year(ym: str) -> float:
    """Convert ``YYYY-MM`` to a decimal year.

    Args:
        ym: Year-month string ``YYYY-MM``.

    Returns:
        Decimal calendar year.
    """
    return int(ym[:4]) + (int(ym[5:7]) - 0.5) / 12.0


def wealth(lines: list[dict[str, Any]]) -> str:  # long-function: two-panel animated wealth chart
    """Figure 1, animated: growth of 1 (log10) and drawdown, 2001 to 2026.

    Args:
        lines: Recorded rows from ``results.jsonl``.

    Returns:
        Rendered SVG markup.
    """
    pts = [r for r in lines if r["kind"] == "path"]
    xs = [_month_year(p["month"]) for p in pts]
    end = pts[-1]
    fig = Figure(
        [
            f"Unlevered risk parity ended at {end['rule']:.2f}x vs 1/N's "
            f"{end['buy_and_hold']:.2f}x,",
            "leading only before 2011 and losing its 2008 edge in 2022",
        ],
        [
            "Monthly compounded growth of 1 on a log10 scale (top) and drawdown in % (bottom),",
            "net of costs before tax, 2001-2026. Vertical line marks Asness et al. (2012) end.",
        ],
        f"Two stacked charts from 2001 to 2026. Wealth ends at {end['rule']:.2f}x for unlevered "
        f"risk parity, {end['buy_and_hold']:.2f}x for 1/N buy and hold, and "
        f"{end['bh_scaled_down']:.2f}x for volatility-matched 1/N. Worst drawdowns are -21.2% "
        f"for the rule in 2022 and -27.4% for 1/N in 2008.",
    )
    first, last = xs[0] - 0.3, xs[-1] + 1.2
    p_top = Panel(fig, (58, fig.body_top + 22, 622, 178), (first, last), (-0.08, 0.78))
    p_bot = Panel(fig, (58, p_top.top + p_top.height + 44, 622, 122), (first, last), (-32.0, 2.0))
    for lv, lbl in (
        (0.0, "1x"),
        (math.log10(2.0), "2x"),
        (math.log10(3.0), "3x"),
        (math.log10(5.0), "5x"),
    ):
        p_top.horizontal(lv, "grid")
        fig.text(p_top.left - 8, p_top.y(lv) + 3.5, lbl, "small", "end")
    ticks_x = [2002, 2006, 2010, 2014, 2018, 2022, 2026]
    p_top.grid_x(ticks_x, 0)
    p_top.head("growth of 1 (log scale)")
    p_top.horizontal(0.0, "dip")
    p_bot.grid_y([-30, -20, -10, 0], 0)
    p_bot.grid_x(ticks_x, 0)
    p_bot.head("drawdown from peak, %")
    p_bot.horizontal(0.0, "dip")
    p_top.vertical(2011.0, "dip")
    p_bot.vertical(2011.0, "dip")
    fig.text(p_top.x(2011.0) + 5, p_top.top + 12, "Source end (2010)", "small")

    # Reveal each macro era sequentially so the 2010 regime shift is visible.
    n_eras = len(ERA_BOUNDS) - 1
    starts = [100.0 * k / n_eras * 0.78 for k in range(n_eras)]
    styles = [reveal(f"rp{k}", at, CYCLE) for k, at in enumerate(starts)]
    for k in range(n_eras):
        lo, hi = ERA_BOUNDS[k], ERA_BOUNDS[k + 1]
        idxs = [i for i, x in enumerate(xs) if lo <= x <= hi]
        if idxs and idxs[0] > 0:
            idxs = [idxs[0] - 1, *idxs]
        fig.marks.append(f'<g class="rp{k}">')
        for key, cls, _, _ in WEALTH_LINES:
            p_top.curve(
                [xs[i] for i in idxs], [math.log10(max(pts[i][key], 0.1)) for i in idxs], cls
            )
        for key, cls in (("dd_bh", "line sc2"), ("dd_rule", "line sc1")):
            p_bot.curve([xs[i] for i in idxs], [pts[i][key] * 100.0 for i in idxs], cls)
        fig.marks.append("</g>")
    ex = p_top.x(xs[-1]) + 4
    fig.marks.append(f'<g class="rp{n_eras - 1}">')
    fig.text(
        ex, p_top.y(math.log10(end["buy_and_hold"])) - 2, f"{end['buy_and_hold']:.2f}x", "small fc2"
    )
    fig.text(ex, p_top.y(math.log10(end["rule"])) + 9, f"{end['rule']:.2f}x", "small fc1")
    fig.text(
        ex,
        p_top.y(math.log10(end["bh_scaled_down"])) + 4,
        f"{end['bh_scaled_down']:.2f}x",
        "small fc3",
    )
    fig.marks.append("</g>")

    below = p_bot.top + p_bot.height
    for (cls, css), name in zip(counter("rpe", starts, CYCLE), ERA_NAMES, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(p_bot.left, below + 32, f"era: {name}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.legend(below + 56, [(fc, lbl) for _, _, fc, lbl in WEALTH_LINES])
    fig.bottom = below + 84
    return fig.render()


def matched_risk(lines: list[dict[str, Any]]) -> str:  # long-function: two-panel risk comparison
    """Figure 2: Sharpe ratios by era (left) and matched-risk controls (right).

    Args:
        lines: Recorded rows from ``results.jsonl``.

    Returns:
        Rendered SVG markup.
    """
    periods = {(r["period"], r["series"]): r for r in lines if r["kind"] == "period"}
    fig = Figure(
        [
            "After 2010 the Sharpe edge turns negative, and financing erodes scaling up",
            "to benchmark risk (1.32x gross)",
        ],
        [
            "Left: annualized Sharpe over bills by era. Right: full-sample Sharpe (and CAGR)",
            "across matched-exposure (1.00x) and matched-volatility (6.7% and 8.8%) controls.",
        ],
        "Two-panel comparison. Left shows rule vs 1/N Sharpe by era: 0.94 vs 0.55 in 2001-2010, "
        "0.82 vs 0.73 in 2011-2019, 0.32 vs 0.49 in 2020-2026, and 0.53 vs 0.59 post-2010. "
        "Right compares full-sample Sharpe across scaled-down 1/N, scaled-up rule, and twin.",
    )
    # Left panel shows era Sharpe ratios; right panel shows full-sample risk controls.
    era_keys = (
        ("2001-2010", "01-10"),
        ("2011-2019", "11-19"),
        ("2020-2026", "20-26"),
        ("2011-2026", "11-26"),
        ("all", "Full"),
    )
    p_l = Panel(fig, (48, fig.body_top + 22, 265, 224), (-0.5, 4.5), (0.0, 1.10))
    p_l.grid_y([0.0, 0.25, 0.50, 0.75, 1.00], 2)
    p_l.head("Sharpe over bills by era")
    y0 = p_l.y(0.0)
    bw = 17.0
    for i, (ek, lbl) in enumerate(era_keys):
        sr_r = periods[(ek, "rule")]["sharpe"]
        sr_b = periods[(ek, "buy_and_hold")]["sharpe"]
        cx = p_l.x(i)
        xr, xb = cx - bw - 1.5, cx + 1.5
        fig.marks.append(
            f'<rect x="{xr:.1f}" y="{p_l.y(sr_r):.1f}" width="{bw:.1f}" '
            f'height="{y0 - p_l.y(sr_r):.1f}" class="fc1"/>'
        )
        fig.marks.append(
            f'<rect x="{xb:.1f}" y="{p_l.y(sr_b):.1f}" width="{bw:.1f}" '
            f'height="{y0 - p_l.y(sr_b):.1f}" class="fc2"/>'
        )
        fig.text(xr + bw / 2, p_l.y(sr_r) - 4, f"{sr_r:.2f}", "small", "middle")
        fig.text(xb + bw / 2, p_l.y(sr_b) - 4, f"{sr_b:.2f}", "small", "middle")
        fig.text(cx, y0 + 14, lbl, "small", "middle")

    controls = (
        ("levered twin (1.61x)", "levered_twin", "fc3"),
        ("unlevered rule (1.00x)", "rule", "fc1"),
        ("rule 1.32x (0 bp)", "rule_scaled_up", "fc1"),
        ("rule 1.32x (150 bp)", "rule_scaled_up_150bp", "fc1"),
        ("buy & hold (1.00x)", "buy_and_hold", "fc2"),
        ("1/N 0.76x (6.7% vol)", "bh_scaled_down", "fc3"),
        ("rule 1.32x (500 bp)", "rule_scaled_up_500bp", "fneutral"),
    )
    p_r = Panel(fig, (476, fig.body_top + 22, 212, 224), (0.0, 1.02), (-0.5, 6.5))
    p_r.grid_x([0.0, 0.25, 0.50, 0.75], 2)
    p_r.head("full-sample Sharpe (CAGR)")
    x0 = p_r.x(0.0)
    for idx, (lbl, skey, cls) in enumerate(controls):
        yp = 6 - idx
        rec = periods[("all", skey)]
        sr = rec["sharpe"]
        cagr = rec["cagr"] * 100.0
        yc = p_r.y(yp)
        fig.marks.append(
            f'<rect x="{x0:.1f}" y="{yc - 8:.1f}" width="{p_r.x(sr) - x0:.1f}" '
            f'height="16" class="{cls}"/>'
        )
        fig.text(p_r.left - 6, yc + 3.5, lbl, "small", "end")
        fig.text(p_r.x(sr) + 4, yc + 3.5, f"{sr:.2f} ({cagr:.1f}%)", "small")

    below = p_l.top + p_l.height
    fig.legend(
        below + 34,
        [
            ("fc1", "unlevered / scaled rule"),
            ("fc2", "buy & hold 1/N (gross 1.00)"),
            ("fc3", "vol-matched 1/N / levered twin"),
        ],
    )
    fig.bottom = below + 62
    return fig.render()


def family_and_stepm(lines: list[dict[str, Any]]) -> str:  # long-function: two-panel family & StepM
    """Figure 3: 7-trial family after-tax Sharpe gap (left) and StepM stability (right).

    Args:
        lines: Recorded rows from ``results.jsonl``.

    Returns:
        Rendered SVG markup.
    """
    fam = sorted(
        [r for r in lines if r["kind"] == "family"],
        key=lambda x: x["after_tax_sharpe_diff_annual"],
        reverse=True,
    )
    splits = {r["span"]: r["pass_10"] for r in lines if r["kind"] == "stepm_split"}
    loyo = {r["dropped_year"]: r["pass_10"] for r in lines if r["kind"] == "stepm_loyo"}
    seeds = {r["fwer"]: r["passes"] for r in lines if r["kind"] == "stepm_seed"}
    fig = Figure(
        [
            "Only the two commodity trials clear protocol 11, and dropping",
            "one suspect 2001 gold bar flips StepM to fail",
        ],
        [
            "Left: protocol-11 after-tax annual Sharpe gap over 1/N across all 7 family trials.",
            "Right: StepM stability (block=5, lags=5) across FWER, splits, and leave-one-year-out.",
        ],
        "Two-panel summary. Left shows only the two 6-contract commodity rules have positive "
        "after-tax Sharpe gaps (+0.046 and +0.042). Right shows StepM passes 10/10 seeds at 10% "
        "FWER but fails at 5% FWER, post-2010, and when dropping 2001-09-14 or 2008.",
    )
    # Left panel ranks all 7 family trials; right panel summarizes StepM fragility.
    p_l = Panel(fig, (176, fig.body_top + 22, 198, 232), (-0.185, 0.10), (-0.5, 6.5))
    p_l.grid_x([-0.12, -0.06, 0.0, 0.06], 2)
    p_l.vertical(0.0, "dip")
    p_l.head("after-tax Sharpe gap vs 1/N")
    x0 = p_l.x(0.0)
    for idx, r in enumerate(fam):
        yc = p_l.y(6 - idx)
        val = r["after_tax_sharpe_diff_annual"]
        xv = p_l.x(val)
        cls = (
            "fc1"
            if r["verdict"] == "paper trade"
            else ("fneutral" if r["verdict"] == "rejected" else "fc2")
        )
        bx = min(x0, xv)
        bw = max(abs(xv - x0), 1.5)
        fig.marks.append(
            f'<rect x="{bx:.1f}" y="{yc - 8:.1f}" width="{bw:.1f}" height="16" class="{cls}"/>'
        )
        fig.text(p_l.left - 6, yc + 3.5, FAMILY_LABELS[r["strategy"]], "small", "end")
        tx, anc = (xv + 4, "start") if val >= 0 else (xv - 4, "end")
        fig.text(tx, yc + 3.5, f"{val:+.3f}", "small", anc)

    checks = (
        ("full sample, 10% FWER", seeds[0.1] == 10, f"{seeds[0.1]}/10 seeds"),
        ("full sample, 5% FWER", seeds[0.05] > 0, f"{seeds[0.05]}/10 seeds"),
        ("pre-source (2001-2010)", splits["2001-2010"], "n=2,376"),
        ("post-source (2011-2026)", splits["2011-2026"], "n=4,013"),
        ("drop 2001-09-14 (1 day)", splits["excl_2001-09-14"], "n=6,388"),
        ("start 2001-09-25 (-14d)", splits["from_2001-09-25"], "n=6,375"),
        ("drop 2008 (GFC)", loyo[2008], "LOYO"),
        ("drop 2010 / 2011 / 2020", loyo[2010] and loyo[2011] and loyo[2020], "LOYO"),
        ("drop 2022 (rate shock)", loyo[2022], "LOYO"),
    )
    p_r = Panel(fig, (552, fig.body_top + 22, 148, 232), (0.0, 1.0), (-0.5, 8.5))
    p_r.head("StepM stability")
    for idx, (lbl, passed, note) in enumerate(checks):
        yc = p_r.y(8 - idx)
        cls = "fc1" if passed else "fc2"
        tag = "PASS" if passed else "FAIL"
        fig.text(p_r.left - 8, yc + 3.5, lbl, "small", "end")
        fig.marks.append(
            f'<rect x="{p_r.left:.1f}" y="{yc - 7.5:.1f}" width="42" '
            f'height="15" rx="3" class="{cls}"/>'
        )
        fig.marks.append(
            f'<text x="{p_r.left + 21:.1f}" y="{yc + 3.5:.1f}" class="small" '
            f'text-anchor="middle" style="fill:#ffffff;font-weight:600">{tag}</text>'
        )
        fig.text(p_r.left + 48, yc + 3.5, note, "small")

    below = p_l.top + p_l.height
    fig.legend(
        below + 34,
        [
            ("fc1", "paper trade / StepM pass"),
            ("fc2", "candidate / StepM fail"),
            ("fneutral", "rejected"),
        ],
    )
    fig.bottom = below + 62
    return fig.render()


FIGURES = {
    PAPER / "media" / "wealth.svg": wealth,
    PAPER / "media" / "matched_risk.svg": matched_risk,
    PAPER / "media" / "family_and_stepm.svg": family_and_stepm,
}
