"""The figures of the paper on supplier and customer industries (#3887), from its results.

``scripts/industry_links_study.py`` writes the results. ``scripts/paper_figures_extra.py``
registers each figure, so a test draws them again and fails if a file differs.
"""

from __future__ import annotations

import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import reveal  # noqa: E402
from figure_svg import Figure, columns  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "industry-links-after-publication"
CYCLE = "9s"
SORTS = (("composite", "c1"), ("supplier", "c2"), ("customer", "c3"))
ERAS = ((1991 + 11 / 12, "first table known"), (2010 + 7 / 12, "article printed"))
STEP = 48  # the months that each frame of the animation adds
BIN, LOWEST = 1.0, -12.0  # the histogram's bins, in percent a year
Rows = Sequence[Mapping[str, Any]]


def when(month: str) -> float:
    """A month as a year with a fraction, at the month's end.

    Args:
        month: The month, as "YYYY-MM".

    Returns:
        The year.
    """
    return int(month[:4]) + int(month[5:]) / 12


def gain(lines: Rows) -> str:  # long-function: one figure, drawn in order
    """Figure 1, animated: the sum of each sort's monthly spreads since July 1963.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    # Sums instead of compounded wealth, so that equal slopes mean equal spreads in any year.
    months = [r for r in lines if r["row"] == "month"]
    xs = [when(r["month"]) for r in months]
    early = sum(r["composite"] for r in months if r["month"] < "1991-12")
    share = early / sum(r["composite"] for r in months)
    fig = Figure(
        [
            f"{share:.0%} of the composite's gain came before December 1991,",
            "when the first table was known",
        ],
        [
            "The sum of the monthly spreads since July 1963, in percent, before costs. Before the "
            "first table was",
            "known, the links look ahead",
        ],
        "Three lines from 1963 to 2026. All three rise until December 1991. The customer line "
        "goes on rising until 2010 and slowly after it. The composite line rises more slowly "
        "after 1991. The supplier line peaks in 2001 and then falls.",
    )
    fig.legend(fig.body_top + 10, [(f"f{cls}", name) for name, cls in SORTS])
    (panel,) = columns(fig, 1, 50, fig.body_top + 44, 300, (1963.0, 2034.0), (-30.0, 280.0))
    panel.grid_y([0, 50, 100, 150, 200, 250], 0)
    for year in range(1970, 2021, 10):
        fig.text(panel.x(year), panel.top + panel.height + 16, str(year), "small", "middle")
    for year, label in ERAS:
        panel.vertical(year, "dip")
        fig.text(panel.x(year) - 4, panel.top + 10, label, "small", "end")
    sums = {name: [0.0] for name, _ in SORTS}
    for row in months:
        for name, _ in SORTS:
            sums[name].append(sums[name][-1] + row[name] * 100)
    # Each step starts at the last point of the step before it, so the revealed lines join up.
    starts = range(0, len(months), STEP)
    styles = []
    for k, start in enumerate(starts):
        styles.append(reveal(f"g{k}", 80.0 * k / len(starts), CYCLE))
        fig.marks.append(f'<g class="g{k}">')
        stop = min(start + STEP, len(months))
        for name, cls in SORTS:
            points = [
                (panel.x(xs[i - 1] if i else xs[0] - 1 / 12), panel.y(sums[name][i]))
                for i in range(start, stop + 1)
            ]
            fig.path(points, f"line s{cls}")
        fig.marks.append("</g>")
    for name, _ in SORTS:
        fig.text(panel.x(xs[-1]) + 5, panel.y(sums[name][-1]) + 4, name, "small")
    fig.motion = "".join(styles)
    fig.bottom += 10
    return fig.render()


def spreads(lines: Rows) -> str:  # long-function: one figure, drawn in order
    """Figure 2: each sort's yearly spread before and after publication.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    heads = {
        "draft": "1963 to 2002, looks ahead",
        "before": "Dec 1991 to Jul 2010",
        "after": "Aug 2010 to Oct 2026",
    }
    fig = Figure(
        ["After publication, the interval of every sort crosses zero"],
        [
            "The yearly spread between the top and the bottom fifth of industries, in percent, "
            "before costs, with its",
            "95% interval",
        ],
        "Three panels of three intervals. In the replication from 1963 to 2002 all three lie "
        "above zero. Before publication only the customer sort does. After publication none does.",
    )
    # One scale for the three panels, so that the intervals can be compared across the spans.
    panels = columns(fig, 3, 50, fig.body_top + 30, 230, (-0.5, 2.5), (-6.0, 12.0), gap=34)
    for panel, (span, head) in zip(panels, heads.items(), strict=True):
        panel.grid_y([-6, -3, 0, 3, 6, 9, 12], 0, labels=span == "draft")
        panel.horizontal(0.0, "dip")
        panel.head(head)
        for k, (sort, cls) in enumerate(SORTS):
            row = next(
                r
                for r in lines
                if r["row"] == "spread"
                and r["span"] == span
                and r["version"] == "main"
                and r["sort"] == sort
            )
            x = panel.x(k)
            fig.line(x, panel.y(row["low"] * 100), x, panel.y(row["high"] * 100), f"line s{cls}")
            fig.dot(x, panel.y(row["mean"] * 100), 4, f"f{cls}")
            fig.text(
                x + 8,
                panel.y(row["mean"] * 100) + 4,
                f"{row['mean'] * 100:.1f}".replace("-", "−"),
                "small",
            )
            fig.text(x, panel.top + panel.height + 16, sort, "small", "middle")
    fig.bottom += 10
    return fig.render()


def null(lines: Rows) -> str:
    """Figure 3: the composite spread among 2,000 random relabellings of the links.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    found = {r["span"]: r for r in lines if r["row"] == "null"}
    share = f"{found['after']['beaten']:.0%}"
    fig = Figure(
        [
            f"After publication, the true links beat {share} of random ones,",
            "short of the 95% that the rule asks",
        ],
        [
            "How many of 2,000 random relabellings give each yearly composite spread, in percent. "
            "The line is the",
            "spread with the true links",
        ],
        "Two histograms centred just below zero. The line of the true links lies in the right "
        "tail before publication, and closer to the middle after it.",
    )
    heads = {"before": "Dec 1991 to Jul 2010", "after": "Aug 2010 to Oct 2026"}
    # Both panels share their scales, so the shift of the true links' line is the finding.
    panels = columns(fig, 2, 50, fig.body_top + 30, 200, (-8.0, 8.0), (0.0, 450.0), gap=50)
    for panel, (span, head) in zip(panels, heads.items(), strict=True):
        row = found[span]
        panel.grid_y([0, 150, 300, 450], 0)
        panel.grid_x([-8, -4, 0, 4, 8], 0)
        panel.head(head)
        for i, count in enumerate(row["counts"]):
            left = LOWEST + BIN * i
            if count:
                fig.bar(
                    panel.x(left) + 0.5,
                    panel.y(0.0),
                    panel.x(BIN) - panel.x(0.0) - 1,
                    panel.y(count) - panel.y(0.0),
                    "fneutral",
                )
        panel.vertical(row["real"] * 100, "line sc1")
        fig.text(
            panel.x(row["real"] * 100) + 5, panel.top + 12, f"{row['real'] * 100:.1f}%", "small"
        )
    fig.bottom += 10
    return fig.render()


FIGURES = {PAPER / "media" / f"{draw.__name__}.svg": draw for draw in (gain, spreads, null)}
