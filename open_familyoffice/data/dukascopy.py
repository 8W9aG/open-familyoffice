"""A currency pair's hourly bars from Dukascopy's free datafeed, back to 2003 (#3287).

Yahoo keeps only about 730 days of hourly bars. Dukascopy, a Swiss bank, serves its own quotes
free at ``datafeed.dukascopy.com``. Each file is LZMA data of fixed records, big-endian:

- a month's hourly candles, ``<SYM>/<YYYY>/<MM>/BID_candles_hour_1.bi5`` (and ``ASK_``),
- a day's minute candles, ``<SYM>/<YYYY>/<MM>/<DD>/BID_candles_min_1.bi5`` (and ``ASK_``),
- an hour's ticks, ``<SYM>/<YYYY>/<MM>/<DD>/<HH>h_ticks.bi5``, with both sides in one file.

``MM`` counts from 00 for January. A candle is six numbers: its start in seconds after the
file's start, then open, close, low and high in points, then volume. A tick is five: its time in
milliseconds after the hour's start, then ask and bid in points, then ask and bid volume.

A month's file comes out some days after the month ends. So the pull reads a finished month's
file. When the month has no file yet, it reads each finished day's minute files. For today, it
reads each finished hour's ticks. Each bar is the mean of the BID and ASK candles of its hour.
So it is a mid price, like Yahoo's. The spread widens around 22:00 UTC, so one side alone
would show false moves there. An hour with no volume on either side, such as a weekend hour, is
left out. Each bar is stamped at its start in UTC, as Yahoo stamps a currency pair's hourly bars.

**One connection (#3845).** The feed is slow to accept a connection, not to give a file. On
2026-12-23, one connection took 23 s to open, and then ten files came over it in 5 s. So every
pull of a process reads its files over the same connection (:mod:`dukascopy_line`).

**The limits (#3612).** The feed can also take minutes to answer. So a later pull of a series
stops after :data:`BUDGET` seconds, and the next tick tries again. A first pull has no limit. A
later pull that stops part of the way keeps the bars that it read, when one of them is new
(#3845). They are the oldest ones, so the next pull goes on from there and no hour is lost. No
pull reads the tick files of the hours when the market is closed (:func:`closed`).
"""

from __future__ import annotations

import lzma
import math
import struct
import time
from collections.abc import Callable, Iterable, Iterator
from datetime import UTC, date, datetime, timedelta
from functools import partial

from labinacan.progress import Progress

from open_familyoffice.costs.quotes import BAR_SPREAD
from open_familyoffice.data.dukascopy_line import DATASET as DATASET
from open_familyoffice.data.dukascopy_line import FAILURES, MAX_BYTES, get
from open_familyoffice.rules.bartime import HOUR
from open_familyoffice.store.store import Bar

FIRST = date(2003, 5, 1)  # the first month of Dukascopy's major currency pairs
OVERLAP = timedelta(hours=3)  # how far before the last bar a later pull starts
SIDES = ("BID", "ASK")
CANDLE = struct.Struct(">5if")  # start, open, close, low, high, volume
TICK = struct.Struct(">3i2f")  # milliseconds, ask, bid, ask volume, bid volume
FIELDS = ("Open", "Close", "Low", "High")  # a candle's prices, in the file's order
# Points a unit of price: a yen pair quotes 3 decimals, the other pairs 5.
POINTS = {"USDJPY": 1e3}
DEFAULT_POINTS = 1e5
BUDGET = 120.0  # the seconds that a later pull of one series may take, retries included
MEMLIMIT = 64 * 1024 * 1024  # memory cap for one LZMA decompressor
FRIDAY, SATURDAY, SUNDAY = 4, 5, 6  # datetime.weekday()

Get = Callable[[str], bytes | None]  # reads one file's packed bytes, or None when there is none
Candle = tuple[datetime, dict[str, float]]  # a side's candle: its start, prices and volume


def closed(hour: datetime) -> bool:
    """Whether the currency market is closed for the whole hour, in winter and in summer.

    The market closes on Friday at 17:00 in New York and opens on Sunday at 17:00. That is
    21:00 UTC in summer and 22:00 UTC in winter.

    Args:
        hour: The hour's start, in UTC.

    Returns:
        True from Friday 22:00 to Sunday 21:00.

    Examples:
        >>> closed(datetime(2024, 1, 5, 22)), closed(datetime(2024, 1, 7, 21))
        (True, False)
    """
    day = hour.weekday()
    return day == SATURDAY or (day == FRIDAY and hour.hour >= 22) or (
        day == SUNDAY and hour.hour < 21)  # fmt: skip


def unpack(packed: bytes, record: struct.Struct) -> list[tuple[float, ...]]:
    """The records of one file.

    Args:
        packed: The file's LZMA bytes. An empty file has no records.
        record: The record's layout: :data:`CANDLE` or :data:`TICK`.

    Returns:
        The records, in the file's order.

    Raises:
        ValueError: The file unpacks to more than :data:`MAX_BYTES`, or to a part record.
    """
    if not packed:
        return []
    decompressor = lzma.LZMADecompressor(memlimit=MEMLIMIT)
    data = decompressor.decompress(packed, max_length=MAX_BYTES)
    if not decompressor.eof:
        raise ValueError(f"{DATASET}: a file unpacks to more than {MAX_BYTES} bytes")
    if len(data) % record.size:
        raise ValueError(f"{DATASET}: {len(data)} bytes is not whole {record.size}-byte records")
    return list(record.iter_unpack(data))


def candles(packed: bytes, start: datetime, points: float) -> list[Candle]:
    """One side's candles from a candle file.

    Args:
        packed: The file's bytes.
        start: The start of the file's month or day, in UTC.
        points: Points a unit of price.

    Returns:
        Each candle's start and its fields ``Open``, ``High``, ``Low``, ``Close`` and
        ``Volume``.
    """
    out = []
    for seconds, *prices, volume in unpack(packed, CANDLE):
        values = {name: price / points for name, price in zip(FIELDS, prices, strict=True)}
        out.append((start + timedelta(seconds=seconds), values | {"Volume": volume}))
    return out


def hours(rows: Iterable[Candle]) -> list[Candle]:
    """Join one side's candles, oldest first, into hourly candles.

    Args:
        rows: The candles, such as a day's minutes, oldest first.

    Returns:
        One candle an hour, stamped at the hour's start: the first open, the highest high,
        the lowest low, the last close and the summed volume.
    """
    joined: dict[datetime, dict[str, float]] = {}
    for start, row in rows:
        hour = start.replace(minute=0, second=0, microsecond=0)
        if (bar := joined.get(hour)) is None:
            joined[hour] = dict(row)
            continue
        bar["High"], bar["Low"] = max(bar["High"], row["High"]), min(bar["Low"], row["Low"])
        bar["Close"] = row["Close"]
        bar["Volume"] += row["Volume"]
    return list(joined.items())


def ticks(packed: bytes, hour: datetime, points: float) -> dict[str, list[Candle]]:
    """An hour's BID and ASK candles from its tick file.

    Args:
        packed: The tick file's bytes.
        hour: The hour's start, in UTC.
        points: Points a unit of price.

    Returns:
        Each side's candle for the hour, by side. A side is empty when the hour has no ticks.
    """
    rows = unpack(packed, TICK)
    out: dict[str, list[Candle]] = {}
    for side, price, volume in (("ASK", 1, 3), ("BID", 2, 4)):
        quotes = [(hour, {"Open": r[price] / points, "High": r[price] / points,
                          "Low": r[price] / points, "Close": r[price] / points,
                          "Volume": float(r[volume])}) for r in rows]  # fmt: skip
        out[side] = hours(quotes)
    return out


def mid(sides: dict[str, list[Candle]]) -> list[Bar]:
    """The bars: the mean of each hour's BID and ASK candles.

    Args:
        sides: Each side's hourly candles.

    Returns:
        A bar for each hour that both sides have, with volume on either side and finite
        prices, oldest first. Its volume is the sum of both sides'. ``Spread`` is the quoted
        spread at its close, ASK less BID, in units of the price.
    """
    ask = dict(sides.get("ASK", []))
    bars = []
    for hour, bid in sorted(sides.get("BID", [])):
        if (other := ask.get(hour)) is None or bid["Volume"] + other["Volume"] <= 0:
            continue
        values = {name: (bid[name] + other[name]) / 2 for name in FIELDS}
        values["Volume"] = bid["Volume"] + other["Volume"]
        values[BAR_SPREAD] = other["Close"] - bid["Close"]
        if all(math.isfinite(v) for v in values.values()):
            bars.append(Bar(hour.isoformat(), values))
    return bars


def months(first: date, last: date) -> list[date]:
    """The first day of each month from ``first``'s to ``last``'s.

    Args:
        first: A day in the first month.
        last: A day in the last month.

    Returns:
        The months, oldest first, or none when ``last`` is before ``first``'s month.

    Examples:
        >>> months(date(2023, 12, 5), date(2024, 1, 1))
        [datetime.date(2023, 12, 1), datetime.date(2024, 1, 1)]
    """
    out, month = [], first.replace(day=1)
    while month <= last:
        out.append(month)
        month = (month + timedelta(days=32)).replace(day=1)
    return out


def folder(symbol: str, day: date) -> str:
    """The datafeed's folder of a month.

    Args:
        symbol: Dukascopy's symbol, such as "EURUSD".
        day: A day in the month.

    Returns:
        The folder, with the month counted from 00. A day's folder is this and the day.

    Examples:
        >>> folder("EURUSD", date(2024, 1, 9))
        'EURUSD/2024/00/'
        >>> folder("EURUSD", date(2024, 12, 9))
        'EURUSD/2024/11/'
    """
    return f"{symbol}/{day.year:04d}/{day.month - 1:02d}/"


def both(read: Get, prefix: str, suffix: str) -> dict[str, bytes] | None:
    """The BID and ASK files of one candle file name, or None when either is missing.

    Args:
        read: Reads one file.
        prefix: The path before the side, such as ``EURUSD/2024/00/``.
        suffix: The name after the side, such as ``_candles_hour_1.bi5``.

    Returns:
        Each side's bytes, by side, or None.
    """
    out = {}
    for side in SIDES:
        if (packed := read(f"{prefix}{side}{suffix}")) is None:
            return None
        out[side] = packed
    return out


def day_bars(symbol: str, day: date, until: datetime, read: Get, points: float,
             since: datetime | None = None) -> Iterator[Bar]:  # fmt: skip
    """One day's bars: from its minute files, or from each closed hour's ticks.

    Some days have no minute files yet, such as today. Such a day is read from its tick files,
    one an hour, from ``since``'s hour up to ``until``. A tick file can take a minute to come,
    so a later pull reads only the hours after its overlap starts.

    Args:
        symbol: Dukascopy's symbol.
        day: The day.
        until: The pull's time less an hour: a bar that starts by then has closed, in UTC.
        read: Reads one file.
        points: Points a unit of price.
        since: The pull's first time, in UTC, or None to read the day from 00:00.

    Yields:
        The day's bars, oldest first, each as soon as its file is read. So a pull that fails
        keeps the hours before the failure.
    """
    if day.weekday() == SATURDAY:
        return  # the market is closed all day
    start = datetime.combine(day, datetime.min.time(), UTC)
    path = f"{folder(symbol, day)}{day.day:02d}/"
    ended = start + timedelta(days=1) <= until + HOUR
    if ended and (packed := both(read, path, "_candles_min_1.bi5")) is not None:
        yield from mid({s: hours(candles(p, start, points)) for s, p in packed.items()})
        return
    hour = start if since is None else max(start, since.replace(minute=0, second=0, microsecond=0))
    while hour <= until and hour < start + timedelta(days=1):
        if not closed(hour) and (packed_ticks := read(f"{path}{hour.hour:02d}h_ticks.bi5")):
            yield from mid(ticks(packed_ticks, hour, points))
        hour += HOUR


def _bars(symbol: str, first: datetime, until: datetime, read: Get) -> Iterator[Bar]:
    """A pair's bars from the files of each month, as :func:`fetch` describes.

    Args:
        symbol: Dukascopy's symbol.
        first: The pull's first time, in UTC.
        until: The pull's time less an hour: a bar that starts by then has closed, in UTC.
        read: Reads one file.

    Yields:
        The bars, oldest first, each as soon as its file is read. A month's file or a day's
        can also give bars before ``first``.
    """
    points = POINTS.get(symbol, DEFAULT_POINTS)
    wanted = months(first.date(), until.date())
    progress = Progress(f"Dukascopy months read for {symbol}", len(wanted))
    for month in wanted:
        progress.step()
        start = datetime.combine(month, datetime.min.time(), UTC)
        # The next month's first day. Any day of the next month gives it.
        following = (month + timedelta(days=32)).replace(day=1)  # pragma: no mutate, equivalent
        end = datetime.combine(following, datetime.min.time(), UTC)
        if end <= until + HOUR:  # a finished month: its last hour has closed
            packed = both(read, folder(symbol, month), "_candles_hour_1.bi5")
            if packed is not None:
                yield from mid({s: candles(p, start, points) for s, p in packed.items()})
                continue
            if following < until.date().replace(day=1):  # older than last month: no history
                continue
        day = max(month, first.date())
        while day < end.date() and day <= until.date():
            yield from day_bars(symbol, day, until, read, points, first)
            day += timedelta(days=1)


def fetch(symbol: str, horizon: str, last: str | None, read: Get | None = None,
          now: datetime | None = None) -> list[Bar]:  # fmt: skip
    """Pull a currency pair's hourly mid bars.

    A first pull starts at :data:`FIRST`. A later pull starts :data:`OVERLAP` before the last
    bar. A month before the current one is read from its two hourly files. When the feed has
    no file for the month before the current one, that month is read day by day. An older
    month with no file is before the pair's history. The current month is read day by day.

    A later pull whose request fails returns the bars before the failure, when one of them is
    after the last bar (#3845). It never skips a file, so the next pull goes on from there. A
    first pull raises the error, so a short history is never taken for the whole one.

    Args:
        symbol: Dukascopy's symbol, such as "EURUSD".
        horizon: "hourly", the only bars that the dataset gives.
        last: The time of the series' last bar, or None for its whole history.
        read: Reads one file of the datafeed. None means :func:`get`, with :data:`BUDGET`
            seconds for a later pull and no limit for a first one.
        now: The time of the pull, or None for the clock's time.

    Returns:
        The closed bars from the start, oldest first.

    Raises:
        ValueError: The horizon isn't hourly.
    """
    if horizon != "hourly":
        raise ValueError(f"{DATASET} gives hourly bars, not {horizon!r}")
    if read is None:
        read = get if last is None else partial(get, deadline=time.monotonic() + BUDGET)
    now = now or datetime.now(UTC)
    until = now - HOUR  # a bar that starts by then has closed
    first = datetime.combine(FIRST, datetime.min.time(), UTC)
    if last is not None:
        first = max(first, datetime.fromisoformat(last) - OVERLAP)
    bars: list[Bar] = []
    try:
        for bar in _bars(symbol, first, until, read):
            if first <= datetime.fromisoformat(bar.time) <= until:
                bars.append(bar)
    except FAILURES:
        # The bars come oldest first, so the newest one says whether the pull got further.
        if last is None or not bars or bars[-1].time <= last:
            raise
    return bars
