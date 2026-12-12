"""The figures of the paper on graph edges between strategies (#2599).

``scripts/edge_strategy_study.py`` writes the results. ``scripts/paper_figures.py`` registers
each figure, so its test draws them again and fails if a file differs from the results.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "graph-edges-strategy-returns"
CYCLE = "8s"  # long enough to read one window's dots before the next
BP = 10_000  # basis points in one unit of a share
GROUPS = (  # each group of the links test, in the order of the figure, with its label
    ("persistent", "gap", "all linked pairs: weekly less daily"),
    ("persistent", "after_weekly", "all linked pairs: weekly"),
    ("narrow", "gap", "one or two tickers each: weekly less daily"),
    ("narrow", "after_weekly", "one or two tickers each: weekly"),
    ("persistent_pcmci", "after_weekly", "linked by a PCMCI edge"),
    ("shared", "after_weekly", "a common ticker, no edge"),
)
VARIANTS = (  # each variant of the weightings, with its label
    ("edges", "raised by the strategy rise"),
    ("edges_tickers", "raised by the ticker rise"),
    ("lag", "lag in every pair"),
)


def _links(lines: list[dict[str, Any]], group: str, outcome: str) -> dict[str, Any]:
    """The links line of one group and one outcome.

    Args:
        lines: The paper's results.
        group: The group's name.
        outcome: The outcome's name.

    Returns:
        The line.
    """
    return next(x for x in lines if x["experiment"] == "links" and x["group"] == group
                and x["outcome"] == outcome)  # fmt: skip


def deciles(lines: list[dict[str, Any]]) -> str:  # long-function: one figure, its text first
    """Figure 1, animated: linked and unlinked pairs by decile, in each half after the builds.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    halves = [("half1_weekly", "2020 to 2022"), ("half2_weekly", "2023 to 2026")]
    got = [_links(lines, "persistent", h) for h, _ in halves]
    fig = Figure(
        [
            "Strategies whose tickers share a persistent edge do not move together more than",
            f"their earlier correlation says: the gaps are {got[0]['gap']:+.3f} and "
            f"{got[1]['gap']:+.3f} of weekly correlation",
        ],
        ["Mean weekly correlation of two strategies after the builds, by decile of their weekly",
         "correlation from 2017 to 2019. The dots step from the first half after the builds "
         "to the second"],
        f"Ten deciles, each with a dot for {got[0]['linked']} linked pairs of strategies and one "
        f"for the other {got[0]['pairs'] - got[0]['linked']} pairs. Both rise with the decile, "
        "and the two dots lie close together in most deciles, in both halves.",
    )  # fmt: skip
    values = [b[k] for g in got for b in g["bins"] for k in ("linked", "unlinked")]
    low, high = math.floor(min(values) * 10) / 10, math.ceil(max(values) * 10) / 10
    panel = Panel(fig, (64, fig.body_top + 28, 652, 250), (0.5, 10.5), (low, high))
    panel.grid_y([k / 10 for k in range(round(low * 10), round(high * 10) + 1)], 1)
    for b in range(10):
        fig.text(panel.x(b + 1), panel.top + panel.height + 15, str(b + 1), "small", "middle")
    panel.x_title("Decile of the weekly correlation from 2017 to 2019 (1 is the lowest)")
    panel.head("Mean weekly correlation after the builds")
    styles = []
    for (cls, css), g, (_, label) in zip(counter("w", [0.0, 50.0], CYCLE), got, halves,
                                         strict=True):  # fmt: skip
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        for b in g["bins"]:
            x = panel.x(b["bin"] + 1)
            fig.line(x, panel.y(b["unlinked"]), x, panel.y(b["linked"]), "dip")
            fig.dot(x, panel.y(b["unlinked"]), 5, "fneutral")
            fig.dot(x, panel.y(b["linked"]), 5, "fc1")
        fig.text(panel.left + 8, panel.top + 16, label, "head")
        fig.text(panel.left + 8, panel.top + 32,
                 f"linked mean {g['mean_linked']:.3f}, unlinked {g['mean_unlinked']:.3f}",
                 "small")  # fmt: skip
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.legend(panel.top + panel.height + 52,
               [("fc1", "linked by a persistent edge"), ("fneutral", "not linked")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


def groups(lines: list[dict[str, Any]]) -> str:
    """Figure 2: the gap of each group of pairs, beside the 95th percentile of its null.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    got = [(_links(lines, g, o), label) for g, o, label in GROUPS]
    got = [(x, label) for x, label in got if "gap" in x]
    ends = [v for x, _ in got for v in (x["gap"], x["null_95"])]
    low = min(0.0, math.floor(min(ends) * 100) / 100)
    high = max(0.01, math.ceil(max(ends) * 100) / 100)
    fig = Figure(
        ["A common ticker or a PCMCI edge raises two strategies' later correlation, but the",
         "persistent edges as a whole do not: linked pairs fall below unlinked ones"],
        ["Bars: the gap from 2020 to 2026, linked less unlinked, within deciles of the earlier",
         "weekly correlation. Ticks: the 95th percentile of the gap when the links are shuffled"],
        f"{len(got)} bars, one per group of pairs, each with a tick for its null. " + " ".join(
            f"{label}: gap {x['gap']:.3f}, null {x['null_95']:.3f}, {x['linked']} pairs."
            for x, label in got),
    )  # fmt: skip
    panel = Panel(fig, (330, fig.body_top + 28, 380, 36 * len(got)), (low, high), (0, len(got)))
    step = 0.01 if high - low <= 0.06 else 0.02
    panel.grid_x([k * step for k in range(round(low / step), round(high / step) + 1)], 2)
    panel.vertical(0.0, "axis")
    panel.x_title("Gap in correlation, linked less unlinked")
    for i, (x, label) in enumerate(got):
        y = panel.top + 36 * i + 8
        fig.text(panel.left - 10, y + 12, label, "", "end")
        fig.text(panel.left - 10, y + 25, f"{x['linked']} pairs, p = {x['p']:.4f}", "small", "end")
        left, right = sorted((panel.x(0.0), panel.x(x["gap"])))
        fig.bar(left, y, right - left, 20, "fc3" if x["outcome"] == "gap" else "fc1")
        fig.line(panel.x(x["null_95"]), y - 3, panel.x(x["null_95"]), y + 23, "curve")
    entries = [("fc3", "weekly less daily correlation"), ("fc1", "weekly correlation")]
    fig.legend(panel.top + panel.height + 52, entries)
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


def _whisker(stats: dict[str, float]) -> float:
    """Two standard errors of a paired mean, from its t-statistic.

    Args:
        stats: The paired summary.

    Returns:
        The half width, or 0 when the t-statistic is not finite or zero.
    """
    t = stats["t"]
    return 0.0 if not math.isfinite(t) or t == 0 else 2 * abs(stats["mean"] / t)


def changes(lines: list[dict[str, Any]]) -> str:  # long-function: one figure, its text first
    """Figure 3: the paired change in weekly volatility for each variant, in each test.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    baskets = next(x for x in lines if x["experiment"] == "baskets")
    books = next(x for x in lines if x["experiment"] == "portfolios")
    deltas = baskets["deltas"]
    tests = [(baskets, f"{baskets['baskets']} random baskets of {baskets['size']}"),
             (books, f"{books['portfolios']} registered portfolios")]  # fmt: skip
    rows = [(f"{base}_{v}-{base}", f"{name}, {label}") for base, name in
            (("hrp", "HRP"), ("minvar", "min. variance")) for v, label in VARIANTS]  # fmt: skip
    fig = Figure(
        ["Raising the correlation of linked strategies changes a book's weekly volatility by",
         "less than a basis point a year, in random baskets and in the registry's portfolios"],
        [f"Mean paired difference in weekly volatility a year, {baskets['start'][:7]} to "
         f"{baskets['end'][:7]}, in basis points, against",
         f"the same weighting with no change. Rises: {deltas['edges']:.4f} for strategies, "
         f"{deltas['edges_tickers']:.3f} for tickers. Whiskers: two standard errors"],
        "Two panels, random baskets and registered portfolios, each with six rows. " + " ".join(
            f"{head}, {label}: {got['diffs'][f'{k}:vol_weekly']['mean'] * BP:+.2f} basis points."
            for got, head in tests for k, label in rows),
    )  # fmt: skip
    top = fig.body_top + 28
    for j, (got, head) in enumerate(tests):
        stats = [got["diffs"][f"{k}:vol_weekly"] for k, _ in rows]
        ends = [s["mean"] * BP + sign * _whisker(s) * BP for s in stats for sign in (-1, 1)]
        widest = max(max(abs(e) for e in ends), 0.1)
        step = next(s for s in (0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100) if widest <= 3 * s)
        reach = step * math.ceil(widest / step)
        panel = Panel(fig, (300 + j * 220, top, 190, 36 * len(rows)), (-reach, reach), (0, 6))
        ticks = [k * step for k in range(-round(reach / step), round(reach / step) + 1)]
        panel.grid_x(ticks, 0 if step >= 1 else 1)
        panel.vertical(0.0, "axis")
        panel.head(head)
        for i, s in enumerate(stats):
            y = top + 36 * i + 18
            half = _whisker(s) * BP
            kind = i % len(VARIANTS) + 1
            fig.line(panel.x(s["mean"] * BP - half), y, panel.x(s["mean"] * BP + half), y,
                     f"range sc{kind}")  # fmt: skip
            fig.dot(panel.x(s["mean"] * BP), y, 5, f"fc{kind}")
            if j == 0:
                fig.text(panel.left - 14, y + 4, rows[i][1], "", "end")
        panel.x_title("Basis points")
    fig.legend(top + 36 * len(rows) + 52,
               [(f"fc{i + 1}", label) for i, (_, label) in enumerate(VARIANTS)])  # fmt: skip
    fig.bottom = top + 36 * len(rows) + 60
    return fig.render()


# This paper's figures, by file: each file is named after the function that draws it.
FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (deciles, groups, changes)}
