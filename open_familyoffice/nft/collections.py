"""The NFT collections' daily bars, from the days of sales kept beside them (#1711).

A symbol is the address of an ERC-721 contract on Ethereum. The store keeps every collection's
sales, one file for each day: ``nft/sales/<year>/<day>.parquet``. A pull first adds the days that
the public bucket has since the last one (:mod:`nft.chain`). It then makes the collection's
bars from the files, so all the collections share one read of each day.

A bar starts at its day's start and is public at its end: each sale is on the chain when its
block is. Prices are in ETH. Their dollar value comes from the ETH-USD ticker.
"""

from __future__ import annotations

import io
import re
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pyarrow.compute as pc
import pyarrow.parquet as pq
from labinacan.progress import Progress

from open_familyoffice.nft import chain, wash
from open_familyoffice.nft.chain import Sale
from open_familyoffice.storage.files import write_atomic
from open_familyoffice.store.store import Bar

DATASET = "ethereum-nft-sales"  # the dataset's id in the registry
FOLDER = Path("nft") / "sales"  # the days' folder, under the store's root
FIRST = date(2021, 1, 1)  # the first day kept
ADDRESS = re.compile(r"0x[0-9a-f]{40}")
DAY = timedelta(days=1)
COMPRESSION = "zstd"

Read = Callable[[date], list[Sale]]  # reads one day's sales


def path(root: Path, day: date) -> Path:
    """The file of one day's sales.

    Args:
        root: The store's root.
        day: The day.

    Returns:
        The file.
    """
    return root / FOLDER / str(day.year) / f"{day}.parquet"


def keep(root: Path, day: date, rows: list[Sale]) -> None:
    """Write one day's sales.

    Args:
        root: The store's root.
        day: The day.
        rows: Every collection's sales on it.
    """
    body = io.BytesIO()
    pq.write_table(chain.table(rows), body, compression=COMPRESSION)
    write_atomic(path(root, day), body.getvalue())


def newest(root: Path) -> date:
    """The last day kept.

    Args:
        root: The store's root.

    Returns:
        The day.

    Raises:
        ValueError: No day is kept. The history is too long for a tick, so
            ``scripts/nft_collections.py`` pulls it first.
    """
    kept = [f.stem for f in (root / FOLDER).glob("*/*.parquet")]
    if not kept:
        raise ValueError(f"no day in {FOLDER}: pull the history with scripts/nft_collections.py")
    return date.fromisoformat(max(kept))


def sales(root: Path, collection: str, first: date, last: date) -> list[Sale]:
    """One collection's sales.

    Args:
        root: The store's root.
        collection: Its contract's address.
        first: The first day.
        last: The last day. Each day between them must have its file.

    Returns:
        The sales, in time order.
    """
    found = []
    for n in range((last - first).days + 1):
        rows = pq.read_table(path(root, first + n * DAY),
                             filters=pc.field("collection") == collection)  # fmt: skip
        found += [Sale(**row) for row in rows.to_pylist()]
    return found


def catch_up(root: Path, until: date, read: Read) -> str | None:
    """Add each day that the store doesn't have yet.

    Args:
        root: The store's root.
        until: The last day to add.
        read: Reads one day.

    Returns:
        Why it stopped before ``until``, or None.
    """
    first = newest(root) + DAY
    days = [first + n * DAY for n in range((until - first).days + 1)]
    progress = Progress(f"{DATASET} days", len(days))
    for day in days:
        try:
            keep(root, day, read(day))
        except chain.DayMissing as missing:
            return str(missing)
        progress.step()
    return None


def fetch(symbol: str, horizon: str, last: str | None, root: Path | None = None,
          read: Read = chain.read, now: datetime | None = None) -> list[Bar]:  # fmt: skip
    """Pull one collection's daily bars.

    Args:
        symbol: The contract's address, in lower case.
        horizon: Unused: the bars are daily.
        last: The time of the last stored bar, or None. A day never changes, so only later days
            are read.
        root: The store's root, which the tick passes (``fetchers.ROOTED``).
        read: Reads one day's sales.
        now: The time of the pull, or None for the clock's time.

    Returns:
        A bar for each whole day since ``last``, or since the collection's first sale.

    Raises:
        ValueError: The symbol isn't an address, or there is no root.
        FetchSkipped: The bucket doesn't have yesterday yet. It holds the bars up to the last
            day that the bucket has, and the next tick tries again.
    """
    from open_familyoffice.data.markets.fetchers import PARTIAL, FetchSkipped  # it imports this

    del horizon  # the bars are daily
    if not ADDRESS.fullmatch(symbol):
        raise ValueError(f"{symbol!r} is not a contract's address in lower case")
    if root is None:
        raise ValueError(f"{DATASET} needs the store's root, where the days are kept")
    short = catch_up(root, (now or datetime.now(UTC)).date() - DAY, read)
    end = newest(root)
    first = FIRST if last is None else datetime.fromisoformat(last).date() + DAY
    found = sales(root, symbol, max(FIRST, first - wash.LOOKBACK), end)
    if last is None:
        first = wash.day_of(found[0]) if found else end + DAY
    bars = wash.bars(found, first, end)
    if short:
        raise FetchSkipped(PARTIAL + short if bars else short, bars)
    return bars
