"""The hour at which each daily series' value is struck, and the graph edges that it makes (#3882).

The graph lines daily series up by date, but two series of one date can close at different hours.
A US stock closes at 16:00 in New York. A copper future's daily close is taken at 13:00. So
the stock's change on Monday holds three hours of news. The future's change takes them in on
Tuesday. The stock then "predicts" the future at a lag of one day, with nothing to trade. The
future had moved before the stock's close was known.

:func:`overlaps` says whether a pair has that problem: the source's value of a day is struck later
than the target's. ``graph.Edge.clock`` applies it to an edge, and an edge with it isn't usable.

The hours are in New York time, with their fractions, so 13.5 is 13:30:

- **Futures** (:data:`FUTURES`) are measured from Yahoo's hourly bars, by
  ``scripts/graph_clock_measure.py`` on 2026-12-24. The hour is the one whose hour-to-hour returns
  agree best with the daily returns. When the next hour agrees within 0.01 in rank correlation,
  the close is between the two, and the midpoint is kept. Only the day session's hours count.
- **Currency pairs and coins** close at 00:00 UTC, 19:00 or 20:00 in New York (``yahoo_fx.py``).
  From August 2010, a pair has no bar dated Friday (#2314). So on a Friday the graph reads the
  close of Thursday evening, :data:`EARLY`, and a pair overlaps with a stock in both directions.
- **US stocks and funds** close at 16:00.
- **FRED's series** (:data:`FRED`) have the time that their publisher gives. A series whose
  publisher gives none has no hour here, so its edges are never marked, and the build can't vouch
  for them.
"""

from __future__ import annotations

from collections.abc import Mapping

STOCK = 16.0  # the regular close of US stocks and funds
EVENING = 20.0  # 00:00 UTC in summer, the close of a currency pair or a coin. 19:00 in winter.
EARLY = EVENING - 24  # the evening before: what a currency pair's Friday reading holds
PAIR, COIN, FUTURE = "=X", "-USD", "=F"  # the ends of Yahoo's symbols of each kind
WEEK = 5  # the weekdays of the graph's daily grid
YAHOO = "yahoo-finance/"  # the start of a Yahoo member's key

# Each continuous future's daily close, by Yahoo's symbol. A test fails on a registered future
# with no hour, so none joins the graph with a guessed one.
FUTURES: Mapping[str, float] = {
    "CC=F": 12.0,
    "SB=F": 13.0, "KC=F": 13.0, "HG=F": 13.0, "PL=F": 13.0,
    "SI=F": 13.5, "GC=F": 13.5, "MGC=F": 13.5,
    "HE=F": 14.0, "LE=F": 14.0,
    "CL=F": 14.5, "HO=F": 14.5, "NG=F": 14.5, "ZC=F": 14.5,
    "6E=F": 15.0, "CT=F": 15.0, "ZB=F": 15.0, "ZN=F": 15.0, "ZS=F": 15.0, "ZW=F": 15.0,
    # CME settled these at 16:15 until 26 October 2020, and at 16:00 since. The earlier hour is
    # kept, because it holds for most of each fit. The hourly bars show only the later one.
    "ES=F": 16.25, "NQ=F": 16.25,
}  # fmt: skip
# Yahoo's two index series, measured in the same way: the 13-week bill yield and the dollar index.
INDEXES: Mapping[str, float] = {"^IRX": 15.0, "DX-Y.NYB": 15.0}

YIELD = 15.5  # the Treasury's quotes for its yield curves, "at or near 3:30 PM"
VIX = 16.25  # Cboe calculates the index, and its three-month one, to 4:15 p.m.
NOON = 12.0  # the H.10 release's noon buying rates in New York
# Each daily FRED series whose publisher states its time. The others have no hour.
FRED: Mapping[str, float] = {
    **{s: YIELD for s in ("DGS1MO", "DGS3MO", "DGS1", "DGS2", "DGS3", "DGS5", "DGS10",
                          "T10Y2Y", "T10Y3M")},
    **{f"DEX{c}": NOON for c in ("BZUS", "CAUS", "DNUS", "JPUS", "NOUS", "SDUS", "SZUS",
                                 "USAL", "USEU", "USNZ", "USUK")},
    "VIXCLS": VIX, "VXVCLS": VIX,
}  # fmt: skip


def hours(key: str) -> tuple[float, ...] | None:
    """The New York hour of the close that the graph reads on each weekday, Monday first.

    Args:
        key: A daily member's key, such as "yahoo-finance/HG=F".

    Returns:
        Five hours. An hour below 0 is on the evening before. None when the hour isn't known.

    Examples:
        >>> hours("yahoo-finance/HG=F")
        (13.0, 13.0, 13.0, 13.0, 13.0)
        >>> hours("yahoo-finance/EURUSD=X")
        (20.0, 20.0, 20.0, 20.0, -4.0)
        >>> hours("fred/DCOILWTICO") is None
        True
    """
    symbol = key.partition("/")[2]  # pragma: no mutate, equivalent: these symbols have no "/"
    if not key.startswith(YAHOO):
        found = FRED.get(symbol)
    elif symbol.endswith(PAIR):
        return (EVENING,) * (WEEK - 1) + (EARLY,)
    elif symbol.endswith(COIN):
        found = EVENING
    elif symbol.endswith(FUTURE):
        found = FUTURES.get(symbol)
    else:
        found = INDEXES.get(symbol, STOCK)
    return None if found is None else (found,) * WEEK


def overlaps(source: str, target: str) -> bool | None:
    """Whether a daily source's value is struck later than its target's, on any weekday.

    Then the source's change of a day and the target's change of the next day share the time
    between the two closes. So the source predicts the target with nothing to trade.

    Args:
        source: The source's key.
        target: The target's key.

    Returns:
        True or False, or None when the hour of either isn't known.

    Examples:
        >>> overlaps("yahoo-finance/FCX", "yahoo-finance/HG=F")
        True
        >>> overlaps("yahoo-finance/HG=F", "yahoo-finance/FCX")
        False
        >>> overlaps("yahoo-finance/EURUSD=X", "yahoo-finance/SPY")
        True
        >>> overlaps("yahoo-finance/SPY", "yahoo-finance/EURUSD=X")
        True
    """
    a, b = hours(source), hours(target)
    if a is None or b is None:
        return None
    return any(x > y for x, y in zip(a, b, strict=True))  # pragma: no mutate, equal lengths
