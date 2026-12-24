"""NYSE's calendar and the events that follow from its rules, as point-in-time events (#1394).

Each series is in ``macro-calendar``, in the family :data:`FAMILY`:

- ``market.holiday`` is each weekday on which NYSE had no session, at 00:00 ET of that day.
  ``adhoc`` is 1 for a closure that no rule gave, such as 11 September 2001.
- ``market.early_close`` is each early close, at its close in ET. ``close`` is the close's
  hour in ET, such as 13.0, and ``adhoc`` is as for a holiday.
- ``market.expiry`` is the last session of each month's equity options. That is the third
  Friday, or the last session before it when the Friday is a holiday. Its bar is at that
  session's close. ``quarterly`` is 1 in March, June, September and December. ``moved`` is
  1 when a holiday moved the expiry off the Friday.
- ``market.period_end`` is the last session of each month, at its close. ``quarter`` and
  ``year`` are 1 at the end of a quarter and of a year.
- ``market.uk_tax_year`` is the end of each UK tax year, 00:00 London time on 6 April, with
  ``ends`` 1.
- ``market.ahead`` is one bar for each weekday at 00:00 ET. Each of its fields
  (:data:`AHEAD`) is the number of weekdays to the next event of its kind. Only an event
  that is known on that day counts. It is 1 on the eve and 0 on the day. It is
  :data:`fomc.NONE_KNOWN` when no event is known. A rule can't see a bar whose time is still
  to come. So this series lets a rule act before an event, as ``fomc.ahead`` does.

The holidays, the closures and the early closes come from the ``exchange_calendars``
library's NYSE calendar, from :data:`nyse_calendar.START` (:func:`nyse_calendar.read`).
Each of its rules holds only for the years that the rule held, such as Juneteenth from 2022.

A day that a rule gives is known from 00:00 ET on 1 January of the year before it
(:func:`rule_known`). NYSE publishes its holidays years ahead. The library doesn't record
when, so this rule is never early. A rule that starts in the data, such as Juneteenth, is
known only from 1 January of its first year. The library doesn't record when NYSE adopted
it. An ad hoc closure or early close is known only from 00:00 ET on the day after it. The
library doesn't record when it was announced. An expiry or a period end is known only when
each closure and early close that moves it is known (:func:`session_events`).

Only events whose time has passed are kept, because a future event could move. ``ahead``
reads the events to come as well.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

import numpy as np

from open_familyoffice.data.macro.fomc import NONE_KNOWN
from open_familyoffice.data.macro.nyse_calendar import ET, START, Calendar, read
from open_familyoffice.store.store import KNOWN, Bar

FAMILY = "market"  # the family of symbols in macro-calendar
SERIES = ("holiday", "early_close", "expiry", "period_end", "uk_tax_year", "ahead")
# The fields of market.ahead, each the weekdays to the next event of its kind.
AHEAD = ("holiday", "early_close", "expiry", "quarterly_expiry", "month_end", "quarter_end",
         "year_end", "uk_tax_year")  # fmt: skip
LONDON = ZoneInfo("Europe/London")
CLOSE = time(16)  # NYSE's regular close in ET, for the whole of the calendar
YEARS_AHEAD = 2  # the calendar ends on 31 December of this many years after the pull
QUARTER_ENDS = (3, 6, 9, 12)  # the months that end a quarter


def moment(day: date, at: time, zone: ZoneInfo = ET) -> datetime:
    """A day and a time in a zone, as an aware datetime.

    Args:
        day: The day.
        at: The time.
        zone: The zone. The default is ET.

    Returns:
        The moment.
    """
    return datetime.combine(day, at, tzinfo=zone)


def first_years(rules: Mapping[date, str | None]) -> dict[str, int]:
    """The first year in which each rule gave a day.

    Args:
        rules: Days, each with the name of its rule, or None when no rule gave it.

    Returns:
        The first year of each rule, by its name.
    """
    first: dict[str, int] = {}
    for day in sorted(rules):
        name = rules[day]
        if name is not None:
            first.setdefault(name, day.year)
    return first


def rule_known(day: date, first: int = START.year) -> datetime:
    """When a day that a rule gives is known: 1 January of the year before, at 00:00 ET.

    Args:
        day: The day.
        first: The rule's first year. The day is never known before 1 January of it.

    Returns:
        The moment.
    """
    return moment(date(max(day.year - 1, first), 1, 1), time(0))


def known(day: date, name: str | None, first: Mapping[str, int]) -> datetime:
    """When a closure or an early close is known.

    Args:
        day: Its day.
        name: The name of its rule, or None for an ad hoc one.
        first: The first year of each rule (:func:`first_years`).

    Returns:
        :func:`rule_known` for a day that a rule gives. 00:00 ET on the day after for an ad
        hoc one.
    """
    if name is None:
        return moment(day + timedelta(days=1), time(0))
    return rule_known(day, first[name])


@dataclass(frozen=True)
class Event:
    """One event of the calendar.

    Attributes:
        at: Its time, with a time zone.
        known: When it was known, with a time zone.
        values: Its fields, without :data:`KNOWN`.
    """

    at: datetime
    known: datetime
    values: dict[str, float]

    @property
    def day(self) -> date:
        """The event's day in ET.

        Returns:
            The day.
        """
        return self.at.astimezone(ET).date()

    def bar(self) -> Bar:
        """The event as a bar, at its time in UTC, with :data:`KNOWN`.

        Returns:
            The bar.
        """
        values = self.values | {KNOWN: self.known.timestamp()}
        return Bar(self.at.astimezone(UTC).isoformat(), values)


def closures(cal: Calendar) -> list[Event]:
    """Each weekday with no session, at 00:00 ET, with ``adhoc``.

    Args:
        cal: The calendar.

    Returns:
        The events, in time order.
    """
    first = first_years(cal.closed)
    return [Event(moment(day, time(0)), known(day, cal.closed[day], first),
                  {"adhoc": float(cal.closed[day] is None)})
            for day in sorted(cal.closed)]  # fmt: skip


def early_closes(cal: Calendar) -> list[Event]:
    """Each early close, at its close in ET, with ``close`` and ``adhoc``.

    Args:
        cal: The calendar.

    Returns:
        The events, in time order.
    """
    first = first_years({day: name for day, (_, name) in cal.early.items()})
    out = []
    for day in sorted(cal.early):
        at, name = cal.early[day]
        values = {"close": at.hour + at.minute / 60, "adhoc": float(name is None)}
        out.append(Event(moment(day, at), known(day, name, first), values))
    return out


def third_friday(year: int, month: int) -> date:
    """The third Friday of a month.

    Args:
        year: The year.
        month: The month.

    Returns:
        The day.
    """
    first = date(year, month, 1)
    return first + timedelta(days=(4 - first.weekday()) % 7 + 14)


def last_weekday(year: int, month: int) -> date:
    """The last weekday of a month.

    Args:
        year: The year.
        month: The month.

    Returns:
        The day.
    """
    day = date(year + month // 12, month % 12 + 1, 1) - timedelta(days=1)
    while day.weekday() >= 5:
        day -= timedelta(days=1)
    return day


def session_on_or_before(cal: Calendar, day: date) -> date:
    """The last session on or before a weekday.

    Args:
        cal: The calendar.
        day: A weekday.

    Returns:
        The day itself when NYSE was open, else the last weekday before it with no closure.
    """
    while day in cal.closed or day.weekday() >= 5:
        day -= timedelta(days=1)
    return day


Fields = Callable[[int, date, date], dict[str, float]]  # month, weekday, session


def session_events(cal: Calendar, target: Callable[[int, int], date],
                   fields: Fields) -> list[Event]:  # fmt: skip
    """For each month, an event at the close of the last session on or before a weekday.

    The event is known from :func:`rule_known` of its day, or later when a closure or an
    early close moves it or its close. Each closure from the session to the weekday moves
    the session, so the event is known only when all of them are known. An early close on the
    session moves its close.

    Args:
        cal: The calendar.
        target: The weekday of a year and a month, such as :func:`third_friday`.
        fields: The event's values, from its month, weekday and session.

    Returns:
        The events from :data:`START` to the calendar's end, in time order.
    """
    closed = first_years(cal.closed)
    early = first_years({day: name for day, (_, name) in cal.early.items()})
    out = []
    # A later year has no day before the calendar's end, so it would add nothing.
    for year in range(START.year, cal.end.year + 1):  # pragma: no mutate, equivalent
        for month in range(1, 13):
            day = target(year, month)
            if day > cal.end:  # the later months are after the end too
                continue  # pragma: no mutate, equivalent
            session = session_on_or_before(cal, day)
            seen = [rule_known(day)]
            seen += [known(d, cal.closed[d], closed) for d in cal.closed if session < d <= day]
            at = CLOSE
            if session in cal.early:
                at, name = cal.early[session]
                seen.append(known(session, name, early))
            out.append(Event(moment(session, at), max(seen), fields(month, day, session)))
    return out


def expiries(cal: Calendar) -> list[Event]:
    """Each month's equity option expiry, at its last session's close.

    Args:
        cal: The calendar.

    Returns:
        The events, with ``quarterly`` and ``moved``.
    """
    return session_events(cal, third_friday, lambda m, day, session: {
        "quarterly": float(m in QUARTER_ENDS), "moved": float(session != day)})  # fmt: skip


def period_ends(cal: Calendar) -> list[Event]:
    """Each month's last session, at its close.

    Args:
        cal: The calendar.

    Returns:
        The events, with ``quarter`` and ``year``.
    """
    return session_events(cal, last_weekday, lambda m, _d, _s: {
        "quarter": float(m in QUARTER_ENDS), "year": float(m == 12)})  # fmt: skip


def uk_tax_years(cal: Calendar) -> list[Event]:
    """The end of each UK tax year: 00:00 London time on 6 April.

    Args:
        cal: The calendar.

    Returns:
        The events, with ``ends``, each known from :func:`rule_known` of 5 April.
    """
    out = []
    for y in range(START.year, cal.end.year + 1):
        # rule_known reads only the year, so another day of the year gives the same time.
        seen = rule_known(date(y, 4, 5))  # pragma: no mutate, equivalent
        out.append(Event(moment(date(y, 4, 6), time(0), LONDON), seen, {"ends": 1.0}))
    return out


def kinds(cal: Calendar) -> dict[str, list[Event]]:
    """The events of each field of ``market.ahead`` (:data:`AHEAD`).

    Args:
        cal: The calendar.

    Returns:
        The events of each field, by its name.
    """
    expiry, ends = expiries(cal), period_ends(cal)
    return {
        "holiday": closures(cal), "early_close": early_closes(cal), "expiry": expiry,
        "quarterly_expiry": [e for e in expiry if e.values["quarterly"]],
        "month_end": ends, "quarter_end": [e for e in ends if e.values["quarter"]],
        "year_end": [e for e in ends if e.values["year"]], "uk_tax_year": uk_tax_years(cal),
    }  # fmt: skip


def weekdays(start: date, end: date) -> int:
    """The weekdays after ``start``, up to and including ``end``, as :func:`fomc.weekdays`.

    Args:
        start: The first day, not counted.
        end: The last day, counted if it is a weekday.

    Returns:
        The count, 0 when ``end`` isn't after ``start``.
    """
    # busday_count is negative when end is before start.
    return max(0, int(np.busday_count(start + timedelta(days=1), end + timedelta(days=1))))


def countdown(events: Iterable[Event], day: date) -> int:
    """The weekdays from a day to the next event on or after it that is known by its 00:00 ET.

    Args:
        events: The events of one kind, in time order.
        day: The day.

    Returns:
        The count, or :data:`NONE_KNOWN` when no such event is known.
    """
    start = moment(day, time(0))
    for e in events:
        if e.day >= day and e.known <= start:
            return weekdays(day, e.day)
    return NONE_KNOWN


def ahead(cal: Calendar, until: date) -> list[Bar]:
    """For each weekday, the weekdays to the next event of each kind known on that day.

    A bar is at 00:00 ET, from :data:`START` to ``until``. The bars have no ``KNOWN`` field:
    each is known at its own time, as ``fomc.ahead`` is.

    Args:
        cal: The calendar.
        until: The last day.

    Returns:
        The bars, in time order, each with the fields of :data:`AHEAD`.
    """
    return countdowns(kinds(cal), AHEAD, START, until)


def countdowns(found: Mapping[str, list[Event]], fields: tuple[str, ...], start: date,
               until: date) -> list[Bar]:  # fmt: skip
    """For each weekday, the weekdays to the next event of each kind known on that day.

    A bar is at 00:00 ET, from ``start`` to ``until``, with no ``KNOWN`` field (:func:`ahead`).

    Args:
        found: The events of each kind, each in time order, by the kind's name.
        fields: The kinds that the bars count, each one of their fields.
        start: The first day.
        until: The last day.

    Returns:
        The bars, in time order.
    """
    # The first event of each kind not before the day: the countdown reads from there.
    index = dict.fromkeys(fields, 0)
    out, day = [], start
    while day <= until:
        if day.weekday() < 5:
            values = {}
            for name in fields:
                events = found[name]
                while index[name] < len(events) and events[index[name]].day < day:
                    index[name] += 1
                values[name] = float(countdown(events[index[name] :], day))
            out.append(Bar(moment(day, time(0)).astimezone(UTC).isoformat(), values))
        day += timedelta(days=1)
    return out


def check(series: str) -> None:
    """Refuse a series that the family doesn't have.

    Args:
        series: The series.

    Raises:
        ValueError: The series isn't one of :data:`SERIES`.
    """
    if series not in SERIES:
        names = ", ".join(f"{FAMILY}.{s}" for s in SERIES)
        raise ValueError(f"{FAMILY}.{series} is not one of {names}")


def bars(series: str, cal: Calendar, now: datetime) -> list[Bar]:
    """One series' bars: its events that have passed, or the countdown to the next ones.

    Args:
        series: One of :data:`SERIES`.
        cal: The calendar.
        now: The time of the pull.

    Returns:
        The bars, in time order. :func:`check` refuses a series that is unknown.
    """
    check(series)
    if series == "ahead":
        return ahead(cal, now.astimezone(ET).date())
    events = {"holiday": closures, "early_close": early_closes, "expiry": expiries,
              "period_end": period_ends, "uk_tax_year": uk_tax_years}[series](cal)  # fmt: skip
    return [e.bar() for e in events if e.at <= now]


_CACHE: dict[str, Calendar] = {}  # the calendar, by the hour that it was read


def load(now: datetime, reader: Callable[[date], Calendar] = read) -> Calendar:
    """The calendar, read once an hour however many symbols a pull asks for.

    Args:
        now: The time of the pull.
        reader: Reads the calendar to a last day (:func:`read`).

    Returns:
        The calendar, to 31 December :data:`YEARS_AHEAD` years after ``now``.
    """
    hour = now.strftime("%Y-%m-%dT%H")
    if hour not in _CACHE:
        _CACHE.clear()
        _CACHE[hour] = reader(date(now.year + YEARS_AHEAD, 12, 31))
    return _CACHE[hour]


def pull(series: str, now: datetime | None = None,
         reader: Callable[[date], Calendar] = read) -> list[Bar]:  # fmt: skip
    """One series' bars now (:func:`load`, :func:`bars`).

    Args:
        series: One of :data:`SERIES`.
        now: The time of the pull. The default is now.
        reader: Reads the calendar (:func:`read`).

    Returns:
        The bars. :func:`check` refuses a series that is unknown.
    """
    check(series)
    now = now or datetime.now(UTC)
    return bars(series, load(now, reader), now)
