"""Polymarket's markets as a price history, not as every trade (#1656).

A big market has too many trades to read. The 2024 presidential market has more than
500,000, and :func:`polymarket.trades` stops at :data:`web.MAX_PAGES`. The CLOB's
``/prices-history`` gives an outcome token's price at a fixed step instead. It needs no key.

This dataset takes the symbols of :mod:`open_familyoffice.polymarket`: a market's condition
id, ``series:<slug>`` or ``tag:<slug>``. A market's bars are:

- the first outcome's price (usually "Yes") at each point of the history, at the point's own
  time. That is when the price was public, so the bars need no back-fill delay. The second
  outcome's price is close to 1 minus the first, so it is not read.
- the rules at the market's start, and the payout and dispute flag at its resolution, as in
  :func:`polymarket.bars`.

A point holds a price only. It has no size and no side, so it can mark a position but can't
fill one. The contract replay (:mod:`open_familyoffice.event_contracts`) does not read it.

The CLOB refuses a ``startTs`` to ``endTs`` span of 20 days, and gives no points for
``interval=max`` at an hourly step. So a market is read in spans of :data:`SPAN`.
"""

from __future__ import annotations

import json
import urllib.parse
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from open_familyoffice import polymarket
from open_familyoffice.kalshi import PRICE
from open_familyoffice.prediction_series import pull
from open_familyoffice.schedule import DAILY, HOURLY
from open_familyoffice.store import Bar

DATASET = "polymarket-prices"  # the dataset's registry id
HISTORY_URL = "https://clob.polymarket.com/prices-history"
# The span of one request. The CLOB takes 15 days and refuses 20 (2026-12-04).
SPAN_DAYS = 14
SPAN = SPAN_DAYS * 86400  # in seconds
FIDELITY = {DAILY: 1440, HOURLY: 60}  # the minutes between two points, by the bars' horizon

Get = polymarket.Get


def token(market: dict[str, Any] | None) -> str | None:
    """The first outcome's CLOB token id, or None when the market has none.

    Args:
        market: The market's Gamma record, or None. Gamma gives ``clobTokenIds`` as a JSON
            string of a list.

    Returns:
        The token id.
    """
    ids = json.loads((market or {}).get("clobTokenIds") or "[]")
    return ids[0] if ids else None


def end(market: dict[str, Any] | None, now: datetime) -> datetime:
    """The time to read a market's prices to: its close once closed, else ``now``.

    Args:
        market: The market's Gamma record, or None.
        now: The time of the pull.

    Returns:
        The time. A close after ``now`` gives ``now``.
    """
    closed = (market or {}).get("closedTime")
    return min(datetime.fromisoformat(closed), now) if closed else now


def points(asset: str, start: datetime, stop: datetime, fidelity: int,
           read: Get) -> list[dict[str, float]]:  # fmt: skip
    """A token's price points from ``start`` to ``stop``, read one :data:`SPAN` at a time.

    Args:
        asset: The CLOB token id.
        start: The earliest time.
        stop: The latest time.
        fidelity: The minutes between two points.
        read: Reads a URL as JSON.

    Returns:
        The points, each ``{"t": seconds since 1970, "p": price}``, in time order, each time
        once.
    """
    found: dict[int, float] = {}
    first, last = int(start.timestamp()), int(stop.timestamp())
    while first < last:
        query = {"market": asset, "startTs": first, "endTs": min(first + SPAN, last),
                 "fidelity": fidelity}  # fmt: skip
        for point in read(f"{HISTORY_URL}?" + urllib.parse.urlencode(query))["history"]:
            found[int(point["t"])] = float(point["p"])
        first += SPAN
    return [{"t": t, "p": p} for t, p in sorted(found.items())]


def bars(market: dict[str, Any] | None, resolution: dict[str, Any] | None,
         found: list[dict[str, float]]) -> list[Bar]:  # fmt: skip
    """A market's bars: its prices, its rules at its start, and its payout once resolved.

    Args:
        market: The market's Gamma record, or None.
        resolution: Its resolution record, or None.
        found: Its price points (:func:`points`).

    Returns:
        The bars, in time order (:func:`polymarket.ordered`).
    """
    events = [(datetime.fromtimestamp(p["t"], UTC), {PRICE: p["p"]}) for p in found]
    return polymarket.ordered(events + polymarket.edges(market, resolution))


def market_bars(condition: str, market: dict[str, Any] | None, last: str | None, horizon: str,
                read: Get, now: datetime) -> list[Bar]:  # fmt: skip
    """A market's bars, from its Gamma record, its resolution and its price history.

    Args:
        condition: The market's condition id.
        market: Its Gamma record, or None.
        last: The time of its last bar, or None to read from its start.
        horizon: The bars' horizon, which sets the step between two points (:data:`FIDELITY`).
        read: Reads a URL as JSON.
        now: The time of the pull.

    Returns:
        The bars (:func:`bars`). A market with no token or no start has no prices.
    """
    asset, opened = token(market), (market or {}).get("startDate")
    found = []
    if asset is not None and opened:
        start = polymarket.since(last) or datetime.fromisoformat(opened)
        found = points(asset, start, end(market, now), FIDELITY[horizon], read)
    return bars(market, polymarket.resolution(condition, read), found)


def fetch(symbol: str, horizon: str, last: str | None, read: Get = polymarket.get,
          root: Path | None = None, now: datetime | None = None) -> list[Bar]:  # fmt: skip
    """Pull one Polymarket market's price history, rules and payout, or each market of a series.

    Args:
        symbol: The market's condition id, or a series (:func:`polymarket.series_filter`).
        horizon: The bars' horizon, one of :data:`FIDELITY`. A series also uses it to pick
            its markets' files.
        last: The time of the series' last bar, or None to read from the start. A series
            reads each market's own last bar instead.
        read: Reads a URL as JSON.
        root: The store's root, where a series records its markets (``fetchers.ROOTED``).
        now: The time of the pull, or None for the clock's.

    Returns:
        A market's bars (:func:`bars`), or a series' membership bars
        (:func:`prediction_series.pull`). A market of a series with no start or no end is
        left out of it.

    Raises:
        ValueError: The horizon is not one of :data:`FIDELITY`.
    """
    if horizon not in FIDELITY:
        raise ValueError(f"Polymarket's price history has no {horizon!r} step: use {FIDELITY}")
    at = now or datetime.now(UTC)
    which = polymarket.series_filter(symbol, read)
    if which is None:
        return market_bars(symbol, polymarket.market(symbol, read), last, horizon, read, at)
    records = polymarket.series_markets(*which, read)
    return pull(root, DATASET, polymarket.members(records),
                lambda c, last_bar: market_bars(c, records[c], last_bar, horizon, read, at),
                horizon)  # fmt: skip
