"""Draw the papers' figures from their recorded results (``papers/<slug>/media/*.svg``).

Each figure reads its paper's ``results.jsonl``, so a figure never shows a value that wasn't
measured. ``tests/test_paper_figures.py`` draws each figure again and fails if the file
differs. Run this after each change to a paper's results:

    uv run python scripts/paper_figures.py
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Callable
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import accruals_figures as accruals  # noqa: E402
import bab_figures  # noqa: E402
import clv_figures  # noqa: E402
import clv_nfl_figures  # noqa: E402
import congress_figures  # noqa: E402
import cpi_easing_figures as cpi  # noqa: E402
import crypto_lowskew_figures as lowskew  # noqa: E402
import crypto_lowvol_figures as lowvol  # noqa: E402
import cryptovol_figures  # noqa: E402
import cryptovol_hourly_figures as hourly  # noqa: E402
import cryptovol_trend12_figures as trend12  # noqa: E402
import cryptovol_trend_figures as trend  # noqa: E402
import cryptovol_variance_figures as variance  # noqa: E402
import cryptovol_window_figures as window30  # noqa: E402
import dollar_rising_half_figures as dollar_half  # noqa: E402
import edge_diversity_figures as edges  # noqa: E402
import emotion_volatility_figures as emotion_vol  # noqa: E402
import fil_overnight_figures as fil_overnight  # noqa: E402
import fomc_hourly_figures  # noqa: E402
import fomc_overlay_figures  # noqa: E402
import gold_shock_figures as gold_shock  # noqa: E402
import graph_build_dates_figures as graph_dates  # noqa: E402
import graph_oot_figures as graph_oot  # noqa: E402
import graph_pcmci_refit_figures as graph_pcmci  # noqa: E402
import hyg_lending_figures as hyg  # noqa: E402
import inference_figures as inference  # noqa: E402
import lending_figures  # noqa: E402
import level_or_easing_figures as level_or_easing  # noqa: E402
import market_psychology_figures as market_psych  # noqa: E402
import mayer_multiple_figures as mayer  # noqa: E402
import news_count_figures as news  # noqa: E402
import newsvol_figures as newsvol  # noqa: E402
import order_book_depth_figures as depth  # noqa: E402
import purge_figures  # noqa: E402
import regime_random_figures as regime_random  # noqa: E402
import soccer_figures as soccer  # noqa: E402
import sortino_figures  # noqa: E402
import taker_flow_fade_figures as taker  # noqa: E402
import tax_figures  # noqa: E402
import tsmom_figures  # noqa: E402
import volspy_figures  # noqa: E402
from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402
from inference_figures import whisker as _whisker  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CALIBRATION = ROOT / "papers" / "evaluator-calibration"
GRAPH = ROOT / "papers" / "dependency-graph"
SPAN = 0.8  # the share of a half circle that each side's members spread over
# The kinds of pair, by the datasets at each end, and each one's colour class.
KINDS = (("fred -> yahoo-finance", "c1", "FRED to market"),
         ("yahoo-finance -> fred", "c2", "market to FRED"),
         ("yahoo-finance -> yahoo-finance", "c3", "market to market"),
         ("fred -> fred", "neutral", "FRED to FRED"))  # fmt: skip
CYCLE = "8s"  # the animated figure's loop
POWER_YEARS = (1, 2, 3, 5, 10)  # the years of data in the power experiment, in order


def results(paper: Path) -> list[dict]:
    """A paper's recorded results, one dict per line.

    Args:
        paper: The paper's folder.

    Returns:
        The lines.
    """
    return [json.loads(line) for line in (paper / "results.jsonl").read_text().splitlines()]


def null_rates(lines: list[dict]) -> str:
    """Figure 1: how often the rule promotes the best of N trials that have no edge.

    Args:
        lines: The calibration's results.

    Returns:
        The SVG.
    """
    cells = [c for c in lines if c["experiment"] == "null"]
    worst = max(c["paper_trade"] for c in cells)
    fig = Figure(
        [f"With no edge, the rule paper-trades at most {worst:.1%} of the best trials"],
        [
            "Share of 200 replicates judged candidate (left bar, C) and paper trade (right, P),",
            "with 95% intervals, by trials N and years of data. The grey line is StepM's 10% level",
        ],  # fmt: skip
        "Bar chart. For N of 1, 10 and 50 trials with no edge, over 3 and 10 years, the share "
        "judged candidate and the share judged paper trade, each with a 95% interval.",
    )
    panel = Panel(fig, (70, fig.body_top + 20, 660, 220), (0, 6), (0, 0.5))
    panel.grid_y([0, 0.1, 0.2, 0.3, 0.4, 0.5], 1)
    for i, cell in enumerate(sorted(cells, key=lambda c: (c["years"], c["trials"]))):
        left = panel.x(i) + 18
        for k, (field, cls) in enumerate((("candidate", "fc1"), ("paper_trade", "fc2"))):
            x = left + k * 34
            fig.bar(x, panel.y(0), 30, panel.y(cell[field]) - panel.y(0), cls)
            _whisker(panel, x + 15, *cell[f"{field}_ci"])
            fig.text(x + 15, panel.y(cell[f"{field}_ci"][1]) - 5, "CP"[k], "small", "middle")
        fig.text(left + 32, panel.y(0) + 16, f"N = {cell['trials']}", "small", "middle")
        if cell["trials"] == 1:
            fig.text(left + 32, panel.y(0) + 32, f"{cell['years']} years", "head", "start")
    panel.horizontal(0.10, "dip")
    fig.legend(panel.top + panel.height + 56, [("fc1", "candidate"), ("fc2", "paper trade")])
    fig.bottom += 40
    return fig.render()


def power(lines: list[dict]) -> str:
    """Figure 2, animated: the share of replicates in which the rule finds the real edge.

    The years appear one at a time, so the curves build up as the data grow.

    Args:
        lines: The calibration's results.

    Returns:
        The SVG.
    """
    cells = [c for c in lines if c["experiment"] == "power"]
    irs = sorted({c["ir"] for c in cells})
    top = max(c["found"] for c in cells if c["ir"] == irs[-1] and c["years"] == 10)
    fig = Figure(
        [f"An information ratio of 2 is found {top:.1%} of the time after 10 years"],
        [
            "Share of 200 replicates in which the edge trial is selected and judged paper trade,",
            "for annual information ratios 0.5, 1 and 2, as the years of data grow",
        ],  # fmt: skip
        "Line chart. The share of replicates in which the rule finds the one trial with an edge, "
        "against 1, 2, 3, 5 and 10 years of data, for information ratios 0.5, 1 and 2.",
    )
    panel = Panel(fig, (70, fig.body_top + 20, 620, 240), (0, 10.5), (0, 1))
    panel.grid_y([0, 0.25, 0.5, 0.75, 1.0], 2)
    panel.grid_x(list(POWER_YEARS), 0)
    panel.x_title("years of daily data")
    styles = []
    starts = [100 * 0.8 * i / len(POWER_YEARS) for i in range(len(POWER_YEARS))]
    for ir, cls in zip(irs, ("fc1", "fc2", "fc3"), strict=False):
        points = sorted((c["years"], c["found"]) for c in cells if c["ir"] == ir)
        for k, (years, found) in enumerate(points):
            fig.marks.append(f'<g class="y{k}">')
            if k:  # the segment from the year before, shown with this year
                before = points[k - 1]
                fig.line(panel.x(before[0]), panel.y(before[1]), panel.x(years), panel.y(found),
                         f"line s{cls[1:]}")  # fmt: skip
            fig.dot(panel.x(years), panel.y(found), 4.5, cls)
            fig.marks.append("</g>")
        last = points[-1]
        fig.text(panel.x(last[0]) + 8, panel.y(last[1]) + 4, f"IR {ir:g}", "small")
    for k, at in enumerate(starts):
        styles.append(reveal(f"y{k}", at, CYCLE))
    for (cls, css), years in zip(counter("n", starts, CYCLE), POWER_YEARS, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left + 8, panel.top + 16, f"{years} year{'s' if years > 1 else ''}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    return fig.render()


def _short(node: str) -> str:
    """A node's label: its symbol without the dataset.

    Args:
        node: The node, such as "fred/DGS10".

    Returns:
        The symbol.
    """
    return node.split("/", 1)[1]


def network(lines: list[dict]) -> str:
    """Figure 1: the usable graph, with the members on a circle, FRED's on the left.

    Args:
        lines: The dependency graph paper's results.

    Returns:
        The SVG.
    """
    nodes = [c for c in lines if c["experiment"] == "node"]
    pairs = [c for c in lines if c["experiment"] == "pair"]
    members = next(c for c in lines if c["experiment"] == "members")
    fred = [n["node"] for n in nodes if n["node"].startswith("fred/")]
    market = [n["node"] for n in nodes if not n["node"].startswith("fred/")]
    fig = Figure(
        [f"{len(pairs)} of {2 * members['pairs']:,} ordered pairs keep an edge that survives "
         "the search"],
        ["Each line is a usable pair: a discovery at a 10% false discovery rate whose sign held",
         "in three periods and out of sample. A dot marks the predicted end"],
        f"Network diagram. The {members['members']} members sit on a circle, the 14 FRED series "
        f"on the left and the 19 market series on the right. {len(pairs)} lines join the pairs "
        "with a usable edge, coloured by the datasets at their two ends.",
    )  # fmt: skip
    cx, cy, radius = 380.0, fig.body_top + 250, 205.0
    where = {}
    for side, group in ((-1, fred), (1, market)):
        for i, node in enumerate(group):
            angle = SPAN * math.pi * ((i + 0.5) / len(group) - 0.5)  # a gap at top and bottom
            x, y = cx + side * radius * math.cos(angle), cy + radius * math.sin(angle)
            where[node] = (x, y)
            fig.text(x + side * 9, y + 4, _short(node), "small", "start" if side > 0 else "end")
    colour = {k: c for k, c, _ in KINDS}
    for pair in pairs:
        (x1, y1), (x2, y2) = where[pair["source"]], where[pair["target"]]
        cls = colour[f"{pair['source'].split('/')[0]} -> {pair['target'].split('/')[0]}"]
        fig.marks.append(f'<path class="line s{cls}" stroke-opacity="0.45" stroke-width="1.2" '
                         f'd="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}"/>')  # fmt: skip
        fig.dot(x2, y2, 2.2, f"f{cls}")
    for x, y in where.values():
        fig.dot(x, y, 4, "fneutral")
    fig.bottom = cy + radius + 20
    fig.legend(fig.bottom + 18, [(f"f{c}", label) for _, c, label in KINDS])
    fig.bottom += 30
    return fig.render()


def versions(lines: list[dict]) -> str:
    """Figure 2, animated: the usable pairs of each kind, as the timing rule changes.

    The three versions of the graph appear in turn, and the last one rests.

    Args:
        lines: The dependency graph paper's results.

    Returns:
        The SVG.
    """
    # The builds that change the dating rule. The last one changes only PCMCI's sample.
    rows = [c for c in lines if c["experiment"] == "version" and "PCMCI" not in c["rule"]]
    first, last = rows[0], rows[-1]
    fig = Figure(
        [f"Reading by observation date cuts the usable pairs from "
         f"{first['granger_usable_pairs']} to {last['granger_usable_pairs']}"],
        ["Usable pairs of each kind in the three versions of the graph, by the rule that dates",
         "each value: its release, its release with closes on their own day, or its observation"],
        "Bar chart, animated through three versions. For each kind of pair, the number of usable "
        "pairs when values are dated by release, by release with closes on their own day, and by "
        "observation.",
    )  # fmt: skip
    top = max(max(r["granger_usable_kinds"].values()) for r in rows)
    panel = Panel(fig, (70, fig.body_top + 30, 640, 230), (-0.5, len(KINDS) - 0.5), (0, top * 1.15))
    panel.grid_y([0, 20, 40, 60, 80], 0)
    for i, (_kind, _cls, label) in enumerate(KINDS):
        fig.text(panel.x(i), panel.y(0) + 16, label, "small", "middle")
    starts = [100 * 0.8 * i / len(rows) for i in range(len(rows))]
    styles = []
    for (cls, css), row in zip(counter("v", starts, CYCLE), rows, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        for i, (kind, colour, _label) in enumerate(KINDS):
            value = row["granger_usable_kinds"].get(kind, 0)
            fig.bar(panel.x(i) - 32, panel.y(0), 64, panel.y(value) - panel.y(0), f"f{colour}")
            fig.text(panel.x(i), panel.y(value) - 6, str(value), "head", "middle")
        fig.text(panel.left + 8, panel.top - 10, f"dated by {row['rule']}: "
                 f"{row['granger_usable_pairs']} usable pairs", "head")  # fmt: skip
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.bottom += 20
    return fig.render()


def hubs(lines: list[dict]) -> str:
    """Figure 3: the members with the most usable pairs, as predictor and as predicted.

    Args:
        lines: The dependency graph paper's results.

    Returns:
        The SVG.
    """
    nodes = sorted((c for c in lines if c["experiment"] == "node"),
                   key=lambda c: (-(c["in"] + c["out"]), c["node"]))[:12]  # fmt: skip
    head = max(nodes, key=lambda c: c["in"])
    fig = Figure(
        [f"{_short(head['node'])} is the most predicted member, by {head['in']} others"],
        ["The 12 members with the most usable pairs: how many members each one predicts",
         "(out) and how many predict it (in)"],
        "Horizontal bar chart. For the 12 members with the most usable pairs, the number of "
        "members each predicts and the number that predict it.",
    )  # fmt: skip
    most = max(max(c["in"], c["out"]) for c in nodes)
    panel = Panel(fig, (150, fig.body_top + 20, 560, 22 * len(nodes)), (0, most + 1), (0, 1))
    panel.grid_x(list(range(0, most + 2, 5)), 0)
    for i, c in enumerate(nodes):
        y = panel.top + 22 * i
        fig.text(panel.left - 8, y + 14, _short(c["node"]), "small", "end")
        fig.bar(panel.left, y + 3, panel.x(c["out"]) - panel.left, 7, "fc1")
        fig.bar(panel.left, y + 11, panel.x(c["in"]) - panel.left, 7, "fc2")
    panel.x_title("members")
    keys = [("fc1", "predicts (out)"), ("fc2", "predicted by (in)")]
    fig.legend(panel.top + panel.height + 56, keys)
    fig.bottom += 40
    return fig.render()


def methods(lines: list[dict]) -> str:
    """Figure 4: the usable pairs that Granger and PCMCI find, alone and together.

    Args:
        lines: The dependency graph paper's results.

    Returns:
        The SVG.
    """
    c = next(x for x in lines if x["experiment"] == "compare")
    bars = [("Granger only", c["only_granger"], "fc1"), ("both", c["both"], "fc3"),
            ("PCMCI only", c["only_pcmci"], "fc2")]  # fmt: skip
    fig = Figure(
        [f"The two methods share {c['both']} usable pairs, and agree on the sign of all "
         f"{c['same_sign']}"],
        ["Usable ordered pairs that each method finds, on PCMCI's shared dates for its runs,",
         f"and Granger's per-pair dates. Of the shared pairs, {c['same_lag']} also agree on lag"],
        "Horizontal bar chart. The number of usable ordered pairs found by Granger only, by "
        "both methods, and by PCMCI only.",
    )  # fmt: skip
    most = max(n for _, n, _ in bars)
    panel = Panel(fig, (150, fig.body_top + 20, 540, 34 * len(bars)), (0, most * 1.1), (0, 1))
    panel.grid_x([0, 50, 100, 150], 0)
    for i, (label, n, cls) in enumerate(bars):
        y = panel.top + 34 * i
        fig.text(panel.left - 8, y + 18, label, "small", "end")
        fig.bar(panel.left, y + 6, panel.x(n) - panel.left, 18, cls)
        fig.text(panel.x(n) + 6, y + 19, str(n), "head")
    panel.x_title("usable ordered pairs")
    fig.bottom += 20
    return fig.render()


FIGURES: dict[Path, Callable[[list[dict]], str]] = {
    CALIBRATION / "media" / "null-rates.svg": null_rates,
    CALIBRATION / "media" / "power.svg": power,
    GRAPH / "media" / "network.svg": network,
    GRAPH / "media" / "versions.svg": versions,
    GRAPH / "media" / "hubs.svg": hubs,
    GRAPH / "media" / "methods.svg": methods,
    sortino_figures.SORTINO / "media" / "coverage.svg": sortino_figures.coverage,
    sortino_figures.SORTINO / "media" / "downside.svg": sortino_figures.downside,
    sortino_figures.SORTINO / "media" / "deflated.svg": sortino_figures.deflated,
    sortino_figures.SORTINO / "media" / "maxnull.svg": sortino_figures.maxnull,
    sortino_figures.SORTINO / "media" / "real.svg": sortino_figures.real,
    inference.CAPITAL / "media" / "coverage.svg": inference.coverage,
    inference.CAPITAL / "media" / "deflation.svg": inference.deflation,
    inference.TRADING / "media" / "lengths.svg": inference.lengths,
    inference.TRADING / "media" / "false-confirmations.svg": inference.false_confirmations,
    tax_figures.TAX / "media" / "keep-rates.svg": tax_figures.keep_rates,
    tax_figures.TAX / "media" / "rank-agreement.svg": tax_figures.rank_agreement,
    purge_figures.PURGE / "media" / "splits.svg": purge_figures.splits,
    purge_figures.PURGE / "media" / "embargo.svg": purge_figures.embargo,
    purge_figures.PURGE / "media" / "folds.svg": purge_figures.folds,
    purge_figures.PURGE / "media" / "matched.svg": purge_figures.matched,
    clv_figures.CLV / "media" / "calibration.svg": clv_figures.calibration,
    clv_figures.CLV / "media" / "bettors.svg": clv_figures.bettors,
    clv_figures.CLV / "media" / "slopes.svg": clv_figures.slopes,
    clv_figures.CLV / "media" / "stale.svg": clv_figures.stale,
    clv_nfl_figures.NFL / "media" / "calibration.svg": clv_nfl_figures.calibration,
    clv_nfl_figures.NFL / "media" / "slopes.svg": clv_nfl_figures.slopes,
    clv_nfl_figures.NFL / "media" / "bettors.svg": clv_nfl_figures.bettors,
    congress_figures.PAPER / "media" / "path.svg": congress_figures.path,
    congress_figures.PAPER / "media" / "trials.svg": congress_figures.trials,
    congress_figures.PAPER / "media" / "decay.svg": congress_figures.decay,
    congress_figures.PAPER / "media" / "factors.svg": congress_figures.factors,
    bab_figures.BAB / "media" / "waterfall.svg": bab_figures.waterfall,
    bab_figures.BAB / "media" / "trials.svg": bab_figures.trials,
    bab_figures.BAB / "media" / "regimes.svg": bab_figures.regimes,
    volspy_figures.VOLSPY / "media" / "waterfall.svg": volspy_figures.waterfall,
    volspy_figures.VOLSPY / "media" / "century.svg": volspy_figures.century,
    volspy_figures.VOLSPY / "media" / "risk-margin.svg": volspy_figures.risk_margin,
    tsmom_figures.TSMOM / "media" / "waterfall.svg": tsmom_figures.waterfall,
    tsmom_figures.TSMOM / "media" / "pool-crises.svg": tsmom_figures.pool_crises,
    tsmom_figures.TSMOM / "media" / "aqr-assets.svg": tsmom_figures.aqr_assets,
    cryptovol_figures.CRYPTOVOL / "media" / "wealth.svg": cryptovol_figures.wealth,
    cryptovol_figures.CRYPTOVOL / "media" / "compare.svg": cryptovol_figures.compare,
    cryptovol_figures.CRYPTOVOL / "media" / "quarters.svg": cryptovol_figures.quarters,
    cryptovol_figures.CRYPTOVOL / "media" / "grid.svg": cryptovol_figures.grid,
    trend.PAPER / "media" / "gap.svg": trend.gap,
    trend.PAPER / "media" / "placebo.svg": trend.placebo,
    trend.PAPER / "media" / "coins.svg": trend.coins,
    trend.PAPER / "media" / "speed.svg": trend.speed,
    trend12.PAPER / "media" / "gap.svg": trend12.gap,
    trend12.PAPER / "media" / "placebo.svg": trend.placebo,
    trend12.PAPER / "media" / "coins.svg": trend.coins,
    trend12.PAPER / "media" / "speed.svg": trend.speed,
    variance.PAPER / "media" / "wealth.svg": variance.wealth,
    variance.PAPER / "media" / "sweep.svg": variance.sweep,
    variance.PAPER / "media" / "thirds.svg": variance.thirds,
    window30.PAPER / "media" / "wealth.svg": window30.wealth,
    window30.PAPER / "media" / "forecast.svg": window30.forecast,
    window30.PAPER / "media" / "sweep.svg": window30.sweep,
    window30.PAPER / "media" / "thirds.svg": window30.thirds,
    hourly.PAPER / "media" / "gap.svg": hourly.gap,
    lowvol.PAPER / "media" / "wealth.svg": lowvol.wealth,
    lowvol.PAPER / "media" / "ranking.svg": lowvol.ranking,
    lowvol.PAPER / "media" / "placebo.svg": lowvol.placebo,
    lowskew.PAPER / "media" / "wealth.svg": lowskew.wealth,
    lowskew.PAPER / "media" / "ranking.svg": lowskew.ranking,
    lowskew.PAPER / "media" / "placebo.svg": lowskew.placebo,
    hourly.PAPER / "media" / "grid.svg": hourly.grid,
    hourly.PAPER / "media" / "forecasts.svg": hourly.forecasts,
    lending_figures.LENDING / "media" / "wealth.svg": lending_figures.wealth,
    lending_figures.LENDING / "media" / "cycles.svg": lending_figures.cycles,
    lending_figures.LENDING / "media" / "timing.svg": lending_figures.timing,
    cpi.PAPER / "media" / "wealth.svg": cpi.wealth,
    cpi.PAPER / "media" / "cycles.svg": cpi.cycles,
    cpi.PAPER / "media" / "years.svg": cpi.years,
    cpi.PAPER / "media" / "timing.svg": cpi.timing,
    level_or_easing.PAPER / "media" / "wealth.svg": level_or_easing.wealth,
    level_or_easing.PAPER / "media" / "cycles.svg": level_or_easing.cycles,
    level_or_easing.PAPER / "media" / "classes.svg": level_or_easing.classes,
    level_or_easing.PAPER / "media" / "timing.svg": level_or_easing.timing,
    fomc_overlay_figures.OVERLAY / "media" / "eves.svg": fomc_overlay_figures.eves,
    fomc_overlay_figures.OVERLAY / "media" / "placebo.svg": fomc_overlay_figures.placebo,
    fomc_overlay_figures.OVERLAY / "media" / "periods.svg": fomc_overlay_figures.periods,
    fomc_hourly_figures.PAPER / "media" / "windows.svg": fomc_hourly_figures.windows,
    fomc_hourly_figures.PAPER / "media" / "parts.svg": fomc_hourly_figures.parts,
    fomc_hourly_figures.PAPER / "media" / "placebo.svg": fomc_hourly_figures.placebo,
    hyg.PAPER / "media" / "growth.svg": hyg.growth,
    hyg.PAPER / "media" / "selloffs.svg": hyg.selloffs,
    hyg.PAPER / "media" / "timing.svg": hyg.timing,
    gold_shock.PAPER / "media" / "ratio.svg": gold_shock.ratio,
    gold_shock.PAPER / "media" / "spells.svg": gold_shock.spells,
    gold_shock.PAPER / "media" / "tests.svg": gold_shock.tests,
    taker.PAPER / "media" / "wealth.svg": taker.wealth,
    taker.PAPER / "media" / "positions.svg": taker.positions,
    taker.PAPER / "media" / "nulls.svg": taker.nulls,
    taker.PAPER / "media" / "grid.svg": taker.grid,
    mayer.PAPER / "media" / "multiples.svg": mayer.multiples,
    mayer.PAPER / "media" / "growth.svg": mayer.growth,
    mayer.PAPER / "media" / "attribution.svg": mayer.attribution,
    mayer.PAPER / "media" / "grid.svg": mayer.grid,
    dollar_half.PAPER / "media" / "quarters.svg": dollar_half.quarters,
    dollar_half.PAPER / "media" / "growth.svg": dollar_half.growth,
    dollar_half.PAPER / "media" / "placebo.svg": dollar_half.placebo,
    dollar_half.PAPER / "media" / "sizes.svg": dollar_half.sizes,
    accruals.PAPER / "media" / "held.svg": accruals.held,
    accruals.PAPER / "media" / "growth.svg": accruals.growth,
    accruals.PAPER / "media" / "placebo.svg": accruals.placebo,
    soccer.PAPER / "media" / "effects.svg": soccer.effects,
    soccer.PAPER / "media" / "buildup.svg": soccer.buildup,
    news.PAPER / "media" / "trials.svg": news.trials,
    news.PAPER / "media" / "buildup.svg": news.buildup,
    news.PAPER / "media" / "coefficients.svg": news.coefficients,
    emotion_vol.PAPER / "media" / "trials.svg": emotion_vol.trials,
    emotion_vol.PAPER / "media" / "buildup.svg": emotion_vol.buildup,
    newsvol.PAPER / "media" / "stages.svg": newsvol.stages,
    newsvol.PAPER / "media" / "breakeven.svg": newsvol.breakeven,
    newsvol.PAPER / "media" / "running.svg": newsvol.running,
    market_psych.PAPER / "media" / "profiles.svg": market_psych.profiles,
    market_psych.PAPER / "media" / "trials.svg": market_psych.trials,
    market_psych.PAPER / "media" / "buildup.svg": market_psych.buildup,
    market_psych.PAPER / "media" / "mechanisms.svg": market_psych.mechanisms,
    fil_overnight.PAPER / "media" / "buildup.svg": fil_overnight.buildup,
    fil_overnight.PAPER / "media" / "subsamples.svg": fil_overnight.subsamples,
    fil_overnight.PAPER / "media" / "deciles.svg": fil_overnight.deciles,
    fil_overnight.PAPER / "media" / "family.svg": fil_overnight.family,
    graph_oot.PAPER / "media" / "groups.svg": graph_oot.groups,
    graph_oot.PAPER / "media" / "bins.svg": graph_oot.bins,
    graph_oot.PAPER / "media" / "kinds.svg": graph_oot.kinds,
    graph_pcmci.PAPER / "media" / "groups.svg": graph_pcmci.groups,
    graph_pcmci.PAPER / "media" / "lifts.svg": graph_pcmci.lifts,
    graph_dates.PAPER / "media" / "lifts.svg": graph_dates.lifts,
    graph_dates.PAPER / "media" / "tradables.svg": graph_dates.tradables,
    edges.PAPER / "media" / "deciles.svg": edges.deciles,
    edges.PAPER / "media" / "groups.svg": edges.groups,
    edges.PAPER / "media" / "baskets.svg": edges.baskets,
    depth.PAPER / "media" / "markets.svg": depth.markets,
    depth.PAPER / "media" / "today.svg": depth.today,
    depth.PAPER / "media" / "curve.svg": depth.curve,
    regime_random.PAPER / "media" / "gates.svg": regime_random.gates,
    regime_random.PAPER / "media" / "conditions.svg": regime_random.conditions,
    regime_random.PAPER / "media" / "forecast.svg": regime_random.forecast,
}


def main() -> None:
    """Draw every figure from its paper's results."""
    for path, draw in FIGURES.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(draw(results(path.parents[1])))


if __name__ == "__main__":
    main()
