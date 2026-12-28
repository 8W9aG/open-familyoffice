"""Helpers for the market family's rules of index reviews, expiries and crypto (#1685).

:func:`at_close` puts an event at a session's close. The event is known when each closure
that moves it is known, as in :func:`market_calendar.session_events`. :data:`ANNOUNCED`
holds the day on which each rule's source announced it.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta

from open_familyoffice.data.macro.market_calendar import (
    CLOSE,
    Event,
    first_years,
    known,
    moment,
    rule_known,
    session_on_or_before,
    third_friday,
)
from open_familyoffice.data.macro.nyse_calendar import Calendar

WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday")
VIX_FIRST = date(2004, 3, 26)  # VIX futures' first day of trading

# The day each rule's source announced it, where that is later than rule_known would say.
ANNOUNCED = {
    "sp_rebalance": date(2016, 8, 1),  # S&P DJI's press release
    "vix_expiry": VIX_FIRST,
    "deribit_expiry": date(2020, 1, 29),  # Deribit's announcement of daily options
    "russell_april": date(2023, 2, 1),  # the rank day in April, January 2023's update
    "russell_lockdown": date(2024, 6, 1),  # the three-week lock-down, May 2024's update
    "russell_december": date(2025, 11, 5),  # the reconstitution in December
}


@dataclass(frozen=True)
class Firsts:
    """The first year of each rule of a calendar's closures and early closes.

    Attributes:
        closed: The first year of each closure's rule (:func:`first_years`).
        early: The first year of each early close's rule.
    """

    closed: Mapping[str, int]
    early: Mapping[str, int]

    @classmethod
    def of(cls, cal: Calendar) -> Firsts:
        """The first years of a calendar's rules.

        Args:
            cal: The calendar.

        Returns:
            The first years.
        """
        early = first_years({day: name for day, (_, name) in cal.early.items()})
        return cls(first_years(cal.closed), early)


def at_close(cal: Calendar, firsts: Firsts, day: date, session: date, base: datetime,
             values: dict[str, float]) -> Event:  # fmt: skip
    """An event at the close of a session, which closures may have moved from a day.

    The event is known from ``base``, or later when a closure or an early close moves it or
    its close. Each closure from the day to the session moves the session, so the event is
    known only when all of them are known. An early close on the session moves its close.

    Args:
        cal: The calendar.
        firsts: The first years of the calendar's rules (:meth:`Firsts.of`).
        day: The day that the rule gives.
        session: The session that the event is on: the day, or a session before or after it.
        base: When the rule's day is known.
        values: The event's values.

    Returns:
        The event.
    """
    lo, hi = sorted((day, session))
    seen = [base] + [known(d, cal.closed[d], firsts.closed) for d in cal.closed if lo <= d <= hi]
    at = CLOSE
    if session in cal.early:
        at, name = cal.early[session]
        seen.append(known(session, name, firsts.early))
    return Event(moment(session, at), max(seen), values)


def announced(name: str) -> datetime:
    """When a rule's source announced it: 00:00 ET of the day in :data:`ANNOUNCED`.

    Args:
        name: The rule's name in :data:`ANNOUNCED`.

    Returns:
        The moment.
    """
    return moment(ANNOUNCED[name], time(0))


def session_on_or_after(cal: Calendar, day: date) -> date:
    """The first session on or after a weekday.

    Args:
        cal: The calendar.
        day: A weekday.

    Returns:
        The day itself when NYSE was open, else the first weekday after it with no closure.
    """
    while day in cal.closed or day.weekday() >= 5:
        day += timedelta(days=1)
    return day


def months(cal: Calendar, first: date, chosen: tuple[int, ...]) -> list[tuple[int, int]]:
    """The years and months from a first month to the calendar's end.

    Args:
        cal: The calendar.
        first: A day in the first month.
        chosen: The months of a year to give.

    Returns:
        Each year and month, in time order.
    """
    return [(y, m) for y in range(first.year, cal.end.year + 1) for m in chosen
            if date(first.year, first.month, 1) <= date(y, m, 1) <= cal.end]  # fmt: skip


def last_friday(year: int, month: int) -> date:
    """The last Friday of a month.

    Args:
        year: The year.
        month: The month.

    Returns:
        The day.
    """
    day = date(year + month // 12, month % 12 + 1, 1) - timedelta(days=1)
    return day - timedelta(days=(day.weekday() - 4) % 7)


def weeklies(cal: Calendar, listed: Mapping[int, tuple[date, date]]) -> list[Event]:
    """Each weekly option expiry, at the session's close, with one bar for each session.

    A holiday on a Monday moves its expiry to the next session. A holiday on another weekday
    moves it to the session before. The third Friday is left out: it is the monthly expiry.

    Args:
        cal: The calendar.
        listed: For each weekday that has expiries, from 0 for Monday, its first expiry and the
            day on which it was listed.

    Returns:
        The events, in time order, with ``monday`` to ``friday`` and ``moved``.
    """
    firsts = Firsts.of(cal)
    found: dict[date, Event] = {}
    day = min(first for first, _ in listed.values())
    while day <= cal.end:
        weekday = day.weekday()
        if weekday in listed and day >= listed[weekday][0] and day != third_friday(
                day.year, day.month):  # fmt: skip
            move = session_on_or_after if weekday == 0 else session_on_or_before
            session = move(cal, day)
            base = max(rule_known(day), moment(listed[weekday][1], time(0)))
            values = dict.fromkeys(WEEKDAYS, 0.0) | {
                WEEKDAYS[weekday]: 1.0,
                "moved": float(session != day),
            }
            event = at_close(cal, firsts, day, session, base, values)
            if session in found:  # two expiries on one session are one
                was = found[session]
                values = {k: max(v, was.values[k]) for k, v in event.values.items()}
                event = Event(event.at, max(event.known, was.known), values)
            found[session] = event
        day += timedelta(days=1)
    return [found[d] for d in sorted(found) if d <= cal.end]
