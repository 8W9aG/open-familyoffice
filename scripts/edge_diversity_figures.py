"""The figures of the paper on graph edges between a portfolio's holdings (#2458).

``scripts/edge_diversity_study.py`` writes the results. ``scripts/paper_figures.py``
registers each figure, so its test draws them again and fails if a file differs from the
results.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "graph-edges-portfolio-diversity"
CYCLE = "8s"  # long enough to read one window's dots before the next
BP = 10_000  # basis points in one unit of a share
GROUPS = (  # each group of the links test, in the order of the figure, with its label
    ("persistent", "gap", "all persistent edges: weekly less daily"),
    ("persistent", "after_weekly", "all persistent edges: weekly"),
    ("persistent_granger", "after_weekly", "Granger only"),
    ("persistent_pcmci", "after_weekly", "PCMCI only"),
    ("two_way", "after_weekly", "an edge each way"),
    ("last_build_only", "after_weekly", "in the last build, not in all three"),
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
            "A pair linked by a persistent edge in 2019 moves together a little more afterwards,",
            f"by {got[0]['gap']:.3f} and {got[1]['gap']:.3f} of weekly correlation "
            "in the two halves after the builds",
        ],
        ["Mean weekly correlation after the builds, by decile of the weekly correlation from "
         "2017 to 2019.",
         "The dots step from the first half after the builds to the second"],
        f"Ten deciles, each with a dot for {got[0]['linked']} linked pairs and one for the "
        f"other {got[0]['pairs'] - got[0]['linked']} pairs. Both rise with the decile. The "
        "linked dot is higher in most deciles and lower in the first, in both halves.",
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
    """Figure 2: the gap of each group of edges, beside the 95th percentile of its null.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    got = [(_links(lines, g, o), label) for g, o, label in GROUPS]
    top = max(max(x["gap"], x["null_95"]) for x, _ in got)
    fig = Figure(
        ["Each group of persistent edges adds correlation beyond its null, the few PCMCI and",
         "two-way pairs the most. Edges in the last build only stay inside theirs"],
        ["Bars: the gap in correlation from 2020 to 2026, linked less unlinked, within deciles.",
         "Ticks: the 95th percentile of the gap when the links are shuffled within deciles"],
        "Six bars, one per group of edges, each with a tick for its null. " + " ".join(
            f"{label}: gap {x['gap']:.3f}, null {x['null_95']:.3f}, {x['linked']} pairs."
            for x, label in got),
    )  # fmt: skip
    ceiling = math.ceil(top * 100) / 100
    panel = Panel(fig, (270, fig.body_top + 28, 440, 36 * len(got)), (0.0, ceiling), (0, len(got)))
    panel.grid_x([k / 100 for k in range(round(ceiling * 100) + 1)], 2)
    panel.x_title("Gap in correlation, linked less unlinked")
    for i, (x, label) in enumerate(got):
        y = panel.top + 36 * i + 8
        fig.text(panel.left - 10, y + 12, label, "", "end")
        fig.text(panel.left - 10, y + 25, f"{x['linked']} pairs, p = {x['p']:.4f}", "small", "end")
        fig.bar(panel.left, y, panel.x(x["gap"]) - panel.left, 20, "fc1" if i else "fc3")
        fig.line(panel.x(x["null_95"]), y - 3, panel.x(x["null_95"]), y + 23, "curve")
    entries = [("fc3", "weekly less daily correlation"), ("fc1", "weekly correlation")]
    fig.legend(panel.top + panel.height + 52, entries)
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


def baskets(lines: list[dict[str, Any]]) -> str:  # long-function: one figure, its text first
    """Figure 3: the paired change in each measure when a weighting reads the edges or the lag.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    got = next(x for x in lines if x["experiment"] == "baskets")
    rows = [("hrp_edges-hrp", "HRP, linked pairs raised"),
            ("hrp_lag-hrp", "HRP, lag in every pair"),
            ("minvar_edges-minvar", "min. variance, linked raised"),
            ("minvar_lag-minvar", "min. variance, lag in every pair")]  # fmt: skip
    panels = [("vol_weekly", "Weekly volatility, a year"), ("a_year", "Return a year")]
    fig = Figure(
        [f"Raising the correlation of linked pairs by {got['delta']:.3f} changes the baskets' "
         "risk by less than",
         "a hundredth of a percentage point, smaller than the change from the lag in every pair"],
        [f"Mean paired difference over {got['baskets']} baskets of {got['size']} tickers, "
         f"{got['start'][:7]} to {got['end'][:7]}, in basis points,",
         "against the same weighting with no change. Whiskers: two standard errors"],
        "Two panels, weekly volatility and return a year, each with four rows. " + " ".join(
            f"{label}: {got['diffs'][f'{k}:vol_weekly']['mean'] * BP:+.2f} and "
            f"{got['diffs'][f'{k}:a_year']['mean'] * BP:+.2f} basis points."
            for k, label in rows),
    )  # fmt: skip
    top = fig.body_top + 28
    for j, (m, head) in enumerate(panels):
        stats = [got["diffs"][f"{k}:{m}"] for k, _ in rows]
        ends = [s["mean"] * BP + sign * 2 * abs(s["mean"] / s["t"]) * BP
                for s in stats for sign in (-1, 1)]  # fmt: skip
        widest = max(abs(e) for e in ends)
        step = next(s for s in (1, 2, 5, 10, 20, 50) if widest <= 3 * s)
        reach = step * math.ceil(widest / step)
        panel = Panel(fig, (230 + j * 270, top, 230, 36 * len(rows)), (-reach, reach), (0, 4))
        panel.grid_x([float(k) for k in range(-reach, reach + 1, step)], 0)
        panel.vertical(0.0, "axis")
        panel.head(head)
        for i, s in enumerate(stats):
            y = top + 36 * i + 18
            half = 2 * abs(s["mean"] / s["t"]) * BP
            fig.line(panel.x(s["mean"] * BP - half), y, panel.x(s["mean"] * BP + half), y,
                     "range sc1" if i % 2 == 0 else "range sc2")  # fmt: skip
            fig.dot(panel.x(s["mean"] * BP), y, 5, "fc1" if i % 2 == 0 else "fc2")
            if j == 0:
                fig.text(panel.left - 14, y + 4, rows[i][1], "", "end")
        panel.x_title("Basis points")
    fig.legend(top + 36 * len(rows) + 52,
               [("fc1", "linked pairs raised"), ("fc2", "lag in every pair")])  # fmt: skip
    fig.bottom = top + 36 * len(rows) + 60
    return fig.render()


# This paper's figures, by file: each file is named after the function that draws it.
FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (deciles, groups, baskets)}
