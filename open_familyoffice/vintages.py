"""When each value of a series first became visible to a strategy, from its vintages (#1074).

The interpreter reads a series beside a ticker's bars on those bars. At each bar it takes the
series' last value that was visible then. :func:`released` gives each value's first
visibility. The harness and the tick pass it to the strategy's data
(:class:`strategies.Data`).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.feed import SCHEDULED, _ahead
from open_familyoffice.store import known_times


def released(records: Sequence[dict[str, Any]], delay: timedelta | None,
             scheduled: bool = False) -> dict[float, float]:  # fmt: skip
    """When each time of a series first became visible to a strategy, from its vintages (#1074).

    A line is visible from when it became public (:func:`store.known_times`), but not before
    its own time. A scheduled line known ahead of its time is the exception, as in
    :class:`feed.Scheduled`. A time's first visibility is the earliest of its lines. A revision
    later does not move it.

    Args:
        records: A series' lines, in the order written (``Store.records``).
        delay: The dataset's back-fill delay (``fetchers.BACKFILL``), or None.
        scheduled: True for a dataset in :data:`SCHEDULED`.

    Returns:
        Each time, in seconds since 1970, and when it first became visible, in the same unit.

    Examples:
        >>> jan, seen = "2024-01-01T00:00:00+00:00", "2024-12-01T00:00:00+00:00"
        >>> lines = [
        ...     {"time": jan, "values": {"value": 1.0, "known": 1707782400.0}, "seen_at": seen},
        ...     {"time": jan, "values": {"value": 1.1, "known": 1739404800.0}, "seen_at": seen},
        ... ]
        >>> released(lines, None)
        {1704067200.0: 1707782400.0}
    """
    out: dict[float, float] = {}
    for at, line in known_times(list(records), delay):
        time = datetime.fromisoformat(line["time"])
        ahead = scheduled and _ahead(line["values"], time)
        visible = at if ahead else max(at, time.timestamp())
        key = time.timestamp()
        out[key] = min(out.get(key, visible), visible)
    return out


def releases(
    delays: Mapping[str, timedelta],
) -> Callable[[Sequence[dict[str, Any]], str], dict[float, float]]:
    """A :func:`released` that works out each series once, for a backtest's many reads.

    Args:
        delays: Each dataset's back-fill delay (``fetchers.BACKFILL``).

    Returns:
        The function, from a series' lines and its dataset to :func:`released`'s map.
    """
    kept: dict[int, tuple[Sequence[dict[str, Any]], dict[float, float]]] = {}

    def of(records: Sequence[dict[str, Any]], dataset: str) -> dict[float, float]:
        """Each time of the series and when it first became visible.

        Args:
            records: A series' lines.
            dataset: The series' dataset, for its back-fill delay and its schedule.

        Returns:
            The map of :func:`released`.
        """
        held = kept.get(id(records))
        # The id of a freed list can come back, so the list itself must match too.
        if held is None or held[0] is not records:
            got = released(records, delays.get(dataset), dataset in SCHEDULED)
            held = kept[id(records)] = (records, got)
        return held[1]

    return of
