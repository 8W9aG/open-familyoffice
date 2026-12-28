"""One day of NFT sales, read from AWS's public copy of Ethereum (#1711).

The bucket has one folder of Parquet files for each day of the chain's logs and of its token
transfers. It needs no key, and the files for a day arrive a few hours after its end. The logs
give the marketplaces' events. The transfers beside an event, in the same transaction, give the
wallets that sold and bought. An ERC-721 transfer is one whose event has no data: an ERC-20
transfer has its amount there.

The source keeps a token's number as a float, so two numbers above 2**53 can look the same. Only
contracts with hashes as numbers, such as ENS's names, have such numbers.
"""

from __future__ import annotations

import functools
from collections import defaultdict
from collections.abc import Callable, Collection, Iterator
from datetime import UTC, date, datetime, timedelta
from typing import Any, NamedTuple

import certifi
import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.fs as pafs
import pyarrow.parquet as pq

from open_familyoffice.nft import events

# Read the parts of a file ahead, which changes the speed and not what is read.
opened = functools.partial(pq.ParquetFile, pre_buffer=True)
BUCKET = "aws-public-blockchain/v1.0/eth"
REGION = "us-east-2"
LOGS, TRANSFERS = "logs", "token_transfers"  # the folders of the bucket that a day needs
LOG_COLUMNS = ["address", "data", "block_number", "transaction_index", "log_index",
               "block_timestamp"]  # fmt: skip
TOPICS = "topics"  # an event's signature, then its indexed fields
MOVE_COLUMNS = ["token_address", "from_address", "to_address", "value", "block_number", "log_index"]
SHIFT = 1 << 20  # more than the logs or the transactions of any block, so a key is one number
EDGE = timedelta(minutes=10)  # a whole day's first and last logs are this close to its ends
# A coin transfer of this share of a price is its payment, less the fees. The source keeps an amount
# as a float, which can round to a little more than the price.
PAYMENT = (0.8, 1.000001)
SCHEMA = pa.schema([("time", pa.int64()), ("venue", pa.string()), ("collection", pa.string()),
                    ("token", pa.float64()), ("seller", pa.string()), ("buyer", pa.string()),
                    ("eth", pa.float64())])  # fmt: skip


class DayMissing(Exception):
    """The bucket doesn't have the whole day yet."""


class Sale(NamedTuple):
    """One token's sale: its block's time, the venue, the token, the two wallets and the price."""

    time: int
    venue: str
    collection: str
    token: float
    seller: str
    buyer: str
    eth: float


class Event(NamedTuple):
    """One event of a marketplace's contract, with its place in its block."""

    log: int
    time: int
    contract: str
    data: str


class Move(NamedTuple):
    """One token transfer. ``nft`` is whether it moved an ERC-721 token, and not a coin."""

    log: int
    contract: str
    sender: str
    receiver: str
    value: float
    nft: bool


def bucket() -> pafs.FileSystem:
    """The public bucket, read with no key.

    Returns:
        The file system. It trusts certifi's certificates: the ones that pyarrow finds by itself
        depend on the machine.
    """
    return pafs.S3FileSystem(anonymous=True, region=REGION, tls_ca_file_path=certifi.where())


def parts(source: pafs.FileSystem, root: str, kind: str, day: date) -> list[pq.ParquetFile]:
    """The files of one day.

    Args:
        source: The file system.
        root: The folder that holds the kinds.
        kind: :data:`LOGS` or :data:`TRANSFERS`.
        day: The day, in UTC.

    Returns:
        The open files.

    Raises:
        DayMissing: The day has no file.
    """
    folder = pafs.FileSelector(f"{root}/{kind}/date={day}", allow_not_found=True)
    found = [f.path for f in source.get_file_info(folder) if f.size]
    if not found:
        raise DayMissing(f"no {kind} for {day}")
    return [opened(source.open_input_file(path)) for path in sorted(found)]


def groups(files: list[pq.ParquetFile], columns: list[str]
           ) -> Iterator[tuple[pa.Table, Callable[[str], pa.ChunkedArray]]]:  # fmt: skip
    """The tables of some files, one row group at a time, so that a day fits in memory.

    Args:
        files: The files.
        columns: The columns to read.

    Yields:
        Each row group, and what reads one more of its columns.
    """

    def column(file: pq.ParquetFile, number: int, name: str) -> pa.ChunkedArray:
        """One column of a row group.

        Args:
            file: The file.
            number: The row group's number.
            name: The column.

        Returns:
            Its values.
        """
        return file.read_row_group(number, columns=[name])[name]

    for file in files:
        for number in range(file.num_row_groups):
            more = functools.partial(column, file, number)
            yield file.read_row_group(number, columns=columns), more


def filled(rows: list[dict[str, Any]], mine: pa.Array,
           more: Callable[[str], pa.ChunkedArray]) -> list[bool]:  # fmt: skip
    """Which of the marketplaces' events can be a sale (#4800).

    Anyone can cancel an order of their own on Blur's second exchange, with any numbers and at no
    price. The data of that event can look like a sale's.

    Args:
        rows: The events, each with its ``address`` and ``data``.
        mine: Which rows of the row group are these events.
        more: Reads one more column of the row group. The topics are the largest, so it reads them
            only when the data of an event can't tell (:func:`events.unclear`).

    Returns:
        For each event, False when it is another event than a sale.
    """
    clear = [not events.unclear(row["address"], row["data"]) for row in rows]
    if all(clear):
        return clear
    topics = more(TOPICS).filter(mine).to_pylist()
    found = zip(clear, topics, strict=True)  # pragma: no mutate, equivalent: one length
    return [ok or (names or [])[:1] == [events.PACKED_SALE] for ok, names in found]


def key(table: pa.Table, column: str) -> np.ndarray[Any, np.dtype[np.int64]]:
    """One number for each row's place on the chain.

    Args:
        table: The rows.
        column: The place in the block: ``log_index`` or ``transaction_index``.

    Returns:
        The block's number times :data:`SHIFT`, plus the place.
    """
    block, place = (table[c].to_numpy().astype(np.int64) for c in ("block_number", column))
    places: np.ndarray[Any, np.dtype[np.int64]] = block * SHIFT + place
    return places


def whole(first: datetime, last: datetime, day: date) -> bool:
    """Whether logs cover a day from its start to its end.

    Args:
        first: The first log's time, in UTC with no zone.
        last: The last log's time.
        day: The day.

    Returns:
        Whether both are within :data:`EDGE` of the day's ends.
    """
    start = datetime(day.year, day.month, day.day)
    return first - start <= EDGE and start + timedelta(days=1) - last <= EDGE


def read_logs(files: list[pq.ParquetFile], day: date,
              contracts: Collection[str] = events.VENUES.keys(),
              ) -> tuple[dict[int, list[Event]], dict[int, tuple[int, bool]]]:  # fmt: skip
    """The marketplaces' events of a day, and the logs beside them.

    Args:
        files: The day's logs.
        day: The day.
        contracts: The marketplaces' contracts.

    Returns:
        The events by their transaction's key, and by each log's key in those transactions, the
        transaction's key and whether the log has no data.

    Raises:
        DayMissing: The files don't cover the whole day.
    """
    venues = pa.array(sorted(contracts))
    found: dict[int, list[Event]] = defaultdict(list)
    spans, logs, txs, bare = [], [], [], []
    for table, more in groups(files, LOG_COLUMNS):
        limits = pc.min_max(table["block_timestamp"]).as_py()
        spans += [limits["min"], limits["max"]]
        tx = key(table, "transaction_index")
        logs.append(key(table, "log_index"))
        txs.append(tx)
        bare.append(pc.equal(table["data"], "0x").to_numpy())
        mine = pc.is_in(table["address"], venues)
        rows = table.filter(mine).to_pylist()
        owners = tx[mine.to_numpy()].tolist()
        sold = filled(rows, mine, more)
        pairs = zip(owners, rows, sold, strict=True)  # pragma: no mutate, equivalent: one length
        for owner, row, sale in pairs:
            if sale:
                when = int(row["block_timestamp"].replace(tzinfo=UTC).timestamp())
                found[owner].append(Event(row["log_index"], when, row["address"], row["data"]))
    if not spans or not whole(min(spans), max(spans), day):
        raise DayMissing(f"the {LOGS} for {day} are not complete")
    all_txs = np.concatenate(txs)
    beside = np.isin(all_txs, np.array(list(found)))
    place, owner_tx, empty = (np.concatenate(x)[beside].tolist() for x in (logs, txs, bare))
    near = zip(owner_tx, empty, strict=True)  # pragma: no mutate, equivalent: one length
    return found, dict(zip(place, near, strict=True))  # pragma: no mutate, equivalent: one length


def read_moves(files: list[pq.ParquetFile],
               logs: dict[int, tuple[int, bool]]) -> dict[int, list[Move]]:  # fmt: skip
    """The token transfers in the transactions of the marketplaces' events.

    Args:
        files: The day's transfers.
        logs: The logs beside the events (:func:`read_logs`).

    Returns:
        The transfers by their transaction's key, in the order of their logs.
    """
    wanted = np.array(list(logs))
    found: dict[int, list[Move]] = defaultdict(list)
    for table, _ in groups(files, MOVE_COLUMNS):
        places = key(table, "log_index")
        mine = np.isin(places, wanted)
        rows = table.filter(pa.array(mine)).to_pylist()
        own = places[mine].tolist()
        pairs = zip(own, rows, strict=True)  # pragma: no mutate, equivalent: one length
        for place, row in pairs:
            tx, bare = logs[place]
            found[tx].append(Move(
                row["log_index"], row["token_address"], events.address(row["from_address"]),
                events.address(row["to_address"]), float(row["value"] or 0), bare))  # fmt: skip
    return {tx: sorted(moves) for tx, moves in found.items()}


def wyvern(price: int, moves: list[Move]) -> list[events.Offer]:
    """The tokens in one sale of Wyvern's, from the transfers just before its event.

    Args:
        price: The sale's price, in the units of its coin.
        moves: The transfers since the sale before it in the transaction.

    Returns:
        The sales. None when a coin other than wrapped ETH paid the price.
    """
    coins = [m for m in moves if not m.nft and m.contract not in events.ETHER]
    low, high = (price * share for share in PAYMENT)
    if price <= 0 or any(low <= m.value <= high for m in coins):
        return []
    moved = dict.fromkeys((m.contract, int(m.value)) for m in moves if m.nft)
    return events.split(list(moved), price)


def sales(found: list[Event], moves: list[Move]) -> list[Sale]:
    """The sales in one transaction.

    An aggregator buys a token and passes it on in the same transaction. So a token's buyer is
    the last wallet that got it there. Two orders that Seaport matched with each other are two
    events for one transfer. They count once, at the higher price: the lower leaves out the fees.

    Args:
        found: The marketplaces' events.
        moves: The transaction's transfers, in order.

    Returns:
        The sales. A token that no ERC-721 transfer moved gives none, and neither does a token
        that its contract minted in the transaction.
    """
    sold: dict[tuple[str, float], list[tuple[int, Event]]] = defaultdict(list)
    before = 0  # the first log that can belong to the next Wyvern sale
    for event in sorted(found):
        price = events.wyvern_price(event.contract, event.data)
        if price is None:
            offers = events.offers(event.contract, event.data)
        else:
            offers = wyvern(price, [m for m in moves if m.log in range(before, event.log)])
            before = event.log
        for offer in offers:
            sold[offer.collection, float(offer.token)].append((offer.wei, event))
    out = []
    for (collection, token), orders in sold.items():
        path = [m for m in moves if m.nft and m.contract == collection and m.value == token]
        if len(orders) > len(path):
            orders = sorted(orders)[len(orders) - len(path) :]
        for n, (wei, event) in enumerate(orders):
            seller, last = path[n].sender, path[-1 if n == len(orders) - 1 else n]
            if seller != events.NATIVE:
                out.append(Sale(event.time, events.VENUES[event.contract], collection, token,
                                seller, last.receiver, wei / events.WEI))  # fmt: skip
    return out


def read(day: date, source: pafs.FileSystem | None = None, root: str = BUCKET) -> list[Sale]:
    """Every sale of an ERC-721 token for ETH on one day.

    Args:
        day: The day, in UTC.
        source: The file system, or None for the public bucket.
        root: The folder in it.

    Returns:
        The sales, in the order of their transactions. :func:`parts` and :func:`read_logs` raise
        DayMissing when the bucket doesn't have the whole day.
    """
    source = source or bucket()
    logs, transfers = (parts(source, root, kind, day) for kind in (LOGS, TRANSFERS))
    found, beside = read_logs(logs, day)
    moves = read_moves(transfers, beside)
    return [s for tx in sorted(found) for s in sales(found[tx], moves.get(tx, []))]


def table(rows: list[Sale]) -> pa.Table:
    """The sales as a table, to keep in a file.

    Args:
        rows: The sales.

    Returns:
        The table.
    """
    return pa.Table.from_pylist([r._asdict() for r in rows], schema=SCHEMA)
