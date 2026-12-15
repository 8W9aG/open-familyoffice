"""Figures for the causality-graph multi-legged SPRT sizing paper (#3039)."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, columns  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "graph-multileg-sprt"
CYCLE = "9s"
ARM_META = (
    ("single_leg", "Single-leg", "fc2"),
    ("multileg_fixed", "Fixed", "fc3"),
    ("multileg_sprt_smooth", "Smooth", "fc1"),
    ("multileg_sprt_ramp", "Ramp", "fc1"),
    ("multileg_sprt_stepped", "Stepped", "fc1"),
)
PLACEBO_KEY = {
    "multileg_sprt_smooth": "smooth",
    "multileg_sprt_ramp": "ramp",
    "multileg_sprt_stepped": "stepped",
}


def portfolio_figure(lines: list[dict[str, Any]]) -> str:  # long-function: one figure
    """Figure 1 (animated): 20-motif portfolio Sharpe and drawdown vs random-timing controls.

    Args:
        lines: Parsed JSONL records from the paper's ``results.jsonl``.
    """
    port = next(r for r in lines if r["record"] == "portfolio")
    mets, plac = port["metrics"], port["placebo"]
    fig = Figure(
        [
            "SPRT sizing cuts drawdowns on decayed graph edges, yet trails",
            "exposure-matched random timing on both Sharpe ratio and drawdown",
        ],
        [
            "20-motif equal-weighted portfolio, post-2020-01-01 weekly rebalance, net of costs.",
            "Black ticks and dots mark the median of 50 exposure-matched circular-shift controls.",
        ],
        "Two-panel bar chart comparing five portfolio arms (single-leg, fixed multi-leg, and "
        "smooth, ramp, and stepped SPRT) on post-build Sharpe ratio and maximum drawdown, "
        "with random-timing control medians overlaid.",
    )
    p_sr, p_dd = columns(fig, 2, 62, fig.body_top + 24, 240, (-0.6, 4.6), (-3.0, 0.2), gap=66)
    p_dd.y_range = (-80.0, 5.0)
    p_sr.grid_y([-3.0, -2.5, -2.0, -1.5, -1.0, -0.5, 0.0], 1)
    p_dd.grid_y([-80, -60, -40, -20, 0], 0, "%")
    p_sr.head("Post-build Sharpe ratio (over bills)")
    p_dd.head("Maximum drawdown (%)")
    p_sr.horizontal(0.0, "dip")
    p_dd.horizontal(0.0, "dip")

    # Reveal fixed controls, SPRT arms, and random-timing medians sequentially in three steps.
    starts = [0.0, 33.0, 66.0]
    labels = ("showing: fixed controls", "adding: SPRT-sized arms", "adding: random-timing medians")
    styles = [reveal(f"gs{k}", at, CYCLE) for k, at in enumerate(starts)]
    below = p_sr.top + p_sr.height
    for (cls, css), lbl in zip(counter("gsc", starts, CYCLE), labels, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(p_sr.left, below + 44, lbl, "head")
        fig.marks.append("</g>")

    bar_w = 0.56
    for idx, (key, label, col) in enumerate(ARM_META):
        grp = "gs0" if idx < 2 else "gs1"
        sr = mets[key]["sharpe"]
        mdd = mets[key]["max_drawdown"] * 100.0
        fig.marks.append(f'<g class="{grp}">')
        x0, x1 = p_sr.x(idx - bar_w / 2), p_sr.x(idx + bar_w / 2)
        y0, y1 = p_sr.y(0.0), p_sr.y(sr)
        fig.bar(x0, min(y0, y1), x1 - x0, abs(y1 - y0), col)
        fig.text(p_sr.x(idx), y1 + 12, f"{sr:+.2f}", "small", anchor="middle")

        dx0, dx1 = p_dd.x(idx - bar_w / 2), p_dd.x(idx + bar_w / 2)
        dy0, dy1 = p_dd.y(0.0), p_dd.y(mdd)
        fig.bar(dx0, min(dy0, dy1), dx1 - dx0, abs(dy1 - dy0), col)
        fig.text(p_dd.x(idx), dy1 + 12, f"{mdd:.1f}%", "small", anchor="middle")
        fig.marks.append("</g>")

        fig.text(p_sr.x(idx), below + 18, label, "small", anchor="middle")
        fig.text(p_dd.x(idx), below + 18, label, "small", anchor="middle")

    fig.marks.append('<g class="gs2">')
    for idx, (key, _label, _col) in enumerate(ARM_META):
        pkey = PLACEBO_KEY.get(key)
        if pkey is None or plac[pkey].get("median_sharpe") is None:
            continue
        rsr = plac[pkey]["median_sharpe"]
        rmdd = plac[pkey]["median_mdd"] * 100.0
        fig.line(p_sr.x(idx - 0.34), p_sr.y(rsr), p_sr.x(idx + 0.34), p_sr.y(rsr), "mark")
        fig.dot(p_sr.x(idx), p_sr.y(rsr), 3.5, "fink")
        fig.line(p_dd.x(idx - 0.34), p_dd.y(rmdd), p_dd.x(idx + 0.34), p_dd.y(rmdd), "mark")
        fig.dot(p_dd.x(idx), p_dd.y(rmdd), 3.5, "fink")
    fig.marks.append("</g>")

    fig.motion = "".join(styles)
    fig.legend(
        below + 68,
        [
            ("fc2", "Single-leg"),
            ("fc3", "Multi-leg fixed"),
            ("fc1", "SPRT-sized"),
            ("fink", "Random-timing median"),
        ],
    )
    fig.bottom += 78
    return fig.render()


def motifs_figure(lines: list[dict[str, Any]]) -> str:  # long-function: one figure, its text first
    """Figure 2: per-motif smooth SPRT vs fixed multi-leg and 5th-95th random-timing band.

    Args:
        lines: Parsed JSONL records from the paper's ``results.jsonl``.
    """
    motifs = [r for r in lines if r["record"] == "motif"]
    motifs.sort(key=lambda r: r["metrics"]["multileg_fixed"]["sharpe"])
    n = len(motifs)
    panel_h = n * 20
    fig = Figure(
        [
            "Smooth SPRT sits inside or below its random-timing band across 20 motifs;",
            "19 of 20 graph edges decay to negative Sharpe ratios after 2020",
        ],
        [
            "Post-2020-01-01 Sharpe ratio per motif, sorted by fixed multi-leg Sharpe.",
            "Grey: 5th-95th pct of 50 random shifts; tick: median; blue: smooth SPRT; ring: fixed.",
        ],
        "Horizontal dot-and-interval chart across 20 causality-graph motifs showing post-build "
        "Sharpe ratios for smooth SPRT, fixed multi-leg, and exposure-matched random shifts.",
    )
    (panel,) = columns(
        fig, 1, 185, fig.body_top + 18, panel_h, (-2.1, 0.5), (-0.6, n - 0.4), right=36
    )
    panel.grid_x([-2.0, -1.5, -1.0, -0.5, 0.0, 0.5], 1)
    panel.vertical(0.0, "dip")

    # Draw each motif's random-shift interval behind the fixed ring and smooth SPRT dot.
    for i, row in enumerate(motifs):
        y = panel.y(i)
        short = (
            row["motif_id"]
            .replace("lead_lag:", "LL: ")
            .replace("common_driver:", "CD: ")
            .replace("mediator_chain:", "MC: ")
        )
        fig.text(176, y + 4, short, "small", anchor="end")
        pl = row["placebo"]["smooth"]
        if pl.get("n_shifts", 0) > 0:
            x_lo, x_hi = panel.x(pl["p05_sharpe"]), panel.x(pl["p95_sharpe"])
            fig.bar(min(x_lo, x_hi), y - 4, max(abs(x_hi - x_lo), 1.5), 8, "fneutral")
            xm = panel.x(pl["median_sharpe"])
            fig.line(xm, y - 6, xm, y + 6, "mark")
        fx = panel.x(row["metrics"]["multileg_fixed"]["sharpe"])
        sm = panel.x(row["metrics"]["multileg_sprt_smooth"]["sharpe"])
        fig.dot(fx, y, 4.0, "ring sc3")
        fig.dot(sm, y, 4.0, "fc1")

    below = panel.top + panel.height
    fig.legend(
        below + 34,
        [
            ("fc1", "Smooth SPRT"),
            ("fneutral", "Random shifts (5th-95th)"),
            ("fc3", "Fixed multi-leg (ring)"),
        ],
    )
    fig.bottom += 48
    return fig.render()


def daily_family_figure(lines: list[dict[str, Any]]) -> str:  # long-function: one figure
    """Figure 3: registered 4-strategy daily family on the rank-1 edge (MGC=F -> CC=F).

    Args:
        lines: Parsed JSONL records from the paper's ``results.jsonl``.
    """
    fam = next(r for r in lines if r["record"] == "registered_family")["strategies"]
    labels = {
        "graph-singleleg-fixed": "Single-leg",
        "graph-multileg-fixed": "Fixed",
        "graph-multileg-sprt-smooth": "Smooth",
        "graph-multileg-sprt-stepped": "Stepped",
    }
    cols = {
        "graph-singleleg-fixed": "fc2",
        "graph-multileg-fixed": "fc3",
        "graph-multileg-sprt-smooth": "fc1",
        "graph-multileg-sprt-stepped": "fc1",
    }
    fig = Figure(
        [
            "On the rank-1 daily edge (MGC -> CC), stepped SPRT cuts post-build losses",
            "from -1.32 to -0.37 Sharpe by shutting off the decayed trade",
        ],
        [
            "Registered 4-trial family (graph-multileg-fixed), judged on post-2020-01-01",
            "daily bars, net of costs. All four strategies are rejected by the harness.",
        ],
        "Two-panel bar chart of the four registered daily family strategies on post-build Sharpe "
        "ratio and full-sample maximum drawdown.",
    )
    p_sr, p_dd = columns(fig, 2, 62, fig.body_top + 24, 220, (-0.6, 3.6), (-1.7, 0.1), gap=66)
    p_dd.y_range = (-105.0, 5.0)
    p_sr.grid_y([-1.5, -1.0, -0.5, 0.0], 1)
    p_dd.grid_y([-100, -75, -50, -25, 0], 0, "%")
    p_sr.head("Post-build Sharpe ratio (2020-2026)")
    p_dd.head("Full-sample max drawdown (%)")
    p_sr.horizontal(0.0, "dip")
    p_dd.horizontal(0.0, "dip")

    # Pair post-build Sharpe ratio with full-sample max drawdown for each registered variant.
    bar_w = 0.54
    below = p_sr.top + p_sr.height
    for idx, row in enumerate(fam):
        name = row["strategy"]
        sr = row["post_build"]["sharpe"]
        mdd = row["full_sample"]["max drawdown"] * 100.0
        col = cols[name]
        x0, x1 = p_sr.x(idx - bar_w / 2), p_sr.x(idx + bar_w / 2)
        y0, y1 = p_sr.y(0.0), p_sr.y(sr)
        fig.bar(x0, min(y0, y1), x1 - x0, abs(y1 - y0), col)
        fig.text(p_sr.x(idx), y1 + 12, f"{sr:+.2f}", "small", anchor="middle")

        dx0, dx1 = p_dd.x(idx - bar_w / 2), p_dd.x(idx + bar_w / 2)
        dy0, dy1 = p_dd.y(0.0), p_dd.y(mdd)
        fig.bar(dx0, min(dy0, dy1), dx1 - dx0, abs(dy1 - dy0), col)
        fig.text(p_dd.x(idx), dy1 + 12, f"{mdd:.1f}%", "small", anchor="middle")

        fig.text(p_sr.x(idx), below + 18, labels[name], "small", anchor="middle")
        fig.text(p_dd.x(idx), below + 18, labels[name], "small", anchor="middle")

    fig.bottom += 36
    return fig.render()


FIGURES = {
    PAPER / "media" / "portfolio.svg": portfolio_figure,
    PAPER / "media" / "motifs.svg": motifs_figure,
    PAPER / "media" / "daily_family.svg": daily_family_figure,
}
