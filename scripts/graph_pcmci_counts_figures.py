"""The figures of the paper on the daily PCMCI discoveries of the 2013 and 2016 builds (#2754).

``scripts/graph_pcmci_counts.py`` writes the results, once for each build.
``scripts/paper_figures.py`` registers each figure here, so its test draws them again and fails
if a file differs from the results.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import reveal  # noqa: E402
from figure_svg import Figure, columns  # noqa: E402
from graph_oot_figures import _line  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "graph-pcmci-discovery-counts"
CYCLE = "10s"  # the animated figure's loop
STEP = 1000  # the step between the grid lines of the counts' figure
# Each variant of the daily run: its key, the colour class and the name in the legend.
VARIANTS = (("as-built", "c1", "as built"),
            ("without-crisis", "c2", "without Sep 2008 to Jun 2009"),
            ("normal-scores", "c3", "on normal scores (ranks)"),
            ("volatility", "neutral", "on changes over their volatility"))  # fmt: skip


def builds(lines: list[dict]) -> list[str]:
    """The build dates of the results, oldest first.

    Args:
        lines: The paper's results.

    Returns:
        The dates, such as "2007-01-01".
    """
    return sorted({x["build"] for x in lines})


def found(lines: list[dict], build: str, variant: str) -> int:
    """The daily run's discoveries at one build, under one variant.

    Args:
        lines: The paper's results.
        build: The build's date.
        variant: A key of :data:`VARIANTS`.

    Returns:
        The count.
    """
    return _line(lines, "rerun", build=build, variant=variant)["discoveries"]


def counts(lines: list[dict]) -> str:  # long-function: one animated figure, its text first
    """Figure 1, animated: the daily discoveries by build date, under each variant.

    The run as built appears first, then each variant in turn, so that each is read against it.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    dates = builds(lines)
    years = [int(b[:4]) for b in dates]
    got = {(b, v): found(lines, b, v) for b in dates for v, _, _ in VARIANTS}
    rest = [got[b, v] for b in dates for v, _, _ in VARIANTS if v != "as-built"]
    fig = Figure(
        ["Without the crisis of 2008, or on ranks or scaled changes, every build's daily run",
         f"finds {min(rest):,} to {max(rest):,} links. As built, the 2013 and 2016 runs "
         "find over 5,000"],
        ["The daily PCMCI run's discoveries (q ≤ 0.10 over the run's links) at each build "
         "date, as built and under three",
         "variants. The variants appear in turn"],
        f"A line chart with the build year from {years[0]} to {years[-1]} across and the number "
        "of discoveries up. The line of the run as built peaks at the builds of 2013 and 2016. "
        "The lines of the three variants appear one at a time, and stay low at every date.",
    )  # fmt: skip
    cap = float(STEP * (max(got.values()) // STEP + 1))
    (panel,) = columns(fig, 1, 60, fig.body_top + 30, 260, (years[0] - 1, years[-1] + 1),
                       (0.0, cap))  # fmt: skip
    panel.grid_y([float(k) for k in range(0, int(cap) + 1, STEP)], 0)
    panel.grid_x([float(y) for y in years], 0)
    styles = []
    for k, (variant, cls, _) in enumerate(VARIANTS):
        styles.append(reveal(f"v{k}", 10.0 + 70.0 * k / len(VARIANTS), CYCLE))
        fig.marks.append(f'<g class="v{k}">')
        points = [(panel.x(y), panel.y(got[b, variant])) for b, y in zip(dates, years, strict=True)]
        fig.path(points, f"line s{cls}")
        for build, (x, y) in zip(dates, points, strict=True):
            fig.dot(x, y, 3.5, f"f{cls}")
            if variant == "as-built":
                fig.text(x - 6, y - 8, f"{got[build, variant]:,}", "small", "end")
        fig.marks.append("</g>")
    fig.legend(fig.body_top + 4, [(f"f{c}", n) for _, c, n in VARIANTS])
    fig.bottom += 20
    fig.motion = "".join(styles)
    return fig.render()


def kappa(lines: list[dict]) -> str:  # long-function: one bar figure, its text first
    """Figure 2: the median variance factor of a lag-1 correlation, by build date.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    dates = builds(lines)
    got = {b: _line(lines, "panel", build=b) for b in dates}
    high = max(dates, key=lambda b: got[b]["kappa_median"])
    mid = sorted(dates, key=lambda b: got[b]["kappa_median"])[-2]  # the other fit of 2008
    low = min(got[b]["kappa_median_scores"] for b in dates)
    top = max(got[b]["kappa_median_scores"] for b in dates)
    fig = Figure(
        [f"In the fits that span 2008, the typical pair's correlation varies "
         f"{got[mid]['kappa_median']:.1f} to {got[high]['kappa_median']:.1f} times as much",
         f"as the test assumes. On normal scores, the factor is {low:.2f} to {top:.2f}"],
        ["The median over every ordered pair of the daily run's members of the factor κ, by "
         "which the variance of a lag-1",
         "correlation exceeds the 1/n of the analytic test, on the changes as built (blue bar) "
         "and on normal scores (green bar)"],
        "A bar chart with a pair of bars for each build date: the median factor on the changes "
        "as built, and on their normal scores. A grey line marks a factor of 1.",
    )  # fmt: skip
    cap = float(int(max(got[b]["kappa_median"] for b in dates)) + 1)
    (panel,) = columns(fig, 1, 60, fig.body_top + 30, 220, (0.0, float(len(dates))), (0.0, cap))
    panel.grid_y([0.5 * k for k in range(int(2 * cap) + 1)], 1)
    panel.horizontal(1.0, "dip")
    width = (panel.x(1) - panel.x(0)) * 0.36
    for k, build in enumerate(dates):
        left = panel.x(k + 0.14)
        pairs = ((got[build]["kappa_median"], "fc1"), (got[build]["kappa_median_scores"], "fc3"))
        for j, (value, fill) in enumerate(pairs):
            fig.bar(left + j * width, panel.y(0), width - 2, panel.y(value) - panel.y(0), fill)
            fig.text(left + j * width + width / 2 - 1, panel.y(value) - 4, f"{value:.2f}",
                     "small", "middle")  # fmt: skip
        fig.text(panel.x(k + 0.5), panel.y(0) + 15, build[:4], "small", "middle")
    fig.legend(fig.body_top + 4, [("fc1", "changes as built"), ("fc3", "normal scores")])
    fig.bottom += 10
    return fig.render()


# This paper's figures, by file: each file is named after the function that draws it.
FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (counts, kappa)}
