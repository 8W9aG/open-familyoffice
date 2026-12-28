"""The order books of Coinbase, Kalshi and Polymarket, as they are now (#2648).

Each reader yields one ``(symbol, row)`` for each book that it asked for. The row is None when
the venue has no such book. A row has:

- ``symbol``: the product, the contract's ticker, or the market's condition id.
- ``read``: the time that the reply came. ``at`` is the venue's own time of the book, or None.
- ``bids`` and ``asks``: the best :data:`LEVELS` levels of each side as ``[price, size]``, best
  first. A price is in dollars, and a size is in coins or in contracts.
- ``levels``: how many levels each side of the whole book has, bids first.

A Coinbase row also has ``depth`` (:func:`depth`), as its best levels cover only a small part of
the book.

Both prediction markets keep one book for the two sides of a contract. On Kalshi, a bid on "no"
at 40 cents is an offer of "yes" at 60 cents. On Polymarket, the second outcome's book mirrors
the first's. So a row is the book of "yes", or of the first outcome.
"""

from __future__ import annotations

import json
import math
import urllib.error
from collections.abc import Callable, Iterable, Iterator, Sequence
from datetime import UTC, datetime
from typing import Any

from labinacan.progress import Progress

from open_familyoffice.data.markets import coinbase, kalshi, polymarket
from open_familyoffice.paper_trading.kalshi_books import levels, raw_books

LEVELS = 50  # the most levels that a row keeps for each side
BATCH = 100  # the most books that Kalshi gives in one reply
CLOB_URL = "https://clob.polymarket.com/book"
BANDS = (0.001, 0.0025, 0.005, 0.01, 0.02, 0.05)  # the distances from the mid price of `depth`
NO_BOOK = 404  # the HTTP status of a product or a contract with no book

Get = Callable[[str], Any]  # reads one URL as JSON
Clock = Callable[[], datetime]  # gives the time now
Level = list[float]  # a price and a size
Row = dict[str, Any]
Read = Iterator[tuple[str, Row | None]]  # each book's symbol, and its row


def _row(symbol: str, read: datetime, at: str | None, bids: Iterable[Level],
         asks: Iterable[Level]) -> Row:  # fmt: skip
    """One book's row.

    Args:
        symbol: The book's symbol.
        read: The time that the reply came.
        at: The venue's time of the book, or None.
        bids: Every bid, in any order.
        asks: Every ask, in any order.

    Returns:
        The row, as the module describes it, with no ``depth``.
    """
    below, above = sorted(bids, reverse=True), sorted(asks)
    return {"symbol": symbol, "read": read.isoformat(), "at": at, "bids": below[:LEVELS],
            "asks": above[:LEVELS], "levels": [len(below), len(above)]}  # fmt: skip


def _one(url: str, read: Get) -> Any:
    """A book's document, or None when the venue has no such book.

    Args:
        url: The URL.
        read: Reads a URL as JSON.

    Returns:
        The document.

    Raises:
        urllib.error.HTTPError: The venue answered with an error other than :data:`NO_BOOK`.
    """
    try:
        return read(url)
    except urllib.error.HTTPError as error:
        if error.code != NO_BOOK:
            raise
    return None


def _coins(found: Iterable[Sequence[Any]]) -> list[Level]:
    """The levels of one side of a Coinbase book.

    Args:
        found: The levels as ``[price, size, orders]``.

    Returns:
        Each level's price and size, without a level that has a value that is not a finite
        number above 0.
    """
    pairs = [[float(price), float(size)] for price, size, *_ in found]
    return [pair for pair in pairs if all(0 < x < math.inf for x in pair)]


def depth(bids: Sequence[Level], asks: Sequence[Level]) -> dict[str, list[Level]] | None:
    """The size on offer near the mid price, from a whole book.

    Args:
        bids: Every bid.
        asks: Every ask.

    Returns:
        For ``bids`` and for ``asks``, one ``[size, value]`` for each distance of :data:`BANDS`:
        the sum of the sizes, and of price times size in dollars, of the levels at most that
        share of the mid price away from it. None when a side is empty, as there is no mid price.
    """
    if not bids or not asks:
        return None
    mid = (max(bids)[0] + min(asks)[0]) / 2
    found = {}
    for name, side in (("bids", bids), ("asks", asks)):
        near = [[(p, s) for p, s in side if abs(p - mid) <= band * mid] for band in BANDS]
        found[name] = [[math.fsum(s for _, s in part), math.fsum(p * s for p, s in part)]
                       for part in near]  # fmt: skip
    return found


def coinbase_books(products: Sequence[str], read: Get, clock: Clock) -> Read:
    """The book of each Coinbase product that is not delisted.

    Args:
        products: The product ids, such as "BTC-USD".
        read: Reads a URL as JSON.
        clock: Gives the time of each read.

    Yields:
        Each product and its row, which has ``depth`` too.
    """
    states = coinbase.statuses(read)
    listed = [p for p in products if states.get(p) != "delisted"]
    progress = Progress("Coinbase order books", len(listed))
    for product in listed:
        progress.step()
        book = _one(f"{coinbase.API}/products/{product}/book?level=2", read)
        if book is None:
            yield product, None
            continue
        bids, asks = _coins(book["bids"]), _coins(book["asks"])
        yield (
            product,
            _row(product, clock(), book["time"], bids, asks) | {"depth": depth(bids, asks)},
        )


def kalshi_books(series: Sequence[str], read: Get, clock: Clock) -> Read:
    """The book of each open market of some Kalshi series.

    Args:
        series: The series' tickers, such as "KXFED".
        read: Reads a URL as JSON.
        clock: Gives the time of each read.

    Yields:
        Each market's ticker and its row. Kalshi gives no time of the book.

    Raises:
        ValueError: A symbol is one market's ticker, not a series.
    """
    if single := [s for s in series if not kalshi.is_series(s)]:
        raise ValueError(f"{single[0]!r} is not a Kalshi series")
    markets = [t for s in series for t in kalshi.series_markets(s, read, only_open=True)]
    for start in range(0, len(markets), BATCH):
        part = markets[start:start + BATCH]  # fmt: skip
        found = raw_books(part, read)
        now = clock()
        for ticker in part:
            book = found.get(ticker)
            yield ticker, None if book is None else _row(
                ticker, now, None, levels(book.get("yes_dollars")),
                levels(book.get("no_dollars"), ask=True))  # fmt: skip


def polymarket_books(series: Sequence[str], read: Get, clock: Clock) -> Read:
    """The first outcome's book of each open market of some Polymarket series.

    Args:
        series: The series' symbols, such as "series:btc-up-or-down-daily".
        read: Reads a URL as JSON.
        clock: Gives the time of each read.

    Yields:
        Each market's condition id and its row. A market that takes no orders is left out.

    Raises:
        ValueError: A symbol is one market's condition id, not a series.
    """
    tokens: dict[str, str] = {}
    for symbol in series:
        which = polymarket.series_filter(symbol, read)
        if which is None:
            raise ValueError(f"{symbol!r} is not a Polymarket series")
        for market, record in polymarket.series_markets(*which, read, only_open=True).items():
            if record.get("acceptingOrders"):
                tokens[market] = json.loads(record["clobTokenIds"])[0]
    progress = Progress("Polymarket order books", len(tokens))
    for market, token in tokens.items():
        progress.step()
        book = _one(f"{CLOB_URL}?token_id={token}", read)
        if book is None:
            yield market, None
            continue
        at = datetime.fromtimestamp(int(book["timestamp"]) / 1000, UTC).isoformat()
        bids, asks = (levels([(x["price"], x["size"]) for x in book[k]]) for k in ("bids", "asks"))
        yield market, _row(market, clock(), at, bids, asks)
