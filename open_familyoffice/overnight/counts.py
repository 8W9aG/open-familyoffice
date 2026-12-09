"""A ticker's news counts from ``gdelt``, and the variance of a day's range (#1987, #2076).

#1987 fixed these steps before any count was read against a price. ``scripts/gdelt_volume_model.py``
uses them for the forecasting study, and the rule inputs ``overnight_news`` and ``log_range``
use them in a strategy (#2092).
"""

from __future__ import annotations

import bisect
import math
from collections.abc import Sequence
from datetime import datetime, timedelta

BATCH = timedelta(minutes=15)  # GDELT's time between batches
PER_DAY = 96  # GDELT's batches in 24 hours: a count is per this many served batches
COVERED = 0.9  # the share of a window's batches that GDELT must serve, or its count is missing
WINDOW = 60  # the trading days of a count's trailing mean (docs/emotions.md's window)
LEAST = 40  # the days of that window that must have a count
FLOOR = 1.0  # the trailing mean count a day must reach for the ticker-day to be tested


def window_count(start: float, end: float, served: Sequence[float], times: Sequence[float],
                 mentions: Sequence[float]) -> float | None:  # fmt: skip
    """A ticker's mentions in one window, per :data:`PER_DAY` batches that GDELT served.

    Args:
        start: The window's start, in seconds since 1970. A batch at it is out.
        end: The window's end. A batch at it is in.
        served: The time of each batch that GDELT served, sorted.
        times: The time of each of the ticker's bars, sorted.
        mentions: Each of those bars' mentions.

    Returns:
        The count, or None when GDELT served fewer than :data:`COVERED` of the batches.
    """
    got = bisect.bisect_right(served, end) - bisect.bisect_right(served, start)
    if got < COVERED * (end - start) / BATCH.total_seconds():
        return None
    inside = mentions[bisect.bisect_right(times, start) : bisect.bisect_right(times, end)]
    return PER_DAY * float(sum(inside)) / got


def daily_counts(
    windows: Sequence[tuple[datetime, datetime]],
    served: Sequence[float],
    mentions: Sequence[tuple[float, float]],
) -> list[float | None]:
    """A ticker's mentions in each window, per :data:`PER_DAY` batches that GDELT served.

    GDELT failed to serve some batches (404s). A batch that the ``_all`` series lacks is
    missing, not a batch with no news. So the count is scaled by the batches served, which
    also puts a weekend's window on the scale of one day's. A window with fewer than
    :data:`COVERED` of its batches served has no count.

    Args:
        windows: The news windows, each a start and an end.
        served: The POSIX time of each batch that GDELT served, sorted.
        mentions: The ticker's (POSIX time, mentions) bars, sorted by time.

    Returns:
        Each window's count, or None.
    """
    times, values = [t for t, _ in mentions], [m for _, m in mentions]
    return [window_count(start.timestamp(), end.timestamp(), served, times, values)
            for start, end in windows]  # fmt: skip


def mean_before(past: Sequence[float | None], least: int = LEAST) -> float | None:
    """The mean of the past values that are not None.

    Args:
        past: The values before a day, at most :data:`WINDOW` of them.
        least: The values that must not be None.

    Returns:
        The mean, or None when fewer than ``least`` values are not None.
    """
    kept = [v for v in past if v is not None]
    return sum(kept) / len(kept) if len(kept) >= least else None


def trailing_mean(values: Sequence[float | None], window: int = WINDOW,
                  least: int = LEAST) -> list[float | None]:  # fmt: skip
    """The mean of each day's previous ``window`` values that are not None.

    Args:
        values: The series, oldest first, with None where it has no value.
        window: The days before each day that the mean reads.
        least: The values of those days that must not be None.

    Returns:
        Each day's trailing mean, or None when it has fewer than ``least`` values.
    """
    return [mean_before(values[max(0, i - window) : i], least) for i in range(len(values))]


def surprise(count: float | None, mean: float | None, floor: float = FLOOR) -> float | None:
    """A count against its trailing mean: ln(1 + count) less ln(1 + mean).

    Args:
        count: The day's count, or None.
        mean: The mean of the days before it, or None.
        floor: The trailing mean that the day must reach.

    Returns:
        The value, or None when either is None or the mean is under ``floor``.
    """
    if count is None or mean is None or mean < floor:
        return None
    return math.log1p(count) - math.log1p(mean)


def abnormal(counts: Sequence[float | None], floor: float = FLOOR) -> list[float | None]:
    """Each day's abnormal count: ln(1 + count) less ln(1 + its trailing mean).

    A thin ticker's count is mostly 0, and its ratio is noise. So a day is tested only when
    the ticker's trailing mean reaches ``floor`` mentions a day, read point-in-time.

    Args:
        counts: The daily counts, as :func:`daily_counts` gives them.
        floor: The trailing mean that a day must reach.

    Returns:
        Each day's abnormal count, or None.
    """
    means = trailing_mean(counts)
    return [surprise(c, m, floor) for c, m in zip(counts, means, strict=True)]


def parkinson(high: float, low: float) -> float | None:
    """Parkinson's range estimator of a day's variance: (ln H − ln L)² / (4 ln 2).

    Args:
        high: The day's high.
        low: The day's low.

    Returns:
        The variance, or None when the range is not positive.
    """
    if not (high > low > 0):
        return None
    return math.log(high / low) ** 2 / (4 * math.log(2))
