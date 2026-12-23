"""The figures of the paper on the capped shared pool of four drawn strategies (#3781).

``scripts/idle_capital_study.py`` writes ``results.jsonl``.
``scripts/unit_paper_figures.py`` registers each figure here, so ``tests/test_paper_figures.py``
redraws them and fails if stale.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402
from idle_capital_pool import (  # noqa: E402
    CREDIT,
    FOOTBALL,
    FUTURES,
    METALS,
    PRICES,
    UNIT,
)

PAPER = Path(__file__).resolve().parents[1] / "papers" / UNIT
CYCLE = "10s"  # the loop of Figure 1's build-up
STAGES = (2005, 2008, 2011, 2015, 2019, 2023, 2027)  # the first year that each stage leaves out
ORDER = (FOOTBALL, CREDIT, FUTURES, METALS)
NAME = {
    FOOTBALL: "football bets",
    CREDIT: "high-yield bonds",
    FUTURES: "commodity futures",
    METALS: "metal funds",
}
LINE = {FOOTBALL: "sc1", CREDIT: "sc2", FUTURES: "sc3", METALS: "sneutral"}
SPAN_NAME = {
    "with football": "from July 2005",
    "2005-2015": "2005 to 2015",
    "2016-2026": "2016 to 2026",
}
PRICE_NAME = {
    "taken": "as recorded",
    "cut to maximum": "cut to the maximum",
    "at or under maximum": "only at or under it",
    "average": "at the average price",
}


def _rows(lines: list[dict], kind: str) -> list[dict]:
    """The rows of one kind.

    Args:
        lines: The rows of ``results.jsonl``.
        kind: The kind.

    Returns:
        The rows, in order.
    """
    return [r for r in lines if r["kind"] == kind]


def parts(lines: list[dict]) -> str:  # long-function: four curves, built up by stage
    """Figure 1, animated: what each member added to the pool so far, in points of return.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    months = _rows(lines, "path")
    last = {s: months[-1]["parts"][s] * 100 for s in ORDER}
    share = last[FOOTBALL] / sum(last.values()) * 100
    fig = Figure(
        [
            f"Football bets gave {last[FOOTBALL]:.0f} of the {sum(last.values()):.0f} points "
            "that the pool earned over bills,",
            f"or {share:.0f}%, and the three price members {100 - share:.0f}%",
        ],
        [
            "Each member's return over bills in the pool, summed month by month, in points of "
            "the pool's capital,",
            "October 2000 to December 2026, net of costs. The figure builds up by year.",
        ],
        "A line chart of four running sums. At the end: "
        + "; ".join(f"{NAME[s]} {last[s]:+.1f} points" for s in ORDER)
        + ".",
    )
    xs = [int(m["month"][:4]) + (int(m["month"][5:]) - 1) / 12 for m in months]
    ys = {s: [m["parts"][s] * 100 for m in months] for s in ORDER}
    low = min(min(v) for v in ys.values()) - 8
    high = max(max(v) for v in ys.values()) + 12
    panel = Panel(fig, (56, fig.body_top + 14, 480, 270), (xs[0] - 0.2, xs[-1] + 0.2), (low, high))
    panel.grid_x([2005, 2010, 2015, 2020, 2025], 0)
    panel.grid_y([0, 50, 100, 150], 0)
    starts = [80.0 * k / len(STAGES) for k in range(len(STAGES))]
    styles = [reveal(f"st{k}", at, CYCLE) for k, at in enumerate(starts)]
    before = 0
    for k, end in enumerate(STAGES):
        # Start each stage at the month before, so that the curves join.
        idx = [i for i, x in enumerate(xs) if before <= x < end]
        idx = ([idx[0] - 1] if idx[0] else []) + idx
        before = end
        fig.marks.append(f'<g class="st{k}">')
        for s in ORDER:
            panel.curve([xs[i] for i in idx], [ys[s][i] for i in idx], f"line {LINE[s]}")
        fig.marks.append("</g>")
    # Three of the lines end close together, so their labels are spread by at least 15 pixels.
    at = float("-inf")
    for s in sorted(ORDER, key=lambda s: -last[s]):
        at = max(panel.y(last[s]) + 4, at + 15)
        fig.text(panel.left + panel.width + 8, at, f"{NAME[s]} {last[s]:+.0f}", "small")
    below = panel.top + panel.height
    for (cls, css), end in zip(counter("yr", starts, CYCLE), STAGES, strict=True):
        styles.append(css)
        said = "to the end of the record" if end == STAGES[-1] else f"to the end of {end - 1}"
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left, below + 44, f"shown: {said}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.bottom = below + 58
    return fig.render()


def steps(lines: list[dict]) -> str:
    """Figure 2: the parent's ratio, the three parts of the gain, and the pool's ratio.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    row = next(r for r in _rows(lines, "split") if r["span"] == "full")
    end = row["ratio"]["pool|pool"]
    start = end - row["gain"] - row["cost"]
    # Each bar starts where the one above it ends, and the last one is the whole ratio.
    bars = (
        ("the parent, net", 0.0, start, "fneutral"),
        ("no daily moves of money", start, row["cost"], "fc3"),
        ("football at full size", start + row["cost"], row["football"], "fc1"),
        ("price members' weights", end - row["others"], row["others"], "fc2"),
        ("the shared pool", 0.0, end, "fneutral"),
    )
    whole = end - start
    fig = Figure(
        [
            f"Football's larger size gives {row['football'] / whole * 100:.0f}% of the gain "
            "over the parent;",
            "the rest is the price members' weights and fewer moves of money",
        ],
        [
            "The daily Sharpe ratio over bills, October 2000 to December 2026, from the parent's "
            "to the pool's.",
            "Each weight's part is the mean of the two orders in which the weights can change.",
        ],
        "Horizontal bars, from the parent to the pool: "
        + "; ".join(f"{name} {size:.2f}" for name, _, size, _ in bars)
        + ".",
    )
    panel = Panel(fig, (190, fig.body_top + 10, 430, 34 * len(bars)), (0, 1), (0, 1))
    panel.grid_x([0, 0.2, 0.4, 0.6, 0.8, 1.0], 1)
    panel.x_title("Sharpe ratio over bills, a year")
    for i, (name, left, size, cls) in enumerate(bars):
        y = panel.top + 34 * i
        fig.text(panel.left - 10, y + 22, name, "small", "end")
        fig.bar(panel.x(left), y + 7, panel.x(size) - panel.x(0), 20, cls)
        sign = "" if cls == "fneutral" else "+"
        fig.text(panel.x(left + size) + 6, y + 22, f"{sign}{size:.2f}", "small")
    fig.bottom = panel.top + panel.height + 44
    return fig.render()


def scale(lines: list[dict]) -> str:
    """Figure 3: the pool's ratio with its price members at other sizes, on three spans.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    rows = {r["span"]: r for r in _rows(lines, "scale")}
    main = rows["with football"]
    fig = Figure(
        [
            f"The price members would have helped most at {main['best']:.1f} of their size,",
            f"and then by only {main['best_ratio'] - main['ratios'][0]:.2f} of Sharpe ratio",
        ],
        [
            "The pool's daily Sharpe ratio over bills when its three price members are held at a "
            "multiple",
            "of their size. At 0 the pool is football alone, and at 1 it is the pool as recorded.",
        ],
        "Three curves of the Sharpe ratio against the multiple. "
        + " ".join(
            f"{name}: {rows[s]['ratios'][0]:.2f} at 0, {rows[s]['ratios'][4]:.2f} at 1, "
            f"best at {rows[s]['best']:.2f}, {rows[s]['ratios'][-1]:.2f} at 4."
            for s, name in SPAN_NAME.items()
        ),
    )
    panel = Panel(fig, (56, fig.body_top + 14, 480, 230), (0, 4), (0.2, 1.3))
    panel.grid_x([0, 1, 2, 3, 4], 0)
    panel.grid_y([0.2, 0.4, 0.6, 0.8, 1.0, 1.2], 1)
    panel.vertical(1.0, "dip")  # the pool as recorded
    # Each curve carries its own label, so no reader needs the colours.
    panel.x_title("size of the price members, as a multiple of the pool's")
    for (span, name), cls in zip(SPAN_NAME.items(), ("sc1", "sc2", "sc3"), strict=True):
        row = rows[span]
        panel.curve(row["scales"], row["ratios"], f"line {cls}")
        fig.text(panel.left + panel.width + 8, panel.y(row["ratios"][-1]) + 4, name, "small")
    fig.bottom = panel.top + panel.height + 44
    return fig.render()


def prices(lines: list[dict]) -> str:
    """Figure 4: the pool and football alone, with the football bets at four prices.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    rows = {r["price"]: r for r in _rows(lines, "price")}
    ratio = {p: {n: rows[p]["spans"]["full"][n]["sharpe"] for n in ("pool", FOOTBALL)}
             for p in PRICES}  # fmt: skip
    fig = Figure(
        [
            f"With each bet cut to the market's maximum price, the ratio falls from "
            f"{ratio['taken']['pool']:.2f} to {ratio['cut to maximum']['pool']:.2f},",
            f"and at the average price it is {ratio['average']['pool']:.2f}, a rejection",
        ],
        [
            "The daily Sharpe ratio over bills of the pool and of football alone, "
            "October 2000 to December 2026,",
            "with the football bets settled at four prices. The label gives the pool's verdict.",
        ],
        "Paired horizontal bars, one pair a price. "
        + " ".join(
            f"{PRICE_NAME[p]}: pool {ratio[p]['pool']:.2f}, football {ratio[p][FOOTBALL]:.2f}, "
            f"{rows[p]['bets']} bets, verdict {rows[p]['verdict']}."
            for p in PRICES
        ),
    )
    step = 46
    panel = Panel(fig, (170, fig.body_top + 10, 400, step * len(PRICES)), (0, 1), (0, 1))
    panel.grid_x([0, 0.2, 0.4, 0.6, 0.8, 1.0], 1)
    panel.x_title("Sharpe ratio over bills, a year")
    for i, p in enumerate(PRICES):
        y = panel.top + step * i
        fig.text(panel.left - 10, y + 26, PRICE_NAME[p], "small", "end")
        for k, (name, cls) in enumerate((("pool", "fc1"), (FOOTBALL, "fc2"))):
            value = ratio[p][name]
            at = y + 6 + 18 * k
            fig.bar(panel.x(0), at, panel.x(value) - panel.x(0), 15, cls)
            said = f"{value:.2f}" + (f", {rows[p]['verdict']}" if name == "pool" else "")
            fig.text(panel.x(value) + 6, at + 12, said, "small")
    below = panel.top + panel.height
    fig.legend(below + 52, [("fc1", "the pool (upper bar)"),
                            ("fc2", "football alone (lower bar)")])  # fmt: skip
    fig.bottom = below + 62
    return fig.render()


FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (parts, steps, scale, prices)}
