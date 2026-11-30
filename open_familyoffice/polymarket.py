"""Polymarket's trades and resolutions, as known at each time (#686).

Polymarket's Data API needs no key. Its ``/v2/trades`` serves a fixed three-year window,
newest first, and ``/v2/resolutions`` gives a market's outcome. The rules are the market's
description, from the Gamma API. There is no historical order book. Full history beyond
three years needs an on-chain indexer.

A symbol is a market's condition id. The bars are:

- each trade, at its own time. It holds the price of the outcome traded, the shares, a flag
  for a buy, and the outcome's index (0 is usually "Yes").
- the resolution, at its resolution time or its last update, not the market's close. It
  holds the first outcome's payout (1, 0, or 0.5 for a 50/50), and a flag for a dispute.
- the rules, at the market's start: a hash of the description, so an edit is a vintage.
"""

from __future__ import annotations

import json
import urllib.parse
import urllib.request
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Any

from open_familyoffice import web
from open_familyoffice.kalshi import AGENT, OVERLAP, PAYOUT, PRICE, RULES, SIZE, rules_hash
from open_familyoffice.store import Bar

DATA_URL = "https://data-api.polymarket.com/v2"
GAMMA_URL = "https://gamma-api.polymarket.com/markets"
SCALE = 10**18  # a resolution's price is the payout in units of 10^-18
BUY, OUTCOME, DISPUTED = "buy", "outcome", "disputed"

Get = Callable[[str], Any]  # reads one URL as JSON


def get(url: str) -> Any:
    """One of Polymarket's JSON documents.

    Args:
        url: The URL.

    Returns:
        The parsed JSON.
    """
    headers = {"User-Agent": AGENT}  # pragma: no mutate, equivalent: urllib normalises case
    request = urllib.request.Request(url, headers=headers)  # noqa: S310 (a fixed https URL)
    with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310 (a fixed https URL)
        return json.loads(web.read(response, url))


def trades(condition: str, since: datetime | None, read: Get) -> list[dict[str, Any]]:
    """A market's trades, newest first, back to ``since`` or to the window's start.

    Args:
        condition: The market's condition id.
        since: The earliest time to keep, or None for all.
        read: Reads a URL as JSON.

    Returns:
        The trades.

    Raises:
        RuntimeError: There were still pages after :data:`web.MAX_PAGES`.
    """
    floor = since.timestamp() if since else float("-inf")
    query = {"condition": condition, "limit": 500}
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
        It, in UTC.
    """
    if isinstance(when, str) and not when.isdigit():
        return datetime.fromisoformat(when)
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


def bars(market: dict[str, Any] | None, resolution: dict[str, Any] | None,
         found: list[dict[str, Any]]) -> list[Bar]:  # fmt: skip
    """A market's bars: its trades, its rules at its start, and its resolution once resolved.

    Args:
        market: The market's Gamma record, or None.
        resolution: Its resolution record, or None.
        found: Its trades.

    Returns:
        The bars, in time order. Two at one time are a microsecond apart.
    """
    events = [(_at(t["timestamp"]), {PRICE: float(t["price"]), SIZE: float(t["size"]),
                                     BUY: float(t["side"] == "BUY"),
                                     OUTCOME: float(t["outcome_index"])})
              for t in found]  # fmt: skip
    if market is not None and market.get("startDate"):
        events.append((datetime.fromisoformat(market["startDate"]),
                       {RULES: rules_hash(market.get("description") or "")}))  # fmt: skip
    if resolution is not None and resolution.get("status") == "resolved":
        when = resolution.get("resolved_at") or resolution["last_update_timestamp"]
        events.append((_at(when), {PAYOUT: payout(resolution),
                                   DISPUTED: float(bool(resolution["was_disputed"]))}))  # fmt: skip
    kept: dict[datetime, dict[str, float]] = {}
    for when, values in sorted(events, key=lambda e: e[0]):
        while when in kept:
            when += timedelta(microseconds=1)
        kept[when] = values
    return [Bar(when.isoformat(), values) for when, values in kept.items()]


def fetch(symbol: str, horizon: str, last: str | None, read: Get = get) -> list[Bar]:
    """Pull one Polymarket market's trades, rules and resolution.

    Args:
        symbol: The market's condition id.
        horizon: Unused: the bars are events.
        last: The time of the series' last bar, or None for the whole window.
        read: Reads a URL as JSON.

    Returns:
        The bars (:func:`bars`).
    """
    del horizon  # the bars are events
    since = datetime.fromisoformat(last) - OVERLAP if last else None
    quoted = urllib.parse.quote(symbol)
    markets = read(f"{GAMMA_URL}?condition_ids={quoted}&closed=true") or read(
        f"{GAMMA_URL}?condition_ids={quoted}"
    )
    resolutions = read(f"{DATA_URL}/resolutions?condition={quoted}")["data"]
    return bars(markets[0] if markets else None, resolutions[0] if resolutions else None,
                trades(symbol, since, read))  # fmt: skip
