"""Polymarket's trades and resolutions, as known at each time (#686).

Polymarket's Data API needs no key. Its ``/v2/trades`` serves a fixed three-year window,
newest first, and ``/v2/resolutions`` gives a market's outcome. The rules are the market's
description, from the Gamma API. There is no historical order book. Full history beyond
three years needs an on-chain indexer.

A symbol is a market's condition id, or a series of markets (#1495). ``series:<slug>`` is one
of Gamma's series, such as ``series:btc-up-or-down-daily``. ``tag:<slug>`` is every event with
a tag, such as ``tag:us-elections``. A series' pull lists its events, closed and open,
and records each market's bars as its own series
(:mod:`open_familyoffice.betting.prediction_series`).
Gamma serves an events page of over 50 only compressed, so :func:`get` asks for gzip. A
market's bars are:

- each trade, at its own time. It holds the price of the outcome traded, the shares, a flag
  for a buy, and the outcome's index (0 is usually "Yes").
- the resolution, at its resolution time or its last update, not the market's close. It
  holds the first outcome's payout (1, 0, or 0.5 for a 50/50), and a flag for a dispute.
- the on-chain UMA outcome proposal, at its proposal time when available (#5146).
- the rules, at the market's start: a hash of the description, so an edit is a vintage.
"""

from __future__ import annotations

import json
import urllib.parse
import urllib.request
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from open_familyoffice.betting.prediction_series import Listed, patient, pull
from open_familyoffice.data.markets import web
from open_familyoffice.data.markets.kalshi import (
    OVERLAP,
    PAYOUT,
    PRICE,
    RULES,
    SIZE,
    rules_hash,
)
from open_familyoffice.data.markets.prediction import uma as polymarket_uma
from open_familyoffice.store.store import Bar

DATASET = "polymarket"  # the dataset's registry id
DATA_URL = "https://data-api.polymarket.com/v2"
GAMMA_URL = "https://gamma-api.polymarket.com/markets"
EVENTS_URL = "https://gamma-api.polymarket.com/events/keyset"  # pages by a cursor
SERIES_URL = "https://gamma-api.polymarket.com/series"
SERIES = {"series": "series_id", "tag": "tag_slug"}  # each kind of series, and its events' filter
EVENTS_PAGE = 500  # the events a page asks for
GZIP = b"\x1f\x8b"  # the first two bytes of a gzip stream
SCALE = 10**18  # a resolution's price is the payout in units of 10^-18
BUY, OUTCOME, DISPUTED = "buy", "outcome", "disputed"
PROPOSED = polymarket_uma.PROPOSED  # the bar field for an on-chain UMA proposal (#5146)
# The share of a matched trade that the contract replay takes to revert on-chain (#1752). It is
# the worst daily rate in Shen et al. (2026), arXiv 2606.16852: reverts "peaked at 8.5% of all
# settlements". The paper gives no rate over its whole sample, so the worst day stands in for
# one until the review in #1490 gives a rate.
REVERT_HAIRCUT = 0.085

Get = Callable[[str], Any]  # reads one URL as JSON


def _once(url: str) -> Any:
    """One of Polymarket's JSON documents, read once, and decompressed when it is gzip.

    Args:
        url: The URL.

    Returns:
        The parsed JSON.
    """
    # urllib normalises a header's case, so the names' case is equivalent.
    headers = {"User-Agent": web.AGENT, "Accept-Encoding": "gzip"}  # pragma: no mutate, equivalent
    request = urllib.request.Request(url, headers=headers)  # noqa: S310 (a fixed https URL)
    with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310 (a fixed https URL)
        raw = web.read(response, url)
    return json.loads(web.gunzip(raw, url, web.MAX_BYTES) if raw[:2] == GZIP else raw)


get = patient(_once)  # one of Polymarket's JSON documents, tried again after a 429


def trades(condition: str, since: datetime | None, read: Get, *,
           taker_only: bool = True) -> list[dict[str, Any]]:  # fmt: skip
    """A market's trades, newest first, back to ``since`` or to the window's start.

    Args:
        condition: The market's condition id.
        since: The earliest time to keep, or None for all.
        read: Reads a URL as JSON.
        taker_only: True gives each fill once, on its taker's side, as the API does by
            default. False also gives each fill's maker rows, each with the maker's own
            wallet and side (#3408).

    Returns:
        The trades.

    Raises:
        RuntimeError: There were still pages after :data:`web.MAX_PAGES`.
    """
    floor = since.timestamp() if since else float("-inf")  # pragma: no mutate, equivalent: "-INF"
    query: dict[str, Any] = {"condition": condition, "limit": 500}
    if taker_only is False:
        query["taker_only"] = "false"
    found: list[dict[str, Any]] = []
    for _ in range(web.MAX_PAGES):
        page = read(f"{DATA_URL}/trades?" + urllib.parse.urlencode(query))
        found += [t for t in page["data"] if t["timestamp"] >= floor]
        more = page.get("pagination", {})
        if not more.get("has_more") or any(t["timestamp"] < floor for t in page["data"]):
            return found
        query["cursor"] = more["next_cursor"]
    raise RuntimeError(web.too_many_pages(f"Polymarket {condition} trades"))


def _at(when: float | str) -> datetime:
    """A time from the API: seconds since 1970, as a number or as digits, or an ISO 8601 time.

    The resolutions give their last update in either form.

    Args:
        when: The time.

    Returns:
        It. A time with no zone, such as a bare date, is in UTC.
    """
    if isinstance(when, str) and not when.isdigit():
        found = datetime.fromisoformat(when)
        return found if found.tzinfo else found.replace(tzinfo=UTC)
    return datetime.fromtimestamp(float(when), UTC)


def payout(resolution: dict[str, Any]) -> float:
    """The first outcome's payout from a resolution, in either of the API's two forms.

    A market that UMA resolves gives ``price``, the payout in units of 10^-18. A market with
    a reported result, such as Chainlink's up-or-down markets, gives ``payouts``, one share
    for each outcome.

    Args:
        resolution: The resolution record.

    Returns:
        The payout of the first outcome: 1, 0, or a fraction such as 0.5 for a 50/50.
    """
    if "payouts" in resolution:
        shares = [float(x) for x in resolution["payouts"]]
        return shares[0] / sum(shares) if sum(shares) else 0.0
    return int(resolution["price"]) / SCALE


def trade_values(trade: dict[str, Any]) -> dict[str, float]:
    """A trade's values: the price of the outcome traded, the shares, a buy flag and the outcome.

    Args:
        trade: One trade from ``/v2/trades``.

    Returns:
        The values of its bar.
    """
    return {PRICE: float(trade["price"]), SIZE: float(trade["size"]),
            BUY: float(trade["side"] == "BUY"), OUTCOME: float(trade["outcome_index"])}  # fmt: skip


Values = Callable[[dict[str, Any]], dict[str, float]]  # a trade's values, such as trade_values
# Lists a market's trades from a time, such as trades. The maker rows have their own (#3408).
Lister = Callable[[str, datetime | None, Get], list[dict[str, Any]]]
# Looks up a market's UMA proposal time from its resolution record (#5146).
ProposalLookup = Callable[[dict[str, Any] | None], datetime | None]


def bars(market: dict[str, Any] | None, resolution: dict[str, Any] | None,
         found: list[dict[str, Any]], values: Values = trade_values,
         proposed: datetime | None = None) -> list[Bar]:  # fmt: skip
    """A market's bars: its trades, its rules, its UMA proposal and its resolution.

    Args:
        market: The market's Gamma record, or None.
        resolution: Its resolution record, or None.
        found: Its trades.
        values: A trade's values. The ``polymarket-wallets`` dataset adds the taker's wallet.
        proposed: When UMA first proposed the outcome on-chain, or None.

    Returns:
        The bars, in time order. Two at one time are a microsecond apart.
    """
    events = [(_at(t["timestamp"]), values(t)) for t in found]
    return ordered(events + edges(market, resolution, proposed))


Event = tuple[datetime, dict[str, float]]  # a bar's time and values, before ordering


def edges(market: dict[str, Any] | None, resolution: dict[str, Any] | None,
          proposed: datetime | None = None) -> list[Event]:  # fmt: skip
    """A market's rules, UMA proposal and payout, each at its own time.

    Args:
        market: The market's Gamma record, or None.
        resolution: Its resolution record, or None.
        proposed: When UMA first proposed the outcome on-chain, or None.

    Returns:
        The events, each a time and its values. There is none for a market with no start, or
        for a resolution that is not "resolved".
    """
    events = []
    if market is not None and market.get("startDate"):
        events.append((datetime.fromisoformat(market["startDate"]),
                       {RULES: rules_hash(market.get("description") or "")}))  # fmt: skip
    if proposed is not None:
        events.append((proposed, {PROPOSED: 1.0}))
    if resolution is not None and resolution.get("status") == "resolved":
        when = resolution.get("resolved_at") or resolution["last_update_timestamp"]
        events.append((_at(when), {PAYOUT: payout(resolution),
                                   DISPUTED: float(bool(resolution["was_disputed"]))}))  # fmt: skip
    return events


def ordered(events: list[Event]) -> list[Bar]:
    """Events as bars, in time order. Two at one time are made a microsecond apart.

    Args:
        events: Each event's time and values.

    Returns:
        The bars.
    """
    kept: dict[datetime, dict[str, float]] = {}
    for when, values in sorted(events, key=lambda e: e[0]):
        while when in kept:
            when += timedelta(microseconds=1)
        kept[when] = values
    return [Bar(when.isoformat(), values) for when, values in kept.items()]


def since(last: str | None) -> datetime | None:
    """The time to read trades from: :data:`OVERLAP` before the last bar, or None for all.

    Args:
        last: The time of the series' last bar, or None.

    Returns:
        The time.
    """
    return datetime.fromisoformat(last) - OVERLAP if last else None


def _market_bars(condition: str, market: dict[str, Any] | None, last: str | None,
                 read: Get, values: Values = trade_values,
                 listed: Lister = trades,
                 lookup: ProposalLookup = polymarket_uma.proposal_time) -> list[Bar]:  # fmt: skip
    """A market's bars, from its Gamma record, its resolution and its trades.

    Args:
        condition: The market's condition id.
        market: Its Gamma record, or None.
        last: The time of its last bar, or None for the whole window.
        read: Reads a URL as JSON.
        values: A trade's values (:func:`bars`).
        listed: Lists the market's trades (:data:`Lister`).
        lookup: Looks up the market's UMA proposal time (:data:`ProposalLookup`).

    Returns:
        The bars (:func:`bars`).
    """
    found = resolution(condition, read)
    return bars(market, found, listed(condition, since(last), read), values, lookup(found))


def resolution(condition: str, read: Get) -> dict[str, Any] | None:
    """A market's resolution record, or None when the Data API has none.

    Args:
        condition: The market's condition id.
        read: Reads a URL as JSON.

    Returns:
        The first record.
    """
    found = read(f"{DATA_URL}/resolutions?condition={urllib.parse.quote(condition)}")["data"]
    return found[0] if found else None


def series_filter(symbol: str, read: Get) -> tuple[str, str] | None:
    """The events filter of a series' symbol, or None for a market's condition id.

    Args:
        symbol: ``series:<slug>``, ``tag:<slug>``, or a condition id.
        read: Reads a URL as JSON.

    Returns:
        The filter's name and value, such as ("tag_slug", "us-elections"). A series' slug is
        read as its id, as the events filter takes only the id.

    Raises:
        ValueError: Gamma has no series with the slug.
    """
    kind, colon, slug = symbol.partition(":")
    if not colon or kind not in SERIES:
        return None
    if kind == "tag":
        return SERIES[kind], slug
    found = read(f"{SERIES_URL}?slug={urllib.parse.quote(slug)}")
    if not found:
        raise ValueError(f"Polymarket has no series {slug!r}")
    return SERIES[kind], str(found[0]["id"])


def series_markets(name: str, value: str, read: Get,
                   only_open: bool = False) -> dict[str, dict[str, Any]]:  # fmt: skip
    """Every market of a series' events, closed and open, each once, by its condition id.

    Args:
        name: The events filter, such as "tag_slug".
        value: Its value.
        read: Reads a URL as JSON.
        only_open: Whether to list only the events that are not closed.

    Returns:
        Each market's Gamma record, with its event's start and end where it has none. A
        market with no condition id is left out.

    Raises:
        RuntimeError: There were still pages after :data:`web.MAX_PAGES`.
    """
    found: dict[str, dict[str, Any]] = {}
    for closed in ("false",) if only_open else ("true", "false"):
        query = {name: value, "limit": EVENTS_PAGE, "closed": closed}
        for _ in range(web.MAX_PAGES):
            page = read(f"{EVENTS_URL}?" + urllib.parse.urlencode(query))
            for event in page["events"]:
                # Gamma can list a market before it is on chain. Such a market has no
                # condition id. The Data API refuses a query with no id, so skip the market.
                for m in (m for m in event.get("markets", []) if m.get("conditionId")):
                    found[m["conditionId"]] = m | {k: m.get(k) or event.get(k)
                                                   for k in ("startDate", "endDate")}  # fmt: skip
            if not page.get("next_cursor"):
                break
            query["after_cursor"] = page["next_cursor"]
        else:
            raise RuntimeError(web.too_many_pages(f"Polymarket {name}={value} events"))
    return found


def market(condition: str, read: Get) -> dict[str, Any] | None:
    """A market's Gamma record: the closed market first, then the open one.

    Args:
        condition: The market's condition id.
        read: Reads a URL as JSON.

    Returns:
        The record, or None when Gamma lists no market with the id.
    """
    quoted = urllib.parse.quote(condition)
    markets = read(f"{GAMMA_URL}?condition_ids={quoted}&closed=true") or read(
        f"{GAMMA_URL}?condition_ids={quoted}"
    )
    return markets[0] if markets else None


def members(records: dict[str, dict[str, Any]]) -> list[Listed]:
    """A series' markets, each with its start and end. A market with no start or end is left out.

    Args:
        records: Each market's Gamma record, by its condition id (:func:`series_markets`).

    Returns:
        The markets.
    """
    return [Listed(c, _at(r["startDate"]), _at(r["endDate"])) for c, r in records.items()
            if r.get("startDate") and r.get("endDate")]  # fmt: skip


def fetch(symbol: str, horizon: str, last: str | None, read: Get = get,
          root: Path | None = None, *, dataset: str = DATASET,
          values: Values = trade_values, listed: Lister = trades,
          lookup: ProposalLookup = polymarket_uma.proposal_time) -> list[Bar]:  # fmt: skip
    """Pull one Polymarket market's trades, rules and resolution, or each market of a series.

    Args:
        symbol: The market's condition id, or a series (:func:`series_filter`).
        horizon: The bars' horizon. A market's bars are events, so only a series uses it,
            to pick its markets' files.
        last: The time of the series' last bar, or None for the whole window. A series
            reads each market's own last bar instead.
        read: Reads a URL as JSON.
        root: The store's root, where a series records its markets (``fetchers.ROOTED``).
        dataset: The dataset whose folder a series records its markets in.
        values: A trade's values (:func:`bars`).
        listed: Lists a market's trades (:data:`Lister`).
        lookup: Looks up each market's UMA proposal time (:data:`ProposalLookup`).

    Returns:
        A market's bars (:func:`bars`), or a series' membership bars
        (:func:`prediction_series.pull`). A market of a series with no start or no end is
        left out of it.
    """
    which = series_filter(symbol, read)
    if which is None:
        return _market_bars(symbol, market(symbol, read), last, read, values, listed, lookup)
    records = series_markets(*which, read)
    return pull(root, dataset, members(records),
                lambda c, end: _market_bars(c, records[c], end, read, values, listed, lookup),
                horizon)  # fmt: skip
