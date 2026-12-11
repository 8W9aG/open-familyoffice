"""The figures of the paper on ``crypto-low-skewness-quarterly`` (#2715), from its results.

``scripts/crypto_lowskew_experiments.py`` writes the results. ``scripts/paper_figures.py``
registers each figure, so its test draws them again and fails if a file differs from the
results. The axes, the frames and the helpers are those of ``crypto_lowvol_figures``.
"""

from __future__ import annotations

import math
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from crypto_lowvol_figures import CYCLE, HOLD, _one, _run, _years  # noqa: E402
from figure_motion import counter  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "crypto-low-skewness-quarterly"
# The runs that the wealth figure draws: the name, the mark's class and the label.
LINES = (
    ("rule-net", "line sc1", "the rule"),
    ("calm-net", "line sc2", "calmest four"),
    ("high-net", "line sc3", "most skewed four"),
    ("equal-net", "line sneutral", "1/N"),
)
SPLIT = "2021-12-31"  # the source's date, its print year


def wealth(lines: list[dict[str, Any]]) -> str:  # long-function: one figure, its text first
    """Figure 1: the growth of 1 in the rule and its nulls, on a log scale.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    curves, holding = _one(lines, "curves"), _one(lines, "holdings")
    rule, calm, high, equal = (_run(lines, n) for n, _, _ in LINES)
    first = curves["rule-net"][0][0]
    end = {n: curves[n][-1][1] for n, _, _ in LINES}
    fig = Figure(
        [f"The four least skewed coins grew 1 to {end['rule-net']:,.0f}, above 1/N's "
         f"{end['equal-net']:,.0f},",
         f"but the four calmest coins of the same quarter grew 1 to {end['calm-net']:,.0f}"],
        [f"Wealth from 1 on {first}, net of costs, on a log scale. The rule chose among more "
         "than four coins",
         f"from {holding['first_choice']}; the source's print year ends on {SPLIT}"],
        f"Four lines of wealth on a log scale, from {first} to {curves['rule-net'][-1][0]}. The "
        f"rule ends at {end['rule-net']:,.0f}, the calmest four at {end['calm-net']:,.0f}, the "
        f"most skewed four at {end['high-net']:,.0f} and 1/N at {end['equal-net']:,.0f}. The "
        f"Sharpe ratios over bills are {rule['excess_sharpe']:.2f}, "
        f"{calm['excess_sharpe']:.2f}, {high['excess_sharpe']:.2f} and "
        f"{equal['excess_sharpe']:.2f}.",
    )  # fmt: skip
    span = (0.0, _years(curves["rule-net"][-1][0], first))
    low = min(math.log10(w) for n, _, _ in LINES for _, w, _ in curves[n])
    high_ = max(math.log10(w) for n, _, _ in LINES for _, w, _ in curves[n])
    panel = Panel(fig, (60, fig.body_top + 24, 540, 300), span,
                  (min(low, 0.0) - 0.15, math.ceil(high_)))  # fmt: skip
    for tick in range(0, math.ceil(high_) + 1):
        panel.horizontal(tick, "grid")
        fig.text(panel.left - 7, panel.y(tick) + 4, f"{10.0**tick:,g}", "small", "end")
    panel.head("Wealth, log scale")
    for year in range(int(first[:4]) + 1, int(curves["rule-net"][-1][0][:4]) + 1):
        x = _years(f"{year}-01-01", first)
        fig.text(panel.x(x), panel.top + panel.height + 15, str(year), "small", "middle")
    for day, label in ((f"{holding['first_choice']}-01", "choice"), (SPLIT, "source")):
        panel.vertical(_years(day, first), "dip")
        fig.text(panel.x(_years(day, first)) + 4, panel.top + 12, label, "small")
    for name, cls, _ in reversed(LINES):
        rows = curves[name]
        panel.curve([_years(d, first) for d, _, _ in rows], [math.log10(w) for _, w, _ in rows],
                    cls)  # fmt: skip
    ends = sorted((panel.y(math.log10(end[n])), label) for n, _, label in LINES)
    placed: list[float] = []
    for y, label in ends:  # top to bottom, each label at least 13 pixels below the last
        placed.append(max(y, placed[-1] + 13) if placed else y)
        fig.text(panel.left + panel.width + 8, placed[-1] + 4, label, "small")
    fig.legend(panel.top + panel.height + 40,
               [("fc1", "the rule: least skewed four"), ("fc2", "calmest four"),
                ("fc3", "most skewed four"), ("fneutral", "1/N of the 14")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 50
    return fig.render()


def frames(lines: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    """The quarters that the ranking figure shows: each January, and the last quarter.

    Args:
        lines: The paper's results.

    Returns:
        The quarter lines, in order.
    """
    quarters = [x for x in lines if x["experiment"] == "quarter"]
    keep = [x for x in quarters if x["quarter"].endswith("-01")]
    return keep if keep[-1] is quarters[-1] else [*keep, quarters[-1]]


def ranking(lines: list[dict[str, Any]]) -> str:  # long-function: one figure, its text first
    """Figure 2, animated: each coin's 91-day skewness, and the four that the rule held.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    shown, holding = frames(lines), _one(lines, "holdings")
    counts = holding["counts"]
    coins = sorted(counts, key=lambda c: (-counts[c], c))  # the most held first
    values = [v for f in shown for v in f["skewness"].values()]
    low, high = math.floor(min(values)), math.ceil(max(values))
    fig = Figure(
        [f"The least skewed coins changed from quarter to quarter: the rule held "
         f"{len(counts)} coins,",
         f"and bitcoin in only {holding['btc_held']} of {holding['quarters']} quarters"],
        ["Each coin's skewness of its last 91 daily returns, at the start of each January and "
         "of the last quarter.",
         "A filled dot is a coin that the rule held that quarter; an open dot one that it could "
         "rank but did not hold"],
        f"A dot for each coin that could be ranked, on a scale of skewness from {low} to "
        f"{high}, one frame for each of {len(shown)} quarters from {shown[0]['quarter']} to "
        f"{shown[-1]['quarter']}. The rule's four coins are the four dots furthest to the left "
        "whenever more than four coins can be ranked.",
    )  # fmt: skip
    row = 19
    panel = Panel(fig, (110, fig.body_top + 30, 540, row * len(coins)), (low, high),
                  (0.0, float(len(coins))))  # fmt: skip
    for k in range(low, high + 1):
        panel.vertical(float(k), "grid")
        fig.text(panel.x(k), panel.top + panel.height + 15, f"{k:+d}" if k else "0", "small",
                 "middle")  # fmt: skip
    panel.x_title("Skewness of the last 91 daily returns")
    panel.head("Coin")
    for i, coin in enumerate(coins):
        y = panel.top + row * (i + 0.5)
        fig.text(panel.left - 8, y + 4, coin.removesuffix("-USD"), "small", "end")
        fig.line(panel.left, y, panel.left + panel.width, y, "grid")
    starts = [HOLD * k / (len(shown) - 1) for k in range(len(shown))]
    styles = []
    for (cls, css), frame in zip(counter("r", starts, CYCLE), shown, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        for i, coin in enumerate(coins):
            if coin not in frame["skewness"]:
                continue
            x, y = panel.x(frame["skewness"][coin]), panel.top + row * (i + 0.5)
            fig.dot(x, y, 6, "fc1" if coin in frame["held"] else "open sneutral")
        fig.text(panel.left + panel.width, panel.top - 8, frame["quarter"], "head", "end")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.legend(panel.top + panel.height + 50,
               [("fc1", "held that quarter"),
                ("fneutral", "ranked, not held (open dot)")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


def placebo(lines: list[dict[str, Any]]) -> str:  # long-function: one figure, its text first
    """Figure 3: the Sharpe ratios of books that hold four random rankable coins.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    got = _one(lines, "random")
    since = got["from"][:7]
    fig = Figure(
        [f"After it could choose, the rule beat {got['percentile_later']:.0%} of "
         f"{got['draws']:,} books of four random rankable coins,",
         f"with a Sharpe ratio of {got['sharpe_later']:.2f} against their median of "
         f"{got['later']['p50']:.2f}"],
        ["Sharpe ratio over bills of each random book, net of costs: over the whole run (left), "
         "and from",
         f"{since}, the first quarter with more than four rankable coins (right). The line is "
         "the rule"],
        f"Two histograms of {got['draws']:,} Sharpe ratios. Over the whole run the rule's "
        f"{got['sharpe']:.2f} is above {got['percentile']:.1%} of the books, whose median is "
        f"{got['whole']['p50']:.2f}. From {since} the rule's {got['sharpe_later']:.2f} is "
        f"above {got['percentile_later']:.1%}, against a median of {got['later']['p50']:.2f}.",
    )  # fmt: skip
    sides = (("Whole run", got["draws_whole"], got["sharpe"]),
             (f"From {since}", got["draws_later"], got["sharpe_later"]))  # fmt: skip
    low = math.floor(min(min(d) for _, d, _ in sides) * 4) / 4
    high = math.ceil(max(max(max(d), s) for _, d, s in sides) * 4) / 4 + 0.25
    width, bins = 330.0, 40
    edge = (high - low) / bins
    for k, (title, draws, own) in enumerate(sides):
        counts = [0] * bins
        for d in draws:
            counts[min(bins - 1, int((d - low) / edge))] += 1
        panel = Panel(fig, (40 + k * (width + 30), fig.body_top + 24, width, 200), (low, high),
                      (0.0, max(counts) * 1.1))  # fmt: skip
        panel.grid_x([low + 0.5 * i for i in range(int((high - low) / 0.5) + 1)], 1)
        panel.head(title)
        for i, c in enumerate(counts):
            if c:
                x = panel.x(low + i * edge)
                fig.bar(x + 0.5, panel.y(0), panel.x(low + edge) - panel.left - 1,
                        panel.y(c) - panel.y(0), "fneutral")  # fmt: skip
        panel.vertical(own, "line sc1")
        fig.text(panel.x(own) - 4, panel.top + 14, f"rule {own:.2f}", "small", "end")
        panel.x_title("Sharpe ratio over bills")
    fig.bottom = fig.body_top + 24 + 200 + 20
    return fig.render()
