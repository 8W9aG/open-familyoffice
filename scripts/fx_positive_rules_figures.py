"""The figures of the paper on the weekly currency portfolio (#4242).

``scripts/fx_positive_rules_study.py`` writes ``results.jsonl``. ``scripts/unit_paper_figures.py``
registers each figure here, so ``tests/test_paper_figures.py`` redraws them and fails if stale.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402
from past_risk_figures import _month, _rows  # noqa: E402

PAPER = (
    Path(__file__).resolve().parents[1] / "papers" / "fx-weekly-positive-rules-gold-value-invvol"
)
CYCLE = "14s"  # the loop of Figure 1
INK = "ink"  # the text's colour, for a fifth line
LEVEL = 0.10  # the excess check's level
CHOSEN, RULE = 3, 4  # the families in the portfolio, and those that its rule asks for


def _ladder(lines: list[dict]) -> list[dict]:
    """The books of the best 1 to 10 families, in order.

    Args:
        lines: The rows of ``results.jsonl``.
    """
    return [_rows(lines, "book", book=f"top {k}")[0] for k in range(1, 11)]


def ladder(lines: list[dict]) -> str:  # long-function: two panels, revealed in the same stages
    """Figure 1, animated: the ratio and the check's p-value as the families join.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    rows = _ladder(lines)
    own, rule, last = rows[CHOSEN - 1], rows[RULE - 1], rows[-1]
    fig = Figure(
        [
            f"The label is “{own['verdict']}” with three currency families, "
            f"“{rule['verdict']}” with the",
            f"fourth that the rule asks for, and “{last['verdict']}” with all ten",
        ],
        [
            "Families join from the highest recorded Sharpe ratio to the lowest, beside the gold "
            "value rule. Left: Sharpe ratio over",
            "bills, 1996 to 2026, after costs. Right: one-sided p-value of the verdict's check "
            "against the book's own benchmark.",
        ],
        "Two dot charts over the number of currency families, 1 to 10. "
        + " ".join(
            f"With {k}: ratio {r['sharpe']:.2f}, p-value {r['p']:.2f}, {r['verdict']}."
            for k, r in enumerate(rows, 1)
        ),
    )
    left = Panel(fig, (64, fig.body_top + 26, 270, 210), (0.5, 10.5), (-0.45, 0.75))
    right = Panel(fig, (430, left.top, 270, 210), (0.5, 10.5), (0, 1.03))
    left.head("Sharpe ratio over bills")
    right.head("p-value of the check")
    left.grid_y([-0.4, -0.2, 0, 0.2, 0.4, 0.6], 1)
    right.grid_y([0, 0.2, 0.4, 0.6, 0.8, 1], 1)
    for panel in (left, right):
        panel.grid_x(list(range(1, 11)), 0)
        panel.x_title("currency families in the book")
        panel.vertical(CHOSEN, "dip")
    right.horizontal(LEVEL, "dipfloor")
    fig.text(right.x(10.4), right.y(LEVEL) + 14, "passes below 0.10", "small", "end")
    fig.text(left.x(CHOSEN) + 6, left.top + left.height - 8, "the portfolio", "small")
    starts = [8.0 * k for k in range(10)]
    styles = [reveal(f"fa{k}", s, CYCLE) for k, s in enumerate(starts)]
    colours = {"paper trade": "fc1", "candidate": "fc2", "rejected": "fneutral"}
    sizes = {"paper trade": 6.5, "candidate": 5, "rejected": 3.5}  # so colour isn't the only sign
    for k, r in enumerate(rows):
        fig.marks.append(f'<g class="fa{k}">')
        for panel, key in ((left, "sharpe"), (right, "p")):
            fig.dot(panel.x(k + 1), panel.y(r[key]), sizes[r["verdict"]], colours[r["verdict"]])
        fig.marks.append("</g>")
    below = left.top + left.height + 44
    for (cls, css), (k, r) in zip(counter("fan", starts, CYCLE), enumerate(rows, 1), strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(64, below + 22, f"{k} {'family' if k == 1 else 'families'}: Sharpe ratio "
                 f"{r['sharpe']:.2f}, p-value {r['p']:.2f}, {r['verdict']}", "head")  # fmt: skip
        fig.marks.append("</g>")
    said = [("fc1", "paper trade (large)"), ("fc2", "candidate (medium)"),
            ("fneutral", "rejected (small)")]  # fmt: skip
    fig.legend(below + 48, said, 64)
    fig.motion = "".join(styles)
    fig.bottom = below + 36
    return fig.render()


def noise(lines: list[dict]) -> str:  # long-function: two small panels, mostly their words
    """Figure 2: the ratio that the choice of families earns when no rule has an edge.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    choice, fixed = (_rows(lines, "null", rule=r)[0] for r in ("the choice", "no choice"))
    own, share = choice["portfolio's ratio"], choice["portfolio's p"]
    fig = Figure(
        [
            f"Choosing families by their own results earns a Sharpe ratio of {choice['mean']:.2f} "
            "from noise,",
            f"and {share:.0%} of such noise matches the portfolio",
        ],
        [
            f"{choice['draws']:,} bootstrap samples in which every rule's mean return is set to "
            "that of bills. Bars: share of the samples.",
            "Top: each family with a positive mean in the sample is taken. Bottom: the "
            "portfolio's three families, fixed in advance.",
        ],
        f"Two histograms of Sharpe ratios. With the choice the mean is {choice['mean']:.2f} and "
        f"the 95th percentile {choice['high']:.2f}. With fixed families they are "
        f"{fixed['mean']:.2f} and {fixed['high']:.2f}. A line marks the portfolio's {own:.2f}.",
    )
    top = max(*choice["share"], *fixed["share"]) * 1.12
    halves = (
        (choice, "families chosen by result", "fc2"),
        (fixed, "families fixed in advance", "fneutral"),
    )
    for i, (row, said, cls) in enumerate(halves):
        p = row["portfolio's p"]
        panel = Panel(fig, (64, fig.body_top + 26 + 150 * i, 600, 100), (-1.0, 1.5), (0, top))
        panel.head(f"{said}: mean {row['mean']:.2f}")
        panel.grid_x([-1, -0.5, 0, 0.5, 1, 1.5], 1)
        for edge, share in zip(row["edges"], row["share"], strict=False):
            x = panel.x(edge)
            fig.bar(x + 1, panel.y(0), panel.x(edge + 0.1) - x - 2, panel.y(share) - panel.y(0),
                    cls)  # fmt: skip
        panel.vertical(own, "dipfloor")
        fig.text(panel.x(own) + 6, panel.top + 12, f"the portfolio, {own:.2f}: p = {p:.3f}",
                 "small")  # fmt: skip
        if i:
            panel.x_title("Sharpe ratio over bills, estimated")
            fig.bottom = panel.top + panel.height + 24
    return fig.render()


def wealth(lines: list[dict]) -> str:  # long-function: one chart, mostly its words
    """Figure 3: growth of 1 of the portfolio, its best member and the books with more families.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    rows = _rows(lines, "path")
    end = rows[-1]
    series = (("best member", "c3", "the gold and dollar rule alone"),
              ("portfolio", "c1", "the portfolio"), ("rule", "c2", "with the fourth family"),
              ("bills", "neutral", "bills"), ("all ten", INK, "all ten families"))  # fmt: skip
    falls = {k: -_rows(lines, "span", book=b, span="full", freq="daily")[0]["max_drawdown"]
             for k, b in (("own", "top 3"), ("rule", "top 4"),
                          ("best", "gold-dollar-trend-long-dollar"))}  # fmt: skip
    fig = Figure(
        [
            f"The portfolio's largest fall was {falls['own']:.0%}, against {falls['rule']:.0%} "
            "with the fourth family",
            f"and {falls['best']:.0%} for its best member alone, which grew the most",
        ],
        [
            "Month-end growth of 1 on a log scale, November 1996 to December 2026, net of costs "
            "and before UK tax.",
            "The gold and dollar rule holds bills until May 2005.",
        ],
        "Five lines of wealth. They end at "
        + ", ".join(f"{end[k]:.2f} for {said}" for k, _, said in series)
        + ".",
    )
    xs = [_month(r["month"]) / 12 for r in rows]
    log = [math.log10(r[k]) for r in rows for k, _, _ in series]
    panel = Panel(fig, (64, fig.body_top + 22, 600, 260), (xs[0] - 0.3, xs[-1] + 0.3),
                  (min(log) - 0.03, max(log) + 0.03))  # fmt: skip
    panel.head("growth of 1 (log scale)")
    panel.grid_x([2000, 2005, 2010, 2015, 2020, 2025], 0)
    for tick in (1, 2, 4, 8):
        y = panel.y(math.log10(tick))
        fig.line(panel.left, y, panel.left + panel.width, y, "grid")
        fig.text(panel.left - 7, y + 4, f"{tick:g}", "small", "end")
    for key, colour, _ in series:
        line = "curve" if colour == INK else f"line s{colour}"
        panel.curve(xs, [math.log10(r[key]) for r in rows], line)
        fig.text(panel.left + panel.width + 6, panel.y(math.log10(end[key])) + 4,
                 f"{end[key]:.2f}", "small")  # fmt: skip
    below = panel.top + panel.height
    dots = [(c if c == INK else f"f{c}", said) for _, c, said in series]
    fig.legend(below + 46, dots)
    fig.bottom = below + 36
    return fig.render()


FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (ladder, noise, wealth)}
