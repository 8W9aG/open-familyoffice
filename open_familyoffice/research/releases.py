"""How long after its period each slower FRED series is released, and the edges it marks (#4111).

The graph reads a weekly, monthly or quarterly FRED value on the last date of its period, not at
its release (``graphs._end``). So a lag in publication makes no edge. But an edge then doesn't
say what a strategy could know. Consumer prices of December are released in mid-January. At a lag
of one month, they are tested against January's return, and part of January has passed by then.

:func:`late` says whether an edge has that problem. ``graph.Edge.late`` applies it, and an edge
with it isn't usable. ``papers/graph-edges-draw/`` refits monthly edges with their source one more
month back. They did not clearly beat like edges that were not discoveries.

FRED's daily series are not here. ``closes.py`` compares the hours of their values.
"""

from __future__ import annotations

from collections.abc import Mapping

FRED = "fred/"  # the start of a FRED member's key

# The median days from the date on which the graph reads a value to its release, since 2015.
# scripts/graph_release_measure.py measured them on 2026-12-26. A number below 0 is a release
# before that date. A test fails on a slower FRED member with no delay, so none joins the graph
# with a guessed one.
DELAYS: Mapping[str, float] = {
    # Weekly. The graph reads a week on its Sunday.
    "CCSA": 11.0, "FINCP": -3.0, "GASREGW": -6.0, "ICSA": 4.0, "NFCI": 3.0, "TREAST": -3.0,
    "WSHOMCB": -3.0,
    "NFCINONFINLEVERAGE": 3.0,  # the same release as NFCI, measured on 2027-01-02
    # Monthly.
    "ADPMNUSNERSA": 3.0, "CP0000EZ19M086NEST": 17.0, "CPIAUCSL": 12.5, "FEDFUNDS": 1.0,
    "IPN213111S": 16.0,  # the same release as INDPRO
    "INDPRO": 16.0, "M2SL": 16.0, "PAYEMS": 5.0, "PCEC96": 29.0, "RRSFS": 16.0,
    "TRFVOLUSM227NFWA": 39.0, "UNRATE": 5.0,
    "IR3TIB01AUM156N": 11.0, "IR3TIB01CAM156N": 12.0, "IR3TIB01CHM156N": 15.0,
    "IR3TIB01DKM156N": 12.0, "IR3TIB01EZM156N": 15.0, "IR3TIB01GBM156N": 11.0,
    "IR3TIB01JPM156N": 41.0, "IR3TIB01NOM156N": 13.0, "IR3TIB01NZM156N": 11.0,
    "IR3TIB01SEM156N": 13.0, "IR3TIB01USM156N": 13.0,
    **{f"RB{c}BIS": 18.0 for c in ("AU", "CA", "CH", "GB", "JP", "NZ", "XM")},  # 2026-12-31 (#5079)
    # Quarterly. The survey of bank lending and the first GDP nowcast come out in the quarter.
    "DRTSCILM": -56.0, "GDP": 28.0, "GDPC1": 28.0, "GDPNOW": -61.0,
}  # fmt: skip
# The days of the shortest period of each slower frequency: February, and a first quarter.
DAYS: Mapping[str, int] = {"weekly": 7, "monthly": 28, "quarterly": 90}


def late(source: str, frequency: str, lag: int) -> bool:
    """Whether a source's value is released after the target's period has started.

    The value at a lag of one period is read on the last date before the target's period. Each
    further period gives the release that much more time. A weekly series keeps its weekly delay
    at a slower frequency. Measured there, each median moves by at most 3 days, and none changes
    its sign.

    Args:
        source: The source's key, such as "fred/CPIAUCSL".
        frequency: The edge's frequency.
        lag: The periods from the source's value to the target's.

    Returns:
        True for a late release. False for a release in time, for a source with no delay here,
        and at a daily frequency, which no slower series has.

    Examples:
        >>> late("fred/CPIAUCSL", "monthly", 1), late("fred/CPIAUCSL", "monthly", 2)
        (True, False)
        >>> late("fred/IR3TIB01JPM156N", "monthly", 2)
        True
        >>> late("fred/DRTSCILM", "quarterly", 1)
        False
    """
    if not source.startswith(FRED) or frequency not in DAYS:
        return False
    return DELAYS.get(source.removeprefix(FRED), 0.0) > (lag - 1) * DAYS[frequency]
