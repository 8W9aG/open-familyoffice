"""The figures of the capital-efficiency (#30) and paper-trading (#32) papers.

``scripts/paper_figures.py`` registers each one, so its test draws them again and fails if
a file differs from the results. :func:`whisker` is the 95% interval that every paper's
figures draw.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPERS = Path(__file__).resolve().parents[1] / "papers"
CAPITAL = PAPERS / "capital-efficiency"
TRADING = PAPERS / "paper-trading-length"
CYCLE = "8s"  # the animated figures' loop
# The capital-efficiency paper's three standard errors, each with its colour and label.
ERRORS = (("iid", "c1", "delta, i.i.d."), ("hac", "c2", "delta, Newey-West"),
          ("bootstrap", "c3", "block bootstrap"))  # fmt: skip
TESTS = (("raw", "c1", "raw"), ("sidak", "c2", "Šidák"), ("deflated", "c3", "deflated"))
# The paper-trading paper's three stopping rules, each with its colour and label.
RULES = (("fixed", "c1", "fixed length"), ("peek", "c2", "peek at each look"),
         ("wald", "c3", "Wald's test"))  # fmt: skip


def whisker(panel: Panel, x: float, low: float, high: float) -> None:
    """A vertical line from ``low`` to ``high`` at ``x``: a 95% interval.

    Args:
        panel: The panel.
        x: The pixel position.
        low: The interval's low end.
        high: Its high end.
    """
    panel.figure.line(x, panel.y(low), x, panel.y(high), "dip")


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
        whisker(panel, x, *cell["coverage_ci"][key])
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
            whisker(panel, x, low, min(high, top))
            fig.dot(x, panel.y(rate), 3.5, f"f{cls}")
        fig.text(centre, panel.y(0) + 15, f"N = {cell['trials']}", "small", "middle")
        fig.text(centre, panel.y(0) + 29, f"ρ = {cell['rho']:g}", "small", "middle")
        fig.text(centre, panel.y(0) + 43, f"n = {cell['n']:,}", "small", "middle")
    fig.legend(panel.top + panel.height + 70, [(f"f{c}", label) for _, c, label in TESTS])
    fig.bottom = panel.top + panel.height + 48
    return fig.render()


def lengths(lines: list[dict]) -> str:
    """Paper trading, Figure 1, animated: the years to a decision, by horizon and Sharpe ratio.

    The planned live Sharpe ratios appear one at a time, highest first.

    Args:
        lines: The paper-trading study's results.

    Returns:
        The SVG.
    """
    cells = [c for c in lines if c["kind"] == "returns" and c["factor"] == 1]
    horizons = list(dict.fromkeys(c["horizon"] for c in cells))
    lives = sorted({c["live"] for c in cells}, reverse=True)
    one = next(c for c in cells if c["live"] == 1.0 and c["horizon"] == "daily")
    fig = Figure(
        [
            f"A live Sharpe ratio of 1 needs {one['fixed_years']:.1f} years at a fixed length, "
            f"at every horizon"
        ],  # fmt: skip
        [
            "Years to a decision with the planned edge: the fixed length (dash), and Wald's "
            "median (dot) and 90th percentile,",
            f"by horizon and planned live Sharpe ratio a year. {one['replicates']:,} replicates "
            f"a cell, capped at {one['cap_years']} years",
        ],  # fmt: skip
        "Dot chart. For hourly, daily, weekly, monthly and quarterly returns, and live Sharpe "
        "ratios of 1.5, 1 and 0.5, the fixed test's length in years and the median and 90th "
        "percentile of the years Wald's sequential test takes to decide.",
    )
    panel = Panel(fig, (70, fig.body_top + 20, 660, 240), (0, len(horizons)), (0, 30))
    panel.grid_y([0, 5, 10, 15, 20, 25, 30], 0)
    styles, starts = [], [100 * 0.75 * k / len(lives) for k in range(len(lives))]
    for k, (live, cls) in enumerate(zip(lives, ("c3", "c1", "c2"), strict=True)):
        fig.marks.append(f'<g class="s{k}">')
        for i, horizon in enumerate(horizons):
            c = next(c for c in cells if c["live"] == live and c["horizon"] == horizon)
            _length_marks(panel, c, panel.x(i + 0.5) + (k - 1) * 22, cls)
        fig.marks.append("</g>")
        styles.append(reveal(f"s{k}", starts[k], CYCLE))
    for i, horizon in enumerate(horizons):
        fig.text(panel.x(i + 0.5), panel.y(0) + 16, horizon, "small", "middle")
    fig.motion = "".join(styles)
    entries = [(f"f{c}", f"Sharpe {v:g}") for v, c in zip(lives, ("c3", "c1", "c2"), strict=True)]
    fig.legend(panel.top + panel.height + 50, entries)
    fig.bottom = panel.top + panel.height + 30
    return fig.render()


def _length_marks(panel: Panel, cell: dict, x: float, colour: str) -> None:
    """One cell of Figure 1: the fixed length's dash, and Wald's median and 90th percentile.

    Args:
        panel: The panel.
        cell: The cell's results.
        x: The cell's pixel position.
        colour: The colour class of its Sharpe ratio, such as "c1".
    """
    fixed = panel.y(cell["fixed_years"])
    panel.figure.line(x - 8, fixed, x + 8, fixed, f"line s{colour}")
    whisker(panel, x, cell["wald_median_years"], cell["wald_p90_years"])
    panel.figure.dot(x, panel.y(cell["wald_median_years"]), 4, f"f{colour}")


def false_confirmations(lines: list[dict]) -> str:
    """Paper trading, Figure 2: how often each rule confirms a paper trade with no edge.

    Args:
        lines: The paper-trading study's results.

    Returns:
        The SVG.
    """
    cells = [c for c in lines if c["factor"] == 0 and c["live"] in (1.0, 0.03)
             and c["kind"] in ("returns", "bets")]  # fmt: skip
    worst = max(c["confirm"]["peek"] for c in cells)
    fig = Figure(
        [f"Peeking at every look confirms up to {worst:.0%} of paper trades with no edge"],
        [
            f"Share of {cells[0]['replicates']:,} replicates with no edge that each rule "
            "confirms, with 95% intervals, by horizon,",
            "for a planned live Sharpe ratio of 1, and for bets with a planned 3% edge. "
            "The grey line is 5%",
        ],  # fmt: skip
        "Dot chart. For hourly, daily, weekly, monthly and quarterly returns and for seasonal "
        "bets, the false confirmation rate of a fixed-length test, of a test at every look, "
        "and of Wald's sequential test.",
    )
    panel = Panel(fig, (70, fig.body_top + 20, 660, 220), (0, len(cells)), (0, 0.5))
    panel.grid_y([0, 0.1, 0.2, 0.3, 0.4, 0.5], 1)
    panel.horizontal(0.05, "dip")
    for i, c in enumerate(cells):
        centre = panel.x(i + 0.5)
        for m, (key, cls, _) in enumerate(RULES):
            x = centre + (m - 1) * 14
            whisker(panel, x, *c["confirm_ci"][key])
            fig.dot(x, panel.y(c["confirm"][key]), 3.5, f"f{cls}")
        label = "bets" if c["kind"] == "bets" else c["horizon"]
        fig.text(centre, panel.y(0) + 16, label, "small", "middle")
    fig.legend(panel.top + panel.height + 50, [(f"f{c}", label) for _, c, label in RULES])
    fig.bottom = panel.top + panel.height + 30
    return fig.render()
