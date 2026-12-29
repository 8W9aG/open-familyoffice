"""When a rule's bars fall: weekend, hour of a zone, place in the month, count a year (#612).

The interpreter (:mod:`open_familyoffice.rules.interpreter`) reads bars by these rules. They read
only a bar's own time, so they are kept apart from the grammar.
"""

from __future__ import annotations

import bisect
from collections.abc import Sequence
from datetime import UTC, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

import numpy as np

from open_familyoffice.costs.pairs import FX

# Bars a year, by the longest gap between bars that each frequency has: hourly, daily, weekly
# and monthly. A longer gap is quarterly.
PER_YEAR = ((3 * 3600, 252 * 7), (5 * 86400, 252), (10 * 86400, 52), (45 * 86400, 12))
QUARTERS = 4
# Bars a year of a market that trades every day, as crypto does, by the same longest gaps
# (#2401). PER_YEAR counts a weekday session: 252 days, and 7 hourly bars in each, a US stock's.
# :func:`session_bars` replaces the 7 with the series' own count.
EVERY_DAY = ((3 * 3600, 365 * 24), (5 * 86400, 365))
# A series trades every day when at least this share of its bars falls on a Saturday, in UTC.
# Every day gives 1/7 of them, a weekday market none. An FX pair opens on Sunday, not Saturday.
SATURDAYS = 1 / 14
FRIDAY = 4  # datetime.weekday() of a Friday
SATURDAY = 5  # datetime.weekday() of a Saturday
HOUR = timedelta(hours=1)  # an hourly bar's length: it closes one hour after its start


def weekend(time: str) -> bool:
    """Whether a bar's time falls on a Saturday or a Sunday, in UTC.

    Args:
        time: The bar's time, ISO 8601.

    Returns:
        True on a weekend.
    """
    return datetime.fromisoformat(time).astimezone(UTC).weekday() >= 5


def hours(time: str, zone: str) -> float:
    """The time a bar starts, in hours of a zone.

    Args:
        time: The bar's time, ISO 8601 in UTC.
        zone: The IANA zone, such as "America/New_York".

    Returns:
        The local time as hours after midnight: 14:30 is 14.5.
    """
    local = datetime.fromisoformat(time).astimezone(ZoneInfo(zone))
    return local.hour + local.minute / 60


def acting(newest: datetime, now: datetime | None) -> datetime:
    """The start of the bar that a rule acts on at ``now``: the clock that it reads (#1235).

    The bars are on a grid of hours from the start of the newest bar that the rule reads.
    The result is the start of the bar that ``now`` falls in. In a backtest, ``now`` is a
    bar's start, so it is ``now``. In the tick, ``now`` can be some minutes after a bar's
    start. With no ``now``, it is the bar that follows the newest bar.

    Args:
        newest: The start of the newest bar that the rule reads, with a time zone.
        now: The time of the reading, or None.

    Returns:
        The start of the bar.

    Examples:
        >>> newest = datetime(2026, 3, 5, 18, 30, tzinfo=UTC)
        >>> acting(newest, datetime(2026, 3, 5, 20, 7, tzinfo=UTC)).time()
        datetime.time(19, 30)
        >>> acting(newest, None).time()
        datetime.time(19, 30)
    """
    if now is None:
        return newest + HOUR
    return newest + HOUR * ((now - newest) // HOUR)


def currency_pair(data: Any, ticker: str) -> bool:
    """Whether a ticker is a currency pair, whose daily bars have no Friday (:func:`session`).

    Args:
        data: The reading's data (``strategies.Data``). A reader without a registry knows no pair.
        ticker: The ticker's id.

    Returns:
        True for a ticker in the registry's market :data:`costs.pairs.FX`.
    """
    registry = getattr(data, "registry", None)
    known = registry.tickers.get(ticker) if registry is not None else None
    return known is not None and known.market == FX


def session(day: datetime) -> datetime:
    """The weekday whose session a currency pair's daily bar holds (#4811).

    Yahoo's daily bars of a pair are dated Sunday to Thursday since August 2010
    (:mod:`data.markets.yahoo_fx`). The bar dated Sunday runs from the close of Thursday's bar,
    at 00:00 UTC on Friday, to 00:00 UTC on Monday. So it holds Friday's session, and there is
    no bar dated Friday.

    Args:
        day: The bar's time, in UTC.

    Returns:
        00:00 UTC on the Friday before, for 00:00 UTC on a Saturday or a Sunday. Any other time
        itself. So an hourly bar of Sunday evening, which opens the next week, doesn't move.

    Examples:
        >>> session(datetime(2026, 11, 29, tzinfo=UTC)).date()  # a Sunday
        datetime.date(2026, 11, 27)
        >>> session(datetime(2026, 11, 30, tzinfo=UTC)).date()
        datetime.date(2026, 11, 30)
    """
    weekend_days = day.weekday() - FRIDAY  # 1 on a Saturday and 2 on a Sunday
    return day - timedelta(days=weekend_days) if weekend_days > 0 and day.hour == 0 else day


def month_days(time: str, *, weekdays: bool, end: bool, pair: bool = False) -> float:
    """A bar's place in its calendar month, from the calendar only (#1203).

    The count includes the bar's own day. The bar's day is its date in UTC, as for
    :func:`weekend`. The count reads no other bar, so it can't look ahead. The weekdays are
    Monday to Friday. An exchange holiday counts as a weekday, because no holiday calendar is
    in the project. So on Thursday 28 March 2024, before the Good Friday holiday on the month's
    last weekday, ``end`` gives 2.

    Args:
        time: The bar's time, ISO 8601.
        weekdays: Count only Monday to Friday, else every day.
        end: Count the days from the bar's day to the month's last day, else the days from
            the month's first day to the bar's day.
        pair: Whether the ticker is a currency pair (:func:`currency_pair`). Then ``weekdays``
            counts a daily bar dated on a weekend as the Friday before it (:func:`session`).

    Returns:
        The count. With ``weekdays``, a weekend bar before the month's first weekday or after
        its last weekday gives 0.

    Examples:
        >>> month_days("2024-08-30T00:00:00+00:00", weekdays=True, end=True)  # Fri; 31 is Sat
        1.0
        >>> month_days("2024-08-30T00:00:00+00:00", weekdays=False, end=True)
        2.0
        >>> month_days("2024-06-03T00:00:00+00:00", weekdays=True, end=False)  # 1 is a Sat
        1.0
        >>> month_days("2026-11-29T00:00:00+00:00", weekdays=True, end=True, pair=True)  # Sun
        2.0
    """
    at = datetime.fromisoformat(time).astimezone(UTC)
    day = (session(at) if pair and weekdays else at).date()
    first = day.replace(day=1)
    following = (first + timedelta(days=32)).replace(day=1)  # the next month's first day
    start, stop = (day, following) if end else (first, day + timedelta(days=1))
    if weekdays:
        return float(np.busday_count(start, stop))
    return float((stop - start).days)


def session_bars(times: np.ndarray) -> float | None:
    """The median count of bars on a UTC date, over the dates between the first and the last.

    The first and the last date may hold only part of a session, so they don't count. The median
    also leaves out the short dates, such as a future's Sunday evening.

    Args:
        times: The bars' POSIX timestamps, in time order.

    Returns:
        The count, or None when the bars have no date between their first and their last.

    Examples:
        >>> hours = [24 * day + hour for day in range(4) for hour in range(14, 21)]
        >>> session_bars(np.array(hours) * 3600.0)
        7.0
    """
    changes = np.flatnonzero(np.diff(np.floor(times / 86400)))  # the last bar of each date but one
    return float(np.median(np.diff(changes))) if len(changes) >= 2 else None


def per_year_stamps(stamps: Sequence[float]) -> int:
    """The bars a year of a series from sorted POSIX timestamps (:data:`PER_YEAR`).

    A series with Saturday bars (:data:`SATURDAYS`) trades every day, so its hourly and daily
    counts come from :data:`EVERY_DAY` (#2401). Its weekly and monthly counts don't change.
    The hourly count of another series is 252 days of its own session (:func:`session_bars`).
    That is 7 bars for a US stock, 23 for a CME future and 24 for a currency pair.

    Args:
        stamps: The bars' POSIX timestamps, in seconds since 1970, at least 2.

    Returns:
        The count.
    """
    times = np.asarray(stamps)
    gap = float(np.median(np.diff(times)))
    # 1970-01-01 was a Thursday, weekday 3, so a day count gives the weekday by itself.
    saturdays = int(np.count_nonzero((np.floor(times / 86400) + 3) % 7 == SATURDAY))
    every_day = saturdays >= SATURDAYS * len(times)
    if not every_day and gap <= PER_YEAR[0][0]:
        bars = session_bars(times)
        if bars is not None:
            return round(PER_YEAR[1][1] * bars)
    table = EVERY_DAY + PER_YEAR[2:] if every_day else PER_YEAR
    return next((count for most, count in table if gap <= most), QUARTERS)


def per_year(times: Sequence[str]) -> int:
    """The bars a year of a series, from the median gap between its bars (:data:`PER_YEAR`).

    Args:
        times: The bars' times, ISO 8601, at least 2.

    Returns:
        The count.
    """
    return per_year_stamps([datetime.fromisoformat(t).timestamp() for t in times])


def event_stamps(bars: Sequence[Any], field: str | None = None) -> list[float]:
    """Sorted POSIX timestamps of event bars, optionally filtered by a nonzero ``field`` (#644).

    Args:
        bars: The series' bars, in time order.
        field: Optional field name; when given, only bars with a nonzero value count.

    Returns:
        The matching bars' timestamps, in seconds since 1970.
    """
    return [
        datetime.fromisoformat(b.time).timestamp()
        for b in bars
        if field is None or b.values.get(field, 0.0) != 0
    ]


def in_window(
    stamps: Sequence[float], ref: datetime, span_hours: float, *, after: bool = False
) -> bool:
    """Whether any event in ``stamps`` falls within ``span_hours`` before or after ``ref`` (#644).

    Args:
        stamps: Event POSIX timestamps, sorted ascending (:func:`event_stamps`).
        ref: The reference moment, with a time zone.
        span_hours: Positive window length in hours.
        after: When False (``before``), check ``(ref, ref + span]``; when True (``after``),
            check ``(ref - span, ref]``.

    Returns:
        True when at least one event falls inside the half-open window.
    """
    now = ref.timestamp()
    span = span_hours * 3600.0
    lo, hi = (now - span, now) if after else (now, now + span)
    idx = bisect.bisect_right(stamps, lo)
    return idx < len(stamps) and stamps[idx] <= hi
