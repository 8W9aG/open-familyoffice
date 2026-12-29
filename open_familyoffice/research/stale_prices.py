"""The daily series whose price is known to be stale, and the graph edges that it makes (#4112).

A bond that trades seldom keeps an old price. A value struck from such prices takes in the
stock market's move of one day over the next days. Then every series that moves with stocks
"predicts" it, with nothing to trade. ``closes.py`` compares the hours of two closes, and doesn't
see this, because the value has the right hour and an old price.

:func:`stale` says whether an edge has that problem. ``graph.Edge.stale_price`` applies it, and an
edge with it isn't usable. Only the target counts: an old price in the source gives it no lead.

``scripts/graph_stale_measure.py`` finds the series, and holds the rule. On 2026-12-26 it measured
286 daily members, and two passed:

- ``VWEHX`` is a mutual fund of high-yield bonds. Its value is a net asset value, not a trade.
- ``BAA10Y`` is the yield of Baa corporate bonds less the ten-year Treasury yield.

No fund that trades on an exchange passed, including those with days of no trade.

A later mutual fund joins the list with no measurement, because its value has the same problem:
the funds of catastrophe bonds and of convertible bonds (#4813).
"""

from __future__ import annotations

STALE = frozenset({"yahoo-finance/VWEHX", "fred/BAA10Y",
                   *(f"yahoo-finance/{fund}" for fund in ("SHRIX", "CBYYX", "CMNIX", "ARBIX")),
                   })  # fmt: skip  # the members' keys

# The frequencies that the delay reaches. Each series still answers the stock market one week
# late in at least two of the script's three windows. Over a month or more, days are a small part.
REACH = ("weekly", "daily")


def stale(target: str, frequency: str) -> bool:
    """Whether a stale price of the target can make an edge.

    Args:
        target: The target's key, such as "yahoo-finance/VWEHX".
        frequency: The edge's frequency.

    Returns:
        True for a series of :data:`STALE` at a frequency of :data:`REACH`. The lag doesn't
        matter, because the delay lasts for several days.

    Examples:
        >>> stale("yahoo-finance/VWEHX", "daily"), stale("yahoo-finance/VWEHX", "monthly")
        (True, False)
        >>> stale("yahoo-finance/HYG", "daily")
        False
    """
    return target in STALE and frequency in REACH
