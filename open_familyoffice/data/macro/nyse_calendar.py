"""NYSE's calendar from the ``exchange_calendars`` library, from :data:`START` (#1394).

:func:`read` gives each weekday with no session and each early close. Each has the name of
the library's rule that gave it, or None for an ad hoc one. :mod:`market_calendar` turns the
calendar into events.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, time
from typing import Any
from zoneinfo import ZoneInfo

EXCHANGE = "XNYS"  # NYSE, in exchange_calendars
START = date(1980, 1, 1)  # the first day of the calendar
ET = ZoneInfo("America/New_York")


@dataclass(frozen=True)
class Calendar:
    """NYSE's calendar from :data:`START` to its end.

    Attributes:
        end: The last day of the calendar.
        closed: Each weekday with no session, with the name of the rule that gave it, or
            None for an ad hoc closure.
        early: Each early close, with its close in ET and the name of the rule that gave it,
            or None for an ad hoc early close.
    """

    end: date
    closed: Mapping[date, str | None]
    early: Mapping[date, tuple[time, str | None]]


def read(end: date) -> Calendar:
    """NYSE's calendar from ``exchange_calendars``, from :data:`START` to ``end``.

    Args:
        end: The last day.

    Returns:
        The calendar. A closure or an early close that no rule of the library gives is ad hoc.
    """
    import exchange_calendars  # noqa: PLC0415  # a slow import, needed only for a pull
    import pandas as pd  # noqa: PLC0415

    cal = exchange_calendars.get_calendar(EXCHANGE, start=START.isoformat(), end=end.isoformat())
    lo, hi = pd.Timestamp(START), pd.Timestamp(end)

    def names(rules: Any) -> dict[date, str]:
        """Each day that a set of the library's rules gives, with its rule's name.

        Args:
            rules: A ``HolidayCalendar`` of the library.

        Returns:
            The days from :data:`START` to ``end``.
        """
        found = rules.holidays(lo, hi, return_name=True)
        return {ts.date(): str(name) for ts, name in found.items()}

    rule_days = names(cal.regular_holidays)
    sessions = {ts.date() for ts in cal.sessions}
    closed = {ts.date(): rule_days.get(ts.date())
              for ts in pd.bdate_range(lo, hi) if ts.date() not in sessions}  # fmt: skip
    rule_early: dict[date, str] = {}
    for _, rules in cal.special_closes:
        rule_early |= names(rules)
    early = {}
    for ts in cal.early_closes:
        at = cal.closes[ts].tz_convert(ET).time()
        early[ts.date()] = (at, rule_early.get(ts.date()))
    return Calendar(end, closed, early)
