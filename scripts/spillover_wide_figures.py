"""The figures of the paper on suppliers and their customers' news (#3884), from its results.

``scripts/event_spillover_wide.py`` writes the results, and ``scripts/event_spillover.py`` those of
the first study, which Figure 1 sets beside them. ``scripts/paper_figures_extra.py`` registers each
figure, so a test draws them again and fails if a file differs from the results.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import spillover_figures as first  # noqa: E402
from figure_motion import reveal  # noqa: E402
from figure_svg import Figure, columns  # noqa: E402
from spillover_figures import BP, CYCLE, MISS, SESSIONS, SIGNED, Rows, ahead, found  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "supplier-spillovers-wide"
EARLIER = first.PAPER / "results.jsonl"
LINK = "supplier"
OLD, NEW = "c3", "c1"  # the colours of the first study and of this one
SHOWN = 15  # the customers with a bar of their own
NAMES = {"WMT": "Walmart", "AMZN": "Amazon", "AAPL": "Apple", "COR": "Cencora", "MCK": "McKesson",
         "CAH": "Cardinal Health", "AVT": "Avnet", "GOOGL": "Alphabet", "T": "AT&T",
         "MSFT": "Microsoft", "HD": "Home Depot", "F": "Ford", "ARW": "Arrow Electronics",
         "LOW": "Lowe's", "CSCO": "Cisco", "CVS": "CVS", "GM": "General Motors", "BA": "Boeing",
         "PAA": "Plains", "TGT": "Target", "COST": "Costco", "VZ": "Verizon",
         "GE": "General Electric", "XOM": "Exxon Mobil", "DELL": "Dell", "PFE": "Pfizer",
         "BBY": "Best Buy", "KR": "Kroger", "HPQ": "HP", "PEP": "PepsiCo", "EPD": "Enterprise",
         "PSX": "Phillips 66", "OXY": "Occidental", "CVX": "Chevron", "VLO": "Valero"}  # fmt: skip


def trials(lines: Rows, before: Path = EARLIER) -> str:
    """Figure 1, animated: the first study's intervals, then this study's.

    Args:
        lines: The paper's results.
        before: The first study's results.

    Returns:
        The SVG.
    """
    old = [json.loads(x) for x in before.read_text(encoding="utf-8").splitlines()]
    studies = (("S&P 100", OLD, old), ("1,000", NEW, lines))
    rows = [(group, n, name, cls, found(source, LINK, group, f"{n} sessions"))
            for group in (SIGNED, MISS) for n in SESSIONS
            for name, cls, source in studies]  # fmt: skip
    rows = [r for r in rows if "p" in r[4]]  # the first study had too few misses
    passed = sum(r[4]["found"] for r in rows if r[3] == NEW)
    wide = found(lines, LINK, SIGNED, "5 sessions")
    before_wide = found(old, LINK, SIGNED, "5 sessions")
    times = wide["events"] / before_wide["events"]
    count = sum(r[3] == NEW for r in rows)
    fig = Figure(
        [f"With {times:.0f} times the events, the intervals narrow only a little,",
         f"and {passed or 'none'} of the {count} trials passes"],
        ["The mean hedged return of a supplier after its customer's earnings news, in basis "
         "points, positive in the", "expected direction, with its 95% interval. The short grey "
         "bar is the round-trip cost"],
        "Nine rows, grouped by the customer's news and the sessions held. For unusual news, each "
        "holding period has the interval of the S&P 100 study above that of this study, which "
        "is a little narrower. For misses there is this study's interval alone.",
    )  # fmt: skip
    (panel,) = columns(fig, 1, 235, fig.body_top + 16, 22 * len(rows) + 10, (-60.0, 80.0),
                       (0.0, 1.0))  # fmt: skip
    panel.grid_x(range(-60, 81, 20), 0)
    panel.vertical(0.0, "dip")
    panel.x_title("basis points, in the expected direction")
    for k, (group, n, name, cls, row) in enumerate(rows):
        y, (low, mean, high) = panel.top + 14 + 22 * k, ahead(row)
        if n == SESSIONS[0] and (k == 0 or rows[k - 1][0] != group):
            fig.text(20, y + 4, {SIGNED: "unusual", MISS: "misses"}[group], "head")
        fig.text(panel.left - 88, y + 4, str(n), "small", "end")
        fig.text(panel.left - 6, y + 4, name, "small", "end")
        fig.marks.append(f'<g class="{"now" if cls == NEW else "then"}">')
        fig.line(panel.x(low), y, panel.x(high), y, f"line s{cls}")
        fig.dot(panel.x(mean), y, 4, f"f{cls}")
        fig.line(panel.x(row["cost"] * BP), y - 6, panel.x(row["cost"] * BP), y + 6, "dip")
        fig.marks.append("</g>")
    fig.motion = reveal("then", 5.0, CYCLE) + reveal("now", 35.0, CYCLE)
    return fig.render()


def reaction(lines: Rows) -> str:
    """Figure 2: the supplier in the session that reacts to the news, under two hedges.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    hedged = ("reaction session", "reaction session, market hedge")
    top = [ahead(found(lines, LINK, SIGNED, h))[1] for h in hedged]
    fig = Figure(
        [f"Suppliers move {top[1]:.0f} basis points with a customer's unusual news against the "
         f"market, and {top[0]:.0f}", "when their sector is hedged too"],
        ["The mean return of the supplier in the session that reacts to the news, positive in the "
         "expected direction,", "with its 95% interval. It cannot be traded"],
        "Two panels, one with the market and a sector fund hedged, and one with the market "
        "hedged alone. Each has two intervals: unusual news and misses.",
    )  # fmt: skip
    ends = [e for g in (SIGNED, MISS) for h in hedged for e in ahead(found(lines, LINK, g, h))]
    low, high = 10 * (min(0, *ends) // 10), 10 * (max(ends) // 10 + 1)
    panels = columns(fig, 2, 50, fig.body_top + 30, 230, (-0.5, 1.5), (low, high), gap=50)
    heads = ("market and sector fund hedged", "market hedged alone")
    for panel, holding, name in zip(panels, hedged, heads, strict=True):
        panel.grid_y(range(int(low), int(high) + 1, 10), 0)
        panel.horizontal(0.0, "dip")
        panel.head(name)
        for k, (group, label) in enumerate(((SIGNED, "unusual news"), (MISS, "misses"))):
            down, mean, up = ahead(found(lines, LINK, group, holding))
            cls = NEW if group == SIGNED else "c2"
            fig.line(panel.x(k), panel.y(down), panel.x(k), panel.y(up), f"line s{cls}")
            fig.dot(panel.x(k), panel.y(mean), 4, f"f{cls}")
            fig.text(panel.x(k), panel.top + panel.height + 16, label, "small", "middle")
    fig.bottom += 10
    return fig.render()


def customers(lines: Rows) -> str:
    """Figure 3: the customers with the most suppliers.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    pairs = [r for r in lines if r["sample"] == "links"]
    count = Counter(r["customer"] for r in pairs)
    best = sorted(count.items(), key=lambda item: (-item[1], item[0]))[:SHOWN]
    share = 100 * sum(n for _, n in best) / len(pairs)
    fig = Figure(
        [f"{SHOWN} customers make up {share:.0f}% of the {len(pairs)} pairs, and "
         f"{NAMES[best[0][0]]} alone has {best[0][1]} suppliers"],
        ["The suppliers outside the S&P 100 whose 10-K names the customer with a share of sales, "
         "for the customers", "whose earnings news is in the study"],
        f"One bar for each of the {SHOWN} customers with the most suppliers.",
    )  # fmt: skip
    (panel,) = columns(fig, 1, 160, fig.body_top + 8, 19 * SHOWN + 6,
                       (0.0, 5.0 * (best[0][1] // 5 + 1)), (0.0, 1.0))  # fmt: skip
    for k, (symbol, n) in enumerate(best):
        y = panel.top + 12 + 19 * k
        fig.bar(panel.left, y - 6, panel.x(n) - panel.left, 12, f"f{NEW}")
        fig.text(panel.left - 8, y + 4, NAMES.get(symbol, symbol), "small", "end")
        fig.text(panel.x(n) + 6, y + 4, str(n), "small")
    return fig.render()


FIGURES = {PAPER / "media" / f"{name}.svg": draw for name, draw in
           (("trials", trials), ("reaction", reaction), ("customers", customers))}  # fmt: skip
