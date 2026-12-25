"""The figures of the paper on the half put-writing portfolio (#4195).

``scripts/half_put_write_study.py`` writes ``results.jsonl``. ``scripts/unit_paper_figures.py``
registers each figure here, so ``tests/test_paper_figures.py`` redraws them and fails if stale.
"""

from __future__ import annotations

import math
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402
from past_risk_figures import _month, _rows  # noqa: E402

PAPER = (
    Path(__file__).resolve().parents[1]
    / "papers"
    / "options-weekly-put-write-half-fixed-weights-buffer"
)
PUT = "put-write-variance-ratio"
RECORDED, STEPS3 = "estimate", "3 steps"
SHARES = {RECORDED: 100, "90%": 90, "80%": 80, "70%": 70, "60%": 60, "50%": 50, "25%": 25,
          "none": 0}  # each level that is a share of the estimate, in percent  # fmt: skip
CYCLE = "12s"  # the loop of Figure 3
STAGES = (100, 80, 60, 50, 25, 0)  # the lowest share that each stage shows
LEVEL = 0.10  # the check's level
NAMES = {"GC": "gold", "SI": "silver", "PL": "platinum", "HG": "copper", "HO": "heating oil",
         "NG": "natural gas", "ZC": "corn", "ZW": "wheat", "ZS": "soybeans", "LE": "live cattle",
         "HE": "lean hogs", "KC": "coffee", "SB": "sugar", "CT": "cotton",
         "CC": "cocoa"}  # fmt: skip


def steps_share(lines: list[dict]) -> float:
    """Three price steps as a percent of the estimate, from the futures' mean spreads.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The percent.
    """
    rows = _rows(lines, "spread")
    return 300 * sum(r["step_bp"] for r in rows) / sum(r["estimate_bp"] for r in rows)


def flip(lines: list[dict]) -> str:  # long-function: two panels, revealed in the same stages
    """Figure 3, animated: the portfolio's ratio and the check's p-value as the spread falls.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    at = {r["level"]: r for r in _rows(lines, "level")}
    points = sorted((share, at[level]) for level, share in SHARES.items())
    own, low = at[RECORDED], at[STEPS3]
    fig = Figure(
        [
            "At a lower futures spread the portfolio scores above put-writing alone, but it loses",
            "the verdict, because its benchmark is mostly futures and gains more",
        ],
        [
            "Left: daily Sharpe ratio over bills from February 2007, after costs. Right: the "
            "one-sided p-value of the verdict's check",
            "against the benchmark, full record. The spread falls from right to left in six "
            "stages. The vertical line is three price steps.",
        ],
        f"Two line charts over the futures' spread as a percent of the estimate. The "
        f"portfolio's ratio rises from {own['sharpe']:.2f} at 100% to {at['none']['sharpe']:.2f} "
        f"at 0%, over the put rule's {own['put']:.2f}. The p-value rises from {own['p']:.3f} to "
        f"{at['none']['p']:.2f} and crosses {LEVEL:.2f}. At three price steps the two are "
        f"{low['sharpe']:.2f} and {low['p']:.2f}.",
    )
    left = Panel(fig, (64, fig.body_top + 26, 270, 210), (-4, 104), (0.38, 0.62))
    right = Panel(fig, (430, left.top, 270, 210), (-4, 104), (0, 0.26))
    left.head("Sharpe ratio over bills")
    right.head("p-value of the check")
    left.grid_y([0.4, 0.45, 0.5, 0.55, 0.6], 2)
    right.grid_y([0, 0.05, 0.15, 0.2, 0.25], 2)
    mark = steps_share(lines)
    for panel in (left, right):
        panel.grid_x([0, 25, 50, 75, 100], 0)
        panel.x_title("futures' spread, % of the estimate")
        panel.vertical(mark, "dip")
    right.horizontal(LEVEL, "dipfloor")
    fig.text(right.left + 4, right.y(LEVEL) - 5, "fails above 0.10", "small")
    left.curve([0, 100], [own["put"]] * 2, "line sc2")
    starts = [80.0 * k / len(STAGES) for k in range(len(STAGES))]
    styles = [reveal(f"fl{k}", s, CYCLE) for k, s in enumerate(starts)]
    before = 101
    for k, stop in enumerate(STAGES):
        inside = [(s, r) for s, r in points if stop <= s < before]
        joined = inside + [(s, r) for s, r in points if s == before]  # so that the curves meet
        before = stop
        fig.marks.append(f'<g class="fl{k}">')
        for panel, key in ((left, "sharpe"), (right, "p")):
            panel.curve([s for s, _ in joined], [r[key] for _, r in joined], "line sc1")
            for s, r in inside:
                fig.dot(panel.x(s), panel.y(r[key]), 4, "fc1")
        fig.marks.append("</g>")
    below = left.top + left.height + 44
    for (cls, css), stop in zip(counter("fln", starts, CYCLE), STAGES, strict=True):
        styles.append(css)
        r = dict(points)[stop]
        fig.marks.append(f'<g class="{cls}">')
        fig.text(64, below + 22, f"spread at {stop}% of the estimate: Sharpe ratio "
                 f"{r['sharpe']:.2f}, p-value {r['p']:.2f}, so the check "
                 f"{'passes' if r['p'] <= LEVEL else 'fails'}", "head")  # fmt: skip
        fig.marks.append("</g>")
    fig.legend(below + 48, [("fc1", "the portfolio"), ("fc2", "the put rule alone")], 64)
    fig.motion = "".join(styles)
    fig.bottom = below + 36
    return fig.render()


def spreads(lines: list[dict]) -> str:
    """Figure 2: each future's estimated spread beside three of its price steps.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    rows = sorted(_rows(lines, "spread"), key=lambda r: -r["estimate_bp"])
    times = statistics.median(r["estimate_bp"] / (3 * r["step_bp"]) for r in rows)
    fig = Figure(
        [
            f"The estimated spread of each future is {times:.0f} times three of its price steps",
            "at the median, and the rolls pay it twice each time",
        ],
        [
            "Mean spread over the months of the record, in basis points of the price.",
            "The estimate comes from daily highs, lows and closes. A price step is the smallest "
            "move of the closes, except for silver.",
        ],
        "Pairs of horizontal bars, the estimate and three price steps in basis points: "
        + "; ".join(f"{NAMES[r['ticker']]} {r['estimate_bp']:.0f} and {3 * r['step_bp']:.0f}"
                    for r in rows) + ".",
    )  # fmt: skip
    panel = Panel(fig, (120, fig.body_top + 12, 540, 24 * len(rows)), (0, 130), (0, 1))
    panel.grid_x([0, 25, 50, 75, 100, 125], 0)
    panel.x_title("spread, basis points")
    for i, r in enumerate(rows):
        y = panel.top + 24 * i
        fig.text(panel.left - 10, y + 16, NAMES[r["ticker"]], "small", "end")
        for value, top, cls in ((r["estimate_bp"], 3, "fneutral"), (3 * r["step_bp"], 12, "fc1")):
            fig.bar(panel.x(0), y + top, panel.x(value) - panel.x(0), 8, cls)
        fig.text(panel.x(r["estimate_bp"]) + 6, y + 13, f"{r['estimate_bp']:.0f}", "small")
    below = panel.top + panel.height
    fig.legend(below + 60, [("fneutral", "the harness's estimate"), ("fc1", "three price steps")],
               120)  # fmt: skip
    fig.bottom = below + 48
    return fig.render()


def wealth(lines: list[dict]) -> str:  # long-function: one chart, mostly its words
    """Figure 1: growth of 1 of the portfolio, half put-writing, the put rule and the parent.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    rows = _rows(lines, "path")
    end = rows[-1]
    series = (("put", "c2", "the put rule alone"), ("portfolio", "c1", "the portfolio"),
              ("half", "c3", "half in the put rule, half in bills"),
              ("bills", "neutral", "bills"))  # fmt: skip
    falls = {r["book"]: -r["max_drawdown"] * 100 for r in _rows(
        lines, "span", span="claim", freq="daily", level=RECORDED)}  # fmt: skip
    fig = Figure(
        [
            f"At the recorded costs the portfolio grew 1 to {end['portfolio']:.2f}, against "
            f"{end['half']:.2f} for",
            "the same put-writing beside bills, and it fell further",
        ],
        [
            "Month-end growth of 1 on a log scale, February 2007 to December 2026, net of costs "
            "and before UK tax. The largest daily falls",
            f"are {falls['portfolio']:.0f}% for the portfolio, {falls['half put-writing']:.0f}% "
            f"for half put-writing and {falls[PUT]:.0f}% for the put rule.",
        ],
        "Four lines of wealth. They end at "
        + ", ".join(f"{end[k]:.2f} for {said}" for k, _, said in series)
        + ".",
    )
    xs = [_month(r["month"]) / 12 for r in rows]
    top = math.log10(max(r["put"] for r in rows) * 1.06)
    panel = Panel(fig, (64, fig.body_top + 22, 600, 250), (xs[0] - 0.3, xs[-1] + 0.3),
                  (math.log10(0.68), top))  # fmt: skip
    panel.head("growth of 1 (log scale)")
    panel.grid_x([2010, 2015, 2020, 2025], 0)
    for tick in (0.75, 1, 1.5, 2, 3):
        y = panel.y(math.log10(tick))
        fig.line(panel.left, y, panel.left + panel.width, y, "grid")
        fig.text(panel.left - 7, y + 4, f"{tick:g}", "small", "end")
    for key, colour, _ in series:
        panel.curve(xs, [math.log10(r[key]) for r in rows], f"line s{colour}")
        fig.text(panel.left + panel.width + 6, panel.y(math.log10(end[key])) + 4,
                 f"{end[key]:.2f}", "small")  # fmt: skip
    below = panel.top + panel.height
    fig.legend(below + 46, [(f"f{colour}", said) for _, colour, said in series])
    fig.bottom = below + 36
    return fig.render()


def weights(lines: list[dict]) -> str:  # long-function: one chart, mostly its words
    """Figure 4: the ratio at each weight of put-writing, at the two levels of the spread.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    curves = {level: sorted((float(r["book"].split()[1]) * 100, r["sharpe"]) for r in _rows(
        lines, "span", span="claim", freq="daily", level=level) if r["book"].startswith("curve"))
        for level in (RECORDED, STEPS3)}  # fmt: skip
    best = {level: max(c, key=lambda p: p[1]) for level, c in curves.items()}
    fig = Figure(
        [
            "Commodities and bonds earn their place only at a lower spread: the best weight of",
            f"put-writing is {best[RECORDED][0]:.0f}% at the estimate and "
            f"{best[STEPS3][0]:.0f}% at three price steps",
        ],
        [
            "Daily Sharpe ratio over bills from February 2007, after costs, of books with the "
            "rest split equally between commodities",
            "and bonds. Each book has the portfolio's buffer. The weights were not chosen from "
            "this figure, and none of them is a new trial.",
        ],
        "Two curves over the weight of put-writing. "
        + " ".join(
            f"At {said} the ratio is {c[0][1]:.2f} with no put-writing, {dict(c)[50.0]:.2f} at "
            f"50% and {c[-1][1]:.2f} at 100%."
            for said, c in (
                ("the estimate", curves[RECORDED]),
                ("three price steps", curves[STEPS3]),
            )
        ),
    )
    panel = Panel(fig, (64, fig.body_top + 22, 600, 220), (-2, 102), (0.15, 0.65))
    panel.head("Sharpe ratio over bills")
    panel.grid_x([0, 25, 50, 75, 100], 0)
    panel.grid_y([0.2, 0.3, 0.4, 0.5, 0.6], 1)
    panel.x_title("weight of put-writing, %")
    panel.vertical(50, "dip")
    fig.text(panel.x(50) + 6, panel.top + panel.height - 8, "the portfolio's weight", "small")
    for level, cls in ((RECORDED, "neutral"), (STEPS3, "c1")):
        xs, ys = zip(*curves[level], strict=True)
        panel.curve(xs, ys, f"line s{cls}")
        for x, y in curves[level]:
            fig.dot(panel.x(x), panel.y(y), 3.5, f"f{cls}")
    below = panel.top + panel.height
    fig.legend(below + 62, [("fneutral", "futures pay the estimated spread"),
                            ("fc1", "futures pay three price steps")])  # fmt: skip
    fig.bottom = below + 48
    return fig.render()


FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (wealth, spreads, flip, weights)}
