"""The figures of the paper on ``football-price-beats-reference-equal`` (#3173).

``scripts/paper_figures.py`` registers each figure, so ``tests/test_paper_figures.py`` checks
that every SVG matches ``papers/football-price-beats-reference-equal/results.jsonl``.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cryptovol_figures import _year  # noqa: E402
from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402
from flb_portugal_figures import _line  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "football-price-beats-reference-equal"
PINNACLE = "football-favourites-pinnacle-value-all-divisions"
CONSENSUS = "football-odds-dispersion-all-divisions"
CYCLE = "9s"  # the animated figure's loop
STAGES = (0.0, 27.0, 54.0)  # when each stage of Figure 1 shows, in percent of the loop
# Figure 1's stages: (the curve's run, its class, its label at the line's end, the counter).
CURVES = (
    (CONSENSUS, "sc3", "Consensus sleeve", "1 of 3: the consensus sleeve, from 2005"),
    (PINNACLE, "sc2", "Pinnacle sleeve", "2 of 3: the Pinnacle sleeve, from 2012"),
    ("portfolio", "sc1", "Portfolio", "3 of 3: half in each, set again each day"),
)
# Figure 3's rows: (the group's sleeve, the line's experiment, its group, the row's label).
ROWS = (
    ("both", "group", "all", "All 10,246 bets"),
    ("both", "group", "to 2015", "To 2015"),
    ("both", "group", "after 2015", "After 2015"),
    ("both", "group", "home", "Home team"),
    ("both", "group", "away", "Away team"),
    (PINNACLE, "group", "all", "Pinnacle sleeve"),
    (PINNACLE, "book", "IW", "Pinnacle sleeve, Interwetten"),
    (PINNACLE, "group", "without Interwetten", "Pinnacle sleeve, other books"),
    (CONSENSUS, "group", "all", "Consensus sleeve"),
    (CONSENSUS, "group", "to 2015", "Consensus sleeve, to 2015"),
    (CONSENSUS, "group", "after 2015", "Consensus sleeve, after 2015"),
)
BINS = 0.02  # the width of Figure 4's bins of drawdown


def wealth(lines: list[dict[str, Any]]) -> str:
    """Figure 1, animated: each sleeve's bankroll, then the portfolio's.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    curves = {run: _line(lines, "curve", run=run)["rows"] for run, *_ in CURVES}
    downs = {run: _line(lines, "drawdown", run=run) for run, *_ in CURVES}
    port = curves["portfolio"]
    fig = Figure(
        [f"Half in each sleeve grew the bankroll {port[-1][1]:.1f}-fold from 2000 to 2026,"
         f" against {port[-1][2]:.2f} for bills,",
         f"but its largest fall, {-downs['portfolio']['depth']:.0%}, came from the consensus"
         " sleeve's first two seasons"],
        ["Wealth from 1, at each month's end: each sleeve alone, the portfolio, and",
         "three-month bills. A sleeve holds cash before its first bet"],
        "Four lines from 2000 to 2026. Bills rise smoothly to "
        f"{port[-1][2]:.2f}. "
        + " ".join(f"The {label.lower()} ends at {curves[run][-1][1]:.2f}, with a largest fall of "
                   f"{-downs[run]['depth']:.0%} from {downs[run]['peak']} to "
                   f"{downs[run]['trough']}." for run, _, label, _ in CURVES)
        + " The figure adds the consensus sleeve, then the Pinnacle sleeve, then the portfolio.",
    )  # fmt: skip
    high = math.ceil(max(w for c in curves.values() for _, w, _ in c))
    panel = Panel(fig, (68, fig.body_top + 40, 540, 240), (2000.5, 2026.5), (0, high))
    panel.grid_y(list(range(0, high + 1, 2)), 0)
    panel.head("Wealth, from 1")
    for year in range(2000, 2027, 5):
        fig.text(panel.x(year), panel.top + panel.height + 16, str(year), "small", "middle")
    fig.motion = _stages(fig, panel, curves)
    fig.legend(panel.top + panel.height + 44, [("fc1", "Portfolio"), ("fc2", "Pinnacle sleeve"),
                                               ("fc3", "Consensus sleeve"),
                                               ("fneutral", "Bills")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 52
    return fig.render()


def _stages(fig: Figure, panel: Panel, curves: dict[str, list[list[Any]]]) -> str:
    """Draw bills and Figure 1's three stages, each in a group that the motion reveals in turn.

    Args:
        fig: The figure.
        panel: The wealth panel.
        curves: The monthly rows of each run.

    Returns:
        The motion's CSS.
    """
    styles = [reveal(f"s{i}", at, CYCLE) for i, at in enumerate(STAGES)]
    end = panel.x(2026.5) + 6
    port = curves["portfolio"]
    panel.curve([_year(d) for d, _, _ in port], [b for _, _, b in port], "line sneutral")
    fig.text(end, panel.y(port[-1][2]) + 12, "Bills", "small")
    for i, (run, cls, label, _) in enumerate(CURVES):
        rows = curves[run]
        fig.marks.append(f'<g class="s{i}">')
        panel.curve([_year(d) for d, _, _ in rows], [w for _, w, _ in rows], f"line {cls}")
        fig.text(end, panel.y(rows[-1][1]) + 4, label, "small")
        fig.marks.append("</g>")
    for (cls, css), (*_, note) in zip(counter("n", list(STAGES), CYCLE), CURVES, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left, panel.top - 24, note, "small")
        fig.marks.append("</g>")
    return "".join(styles)


def _described(rows: list[dict[str, Any]]) -> str:
    """The alt text of a set of bands: each band's mean, profit and bets.

    Args:
        rows: The bands' lines.

    Returns:
        The text.
    """
    return "; ".join(f"mean {x['mean']:+.1%}, profit {x['roi']:+.1%} over {x['count']:,} bets"
                     for x in rows)  # fmt: skip


def closing(lines: list[dict[str, Any]]) -> str:
    """Figure 2: the profit per unit staked against the closing line value, by band.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    bands = [x for x in lines if x["experiment"] == "clv band" and x["sleeve"] == "both"]
    promised = [x for x in lines if x["experiment"] == "promise band" and x["sleeve"] == "both"
                and x["count"] >= 300]  # fmt: skip
    fit = _line(lines, "slopes", sleeve="both")["clv"]
    fig = Figure(
        ["The bets earned what the closing line said they would: profit rose with closing",
         f"line value with a slope of {fit['slope']:.2f}, and bets that the close moved against"
         " lost"],
        ["Mean profit per unit staked, with a 95% interval, in five bands of closing line",
         "value (circles) and of the edge over the rule's own reference price (squares)"],
        "Points near a diagonal, where profit equals the expected value. By band of closing line "
        f"value: {_described(bands)}. By band of the edge over the reference: "
        f"{_described(promised)}.",
    )  # fmt: skip
    lo, hi = -0.2, 0.3
    panel = Panel(fig, (68, fig.body_top + 28, 420, 280), (-0.15, 0.2), (lo, hi))
    panel.grid_x([-0.1, 0.0, 0.1, 0.2], 1)
    panel.grid_y([-0.2, -0.1, 0.0, 0.1, 0.2, 0.3], 1)
    panel.head("Profit per unit staked")
    fig.line(panel.x(-0.15), panel.y(-0.15), panel.x(0.2), panel.y(0.2), "line sneutral")
    fig.text(panel.x(0.1), panel.y(0.02), "Profit = expected value", "small")
    for rows, shape in ((bands, "dot"), (promised, "square")):
        for x in rows:
            px = panel.x(x["mean"])
            fig.line(px, panel.y(max(x["low"], lo)), px, panel.y(min(x["high"], hi)),
                     "line sneutral")  # fmt: skip
            if shape == "dot":
                fig.dot(px, panel.y(x["roi"]), 5, "fc1")
            else:
                fig.bar(px - 4, panel.y(x["roi"]) - 4, 8, 8, "fc2")
    panel.x_title("Mean expected value per unit staked in the band")
    fig.legend(panel.top + panel.height + 52, [("fc1", "Closing line value"),
                                               ("fc2", "Edge over the reference")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


def groups(lines: list[dict[str, Any]]) -> str:
    """Figure 4: the profit per unit staked of each group, at the best and the average price.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = [(label, _line(lines, kind, sleeve=sleeve, group=group))
            for sleeve, kind, group, label in ROWS]  # fmt: skip
    lo = math.floor(min(min(r["low"], r["average_roi"]) for _, r in rows) * 10) / 10
    hi = math.ceil(max(r["high"] for _, r in rows) * 10) / 10
    fig = Figure(
        ["The edge is in the price: at the price taken most groups earn a few per cent a unit,",
         f"and at the average price {sum(r['average_roi'] < 0 for _, r in rows)} of the"
         f" {len(rows)} groups lose"],
        ["Mean profit per unit staked, with a 95% interval, at the price taken (dots), and of",
         "the same bets at the average pre-match price (open circles)"],
        "A dot with an interval and an open circle for each row. "
        + "; ".join(f"{label}: {r['roi']:+.1%} over {r['count']:,} bets, {r['average_roi']:+.1%} "
                    "at the average price" for label, r in rows)
        + ".",
    )  # fmt: skip
    step = 22
    panel = Panel(fig, (250, fig.body_top + 24, 440, step * len(rows)), (lo, hi), (len(rows), 0))
    panel.grid_x([round(lo + 0.1 * k, 1) for k in range(round((hi - lo) / 0.1) + 1)], 1)
    panel.vertical(0.0, "line sneutral")
    for i, (label, r) in enumerate(rows):
        y = panel.y(i + 0.5)
        fig.line(panel.x(r["low"]), y, panel.x(r["high"]), y, "line sneutral")
        fig.dot(panel.x(r["average_roi"]), y, 4, "open sc2")
        fig.dot(panel.x(r["roi"]), y, 5, "fc1")
        fig.text(panel.left - 10, y + 4, label, "small", "end")
    panel.x_title("Mean profit per unit staked")
    fig.legend(panel.top + panel.height + 52, [("fc1", "At the price taken"),
                                               ("open sc2", "At the average price")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


def drawdowns(lines: list[dict[str, Any]]) -> str:
    """Figure 3: the largest drawdowns of the same daily returns in random orders.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    found = _line(lines, "shuffled drawdown")
    depths = [-d for d in found["drawdowns"]]
    counts: dict[int, int] = {}
    for d in depths:
        counts[int(d / BINS)] = counts.get(int(d / BINS), 0) + 1
    most = max(counts.values())
    top = math.ceil(max(max(depths), -found["recorded"]) * 10) / 10
    fig = Figure(
        [f"The {-found['recorded']:.0%} drawdown is deep but not rare: in random orders of the",
         f"same days the median is {-found['median']:.0%}, and {found['deeper']:.1%} fall further"],
        [f"Largest drawdown of the portfolio's {_line(lines, 'sharpe')['periods']:,} daily"
         " returns in each of"
         f" {found['draws']:,} random orders (seed {found['seed']}),",
         "in bins of 2 percentage points; the line marks the recorded order"],
        f"A histogram of {found['draws']:,} drawdowns from {min(depths):.0%} to {max(depths):.0%},"
        f" with its median at {-found['median']:.0%}. A vertical line at {-found['recorded']:.0%}"
        f" marks the recorded drawdown. {found['deeper']:.1%} of the random orders fall further.",
    )  # fmt: skip
    panel = Panel(fig, (68, fig.body_top + 28, 540, 220), (0.0, top), (0, most * 1.15))
    panel.grid_x([round(0.1 * k, 1) for k in range(round(top * 10) + 1)], 1)
    panel.head("Random orders")
    for k, n in sorted(counts.items()):
        x0, x1 = panel.x(k * BINS), panel.x((k + 1) * BINS)
        fig.bar(x0 + 1, panel.y(n), x1 - x0 - 2, panel.y(0) - panel.y(n), "fc3")
    panel.vertical(-found["recorded"], "line sc1")
    fig.text(panel.x(-found["recorded"]) + 6, panel.top + 14, "Recorded", "small")
    panel.vertical(-found["median"], "line sneutral")
    fig.text(panel.x(-found["median"]) + 6, panel.top + 30, "Median", "small")
    panel.x_title("Largest drawdown")
    fig.bottom = panel.top + panel.height + 44
    return fig.render()


FIGURES = {
    PAPER / "media" / f"{fn.__name__}.svg": fn for fn in (wealth, closing, groups, drawdowns)
}
