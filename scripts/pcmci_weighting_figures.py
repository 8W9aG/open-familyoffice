"""The figures of the paper on a weighting from PCMCI edges alone (#2817).

``scripts/pcmci_weighting_study.py`` writes the results. ``scripts/paper_figures.py``
registers each figure, so its test draws them again and fails if a file differs from the
results.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from edge_strategy_figures import _whisker  # noqa: E402
from figure_motion import counter  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "pcmci-edges-strategy-weighting"
CYCLE = "8s"  # long enough to read one window's dots before the next
BP = 10_000  # basis points in one unit of a share
RISES = (  # each fitted rise, in the order of the figure, with its label
    ("gap", "weekly less daily, on a link"),
    ("level", "weekly correlation, on a link"),
    ("exposure", "weekly correlation, on exposure"),
)
VARIANTS = (  # each variant of the weightings, with its label
    ("pcmci_gap", "link, lead-lag rise"),
    ("pcmci_level", "link, weekly rise"),
    ("pcmci_exposure", "exposure, weekly rise"),
    ("lag", "lag in every pair"),
)
TONES = ("c1", "c2", "c3", "neutral")  # each variant's colour; the lag, a control, is grey


def _line(lines: list[dict[str, Any]], experiment: str, **match: str) -> dict[str, Any]:
    """The first results line of one experiment whose fields match.

    Args:
        lines: The paper's results.
        experiment: The experiment's name.
        **match: Fields that the line must hold.

    Returns:
        The line.
    """
    return next(x for x in lines if x["experiment"] == experiment
                and all(x.get(k) == v for k, v in match.items()))  # fmt: skip


def deciles(lines: list[dict[str, Any]]) -> str:  # long-function: one figure, its text first
    """Figure 1, animated: PCMCI-linked and unlinked pairs by decile, in each half.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    halves = [("half1_weekly", "2020 to 2022, the fit"), ("half2_weekly", "2023 to 2026, the test")]
    got = [_line(lines, "links", outcome=h) for h, _ in halves]
    fig = Figure(
        ["Strategies whose tickers share a persistent PCMCI edge move together more than",
         f"their earlier correlation says, in both halves: gaps of {got[0]['gap']:+.3f} "
         f"and {got[1]['gap']:+.3f}"],
        ["Mean weekly correlation of two strategies after the builds, by decile of their weekly",
         "correlation from 2017 to 2019. The dots step from the half that fits the rise to the "
         "half that tests it"],
        f"Ten deciles, each with a dot for {got[0]['linked']} pairs linked by a PCMCI edge and "
        f"one for the other {got[0]['pairs'] - got[0]['linked']} pairs. Both rise with the "
        "decile. The linked dot lies above the unlinked one in most deciles, in both halves.",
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
                 f"gap {g['gap']:+.3f}, p = {g['p']:.4f}", "small")  # fmt: skip
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    entries = [("fc1", "linked by a persistent PCMCI edge"), ("fneutral", "not linked")]
    fig.legend(panel.top + panel.height + 52, entries)
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


def rises(lines: list[dict[str, Any]]) -> str:
    """Figure 2: each fitted rise, with two standard errors, before the floor at zero.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    fits = _line(lines, "rises")["fits"]
    got = [(fits[k]["linked"], 2 * fits[k]["linked_se"], label) for k, label in RISES]
    ends = [v for b, w, _ in got for v in (b - w, b + w)]
    low = math.floor(min(0.0, *ends) * 100) / 100
    high = math.ceil(max(0.0, *ends) * 100) / 100
    fig = Figure(
        [f"A PCMCI link raises two strategies' weekly correlation by {got[1][0]:.3f}, but a fit",
         "on the share of their tickers that the edges join cannot tell its rise from zero"],
        ["Coefficient in a least-squares fit on pairs of strategies, 2020 to 2022, with two",
         "standard errors. A weighting applies each rise floored at zero"],
        f"{len(got)} rows. " + " ".join(f"{label}: {b:+.4f}, two standard errors {w:.4f}."
                                        for b, w, label in got),
    )  # fmt: skip
    panel = Panel(fig, (330, fig.body_top + 28, 380, 40 * len(got)), (low, high), (0, len(got)))
    step = 0.01 if high - low <= 0.08 else 0.02
    panel.grid_x([k * step for k in range(round(low / step), round(high / step) + 1)], 2)
    panel.vertical(0.0, "axis")
    panel.x_title("Rise in correlation")
    for i, (b, w, label) in enumerate(got):
        y = panel.top + 40 * i + 20
        fig.text(panel.left - 10, y + 4, label, "", "end")
        fig.line(panel.x(b - w), y, panel.x(b + w), y, f"range sc{i + 1}")
        fig.dot(panel.x(b), y, 5, f"fc{i + 1}")
    fig.bottom = panel.top + panel.height + 40
    return fig.render()


def changes(lines: list[dict[str, Any]]) -> str:  # long-function: one figure, its text first
    """Figure 3: the paired change in weekly volatility for each variant, in each test.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    baskets = _line(lines, "baskets")
    books = _line(lines, "portfolios")
    deltas = _line(lines, "rises")["deltas"]
    tests = [(baskets, "", f"{baskets['baskets']} random baskets"),
             (baskets, ":linked", f"{baskets['with_link']} with a PCMCI pair"),
             (books, "", f"{books['portfolios']} registered portfolios")]  # fmt: skip
    rows = [(f"{base}_{v}-{base}", f"{name}, {label}") for base, name in
            (("hrp", "HRP"), ("minvar", "min. var.")) for v, label in VARIANTS]  # fmt: skip
    fig = Figure(
        ["Raising the correlation of PCMCI-linked strategies changes a book's weekly",
         "volatility by less than a basis point a year; a lag in every pair does more"],
        [f"Mean paired difference in weekly volatility a year, {baskets['start'][:7]} to "
         f"{baskets['end'][:7]}, in basis points, against the same",
         f"weighting with no change. Rises: lead-lag {deltas['gap']:.4f}, weekly "
         f"{deltas['level']:.4f}, exposure {deltas['exposure']:.4f}. Whiskers: two standard "
         "errors"],
        "Three panels, each with eight rows. " + " ".join(
            f"{head}, {label}: {got['diffs'][f'{k}:vol_weekly{tag}']['mean'] * BP:+.2f} basis "
            "points." for got, tag, head in tests for k, label in rows),
    )  # fmt: skip
    top = fig.body_top + 28
    for j, (got, tag, head) in enumerate(tests):
        stats = [got["diffs"][f"{k}:vol_weekly{tag}"] for k, _ in rows]
        ends = [s["mean"] * BP + sign * _whisker(s) * BP for s in stats for sign in (-1, 1)]
        widest = max(max(abs(e) for e in ends), 0.1)
        step = next(s for s in (0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100) if widest <= 3 * s)
        reach = step * math.ceil(widest / step)
        panel = Panel(fig, (230 + j * 165, top, 140, 32 * len(rows)), (-reach, reach),
                      (0, len(rows)))  # fmt: skip
        ticks = [k * step for k in range(-round(reach / step), round(reach / step) + 1)]
        panel.grid_x(ticks, 0 if step >= 1 else 1)
        panel.vertical(0.0, "axis")
        panel.head(head)
        for i, s in enumerate(stats):
            y = top + 32 * i + 16
            half = _whisker(s) * BP
            tone = TONES[i % len(VARIANTS)]
            fig.line(panel.x(s["mean"] * BP - half), y, panel.x(s["mean"] * BP + half), y,
                     f"range s{tone}")  # fmt: skip
            fig.dot(panel.x(s["mean"] * BP), y, 5, f"f{tone}")
            if j == 0:
                fig.text(panel.left - 14, y + 4, rows[i][1], "", "end")
        panel.x_title("Basis points")
    entries = [(f"f{t}", label) for t, (_, label) in zip(TONES, VARIANTS, strict=True)]
    fig.legend(top + 32 * len(rows) + 52, entries)
    fig.bottom = top + 32 * len(rows) + 60
    return fig.render()


# This paper's figures, by file: each file is named after the function that draws it.
FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (deciles, rises, changes)}
