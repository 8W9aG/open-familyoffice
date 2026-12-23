"""The figures of the paper on earnings news and linked companies (#3734), from its results.

``scripts/event_spillover.py`` writes the results. ``scripts/paper_figures_extra.py`` registers
each figure, so a test draws them again and fails if a file differs from the results.
"""

from __future__ import annotations

import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import reveal  # noqa: E402
from figure_svg import Figure, columns  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "event-spillovers-sp100"
CYCLE = "10s"  # the animated figure's loop
BP = 1e4
LINKS = (("supplier", "c1"), ("customer", "c2"), ("competitor", "c3"), ("most alike", "neutral"))
SIGNED, MISS = "better less worse", "miss"
NAMES = {SIGNED: "unusual news, signed", MISS: "misses"}
SESSIONS = (1, 3, 5)
ROW = 15  # the pixels of one trial
YEARS = (2008, 2026)  # the first and last filing years of the timeline
Rows = Sequence[Mapping[str, Any]]


def found(lines: Rows, link: str, group: str, holding: str) -> Mapping[str, Any]:
    """The study's row of one link, group and holding.

    Args:
        lines: The paper's results.
        link: The link.
        group: The source's group.
        holding: The holding's name.

    Returns:
        The row.
    """
    return next(r for r in lines if r["sample"] == "study" and r["type"] == f"{link}: {group}"
                and r["holding"] == holding)  # fmt: skip


def ahead(row: Mapping[str, Any]) -> tuple[float, float, float]:
    """A row's mean and interval in basis points, positive in the expected direction.

    Args:
        row: The row.

    Returns:
        The low end, the mean and the high end.
    """
    ends = sorted(row["expected"] * row[k] * BP for k in ("low", "high"))
    return ends[0], row["expected"] * row["mean"] * BP, ends[1]


def trials(lines: list[dict]) -> str:
    """Figure 1, animated: every tested trial's mean and interval, with its cost.

    The trials appear link by link.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    every = [(link, cls, group, n, found(lines, link, group, f"{n} sessions"))
             for link, cls in LINKS for group in (SIGNED, MISS) for n in SESSIONS]  # fmt: skip
    rows = [x for x in every if "p" in x[4]]  # a pair with too few events has no test
    passed = sum(r["found"] for *_, r in rows)
    fig = Figure(
        [f"{passed or 'None'} of the {len(rows)} trials passes: no drift is found in the companies "
         "linked to", "another company's earnings news"],
        ["The mean hedged return of the linked company, in basis points, positive in the "
         "expected direction, with its",
         "95% interval. The short grey bar is the round-trip cost"],
        "One row for each trial, grouped by supplier, customer, competitor and most alike. Every "
        "interval crosses zero. The intervals of suppliers and customers are wide, and those of "
        "the most alike companies are narrow.",
    )  # fmt: skip
    (panel,) = columns(fig, 1, 235, fig.body_top + 16, ROW * len(rows) + 10, (-60.0, 60.0),
                       (0.0, 1.0))  # fmt: skip
    panel.grid_x([-60, -40, -20, 0, 20, 40, 60], 0)
    panel.vertical(0.0, "dip")
    panel.x_title("basis points, in the expected direction")
    styles = []
    for k, (link, cls, group, n, row) in enumerate(rows):
        y, (low, mean, high) = panel.top + 12 + ROW * k, ahead(row)
        name = f"t{link.split()[0]}"
        if k == 0 or rows[k - 1][0] != link:
            styles.append(reveal(name, 8.0 + 20.0 * [x for x, _ in LINKS].index(link), CYCLE))
            fig.text(20, y + 4, link, "head")
        fig.marks.append(f'<g class="{name}">')
        fig.line(panel.x(low), y, panel.x(high), y, f"line s{cls}")
        fig.dot(panel.x(mean), y, 4, f"f{cls}")
        fig.line(panel.x(row["cost"] * BP), y - 5, panel.x(row["cost"] * BP), y + 5, "dip")
        fig.marks.append("</g>")
        if n == SESSIONS[0]:
            fig.text(110, y + 4, NAMES[group], "small")
        fig.text(panel.left - 6, y + 4, str(n), "small", "end")
    fig.motion = "".join(styles)
    return fig.render()


def reaction(lines: list[dict]) -> str:
    """Figure 2: the linked company in the session that reacts to the news, under two hedges.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    kinds = [*LINKS, ("no link", "neutral")]
    hedged = ("reaction session", "reaction session, market hedge")
    top = ahead(found(lines, "supplier", SIGNED, hedged[1]))[1]
    fig = Figure(
        [f"When the news comes out, suppliers move {top:.0f} basis points with it against the "
         "market,", "and the other linked companies hardly move"],
        ["The mean return of the linked company in the session that reacts to unusual news, "
         "signed by the news,", "with its 95% interval. It cannot be traded"],
        "Two panels, one with the market and a sector fund hedged, and one with the market "
        "hedged alone. Each has five intervals: supplier, customer, competitor, most alike and "
        "no link. Only the supplier's mean in the second panel stands clearly above zero, and "
        "its interval just reaches zero.",
    )  # fmt: skip
    panels = columns(fig, 2, 50, fig.body_top + 30, 230, (-0.5, len(kinds) - 0.5),
                     (-30.0, 45.0), gap=50)  # fmt: skip
    heads = ("market and sector fund hedged", "market hedged alone")
    for panel, holding, name in zip(panels, hedged, heads, strict=True):
        panel.grid_y([-30, -15, 0, 15, 30, 45], 0)
        panel.horizontal(0.0, "dip")
        panel.head(name)
        for k, (link, cls) in enumerate(kinds):
            low, mean, high = ahead(found(lines, link, SIGNED, holding))
            fig.line(panel.x(k), panel.y(low), panel.x(k), panel.y(high), f"line s{cls}")
            fig.dot(panel.x(k), panel.y(mean), 4, f"f{cls}")
            fig.text(panel.x(k), panel.top + panel.height + 16, link, "small", "middle")
    fig.bottom += 10
    return fig.render()


def customers(lines: list[dict]) -> str:
    """Figure 3: the years in which each supplier's 10-K names each customer.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    pairs = sorted((r for r in lines if r["sample"] == "links"),
                   key=lambda r: (r["customer"], r["first"], r["supplier"]))  # fmt: skip
    large = max({r["customer"] for r in pairs},
                key=lambda c: sum(r["customer"] == c for r in pairs))  # fmt: skip
    count = sum(r["customer"] == large for r in pairs)
    named = {"WMT": "Walmart"}.get(large, large)
    fig = Figure(
        [f"{count} of the {len(pairs)} pairs of a supplier and a customer have {named} as the "
         "customer"],
        ["The span from the first to the last 10-K of a supplier that names the customer with a "
         "share of its sales.", "Some years between the two can lack the name"],
        f"One bar for each of {len(pairs)} pairs, sorted by customer, over the filing years "
        "2008 to 2026.",
    )  # fmt: skip
    (panel,) = columns(fig, 1, 150, fig.body_top + 12, 13 * len(pairs) + 6,
                       (YEARS[0], YEARS[1] + 1), (0.0, 1.0))  # fmt: skip
    for year in range(YEARS[0], YEARS[1] + 1, 3):
        panel.vertical(year, "grid")
        fig.text(panel.x(year), panel.top + panel.height + 14, str(year), "small", "middle")
    for k, row in enumerate(pairs):
        y = panel.top + 9 + 13 * k
        first = max(int(row["first"]), YEARS[0])
        left, right = panel.x(first), panel.x(int(row["last"]) + 1)
        fig.bar(left, y - 4, right - left - 1, 8, "fc1" if row["customer"] == large else "fc3")
        label = f"{row['supplier'].split('.')[0]} to {row['customer']}"
        fig.text(panel.left - 8, y + 4, label, "small", "end")
    return fig.render()


FIGURES = {PAPER / "media" / f"{draw.__name__}.svg": draw
           for draw in (trials, reaction, customers)}  # fmt: skip
