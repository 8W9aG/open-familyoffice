"""A US fund's hourly bars from Alpha Vantage's intraday prices, back to 2000 (#1360).

Yahoo keeps only about 730 days of hourly bars. Alpha Vantage's ``TIME_SERIES_INTRADAY`` gives
one month of bars a request, back to 2000-01. With ``extended_hours=false``, its 60-minute bars
run from 10:00 to 16:00 New York time and leave out 9:30 to 10:00. Its 30-minute bars cover the
whole session, each stamped at its start. So this module reads the 30-minute bars and joins them
on Yahoo's hourly grid: 9:30 and 10:00 make the 9:30 bar, and so on, and 15:30 alone makes the
15:30 bar. Each bar is stamped at its start, as Yahoo stamps it. So an hourly rule's bar counts
and clock windows mean the same on both sources.

The intraday prices are asked for as traded (``adjusted=false``). One
``TIME_SERIES_DAILY_ADJUSTED`` request gives each split and dividend. As Yahoo does, the prices
are divided by each split after the bar, and the first bar of an ex-date has ``Dividends`` or
``Stock Splits`` (:mod:`open_familyoffice.actions` reads them). A ``month`` before 2000-01 gives
the latest month, not an error, so no request asks for one.
"""

from __future__ import annotations

import json
import math
import os
import time
import urllib.parse
import urllib.request
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from labinacan.progress import Progress

from open_familyoffice import web
from open_familyoffice.alpha_vantage_prices import AV_DIVIDEND, AV_SPLIT
from open_familyoffice.bartime import HOUR
from open_familyoffice.store import Bar

DATASET = "alpha-vantage-intraday"  # the dataset's id in the registry
URL = "https://www.alphavantage.co/query"
NEW_YORK = ZoneInfo("America/New_York")  # the reply's time zone
FIRST = date(2000, 1, 1)  # the first month that Alpha Vantage's intraday prices cover
OPEN = 9 * 60 + 30  # the session's open, in minutes after midnight in New York
OVERLAP = timedelta(days=7)  # how far before the last bar a later pull starts
GAP = 1.0  # the pause before each request, in seconds: under the plan's 75 a minute
RETRIES = 3  # how many times a request that hits the rate limit is tried again
WAIT = 60.0  # the pause, in seconds, before a request that hit the rate limit is tried again
LIMITED = ("Note", "Information")  # the reply's key when a request is over the rate limit
SERIES = "Time Series (30min)"  # the reply's key for the bars
ERROR = "Error Message"  # the reply's key for a month with no intraday bars
# The reply's fields, by Yahoo's name for each
FIELDS = {"Open": "1. open", "High": "2. high", "Low": "3. low", "Close": "4. close",
          "Volume": "5. volume"}  # fmt: skip

Get = Callable[[dict[str, str]], dict[str, Any]]  # reads one query's JSON reply


class NoKey(Exception):
    """ALPHA_VANTAGE_API_KEY isn't set."""


def get(query: dict[str, str]) -> dict[str, Any]:
    """One query's JSON reply, after a pause of :data:`GAP` seconds.

    A reply over the rate limit is tried again, :data:`RETRIES` times, :data:`WAIT` seconds
    apart.

    Args:
        query: The query's fields, with no key.

    Returns:
        The parsed reply. It can still be a rate-limit note, after the last retry.

    Raises:
        NoKey: ALPHA_VANTAGE_API_KEY isn't set.
    """
    key = os.environ.get("ALPHA_VANTAGE_API_KEY")
    if not key:
        raise NoKey("no key: set ALPHA_VANTAGE_API_KEY")
    url = f"{URL}?{urllib.parse.urlencode(query | {'apikey': key})}"
    reply: dict[str, Any] = {}
    for attempt in range(RETRIES + 1):
        time.sleep(GAP if attempt == 0 else WAIT)
        with urllib.request.urlopen(url, timeout=60) as response:  # noqa: S310 (a fixed https URL)
            reply = json.loads(web.read(response, DATASET))
        if not any(k in reply for k in LIMITED):
            break
    return reply


def months(first: date, last: date) -> list[str]:
    """Each month from ``first``'s to ``last``'s, as YYYY-MM.

    Args:
        first: A day in the first month.
        last: A day in the last month.

    Returns:
        The months, oldest first. The list is empty when ``last`` is before ``first``'s month.

    Examples:
        >>> months(date(2023, 11, 20), date(2024, 2, 1))
        ['2023-11', '2023-12', '2024-01', '2024-02']
    """
    out, year, month = [], first.year, first.month
    while (year, month) <= (last.year, last.month):
        out.append(f"{year:04d}-{month:02d}")
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    return out


def actions(days: dict[str, dict[str, str]]) -> dict[str, tuple[float, dict[str, float]]]:
    """Each day's split factor and events, from the daily adjusted reply's rows.

    Args:
        days: The rows of ``Time Series (Daily)``, by date (YYYY-MM-DD).

    Returns:
        By date: the product of the splits after that day, and the day's events.
        ``Dividends`` is divided by that product, as Yahoo's is. ``Stock Splits`` is the
        split's ratio.
    """
    out, later = {}, 1.0  # later: the product of the splits after the day
    for day in sorted(days, reverse=True):
        dividend, split = float(days[day][AV_DIVIDEND]), float(days[day][AV_SPLIT])
        events = {}
        if dividend:
            events["Dividends"] = dividend / later
        if split != 1:
            events["Stock Splits"] = split
        out[day] = (later, events)
        if split != 1:
            later *= split
    return out


def slot(start: datetime) -> datetime:
    """The start of the hourly bar, on Yahoo's grid, that a 30-minute bar belongs to.

    Args:
        start: The 30-minute bar's start, in New York time.

    Returns:
        The hourly bar's start: the open plus a whole number of hours.

    Examples:
        >>> slot(datetime(2015, 3, 2, 10, 0)).time()
        datetime.time(9, 30)
        >>> slot(datetime(2015, 3, 2, 15, 30)).time()
        datetime.time(15, 30)
    """
    minutes = start.hour * 60 + start.minute
    hours = (minutes - OPEN) // 60
    return start.replace(hour=0, minute=0) + timedelta(minutes=OPEN + 60 * hours)


def hourly(rows: dict[str, dict[str, str]],
           days: dict[str, tuple[float, dict[str, float]]]) -> list[Bar]:  # fmt: skip
    """Join 30-minute bars into hourly bars on Yahoo's grid, adjusted for later splits.

    Each hourly bar opens at its first half hour's open and closes at its last's close. Its
    high is their highest, its low their lowest, and its volume their sum. A half hour with
    a value that isn't finite is left out. The first bar of a day with an event has it.

    Args:
        rows: The reply's 30-minute bars, by start (``YYYY-MM-DD HH:MM:SS``, New York).
        days: Each day's split factor and events (:func:`actions`). A day that isn't there
            has no later split.

    Returns:
        The hourly bars, oldest first, each stamped at its start in UTC.
    """
    # Join the half hours in time order, so each hourly bar's open is its first half hour's.
    joined: dict[datetime, dict[str, float]] = {}
    for stamp in sorted(rows):
        row = {name: float(rows[stamp][field]) for name, field in FIELDS.items()}
        if not all(math.isfinite(v) for v in row.values()):
            continue
        hour = slot(datetime.fromisoformat(stamp))
        if (bar := joined.get(hour)) is None:
            joined[hour] = row
            continue
        bar["High"], bar["Low"] = max(bar["High"], row["High"]), min(bar["Low"], row["Low"])
        bar["Close"] = row["Close"]
        bar["Volume"] += row["Volume"]
    # Put each bar on the share basis of today, and a day's events on its first bar only.
    bars, seen = [], set()
    for hour, values in joined.items():
        later, events = days.get(hour.date().isoformat(), (1.0, {}))
        for name in ("Open", "High", "Low", "Close"):
            values[name] /= later
        values["Volume"] *= later
        if hour.date() not in seen:
            values |= events
            seen.add(hour.date())
        bars.append(Bar(hour.replace(tzinfo=NEW_YORK).astimezone(UTC).isoformat(), values))
    return bars


def fetch(symbol: str, horizon: str, last: str | None, read: Get = get,
          now: datetime | None = None) -> list[Bar]:  # fmt: skip
    """Pull a US fund's hourly bars, one month a request.

    A first pull starts at the fund's first daily bar, or at :data:`FIRST`. A later pull
    starts :data:`OVERLAP` before the last bar. The bar that is still open is left out, so
    the tick reads only closed bars, as a backtest does.

    Args:
        symbol: The fund's ticker, such as "SPY".
        horizon: "hourly", the only bars that the dataset gives.
        last: The time of the series' last bar, or None for its whole history.
        read: Reads one query's JSON reply.
        now: The time of the pull, or None for the clock's time.

    Returns:
        The bars, oldest first.

    Raises:
        ValueError: The horizon isn't hourly.
        FetchSkipped: ALPHA_VANTAGE_API_KEY isn't set, or a reply has no series. The
            message gives the reply's note. A month with an error before the first bars is
            skipped instead: the fund's intraday history starts later.
    """
    from open_familyoffice.fetchers import FetchSkipped  # fetchers imports this module

    if horizon != "hourly":
        raise ValueError(f"{DATASET} gives hourly bars, not {horizon!r}")
    now = now or datetime.now(UTC)
    try:
        daily = read({"function": "TIME_SERIES_DAILY_ADJUSTED", "symbol": symbol,
                      "outputsize": "full"})  # fmt: skip
        days = daily.get("Time Series (Daily)")
        if not days:
            raise FetchSkipped(f"no series: {' '.join(str(v) for v in daily.values())[:200]}")
        start = max(FIRST, date.fromisoformat(min(days)))
        if last is not None:
            start = max(start, (datetime.fromisoformat(last) - OVERLAP).date())
        factors, bars = actions(days), []
        wanted = months(start, now.astimezone(NEW_YORK).date())
        progress = Progress(f"Alpha Vantage months read for {symbol}", len(wanted))
        for month in wanted:
            progress.step()
            reply = read({"function": "TIME_SERIES_INTRADAY", "symbol": symbol,
                          "interval": "30min", "month": month, "outputsize": "full",
                          "adjusted": "false", "extended_hours": "false"})  # fmt: skip
            # A fund's first months can have daily bars and no intraday ones (VNQ's 2004-09).
            if SERIES not in reply and not bars and ERROR in reply:
                continue
            if SERIES not in reply:
                raise FetchSkipped(f"{month}: {' '.join(str(v) for v in reply.values())[:200]}")
            rows = {k: v for k, v in reply[SERIES].items() if k.startswith(month)}
            bars += hourly(rows, factors)
    except NoKey as e:
        raise FetchSkipped(str(e)) from e
    first = datetime.combine(start, datetime.min.time(), NEW_YORK)
    return [b for b in bars
            if first <= datetime.fromisoformat(b.time) <= now - HOUR]  # fmt: skip
