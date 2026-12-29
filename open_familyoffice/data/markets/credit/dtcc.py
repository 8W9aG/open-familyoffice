"""Daily spreads of the CDX credit indices, from DTCC's public file of swap trades (#1716).

US rules make each swap trade public soon after it is agreed. DTCC, which collects the reports,
puts each day's credit trades in one file. It is free and needs no login. A day's file holds the
reports from 00:00 to 24:00 UTC. It appears at about 00:15 UTC on the next day, or a day or two
later at a weekend. A bar is known from the time that DTCC gives the file.

DTCC keeps about 28 months of files open, and moves older ones to an archive that refuses a
download. So the store holds more than a new pull can give.

Each bar is about the five-year index that is on the run: the newest series. A new series starts
each March and September (:data:`ROLLS`), and trades at another spread than the one before. A
series also gets a new version when one of its names defaults. The name leaves, the index factor
falls, and the price jumps with no move of the market. CDX high yield did so on 2026-01-15, when
its price rose by 0.9 overnight. So don't subtract two bars' ``spread``. Read ``change``, which
compares a series only with itself, in one version.

The values are derived from the trades. DTCC's pages state no licence for them, so the dataset is
``publish: derived``.
"""

from __future__ import annotations

import csv
import functools
import io
import math
import statistics
import urllib.error
import urllib.request
import zipfile
from collections.abc import Callable, Iterable, Iterator, Mapping
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from email.utils import parsedate_to_datetime
from typing import Any

from labinacan.progress import Progress

from open_familyoffice.data.markets import web
from open_familyoffice.data.markets.credit import cds
from open_familyoffice.store.store import KNOWN, Bar

DATASET = "dtcc-swaps"  # the dataset's id in the registry
# DTCC's dashboard serves the same files, but with no time of publication.
URL = ("https://kgc0418-tdw-data-0.s3.amazonaws.com/cftc/eod/"
       "CFTC_CUMULATIVE_CREDITS_{day:%Y_%m_%d}.zip")  # fmt: skip
HIGH_YIELD = "CDX.NA.HY"
# The day of March and of September from which each index's new series trades. If it falls on a
# weekend, the first bar after it is the new series' first. All 9 rolls from September 2024 to
# September 2026 agree.
ROLLS = {"CDX.NA.IG": 20, HIGH_YIELD: 27}
FIRST = date(2024, 9, 2)  # the oldest file that could be read on 2026-12-27
OVERLAP = timedelta(days=7)  # how far back a later pull starts, for a file that came late
ABSENT = (403, 404)  # the store's answers for a file that is archived or not there yet
MAX = 32 * 1024 * 1024  # the most bytes of one file, not zipped: the largest has 4 MB
# The most bytes of a zipped file, so that the KEPT ones take at most 64 MB. DTCC's have up to
# 0.3 MB, and those of Binance, which binance.py reads with :func:`read`, 0.6 MB.
ZIPPED = 4 * 1024 * 1024
COLUMNS = 1000  # the most columns of a file, about ten times what DTCC's have
KEPT = 16  # the files that a process keeps, so that the second index reads none again

INDEX = "NA/CDS Corp Idx"  # the plain index, not a tranche of it or an option on it
LAST = 10  # the prints at the end of the day whose median is the spread
LEAST = 5  # the fewest prints that make a value
DECIMAL, MONEY, POINTS = "3", "1", "4"  # the notations: a decimal, a price, basis points
# The spreads in basis points, or the prices, that a print may have. A wrong unit falls outside.
BOUNDS = {"CDX.NA.IG": (10.0, 1000.0), HIGH_YIELD: (50.0, 130.0)}

Read = Callable[[str], tuple[bytes, float]]


@dataclass(frozen=True)
class Print:
    """One trade in an index.

    Attributes:
        at: When it was agreed, as DTCC writes it, such as "2026-12-22T14:55:12Z".
        maturity: The index's maturity, as YYYY-MM-DD.
        quote: Its spread in basis points, or its price for high yield.
        notional: Its size in dollars. DTCC caps a large one, so it is a lower bound.
        factor: The share of the index's first notional that is left, or NaN.
    """

    at: str
    maturity: str
    quote: float
    notional: float
    factor: float


def on_the_run(day: date, index: str) -> tuple[date, date]:
    """The maturities of the newest five-year series on a day, and of the one before it.

    Args:
        day: The day.
        index: One of :data:`ROLLS`.

    Returns:
        The two maturities.

    Examples:
        >>> on_the_run(date(2026, 9, 27), "CDX.NA.HY")
        (datetime.date(2031, 12, 20), datetime.date(2031, 6, 20))
        >>> on_the_run(date(2026, 3, 19), "CDX.NA.IG")
        (datetime.date(2030, 12, 20), datetime.date(2030, 6, 20))
    """
    year, roll = day.year, ROLLS[index]
    if day >= date(year, 9, roll):
        return date(year + 5, 12, 20), date(year + 5, 6, 20)
    if day >= date(year, 3, roll):
        return date(year + 5, 6, 20), date(year + 4, 12, 20)
    return date(year + 4, 12, 20), date(year + 4, 6, 20)


def _number(text: str) -> float:
    """A number as DTCC writes it.

    Args:
        text: The text, such as "250,000,000+" for a capped size.

    Returns:
        The number, or NaN when there is none.
    """
    try:
        return float(text.replace(",", "").removesuffix("+"))
    except ValueError:
        return math.nan


def _quote(row: Mapping[str, str], index: str) -> float:
    """A trade's spread in basis points, or its price for high yield.

    DTCC's files give a high yield price of 105.55 as "105.55" in notation 1, and as "0.010555"
    in notation 3.

    Args:
        row: The trade's row.
        index: One of :data:`ROLLS`.

    Returns:
        The quote, or NaN when the row has none in a unit that is known.
    """
    value, notation = _number(row["Spread-Leg 1"]), row["Spread notation-Leg 1"]
    if notation == DECIMAL:
        return value * 10_000
    known = MONEY if index == HIGH_YIELD else POINTS
    return value if notation == known else math.nan


def prints(rows: Iterable[Mapping[str, str]], day: date) -> dict[str, list[Print]]:
    """The usable trades of one day's file, for each index.

    A later row of the file can correct, change or cancel an earlier one, and then the earlier one
    is left out. A part of a package is left out, and so is a trade whose price was set later. So
    is a trade that was agreed on another day, or whose quote is outside :data:`BOUNDS`.

    Args:
        rows: The file's rows.
        day: The file's day.

    Returns:
        The trades, in the order that they were agreed.
    """
    kept = [r for r in rows if r["UPI Underlier Name"] in ROLLS and r["UPI FISN"] == INDEX]
    replaced = {r["Original Dissemination Identifier"] for r in kept
                if r["Action type"] in ("CORR", "EROR", "MODI")}  # fmt: skip
    out: dict[str, list[Print]] = {index: [] for index in ROLLS}
    for row in kept:
        index = row["UPI Underlier Name"]
        low, high = BOUNDS[index]
        quote = _quote(row, index)
        if (row["Action type"] in ("NEWT", "CORR", "MODI")
                and row["Event type"] == "TRAD"
                and row["Dissemination Identifier"] not in replaced
                and row["Package indicator"].lower() != "true"
                and row["Post-priced swap indicator"].lower() != "true"
                and row["Notional currency-Leg 1"] == "USD"
                and row["Execution Timestamp"][:10] == day.isoformat()
                and low <= quote <= high):  # fmt: skip
            out[index].append(Print(row["Execution Timestamp"], row["Expiration Date"], quote,
                                    _number(row["Notional amount-Leg 1"]),
                                    _number(row["Index factor"])))  # fmt: skip
    return {index: sorted(found, key=lambda p: p.at) for index, found in out.items()}


def _spread(quote: float, maturity: date, day: date, index: str) -> float:
    """A quote as a spread in basis points.

    Args:
        quote: The spread in basis points, or the price for high yield.
        maturity: The index's maturity.
        day: The day of the quote.
        index: One of :data:`ROLLS`.

    Returns:
        The spread, to a hundredth of a basis point.
    """
    if index == HIGH_YIELD:
        quote = cds.spread_of(quote, (maturity - day).days / cds.YEAR) * 10_000
    return round(quote, 2)


def _series(trades: list[Print], maturity: date, day: date, index: str) -> dict[str, float]:
    """The last spread of one series on a day, and its factor.

    Args:
        trades: The series' trades of the day, in order: at least one.
        maturity: The series' maturity.
        day: The day.
        index: One of :data:`ROLLS`.

    Returns:
        ``spread`` and ``factor``, the most common index factor of the trades. No ``factor`` when
        no trade has one that can be read.
    """
    last = statistics.median([p.quote for p in trades[-LAST:]])
    values = {"spread": _spread(last, maturity, day, index)}
    if factors := [p.factor for p in trades if math.isfinite(p.factor)]:
        values["factor"] = statistics.mode(factors)
    return values


def summary(found: Iterable[Print], day: date, index: str) -> dict[str, float] | None:
    """One day of an index: the values of its bar, without the change.

    Args:
        found: The index's trades of the day, in order.
        day: The day.
        index: One of :data:`ROLLS`.

    Returns:
        ``spread``, the median of the last :data:`LAST` trades, in basis points; ``day_spread``,
        the median of all of them; ``prints`` and ``notional``, their number and size;
        ``maturity``, the series' maturity as a number such as 20311220; and ``factor``, its index
        factor. High yield has ``price`` too, the quote that ``spread`` comes from.
        ``old_spread`` and ``old_factor`` are the series before's, when it has :data:`LEAST`
        trades. None when the newest series has fewer.
    """
    new, old = on_the_run(day, index)
    by: dict[date, list[Print]] = {new: [], old: []}
    named = {maturity.isoformat(): trades for maturity, trades in by.items()}
    for trade in found:  # another maturity, or a text that isn't a date, counts nowhere
        named.get(trade.maturity, []).append(trade)
    if len(by[new]) < LEAST:
        return None
    quotes = [p.quote for p in by[new]]
    values = _series(by[new], new, day, index) | {
        "day_spread": _spread(statistics.median(quotes), new, day, index),
        "prints": float(len(quotes)),
        "notional": math.fsum(p.notional for p in by[new] if math.isfinite(p.notional)),
        "maturity": float(f"{new:%Y%m%d}"),
    }
    if index == HIGH_YIELD:
        values["price"] = round(statistics.median(quotes[-LAST:]), 4)
    if len(by[old]) >= LEAST:
        before = _series(by[old], old, day, index)
        values |= {f"old_{name}": value for name, value in before.items()}
    return values


def change(before: Mapping[str, float], values: Mapping[str, float]) -> float | None:
    """The move of the spread since the bar before, in one series and one version of it.

    Args:
        before: The values of the bar before.
        values: The day's values.

    Returns:
        The move in basis points. On the first day of a new series, it is the old series' move.
        None when the series has a new version, when the old series didn't trade enough, or when
        the bar before has no factor to compare.
    """
    prefix = "" if values["maturity"] == before["maturity"] else "old_"
    factor = before.get("factor")
    if factor is None or values.get(f"{prefix}factor") != factor:
        return None
    return round(values[f"{prefix}spread"] - before["spread"], 2)


@functools.lru_cache(maxsize=KEPT)
def read(url: str) -> tuple[bytes, float]:
    """One file, with the time that DTCC published it.

    Args:
        url: The file's URL.

    Returns:
        Its bytes, at most :data:`ZIPPED`, and its ``Last-Modified`` time in seconds since 1970.
    """
    headers = {"User-Agent": web.AGENT}  # pragma: no mutate, equivalent: urllib normalises case
    request = urllib.request.Request(url, headers=headers)  # noqa: S310 (a fixed https URL)
    with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310 (a fixed https URL)
        published = parsedate_to_datetime(response.headers["Last-Modified"]).timestamp()
        return web.read(response, url, ZIPPED), published


def rows(data: bytes, what: str) -> Iterator[dict[str, Any]]:
    """The rows of a day's zip file.

    Args:
        data: The zip file, which holds one CSV.
        what: What it is, for an error.

    Yields:
        The CSV's rows, one at a time. A short row fills every column, so all the rows at once
        can take far more memory than the file.

    Raises:
        ValueError: The zip file doesn't hold one CSV, or it is too large or too wide.
    """
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        names = archive.namelist()
        if len(names) != 1:
            raise ValueError(f"{what}: the zip file has {len(names)} files, not 1")
        data = web.unzip(archive, names[0], what, MAX)
    text = data.decode("utf-8-sig")  # pragma: no mutate, equivalent: a codec's case is ignored
    reader = csv.DictReader(io.StringIO(text))
    if len(reader.fieldnames or ()) > COLUMNS:
        raise ValueError(f"{what}: the file has more than {COLUMNS} columns")
    yield from reader


def fetch(symbol: str, horizon: str, last: str | None, get: Read = read,
          today: date | None = None) -> list[Bar]:  # fmt: skip
    """Pull one index's daily bars.

    Args:
        symbol: The index, one of :data:`ROLLS`.
        horizon: Unused: the bars are daily.
        last: The newest bar's time. A pull gives the bars from a week before it, or from
            :data:`FIRST`. It reads one more week, for the first bar's change.
        get: Reads a URL, for the tests.
        today: The day of the pull, whose file isn't out yet. None is the clock's.

    Returns:
        The bars (:func:`summary`), each at 00:00 UTC of its day, with their :func:`change`. A
        day with too few trades, such as a holiday, has none.

    Raises:
        ValueError: The symbol isn't an index of :data:`ROLLS`, or no file of the span could be
            read, which means that DTCC moved them.
    """
    del horizon  # the bars are daily
    if symbol not in ROLLS:
        raise ValueError(f"{symbol!r} is not one of {', '.join(ROLLS)}")
    end = today or datetime.now(UTC).date()
    since = max(FIRST, datetime.fromisoformat(last).date() - OVERLAP) if last else FIRST
    start = max(FIRST, since - OVERLAP)
    days = [start + timedelta(days=n) for n in range((end - start).days)]
    progress = Progress(f"DTCC credit files for {symbol}", len(days))
    out: list[Bar] = []
    found = False  # pragma: no mutate, equivalent: None is false too
    for day in days:
        progress.step()
        url = URL.format(day=day)
        try:
            data, published = get(url)
        except urllib.error.HTTPError as error:
            if error.code not in ABSENT:
                raise
            continue
        found = True
        values = summary(prints(rows(data, url), day)[symbol], day, symbol)
        if values is None:
            continue
        midnight = datetime(day.year, day.month, day.day, tzinfo=UTC)
        # No file is out before its day ends, and a change needs the file of the bar before too.
        known = [published, (midnight + timedelta(days=1)).timestamp()]
        if out:
            known.append(out[-1].values[KNOWN])
            if (moved := change(out[-1].values, values)) is not None:
                values["change"] = moved
        out.append(Bar(midnight.isoformat(), values | {KNOWN: max(known)}))
    if days and not found:
        raise ValueError(f"no DTCC file from {days[0]} to {days[-1]} could be read")
    first = since.isoformat()  # a date alone, so no bar's time equals it
    return [bar for bar in out if bar.time >= first]  # pragma: no mutate, equivalent: no tie
