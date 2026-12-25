"""Polymarket's markets as a price history, not as every trade (#1656).

A big market has too many trades to read. The 2024 presidential market has more than
500,000, and :func:`polymarket.trades` stops at :data:`web.MAX_PAGES`. The data API's
``/v2/prices-history`` gives an outcome token's price at a fixed step instead. It needs no key.
Polymarket retired the CLOB's ``/prices-history``, which this module read until December 2026:
it now answers HTTP 410 (#3183).

This dataset takes the symbols of :mod:`open_familyoffice.data.markets.polymarket`: a
market's condition id, ``series:<slug>`` or ``tag:<slug>``. A market's bars are:

- the first outcome's price (usually "Yes") at each point of the history, at the point's own
  time. That is when the price was public, so the bars need no back-fill delay. The second
  outcome's price is close to 1 minus the first, so it is not read.
- the rules at the market's start, and the payout and dispute flag at its resolution, as in
  :func:`polymarket.bars`.

A point holds a price only. It has no size and no side, so it can mark a position but can't
fill one. The contract replay (:mod:`open_familyoffice.betting.event_contracts`) does not read it.

What the data API gives, as tested on 2026-12-16 (#3183):

- A point's time is the start of its step. Its price is the price at that start, or a few
  seconds after it. It is not the price at the step's close. A test compared 24 hourly
  points of an open market with ``as_of`` at each step's start. Of the 24, 20 had the same
  price, and 4 differed by half a cent. The CLOB gave the same prices, from 2 to 46 seconds
  after the step's start. So a point is stamped at its own time, as before.
- A ``start`` inside a step changes that step's price to the first price after ``start``.
  So a read starts at a step's start (:func:`points`).
- Each answer ends with one more point, at ``end``, with ``resolution_seconds`` 0. It is the
  price at ``end``, and for an old market it is 0.0, which is wrong. It is not kept.
- ``as_of`` gives one point, the price at one time. It is not the history as it was known at
  that time, so it does not change look-ahead. It is not read.
- The API refuses a ``start`` to ``end`` span of more than 15 days. So a market is read in
  spans of :data:`SPAN`. An answer holds at most ``limit`` points (10,000 by default) and
  gives a cursor to the next page.
"""

from __future__ import annotations

import json
import urllib.parse
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from open_familyoffice.betting.prediction_series import pull
from open_familyoffice.data.markets import polymarket, web
from open_familyoffice.data.markets.kalshi import PRICE
from open_familyoffice.schedule import DAILY, HOURLY
from open_familyoffice.store.store import Bar

DATASET = "polymarket-prices"  # the dataset's registry id
HISTORY_URL = "https://data-api.polymarket.com/v2/prices-history"
# The span of one request. The API takes 15 days and refuses more (2026-12-16).
SPAN_DAYS = 14
SPAN = SPAN_DAYS * 86400  # in seconds
STEP = {DAILY: 86400, HOURLY: 3600}  # the seconds between two points, by the bars' horizon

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


def page(asset: str, first: int, last: int, step: int, read: Get) -> list[dict[str, Any]]:
    """A token's points from ``first`` to ``last``, from each page of the data API's answer.

    Args:
        asset: The CLOB token id.
        first: The earliest time, in seconds since 1970. It must be at most :data:`SPAN`
            before ``last``.
        last: The latest time, in seconds since 1970.
        step: The seconds between two points.
        read: Reads a URL as JSON.

    Returns:
        The points as the API gives them, each ``{"timestamp", "price",
        "resolution_seconds"}``, from every page.

    Raises:
        RuntimeError: There were still pages after :data:`web.MAX_PAGES`.
    """
    query: dict[str, Any] = {"token_id": asset, "start": first, "end": last,
                             "bucket_seconds": step}  # fmt: skip
    found: list[dict[str, Any]] = []
    for _ in range(web.MAX_PAGES):
        answer = read(f"{HISTORY_URL}?" + urllib.parse.urlencode(query))
        found += answer["data"]
        more = answer.get("pagination") or {}
        if not (more.get("has_more") and more.get("next_cursor")):
            return found
        query["cursor"] = more["next_cursor"]  # the API needs the other parameters too
    raise RuntimeError(web.too_many_pages(f"Polymarket {asset} price history"))


def points(asset: str, start: datetime, stop: datetime, step: int,
           read: Get) -> list[dict[str, float]]:  # fmt: skip
    """A token's price points from ``start`` to ``stop``, read one :data:`SPAN` at a time.

    Args:
        asset: The CLOB token id.
        start: The earliest time. The read starts at the start of its step, because a start
            inside a step changes that step's price.
        stop: The latest time.
        step: The seconds between two points.
        read: Reads a URL as JSON.

    Returns:
        The points, each ``{"t": seconds since 1970, "p": price}``, in time order, each time
        once. The point at the end of each answer, with ``resolution_seconds`` 0, is left out.
    """
    found: dict[int, float] = {}
    first, last = int(start.timestamp()) // step * step, int(stop.timestamp())
    while first < last:
        for point in page(asset, first, min(first + SPAN, last), step, read):
            if point["resolution_seconds"]:
                found[int(point["timestamp"])] = float(point["price"])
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
        horizon: The bars' horizon, which sets the step between two points (:data:`STEP`).
        read: Reads a URL as JSON.
        now: The time of the pull.

    Returns:
        The bars (:func:`bars`). A market with no token or no start has no prices.
    """
    asset, opened = token(market), (market or {}).get("startDate")
    found = []
    if asset is not None and opened:
        start = polymarket.since(last) or datetime.fromisoformat(opened)
        found = points(asset, start, end(market, now), STEP[horizon], read)
    return bars(market, polymarket.resolution(condition, read), found)


def fetch(symbol: str, horizon: str, last: str | None, read: Get = polymarket.get,
          root: Path | None = None, now: datetime | None = None) -> list[Bar]:  # fmt: skip
    """Pull one Polymarket market's price history, rules and payout, or each market of a series.

    Args:
        symbol: The market's condition id, or a series (:func:`polymarket.series_filter`).
        horizon: The bars' horizon, one of :data:`STEP`. A series also uses it to pick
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
        ValueError: The horizon is not one of :data:`STEP`.
    """
    if horizon not in STEP:
        raise ValueError(f"Polymarket's price history has no {horizon!r} step: use {STEP}")
    at = now or datetime.now(UTC)
    which = polymarket.series_filter(symbol, read)
    if which is None:
        return market_bars(symbol, polymarket.market(symbol, read), last, horizon, read, at)
    records = polymarket.series_markets(*which, read)
    return pull(root, DATASET, polymarket.members(records),
                lambda c, last_bar: market_bars(c, records[c], last_bar, horizon, read, at),
                horizon)  # fmt: skip
