"""When a rule's bars fall: on a weekend, at an hour of a zone, and how many a year (#612).

The interpreter (:mod:`open_familyoffice.interpreter`) reads bars by these rules. They read
only a bar's own time, so they are kept apart from the grammar.
"""

from __future__ import annotations

import statistics
from collections.abc import Sequence
from datetime import UTC, datetime
from zoneinfo import ZoneInfo

# Bars a year, by the longest gap between bars that each frequency has: hourly, daily, weekly
# and monthly. A longer gap is quarterly.
PER_YEAR = ((3 * 3600, 252 * 7), (5 * 86400, 252), (10 * 86400, 52), (45 * 86400, 12))
QUARTERS = 4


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


def per_year(times: Sequence[str]) -> int:
    """The bars a year of a series, from the median gap between its bars (:data:`PER_YEAR`).

    Args:
        times: The bars' times, ISO 8601, at least 2.

    Returns:
        The count.
    """
    stamps = [datetime.fromisoformat(t).timestamp() for t in times]
    gap = statistics.median(b - a for a, b in zip(stamps, stamps[1:], strict=False))
    return next((count for most, count in PER_YEAR if gap <= most), QUARTERS)
