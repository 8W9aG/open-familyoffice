"""Daily and hourly candles of a Coinbase Exchange product, dead coins included (#935, #663).

Coinbase Exchange's public API needs no key. ``/products/<id>/candles`` gives up to
:data:`PAGE` candles a request, newest first, as ``[start, low, high, open, close, volume]``.
It gives an empty list for a window before the product's first trade. ``/products`` lists
every product with its ``status``. A product that Coinbase stopped has the status
``delisted``. It still serves the product's candles, and pads them to today with candles
of no volume at the last price. On 2026-12-02, ANT-USD had 1,061 such days after its last
trade on 2024-01-05. So a delisted product's last candle with volume is its last trade.

The API also serves a few bad prints, and :func:`bad_prints` drops them (#1698). One is
ETH-USD's hourly candle at 2017-03-01 00:00 UTC. It closes at 50.18 between two closes of
15.86, with 9,198,280 ETH of volume against about 4,000 ETH the next hour.
"""

from __future__ import annotations

import json
import logging
import math
import time
import urllib.request
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Any

from labinacan.progress import Progress

from open_familyoffice import web
from open_familyoffice.store import Bar

DATASET = "coinbase-exchange"  # the dataset's id in the registry
API = "https://api.exchange.coinbase.com"
AGENT = "open-familyoffice"  # a generic client name, with no personal details
GRANULARITY = {"daily": 86400, "hourly": 3600}  # seconds a candle, by horizon
PAGE = 300  # the most candles one request gives
START = datetime(2015, 1, 1, tzinfo=UTC)  # before the exchange opened, so no candle is older
EMPTY_RUN = 3  # empty windows in a row, after a candle, that end the walk: a halt leaves gaps
OVERLAP = timedelta(days=7)  # how far before the last bar a later pull starts
GAP = 0.2  # the pause before each request, under the public limit of 10 a second
DELISTED = "Delisted"  # the field on a delisted product's last bar, with the value 1.0
STAMP = "%Y-%m-%dT%H:%M:%SZ"  # a time in a URL: a "+" would read as a space
FIELDS = ("Low", "High", "Open", "Close", "Volume")  # a candle's values, in its order
SPIKE = 2.0  # a close this many times both neighbours' closes, or 1/SPIKE of them, is bad
AGREE = 1.1  # the most that the larger neighbour close can be, as a multiple of the smaller
_statuses: dict[str, str] = {}  # each product's status, read once a process
log = logging.getLogger(__name__)

Get = Callable[[str], Any]  # reads one URL as JSON


def get(url: str) -> Any:
    """One of the API's JSON documents, after a pause of :data:`GAP` seconds.

    Args:
        url: The URL.

    Returns:
        The parsed JSON.
    """
    time.sleep(GAP)
    headers = {"User-Agent": AGENT}  # pragma: no mutate, equivalent: urllib normalises case
    request = urllib.request.Request(url, headers=headers)  # noqa: S310 (a fixed https URL)
    with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310 (a fixed https URL)
        return json.loads(web.read(response, url))


def statuses(read: Get = get) -> dict[str, str]:
    """Each product's status, such as ``online`` or ``delisted``, by product id.

    The list is read once a process, because one tick pulls many products.

    Args:
        read: Reads a URL as JSON.

    Returns:
        The statuses.
    """
    if not _statuses:
        _statuses.update({p["id"]: p["status"] for p in read(f"{API}/products")})
    return _statuses


def clear() -> None:
    """Drop the cached product list, so the next pull or test reads it afresh."""
    _statuses.clear()


def bar(candle: list[float]) -> Bar:
    """One candle as a bar at its start, with Yahoo's field names.

    Args:
        candle: ``[start, low, high, open, close, volume]``, the start in POSIX seconds.

    Returns:
        The bar.

    Raises:
        ValueError: A value is not finite.
    """
    values = [float(v) for v in candle[1:]]
    if not all(map(math.isfinite, values)):
        raise ValueError(f"coinbase candle {candle!r} has a value that isn't finite")
    start = datetime.fromtimestamp(int(candle[0]), UTC)
    return Bar(start.isoformat(), dict(zip(FIELDS, values, strict=True)))


def fetch(symbol: str, horizon: str, last: str | None, read: Get = get,
          now: datetime | None = None) -> list[Bar]:  # fmt: skip
    """Pull a product's candles, walking back from now a window at a time.

    A delisted product's candles can end years ago, so the walk counts empty windows only
    after it finds a candle. It stops after :data:`EMPTY_RUN` of them in a row. It also stops
    at :data:`START`, or, for a later pull, at :data:`OVERLAP` before the last bar. Bad prints
    are dropped (:func:`bad_prints`). A delisted product keeps its bars up to its last trade
    (:func:`traded`). The candle still open now
    is left out, so the tick reads only closed candles.

    Args:
        symbol: The product id, such as "BTC-USD".
        horizon: "daily" or "hourly".
        last: The time of the series' last bar, or None for its whole history.
        read: Reads a URL as JSON.
        now: The time of the pull, or None for the clock's time.

    Returns:
        The bars, oldest first.
    """
    step = timedelta(seconds=GRANULARITY[horizon])
    now = now or datetime.now(UTC)
    floor = START if last is None else max(START, datetime.fromisoformat(last) - OVERLAP)
    window = step * PAGE
    pages = math.ceil((now - floor) / window)  # the most windows back to the floor
    progress = Progress(f"Coinbase windows read for {symbol}", pages)
    found: dict[str, Bar] = {}
    end, empty = now, 0
    for _ in range(pages):
        if empty == EMPTY_RUN:
            break
        progress.step()
        start = max(floor, end - window)
        url = (f"{API}/products/{symbol}/candles?granularity={GRANULARITY[horizon]}"
               f"&start={start.strftime(STAMP)}&end={end.strftime(STAMP)}")  # fmt: skip
        candles = read(url)
        empty = 0 if candles else empty + bool(found)
        for candle in candles:
            kept = bar(candle)
            if datetime.fromisoformat(kept.time) + step <= now:  # closed by now
                found[kept.time] = kept
        end = start
    bars = bad_prints(symbol, [found[t] for t in sorted(found)])
    if bars and statuses(read).get(symbol) == "delisted":
        bars = traded(bars)
    return bars


def traded(bars: list[Bar]) -> list[Bar]:
    """A delisted product's bars up to its last trade, with that bar marked.

    Args:
        bars: The product's bars, oldest first.

    Returns:
        The bars up to the last one with volume, which gets :data:`DELISTED`. No bars when
        none has volume.
    """
    last = max((i for i, b in enumerate(bars) if b.values["Volume"] > 0), default=None)
    if last is None:
        return []
    return [*bars[:last], Bar(bars[last].time, {**bars[last].values, DELISTED: 1.0})]


def bad_prints(symbol: str, bars: list[Bar]) -> list[Bar]:
    """The bars without the bad prints, with a warning in the log for each bar dropped.

    A bar is a bad print when its neighbours' closes agree within :data:`AGREE`, and its close
    passes :data:`SPIKE`. That means more than :data:`SPIKE` times both closes, or under
    ``1 / SPIKE`` of both. A real move that big seldom goes back in the next period. The
    first and the last bar have one neighbour only, so this rule never drops them. The rule
    reads the original neighbours, so two bad prints next to each other both stay.

    Args:
        symbol: The product id, for the log.
        bars: The bars, oldest first.

    Returns:
        The bars that are not bad prints, oldest first.
    """
    kept = bars[:1]
    for i in range(1, len(bars) - 1):
        before, this, after = bars[i - 1], bars[i], bars[i + 1]
        sides_of = (before.values["Close"], after.values["Close"])
        sides = sorted(sides_of)
        close = this.values["Close"]
        if sides[1] <= sides[0] * AGREE and not sides[0] / SPIKE <= close <= sides[1] * SPIKE:
            text = "coinbase %s: dropped the bad print at %s, close %s between %s and %s"
            log.warning(text, symbol, this.time, close, sides_of[0], sides_of[1])
            continue
        kept.append(this)
    return kept + bars[1:][-1:]  # the last bar, unless it is also the first
