"""The depth of Binance's perpetual futures near the price, from its free daily files (#4696).

Binance puts one file a day for each USD-M future on ``data.binance.vision``, from 2023-01-01. A
file has a snapshot about every 30 seconds. It gives the size and the value in dollars of all
orders within 1%, 2%, 3%, 4% and 5% of the price, on each side. The
files from 2026-01-15 have 0.2% too.

- **Which futures.** :func:`products` gives each registered Coinbase product that has a future
  whose files still come. The history of a product of :data:`ENDED` is in the store, but the tick
  asks for no more.
- **The table.** ``binance_depth/<product>/<YYYY-MM>.jsonl.gz`` has the first snapshot of each
  hour (:func:`read_snapshots`). ``at`` is its time. ``known`` is when Binance published the file,
  in seconds since 1970, which is when the row was known. That is some hours after the day ended,
  and it was July 2023 for the first months. ``bids`` and ``asks`` have one ``[size, value]`` for
  each distance in percent, such as "1".
- **When.** :func:`pull` runs in each tick until the file of the day before is there. It asks only
  for the last :data:`WINDOW` days. :func:`main` pulls a longer history into a folder.

These are perpetual futures on another venue, not the spot books of Coinbase that we would trade.
So don't use them for Coinbase's depth before the two are compared.

Binance gives the files under CC BY-NC-SA 4.0 and its own dataset terms. The rows stay private, and
a published figure must credit Binance Vision under the same licence.
"""

from __future__ import annotations

import argparse
import gzip
import io
import json
import math
import urllib.error
import zipfile
from collections.abc import Iterable, Sequence
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

from labinacan.progress import Progress

from open_familyoffice.data.markets import web
from open_familyoffice.data.markets.credit import dtcc
from open_familyoffice.order_books import snapshots
from open_familyoffice.schedule import DAILY, due
from open_familyoffice.storage.files import write_atomic
from open_familyoffice.store.store import KNOWN, Store, series_key
from open_familyoffice.units import Registry, Source

DATASET = "binance-book-depth"  # the dataset's registry id
FOLDER = "binance_depth"  # the store's folder of each product's files
URL = ("https://data.binance.vision/data/futures/um/daily/bookDepth/"
       "{future}/{future}-bookDepth-{day}.zip")  # fmt: skip
FIRST = date(2023, 1, 1)  # the day of the oldest file
NEVER = frozenset({"REP-USD"})  # the products with no file at all
ENDED = frozenset({"EOS-USD", "OXT-USD"})  # those whose files stopped, in 2025-05 and 2026-04
WINDOW = 7  # the days before a tick that it asks for, so that a late file is not lost
LATE = 3  # the days with no new file after which a pull has failed
HEADER = "timestamp,percentage,depth,notional"  # a file's columns
DAY, HOUR, SECOND = 10, 13, 19  # the lengths of "2026-12-27", "2026-12-27 09" and the whole time
MAX = 32 * 1024 * 1024  # the most bytes of one file, not zipped: BTC's have about 2 MB
ABSENT = 404  # the HTTP status of a file that is not there
JOBS = 6  # the files that a history pull reads at once

Row = dict[str, Any]


def products(registry: Registry) -> list[str]:
    """The Coinbase products whose futures still get files.

    Args:
        registry: The registry.

    Returns:
        The products, such as "BTC-USD", in the registry's order.
    """
    listed = snapshots.wanted(registry).get(snapshots.COINBASE, [])
    return [p for p in listed if p not in NEVER | ENDED]


def url(product: str, day: date) -> str:
    """The URL of one product's file of one day.

    Args:
        product: The Coinbase product.
        day: The day, in UTC.

    Returns:
        The URL of its future's file.

    Examples:
        >>> url("BTC-USD", date(2026, 12, 27)).rpartition("/")[2]
        'BTCUSDT-bookDepth-2026-12-27.zip'
    """
    return URL.format(future=product.removesuffix("-USD") + "USDT", day=day)


def _lines(data: bytes, what: str) -> list[str]:
    """The lines of a day's zip file, without the header.

    Args:
        data: The zip file, which holds one CSV.
        what: What it is, for an error.

    Returns:
        The CSV's lines.

    Raises:
        ValueError: The zip file doesn't hold one CSV, or its columns are not :data:`HEADER`.
    """
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        names = archive.namelist()
        if len(names) != 1:
            raise ValueError(f"{what}: the zip file has {len(names)} files, not 1")
        header, *lines = web.unzip(archive, names[0], what, MAX).decode().splitlines()
    if header != HEADER:
        raise ValueError(f"{what}: the columns are {header}")
    return lines


def _is_time(stamp: str) -> bool:
    """Whether a row's time is a real one, such as "2026-12-27 09:00:07".

    Args:
        stamp: The time, as the file writes it.

    Returns:
        False for another form, or for an hour such as 24.
    """
    try:
        return f"{datetime.fromisoformat(stamp):%Y-%m-%d %H:%M:%S}" == stamp
    except ValueError:
        return False


def read_snapshots(data: bytes, day: date, what: str, span: int = HOUR) -> list[Row]:
    """The snapshots of a day's file, with no ``known``.

    It parses only the lines of the snapshots that it keeps. A file has about 28,000 lines, and
    the history has about 20,000 files.

    Args:
        data: The zip file.
        day: The file's day.
        what: What it is, for an error.
        span: Keep the first snapshot of each hour (:data:`HOUR`), or every one (:data:`SECOND`).

    Returns:
        The snapshots, oldest first, as the module describes a row.

    Raises:
        ValueError: The file has no snapshot, one of another day or with no real time, a percentage
            that is not a finite number, or a value that is not one of 0 or more.
    """
    lines = _lines(data, what)
    first: dict[str, str] = {}
    for stamp in sorted({line[:SECOND] for line in lines}):
        first.setdefault(stamp[:span], stamp)
    if not first:
        raise ValueError(f"{what}: no snapshot")
    found: dict[str, Row] = {
        stamp: {"at": f"{stamp.replace(' ', 'T')}+00:00", "bids": {}, "asks": {}}
        for stamp in first.values()
    }
    for line in lines:
        row = found.get(line[:SECOND])
        if row is None:
            continue
        percent, *pair = map(float, line[SECOND + 1 :].split(","))
        # float() also reads "nan" and "inf", and every comparison with nan is False.
        good = math.isfinite(percent) and all(0 <= x < math.inf for x in pair)
        if line[:DAY] != day.isoformat() or not _is_time(line[:SECOND]) or not good:
            raise ValueError(f"{what}: a bad row, {line}")
        row["bids" if percent < 0 else "asks"][f"{abs(percent):g}"] = pair
    return list(found.values())


def fetch_day(product: str, day: date, read: dtcc.Read) -> list[Row]:
    """The hourly rows of one product's file of one day. An HTTP error but a 404 goes through.

    Args:
        product: The Coinbase product.
        day: The day, in UTC.
        read: Reads a URL, with the time that the file was published.

    Returns:
        The rows, or none when there is no file.
    """
    where = url(product, day)
    try:
        data, published = read(where)
    except urllib.error.HTTPError as error:
        if error.code != ABSENT:
            raise
        return []
    return [row | {KNOWN: published} for row in read_snapshots(data, day, where)]


def _file(root: Path, product: str, month: str) -> Path:
    """The file of a product's rows of one month, under a store's root.

    Args:
        root: The store's root.
        product: The Coinbase product.
        month: The month, as YYYY-MM.

    Returns:
        The path.
    """
    return root / FOLDER / product / f"{month}.jsonl.gz"


def read_rows(root: Path, product: str, month: str) -> list[Row]:
    """A product's rows of one month.

    Args:
        root: The store's root.
        product: The Coinbase product.
        month: The month, as YYYY-MM.

    Returns:
        The rows, oldest first, or none when there is no file.
    """
    path = _file(root, product, month)
    if not path.is_file():
        return []
    return [json.loads(line) for line in gzip.decompress(path.read_bytes()).splitlines()]


def save(root: Path, product: str, rows: Iterable[Row]) -> None:
    """Keep some rows with a product's earlier ones. A row that is there already stays as it is.

    Args:
        root: The store's root.
        product: The Coinbase product.
        rows: The new rows, in any order.
    """
    months: dict[str, list[Row]] = {}
    for row in rows:
        months.setdefault(row["at"][:7], []).append(row)
    for month, new in months.items():
        merged = {row["at"]: row for row in (*new, *read_rows(root, product, month))}
        lines = [json.dumps(merged[at], separators=(",", ":")) + "\n" for at in sorted(merged)]
        # The same rows give the same bytes, as the header has a fixed time.
        text = "".join(lines).encode()
        packed = gzip.compress(text, mtime=0)  # pragma: no mutate, equivalent: any fixed time
        write_atomic(_file(root, product, month), packed)


def missing(root: Path, product: str, days: Sequence[date]) -> list[date]:
    """The days of which a product has no row.

    Args:
        root: The store's root.
        product: The Coinbase product.
        days: The days to look for.

    Returns:
        Those with no row, in the same order.
    """
    months = {f"{day:%Y-%m}" for day in days}
    have = {row["at"][:10] for month in months for row in read_rows(root, product, month)}
    return [day for day in days if day.isoformat() not in have]


def _pull_one(store: Store, product: str, now: datetime, read: dtcc.Read) -> tuple[str, int]:
    """Pull the files of the last days that a product has no row of.

    Args:
        store: The store.
        product: The Coinbase product.
        now: The tick's time.
        read: Reads a URL (:func:`dtcc.read`).

    Returns:
        The status, and the number of new rows. The status is "ok" once the file of the day before
        is kept. Until then it says that the file is not out, as an error after :data:`LATE` days.
    """
    today = now.astimezone(UTC).date()
    days = [today - timedelta(days=n) for n in range(WINDOW, 0, -1)]
    new = 0
    for day in missing(store.root, product, days):
        rows = fetch_day(product, day, read)
        save(store.root, product, rows)
        new += len(rows)
    left = missing(store.root, product, days)
    if days[-1] not in left:
        return "ok", new
    if set(days[-LATE:]) <= set(left):
        return f"error: no file for the last {LATE} days", new
    return f"the file of {days[-1]} is not out yet", new


def pull(registry: Registry, store: Store, now: datetime, read: dtcc.Read) -> dict[str, str]:
    """Pull the newest files of each product that is due, and log each pull.

    Args:
        registry: The registry.
        store: The store.
        now: The tick's time.
        read: Reads a URL, with the time that the file was published (:func:`dtcc.read`).

    Returns:
        Each product's status by its key (``store.series_key``): "ok", "not due", that the file is
        not out yet, or why the pull failed. Only "ok" makes the product not due until the next
        day.
    """
    statuses = {}
    for product in products(registry):
        series = Source(DATASET, product)
        key = series_key(series)
        if not due(store.last_pull(series), DAILY, now):
            statuses[key] = "not due"
            continue
        new = 0
        try:
            status, new = _pull_one(store, product, now, read)
        except Exception as error:  # noqa: BLE001 (one failed file mustn't stop the tick)
            status = web.redact(f"error: {type(error).__name__}: {error}")[:300]
        store.log_pull(series, now, status, new)
        if status == "ok":
            store.pulled(series, now)
        statuses[key] = status
    return statuses


def history(root: Path, product: str, days: Sequence[date], read: dtcc.Read) -> list[date]:
    """Pull a product's files of many days that a store has no row of. A rerun goes on from there.

    Args:
        root: The store's root.
        product: The Coinbase product.
        days: The days.
        read: Reads a URL (:func:`dtcc.read`).

    Returns:
        The days that have no file.
    """
    wanted: dict[str, list[date]] = {}
    for day in missing(root, product, days):
        wanted.setdefault(f"{day:%Y-%m}", []).append(day)
    progress = Progress(f"Binance depth files of {product}", sum(map(len, wanted.values())))
    absent = []
    with ThreadPoolExecutor(JOBS) as pool:
        for part in wanted.values():  # a month at a time, so its file is written once
            kept: list[Row] = []
            for day, rows in pool.map(lambda d: (d, fetch_day(product, d, read)), part):
                progress.step()
                kept += rows
                if not rows:
                    absent.append(day)
            save(root, product, kept)
    return absent


def main(argv: Sequence[str] | None = None) -> None:
    """Pull the history of some products into a folder, and print the days that have no file.

    Args:
        argv: The arguments, or None for the command line's.
    """
    parser = argparse.ArgumentParser(description="Pull Binance's daily depth files (#4696).")
    parser.add_argument("products", nargs="+", help="Coinbase products, such as BTC-USD")
    parser.add_argument("--root", type=Path, required=True, help="the staging store's folder")
    parser.add_argument("--since", type=date.fromisoformat, default=FIRST, help="the first day")
    parser.add_argument("--until", type=date.fromisoformat, required=True, help="the last day")
    args = parser.parse_args(argv)
    days = [args.since + timedelta(days=n) for n in range((args.until - args.since).days + 1)]
    for product in args.products:
        absent = history(args.root, product, days, dtcc.read)
        print(f"{product}: no file for {len(absent)} of {len(days)} days:", *absent, flush=True)


if __name__ == "__main__":
    main()
