"""When a rule's bars fall: on a weekend, at an hour of a zone, and how many a year (#612).

The interpreter (:mod:`open_familyoffice.interpreter`) reads bars by these rules. They read
only a bar's own time, so they are kept apart from the grammar.
"""

from __future__ import annotations

import bisect
from collections.abc import Sequence
from datetime import UTC, datetime
from typing import Any
from zoneinfo import ZoneInfo

import numpy as np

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


def per_year_stamps(stamps: Sequence[float]) -> int:
    """The bars a year of a series from sorted POSIX timestamps (:data:`PER_YEAR`).

    Args:
        stamps: The bars' POSIX timestamps, in seconds since 1970, at least 2.

    Returns:
        The count.
    """
    gap = float(np.median(np.diff(np.asarray(stamps, dtype=float))))
    return next((count for most, count in PER_YEAR if gap <= most), QUARTERS)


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
