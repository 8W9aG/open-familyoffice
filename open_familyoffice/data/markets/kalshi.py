"""Kalshi's markets, trades and settlements, as known at each time (#686).

Kalshi's market data needs no key. It splits its data into a live tier and a historical tier
at a cutoff that moves forward. So a market settled before the cutoff is read from
``/historical/markets``, and its trades from ``/historical/trades``. A newer one is read
from ``/markets`` and ``/markets/trades``. A pull reads both tiers' trades, and a trade in
both counts once, by its id. There is no historical order book.

A symbol is a market's ticker, or a series' ticker, such as ``KXFED`` for every Fed decision's
markets (#1495). A market's ticker has a hyphen and a series' ticker has none. A series' pull
lists its markets in both tiers, and records each market's bars as its own series
(:mod:`open_familyoffice.betting.prediction_series`). A market's bars are:

- each trade, at its own time: the yes price in dollars, the contracts, and whether the
  taker bought yes;
- the result, at the settlement time, not the close: the payout of a yes contract, in
  dollars;
- the rules, at the market's open: a hash of their text. An edit changes the hash, and the
  store keeps the new value with the time it was seen, so each edit is a vintage.
"""

from __future__ import annotations

import hashlib
import json
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from open_familyoffice.betting.prediction_series import PAYOUT as PAYOUT
from open_familyoffice.betting.prediction_series import Listed, patient, pull
from open_familyoffice.data.markets import web
from open_familyoffice.store.store import Bar

DATASET = "kalshi"  # the dataset's registry id
URL = "https://api.elections.kalshi.com/trade-api/v2"
OVERLAP = timedelta(days=7)  # how far before the last bar a later pull reads trades
PRICE, SIZE, YES_TAKER = "price", "size", "yes taker"
RULES = "rules"
TIERS = ("/historical", "")  # the historical tier's prefix, then the live tier's

Get = Callable[[str], Any]  # reads one URL as JSON


def _once(url: str) -> Any:
    """One of Kalshi's JSON documents, read once.

    Args:
        url: The URL.

    Returns:
        The parsed JSON.
    """
    headers = {"User-Agent": web.AGENT}  # pragma: no mutate, equivalent: urllib normalises case
    request = urllib.request.Request(url, headers=headers)  # noqa: S310 (a fixed https URL)
    with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310 (a fixed https URL)
        return json.loads(web.read(response, url))


get = patient(_once)  # one of Kalshi's JSON documents, tried again after a 429


def rules_hash(text: str) -> float:
    """A rules text's hash, as a number a bar can hold: the first 12 hex digits of its SHA-256.

    Args:
        text: The rules.

    Returns:
        The hash. 48 bits fit a float exactly.
    """
    return float(int(hashlib.sha256(text.encode()).hexdigest()[:12], 16))


def market(ticker: str, read: Get) -> dict[str, Any] | None:
    """A market's record, from the live tier, or from the historical tier when it has moved.

    Args:
        ticker: The market's ticker.
        read: Reads a URL as JSON.

    Returns:
        The record, or None when neither tier has it. Any error but a 404 is raised again.
    """
    for prefix in reversed(TIERS):
        try:
            return dict(read(f"{URL}{prefix}/markets/{urllib.parse.quote(ticker)}")["market"])
        except urllib.error.HTTPError as error:
            if error.code != 404:
                raise
    return None


def trades(ticker: str, since: datetime | None, read: Get) -> list[dict[str, Any]]:
    """A market's trades in both tiers, each once, from ``since`` or from the first.

    Args:
        ticker: The market's ticker.
        since: The earliest time to read, or None for all.
        read: Reads a URL as JSON.

    Returns:
        The trades, by id.

    Raises:
        RuntimeError: A tier still had pages after :data:`web.MAX_PAGES`.
    """
    found: dict[str, dict[str, Any]] = {}
    for prefix in TIERS:
        query = {"ticker": ticker, "limit": 1000}
        if since is not None:
            query["min_ts"] = int(since.timestamp())
        for _ in range(web.MAX_PAGES):
            page = read(f"{URL}{prefix}/{'trades' if prefix else 'markets/trades'}?"
                        + urllib.parse.urlencode(query))  # fmt: skip
            found |= {t["trade_id"]: t for t in page["trades"]}
            if not page.get("cursor"):
                break
            query["cursor"] = page["cursor"]
        else:
            raise RuntimeError(web.too_many_pages(f"Kalshi {ticker}{prefix or ' live'} trades"))
    return list(found.values())


def series_markets(series: str, read: Get, only_open: bool = False) -> dict[str, dict[str, Any]]:
    """Every market of a series in both tiers, open and settled, each once.

    Args:
        series: The series' ticker, such as "KXFED".
        read: Reads a URL as JSON.
        only_open: Whether to list only the markets open now, which are all in the live tier.

    Returns:
        Each market's record, by its ticker. The live tier's record of a market replaces the
        historical tier's.

    Raises:
        RuntimeError: A tier still had pages after :data:`web.MAX_PAGES`.
    """
    found: dict[str, dict[str, Any]] = {}
    for prefix in ("",) if only_open else TIERS:
        query = {"series_ticker": series, "limit": 1000}
        if only_open:
            query["status"] = "open"
        for _ in range(web.MAX_PAGES):
            page = read(f"{URL}{prefix}/markets?" + urllib.parse.urlencode(query))
            found |= {m["ticker"]: m for m in page["markets"]}
            if not page.get("cursor"):
                break
            query["cursor"] = page["cursor"]
        else:
            raise RuntimeError(web.too_many_pages(f"Kalshi {series}{prefix or ' live'} markets"))
    return found


def _at(when: str) -> datetime:
    """A Kalshi time, such as "2026-09-30T23:47:52.900247Z".

    Args:
        when: The time.

    Returns:
        It, in UTC.
    """
    return datetime.fromisoformat(when)


def bars(record: dict[str, Any] | None, found: list[dict[str, Any]]) -> list[Bar]:
    """A market's bars: its trades, its rules at its open, and its result once settled.

    Args:
        record: The market's record, or None.
        found: Its trades.

    Returns:
        The bars, in time order. Two at one time are a microsecond apart.
    """
    events: list[tuple[datetime, dict[str, float]]] = [
        (_at(t["created_time"]), {PRICE: float(t["yes_price_dollars"]),
                                  SIZE: float(t["count_fp"]),
                                  YES_TAKER: float(t["taker_outcome_side"] == "yes")})
        for t in found]  # fmt: skip
    if record is not None:
        rules = f"{record.get('rules_primary', '')}\n{record.get('rules_secondary', '')}"
        events.append((_at(record["open_time"]), {RULES: rules_hash(rules)}))
        if record.get("settlement_ts") and record.get("settlement_value_dollars") is not None:
            events.append((_at(record["settlement_ts"]),
                           {PAYOUT: float(record["settlement_value_dollars"])}))  # fmt: skip
    kept: dict[datetime, dict[str, float]] = {}
    for when, values in sorted(events, key=lambda e: e[0]):
        while when in kept:
            when += timedelta(microseconds=1)
        kept[when] = values
    return [Bar(when.isoformat(), values) for when, values in kept.items()]


def _since(last: str | None) -> datetime | None:
    """The time to read trades from: :data:`OVERLAP` before the last bar, or None for all.

    Args:
        last: The time of the series' last bar, or None.

    Returns:
        The time.
    """
    return datetime.fromisoformat(last) - OVERLAP if last else None


def is_series(symbol: str) -> bool:
    """Whether a symbol is a series' ticker, such as "KXFED", not a market's.

    Args:
        symbol: The symbol.

    Returns:
        True when it has no hyphen, as a series' ticker has none and a market's has one.
    """
    return "-" not in symbol


def fetch(symbol: str, horizon: str, last: str | None, read: Get = get,
          root: Path | None = None) -> list[Bar]:  # fmt: skip
    """Pull one Kalshi market's trades, rules and result, or each market of a series.

    Args:
        symbol: The market's ticker, or the series' ticker (:func:`is_series`).
        horizon: The bars' horizon. A market's bars are events, so only a series uses it,
            to pick its markets' files.
        last: The time of the series' last bar, or None for all its trades. A series reads
            each market's own last bar instead.
        read: Reads a URL as JSON.
        root: The store's root, where a series records its markets (``fetchers.ROOTED``).

    Returns:
        A market's bars (:func:`bars`), or a series' membership bars
        (:func:`prediction_series.pull`).
    """
    if not is_series(symbol):
        return bars(market(symbol, read), trades(symbol, _since(last), read))
    records = series_markets(symbol, read)
    listed = [Listed(t, _at(r["open_time"]), _at(r["close_time"])) for t, r in records.items()]
    return pull(root, DATASET, listed,
                lambda m, end: bars(records[m], trades(m, _since(end), read)),
                horizon)  # fmt: skip
