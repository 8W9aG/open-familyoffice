"""Which order books the hourly tick keeps, and the table that holds them (#2648).

- **Which books.** :func:`wanted` gives each registered Coinbase product, and each series of
  Kalshi and Polymarket that a live or prelive contract strategy trades. All open markets of a
  series are read, not only those with a position, because a rule could have bought any of them.
- **When.** :func:`pull` runs in each tick after the live units have acted, so it can't stop or
  lose a decision. A row has the time that its book was read.
- **The table.** ``order_books/<venue>/<YYYY-MM-DD>.jsonl.gz`` has one row for each book and read
  of a day in UTC (:mod:`venues`). A snapshot that is missed is lost, because no venue
  gives a past book. So a pull that fails part of the way keeps the books that it read.

It places no order, and none of the three needs a key.
"""

from __future__ import annotations

import gzip
import json
from collections.abc import Callable, Iterable, Mapping, Sequence
from datetime import UTC, date, datetime
from pathlib import Path

from open_familyoffice.betting import event_replay
from open_familyoffice.data.markets import coinbase, kalshi, polymarket, polymarket_wallets
from open_familyoffice.data.markets.web import redact
from open_familyoffice.order_books import venues
from open_familyoffice.order_books.venues import Clock, Get, Read, Row
from open_familyoffice.storage.files import write_atomic
from open_familyoffice.store.store import Store, series_key
from open_familyoffice.units import ACTIVE, Registry, Source

DATASET = "order-books"  # the dataset's registry id
FOLDER = "order_books"  # the store's folder of each venue's files
COINBASE, KALSHI, POLYMARKET = "coinbase", "kalshi", "polymarket"  # the venues
# Reads one URL as JSON, for each venue.
READS: dict[str, Get] = {
    COINBASE: coinbase.get,
    KALSHI: kalshi.get,
    POLYMARKET: polymarket.get,
}
BOOKS: dict[str, Callable[[Sequence[str], Get, Clock], Read]] = {
    COINBASE: venues.coinbase_books,
    KALSHI: venues.kalshi_books,
    POLYMARKET: venues.polymarket_books,
}
# The venue of each dataset whose symbols are series of contracts. Polymarket's trades with the
# wallets are of the same markets.
CONTRACTS = {
    kalshi.DATASET: KALSHI,
    polymarket.DATASET: POLYMARKET,
    polymarket_wallets.DATASET: POLYMARKET,
}


def wanted(registry: Registry) -> dict[str, list[str]]:
    """The products and the series whose books the tick reads.

    Args:
        registry: The registry.

    Returns:
        Each venue's symbols, each once, in the registry's order. A venue with none is left out.
    """
    books = [(COINBASE, x.symbol) for t in registry.tickers.values() for x in t.sources
             if x.dataset == coinbase.DATASET]  # fmt: skip
    for s in registry.strategies.values():
        if s.status not in ACTIVE or not event_replay.is_contracts(registry, s):
            continue
        books += [(CONTRACTS[x.dataset], x.symbol) for t in s.tickers
                  for x in registry.tickers[t].sources if x.dataset in CONTRACTS]  # fmt: skip
    found: dict[str, list[str]] = {}
    for venue, symbol in dict.fromkeys(books):
        found.setdefault(venue, []).append(symbol)
    return found


def _file(root: Path, venue: str, day: date) -> Path:
    """The file of a venue's rows of one day, under a store's root.

    Args:
        root: The store's root.
        venue: The venue, a key of :data:`BOOKS`.
        day: The day, in UTC.

    Returns:
        The path.
    """
    return root / FOLDER / venue / f"{day.isoformat()}.jsonl.gz"


def read_rows(root: Path, venue: str, day: date) -> list[Row]:
    """A venue's rows of one day.

    Args:
        root: The store's root.
        venue: The venue.
        day: The day, in UTC.

    Returns:
        The rows, in the order they were read, or none when there is no file.
    """
    path = _file(root, venue, day)
    if not path.is_file():
        return []
    return [json.loads(line) for line in gzip.decompress(path.read_bytes()).splitlines()]


def save(root: Path, venue: str, day: date, rows: Iterable[Row]) -> None:
    """Keep some rows after a day's earlier ones.

    The file is written whole and then swapped in, so a run that is cut off can't spoil the rows
    of the hours before. Each save adds one gzip member, so the earlier ones aren't packed again.

    Args:
        root: The store's root.
        venue: The venue.
        day: The day, in UTC.
        rows: The rows.
    """
    path = _file(root, venue, day)
    before = path.read_bytes() if path.is_file() else b""
    text = "".join(json.dumps(row, separators=(",", ":")) + "\n" for row in rows)
    write_atomic(path, before + gzip.compress(text.encode()))


def _utc() -> datetime:
    """The clock's time.

    Returns:
        Now, in UTC.
    """
    return datetime.now(UTC)


def _status(asked: int, kept: int, bad: Sequence[tuple[str, Exception]]) -> str:
    """The status of a venue's pull that came to its end.

    Args:
        asked: How many books it asked for.
        kept: How many it kept.
        bad: The symbol and the error of each malformed book.

    Returns:
        "ok", or how many books are missing or malformed. An error when it kept none of them.
    """
    said = []
    if lost := asked - kept - len(bad):
        said.append(f"no order book for {lost} of {asked} markets")
    if bad:
        symbol, error = bad[0]
        said.append(f"malformed order book for {len(bad)} of {asked} markets, such as {symbol}: "
                    f"{type(error).__name__}: {error}")  # fmt: skip
    text = redact("; ".join(said))[:290]  # with "error: ", at most 300 characters
    if not text:
        return "ok"
    return text if kept else f"error: {text}"


def pull(registry: Registry, store: Store, now: datetime, reads: Mapping[str, Get],
         clock: Clock = _utc) -> dict[str, str]:  # fmt: skip
    """Read and keep the order books of each venue, and log each venue's pull.

    Args:
        registry: The registry.
        store: The store.
        now: The tick's time, whose day names the file.
        reads: Reads a URL as JSON, for each venue (:data:`READS`).
        clock: Gives the time of each read.

    Returns:
        Each venue's status, by its key (``store.series_key``): "ok", how many markets have no
        book or a malformed one, or why the pull failed. A pull that finds markets but no book
        at all has failed.
    """
    statuses = {}
    for venue, symbols in wanted(registry).items():
        rows: list[Row] = []
        bad: list[tuple[str, Exception]] = []
        asked = 0
        try:
            for symbol, row in BOOKS[venue](symbols, reads[venue], clock):
                asked += 1
                if isinstance(row, Exception):
                    bad.append((symbol, row))
                elif row is not None:
                    rows.append(row)
            status = _status(asked, len(rows), bad)
        except Exception as error:  # noqa: BLE001 (one failed venue mustn't stop the tick)
            status = redact(f"error: {type(error).__name__}: {error}")[:300]
        if rows:
            save(store.root, venue, now.astimezone(UTC).date(), rows)
        series = Source(DATASET, venue)
        store.log_pull(series, now, status, len(rows))
        statuses[series_key(series)] = status
    return statuses
