"""The close that can first react to an earnings release (#567).

A company furnishes each earnings release on an 8-K under Item 2.02. A release accepted on a
weekday before the 16:00 New York close can move that day's close. A later one, or one on a
weekend, moves the next weekday's close. The rule doesn't know exchange holidays, so a
release before a holiday points at the holiday's date.
"""

from __future__ import annotations

from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

NEW_YORK = ZoneInfo("America/New_York")
CLOSE = time(16)  # the New York close
FRIDAY = 4  # datetime.weekday's number for Friday


def first_close(accepted: datetime) -> float:
    """The first New York close after a filing's acceptance time.

    Args:
        accepted: The acceptance time, with its zone.

    Returns:
        The close's time, in seconds since 1970 (UTC).
    """
    local = accepted.astimezone(NEW_YORK)
    day = local.date()
    if local.time() >= CLOSE:
        day += timedelta(days=1)  # too late for this day's close
    while day.weekday() > FRIDAY:
        day += timedelta(days=1)  # a weekend has no close
    return datetime.combine(day, CLOSE, NEW_YORK).timestamp()
