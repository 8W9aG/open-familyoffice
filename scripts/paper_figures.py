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

import purge_figures  # noqa: E402
import sortino_figures  # noqa: E402
from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CALIBRATION = ROOT / "papers" / "evaluator-calibration"
GRAPH = ROOT / "papers" / "dependency-graph"
CAPITAL = ROOT / "papers" / "capital-efficiency"
SPAN = 0.8  # the share of a half circle that each side's members spread over
# The kinds of pair, by the datasets at each end, and each one's colour class.
KINDS = (("fred -> yahoo-finance", "c1", "FRED to market"),
         ("yahoo-finance -> fred", "c2", "market to FRED"),
         ("yahoo-finance -> yahoo-finance", "c3", "market to market"),
         ("fred -> fred", "neutral", "FRED to FRED"))  # fmt: skip
CYCLE = "8s"  # the animated figure's loop
POWER_YEARS = (1, 2, 3, 5, 10)  # the years of data in the power experiment, in order
# The capital-efficiency paper's three standard errors, each with its colour and label.
ERRORS = (("iid", "c1", "delta, i.i.d."), ("hac", "c2", "delta, Newey-West"),
          ("bootstrap", "c3", "block bootstrap"))  # fmt: skip
TESTS = (("raw", "c1", "raw"), ("sidak", "c2", "Šidák"), ("deflated", "c3", "deflated"))


def results(paper: Path) -> list[dict]:
    """A paper's recorded results, one dict per line.

    Args:
        paper: The paper's folder.

    Returns:
        The lines.
    """
    return [json.loads(line) for line in (paper / "results.jsonl").read_text().splitlines()]


def _whisker(panel: Panel, x: float, low: float, high: float) -> None:
    """A vertical line from ``low`` to ``high`` at ``x``: a 95% interval.

    Args:
        panel: The panel.
        x: The pixel position.
        low: The interval's low end.
        high: Its high end.
    """
    panel.figure.line(x, panel.y(low), x, panel.y(high), "dip")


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


def coverage(lines: list[dict]) -> str:
    """Capital efficiency, Figure 1, animated: each error's coverage, as the record grows.

    The record lengths appear one at a time, so the dots build up from 60 periods to 1,000.

    Args:
        lines: The capital-efficiency study's results.

    Returns:
        The SVG.
    """
    cells = [c for c in lines if c["experiment"] == "coverage"]
    designs = list(dict.fromkeys(c["design"] for c in cells))
    lengths = sorted({c["n"] for c in cells})
    worst = min(cells, key=lambda c: c["coverage"]["hac"])
    fig = Figure(
        [
            f"With crash risk and {worst['n']} periods, a 95% interval covers the truth "
            f"{worst['coverage']['hac']:.0%} of the time"
        ],  # fmt: skip
        [
            f"Share of {worst['replicates']:,} replicates whose 95% interval covers the true "
            "return on capital, with 95% intervals,",
            "by design and record length (periods). The grey line is the nominal 95%",
        ],  # fmt: skip
        "Dot chart. For four designs (futures, stocks, short volatility and prediction markets) "
        "and records of 60, 250 and 1,000 periods, the coverage of 95% intervals from three "
        "standard errors: the delta method with an i.i.d. variance, the delta method with a "
        "Newey-West variance, and a circular block bootstrap.",
    )
    slots = len(designs) * len(lengths)
    panel = Panel(fig, (70, fig.body_top + 20, 660, 240), (0, slots), (0.7, 1.0))
    panel.grid_y([0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0], 2)
    panel.horizontal(0.95, "dip")
    starts = [100 * 0.75 * k / len(lengths) for k in range(len(lengths))]
    for k, n in enumerate(lengths):
        fig.marks.append(f'<g class="n{k}">')
        for d, design in enumerate(designs):
            cell = next(c for c in cells if c["design"] == design and c["n"] == n)
            _coverage_cell(panel, cell, panel.x(d * len(lengths) + k + 0.5))
        fig.marks.append("</g>")
    for d, design in enumerate(designs):
        fig.text(panel.x((d + 0.5) * len(lengths)), panel.y(0.7) + 32, design, "head", "middle")
    fig.motion = "".join(reveal(f"n{k}", at, CYCLE) for k, at in enumerate(starts))
    fig.legend(panel.top + panel.height + 62, [(f"f{c}", label) for _, c, label in ERRORS])
    fig.bottom = panel.top + panel.height + 40
    return fig.render()


def _coverage_cell(panel: Panel, cell: dict, centre: float) -> None:
    """One cell of the coverage figure: each error's dot and interval, and the length.

    Args:
        panel: The panel.
        cell: The cell's results.
        centre: The cell's pixel position.
    """
    for m, (key, cls, _) in enumerate(ERRORS):
        x = centre + (m - 1) * 9
        _whisker(panel, x, *cell["coverage_ci"][key])
        panel.figure.dot(x, panel.y(cell["coverage"][key]), 3.5, f"f{cls}")
    panel.figure.text(centre, panel.y(0.7) + 15, f"{cell['n']:,}", "small", "middle")


def deflation(lines: list[dict]) -> str:
    """Capital efficiency, Figure 2: how often each test calls the best of N null trials positive.

    Args:
        lines: The capital-efficiency study's results.

    Returns:
        The SVG.
    """
    cells = sorted((c for c in lines if c["experiment"] == "deflation"),
                   key=lambda c: (c["n"], c["rho"], c["trials"]))  # fmt: skip
    top = 0.12
    hundred = next(c for c in cells if c["trials"] == 100 and c["rho"] == 0 and c["n"] == 250)
    fig = Figure(
        [
            f"Unadjusted, the best of 100 trials with no edge looks positive "
            f"{hundred['rate']['raw']:.1%} of the time"
        ],  # fmt: skip
        [
            f"Share of {hundred['replicates']:,} replicates in which a one-sided 5% test calls "
            "the best trial positive, with 95% intervals,",
            "by trials N, their correlation ρ and the record's length. The grey line is 5%. "
            "Rates above 12% are printed",
        ],  # fmt: skip
        "Dot chart. For families of 1, 10 and 100 trials with no edge, correlated at 0 or 0.5, "
        "over 250 or 1,000 periods, the false-positive rate of the raw test, the Šidák test "
        "and the deflated test on the best trial's t-statistic.",
    )
    panel = Panel(fig, (70, fig.body_top + 20, 660, 220), (0, len(cells)), (0, top))
    panel.grid_y([0, 0.02, 0.04, 0.06, 0.08, 0.10, 0.12], 2)
    panel.horizontal(0.05, "dip")
    for i, cell in enumerate(cells):
        centre = panel.x(i + 0.5)
        for m, (key, cls, _) in enumerate(TESTS):
            x = centre + (m - 1) * 14
            rate = cell["rate"][key]
            if rate > top:  # off the scale: printed at the top instead
                fig.text(x, panel.y(top) - 4, f"{rate:.1%}", "small", "middle")
                continue
            low, high = cell["rate_ci"][key]
            _whisker(panel, x, low, min(high, top))
            fig.dot(x, panel.y(rate), 3.5, f"f{cls}")
        fig.text(centre, panel.y(0) + 15, f"N = {cell['trials']}", "small", "middle")
        fig.text(centre, panel.y(0) + 29, f"ρ = {cell['rho']:g}", "small", "middle")
        fig.text(centre, panel.y(0) + 43, f"n = {cell['n']:,}", "small", "middle")
    fig.legend(panel.top + panel.height + 70, [(f"f{c}", label) for _, c, label in TESTS])
    fig.bottom = panel.top + panel.height + 48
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
    CAPITAL / "media" / "coverage.svg": coverage,
    CAPITAL / "media" / "deflation.svg": deflation,
    purge_figures.PURGE / "media" / "splits.svg": purge_figures.splits,
    purge_figures.PURGE / "media" / "embargo.svg": purge_figures.embargo,
    purge_figures.PURGE / "media" / "folds.svg": purge_figures.folds,
}


def main() -> None:
    """Draw every figure from its paper's results."""
    for path, draw in FIGURES.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(draw(results(path.parents[1])))


if __name__ == "__main__":
    main()
