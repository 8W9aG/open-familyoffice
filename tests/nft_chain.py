"""A copy of the chain's daily files for the NFT tests, and the events in them (#1711)."""

from datetime import UTC, datetime, timedelta

import pyarrow as pa
import pyarrow.fs as pafs
import pyarrow.parquet as pq

from open_familyoffice.nft import chain, events

WYVERN = min(events.WYVERN)
SEAPORT = min(events.SEAPORT)
ETH = events.WEI
APES, CATS, USDC = ("0x" + c * 40 for c in "acd")
ANN, BOB, CAT, DAN = ("0x" + f"{n:040x}" for n in (0xA1, 0xB0B, 0xCA7, 0xDA2))
FILES = pafs.LocalFileSystem()


def word(value):
    """One word of an event's data: a number, or an address as text."""
    return value[2:].rjust(64, "0") if isinstance(value, str) else f"{value:064x}"


def data(*values):
    """An event's data from its words."""
    return "0x" + "".join(map(word, values))


def seaport(offer, consideration):
    """A filled Seaport order: items of (type, contract, number, amount), and who gets each."""
    asked = [x for *item, to in consideration for x in (*item, to)]
    start = 5 + 4 * len(offer)
    return data(7, ANN, 4 * 32, start * 32, len(offer), *[x for i in offer for x in i],
                len(consideration), *asked)  # fmt: skip


def listing(token, wei, seller=ANN, collection=APES, fee=0):
    """A Seaport order that offers a token for ETH, with a part of the price as a fee."""
    fees = [(0, events.NATIVE, 0, fee, DAN)] if fee else []
    return seaport([(2, collection, token, 1)], [(0, events.NATIVE, 0, wei - fee, seller), *fees])


def blur_2(token, wei, collection=APES, *fee):
    """A packed sale of Blur's second exchange."""
    return data(7, (token << 168) | int(ANN, 16), (wei << 160) | int(collection, 16), *fee)


class Chain:
    """A folder with the public bucket's layout, one day at a time."""

    def __init__(self, root):
        self.root, self.logs, self.moves, self.place = root, [], [], 0

    def log(self, block, tx, contract, body, at, topics=(events.PACKED_SALE,)):
        """Add one log, after the ones before it. A sale's topics hold only its signature."""
        self.place += 1
        self.logs.append({"address": contract, "data": body, "block_number": block,
                          "transaction_index": tx, "log_index": self.place,
                          "block_timestamp": at, "unread": 1,
                          "topics": topics if topics is None else list(topics)})  # fmt: skip

    def move(self, block, tx, contract, sender, receiver, value, at, coin=False):
        """Add a transfer, with its log: an NFT's has no data."""
        self.log(block, tx, contract, data(int(value)) if coin else "0x", at)
        pad = "0x" + "0" * 24
        self.moves.append({"token_address": contract, "from_address": pad + sender[2:],
                           "to_address": pad + receiver[2:], "value": float(value),
                           "block_number": block, "log_index": self.place,
                           "unread": 1})  # fmt: skip

    def write(self, day, whole=True, group=3):
        """Write the day's files, with logs at both ends of the day when it is whole."""
        start = datetime(day.year, day.month, day.day)
        self.log(1, 0, USDC, data(1), start + timedelta(minutes=5))
        if whole:
            self.log(10**6, 0, USDC, data(1), start + timedelta(hours=23, minutes=55))
        for kind, rows in ((chain.LOGS, self.logs), (chain.TRANSFERS, self.moves)):
            folder = self.root / kind / f"date={day}"
            folder.mkdir(parents=True)
            pq.write_table(pa.Table.from_pylist(rows), folder / "part.parquet",
                           row_group_size=group)  # fmt: skip
            (folder / "empty").touch()
        self.logs, self.moves, self.place = [], [], 0


def stamp(when):
    """A time with no zone, in UTC, as POSIX seconds."""
    return int(when.replace(tzinfo=UTC).timestamp())
