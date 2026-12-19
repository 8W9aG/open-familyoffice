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

**The limits (#3612).** The feed can take minutes to give a file. The hourly tick pulls every
series before a strategy acts, so a slow file would stop them all. So a later pull of a series
fails after :data:`BUDGET` seconds, and the next tick tries again. A first pull has no limit. No
pull reads the tick files of the hours when the market is closed (:func:`closed`).
"""

from __future__ import annotations

import lzma
import math
import struct
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Iterable
from datetime import UTC, date, datetime, timedelta
from functools import partial
from typing import Any

from labinacan.progress import Progress

from open_familyoffice.bartime import HOUR
from open_familyoffice.data.markets import web
from open_familyoffice.store import Bar

DATASET = "dukascopy"  # the dataset's id in the registry
URL = "https://datafeed.dukascopy.com/datafeed/"
FIRST = date(2003, 5, 1)  # the first month of Dukascopy's major currency pairs
OVERLAP = timedelta(hours=3)  # how far before the last bar a later pull starts
SIDES = ("BID", "ASK")
CANDLE = struct.Struct(">5if")  # start, open, close, low, high, volume
TICK = struct.Struct(">3i2f")  # milliseconds, ask, bid, ask volume, bid volume
FIELDS = ("Open", "Close", "Low", "High")  # a candle's prices, in the file's order
SPREAD = "Spread"  # a bar's quoted spread at its close: ASK less BID (#3287)
# Points a unit of price: a yen pair quotes 3 decimals, the other pairs 5.
POINTS = {"USDJPY": 1e3}
DEFAULT_POINTS = 1e5
MAX_BYTES = 8_000_000  # the most that a file may hold when unpacked: an hour's ticks are less
RETRIES = 8  # the retries of a request that fails or times out
WAIT = 10.0  # the first pause before a retry, in seconds; each later pause is longer
TIMEOUT = 60.0  # the most seconds that one request waits
BUDGET = 120.0  # the seconds that a later pull of one series may take, retries included
FRIDAY, SATURDAY, SUNDAY = 4, 5, 6  # datetime.weekday()
AGENT = f"open-familyoffice ({web.REPOSITORY})"  # the User-Agent: the project, not a browser

Get = Callable[[str], bytes | None]  # reads one file's packed bytes, or None when there is none
Candle = tuple[datetime, dict[str, float]]  # a side's candle: its start, prices and volume


def get(path: str, deadline: float = math.inf) -> bytes | None:
    """One file of the datafeed, tried again when the feed fails or is slow.

    A request that fails :data:`RETRIES` + 1 times raises its last error, an ``OSError``. So does
    one that fails when its next try would start after the deadline.

    Args:
        path: The file's path under :data:`URL`.
        deadline: The time on ``time.monotonic``'s clock when the pull must end. By
            default there is none.

    Returns:
        The file's packed bytes, or None when the feed has no such file (404).

    Raises:
        TimeoutError: The deadline is past before the first try.
    """
    if time.monotonic() >= deadline:
        raise TimeoutError(f"{DATASET}: no time left to read {path}")
    # urllib writes a header's name in its own case, so a mutant of the case is equivalent.
    agent = {"User-Agent": AGENT}  # pragma: no mutate
    # A fixed https URL and a path that the module builds.
    request = urllib.request.Request(URL + path, headers=agent)  # noqa: S310
    for attempt in range(RETRIES + 1):  # pragma: no mutate, equivalent: the last one raises
        try:
            wait = min(TIMEOUT, deadline - time.monotonic())
            with urllib.request.urlopen(request, timeout=wait) as response:  # noqa: S310
                return _body(response, path, deadline)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if attempt == RETRIES or _late(attempt, deadline):
                raise
        except OSError:  # a timeout or a reset connection
            if attempt == RETRIES or _late(attempt, deadline):
                raise
        time.sleep(WAIT * (attempt + 1))
    return None  # pragma: no cover, the last attempt returns or raises


def _body(response: Any, path: str, deadline: float) -> bytes:
    """A reply's body, at most one byte over :data:`MAX_BYTES`, read before the deadline.

    ``read1`` returns after one read of the connection, so the time is checked between reads.
    ``read`` would wait for all the bytes, and the request's timeout limits only one wait.

    Args:
        response: The open reply.
        path: The file's path, for the error.
        deadline: The time on ``time.monotonic``'s clock when the pull must end.

    Returns:
        The bytes.

    Raises:
        TimeoutError: The deadline passed before the body ended.
    """
    body = b""
    while chunk := response.read1(min(web.CHUNK, MAX_BYTES + 1 - len(body))):
        body += chunk
        if time.monotonic() >= deadline:
            raise TimeoutError(f"{DATASET}: no time left to read {path}")
    return body


def _late(attempt: int, deadline: float) -> bool:
    """Whether the try after a failed one would start at the deadline or later.

    Args:
        attempt: The failed try's number, from 0.
        deadline: The time on ``time.monotonic``'s clock when the pull must end.

    Returns:
        True when the pause before the next try uses up the time.
    """
    return time.monotonic() + WAIT * (attempt + 1) >= deadline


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
    decompressor = lzma.LZMADecompressor()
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
        values[SPREAD] = other["Close"] - bid["Close"]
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
             since: datetime | None = None) -> list[Bar]:  # fmt: skip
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

    Returns:
        The day's bars.
    """
    if day.weekday() == SATURDAY:
        return []  # the market is closed all day
    start = datetime.combine(day, datetime.min.time(), UTC)
    path = f"{folder(symbol, day)}{day.day:02d}/"
    ended = start + timedelta(days=1) <= until + HOUR
    if ended and (packed := both(read, path, "_candles_min_1.bi5")) is not None:
        return mid({s: hours(candles(p, start, points)) for s, p in packed.items()})
    sides: dict[str, list[Candle]] = {s: [] for s in SIDES}
    hour = start if since is None else max(start, since.replace(minute=0, second=0, microsecond=0))
    while hour <= until and hour < start + timedelta(days=1):
        if not closed(hour) and (packed_ticks := read(f"{path}{hour.hour:02d}h_ticks.bi5")):
            for side, rows in ticks(packed_ticks, hour, points).items():
                sides[side] += rows
        hour += HOUR
    return mid(sides)


def fetch(symbol: str, horizon: str, last: str | None, read: Get | None = None,
          now: datetime | None = None) -> list[Bar]:  # fmt: skip
    """Pull a currency pair's hourly mid bars.

    A first pull starts at :data:`FIRST`. A later pull starts :data:`OVERLAP` before the last
    bar. A month before the current one is read from its two hourly files. When the feed has
    no file for the month before the current one, that month is read day by day. An older
    month with no file is before the pair's history. The current month is read day by day.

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
    points = POINTS.get(symbol, DEFAULT_POINTS)
    wanted = months(first.date(), until.date())
    progress = Progress(f"Dukascopy months read for {symbol}", len(wanted))
    bars: list[Bar] = []
    for month in wanted:
        progress.step()
        start = datetime.combine(month, datetime.min.time(), UTC)
        # The next month's first day. Any day of the next month gives it.
        following = (month + timedelta(days=32)).replace(day=1)  # pragma: no mutate, equivalent
        end = datetime.combine(following, datetime.min.time(), UTC)
        if end <= until + HOUR:  # a finished month: its last hour has closed
            packed = both(read, folder(symbol, month), "_candles_hour_1.bi5")
            if packed is not None:
                bars += mid({s: candles(p, start, points) for s, p in packed.items()})
                continue
            if following < until.date().replace(day=1):  # older than last month: no history
                continue
        day = max(month, first.date())
        while day < end.date() and day <= until.date():
            bars += day_bars(symbol, day, until, read, points, first)
            day += timedelta(days=1)
    return [b for b in bars if first <= datetime.fromisoformat(b.time) <= until]
