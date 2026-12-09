"""When each value of a series first became visible to a strategy, from its vintages (#1074).

The interpreter reads a series beside a ticker's bars on those bars. At each bar it takes the
series' last value that was visible then. :func:`released` gives each value's first
visibility. The harness and the tick pass it to the strategy's data
(:class:`strategies.Data`).

FRED's vintages start late (#1102). ALFRED's first vintages of a series hold the observations
before them: each DGS observation before 2005, each CPIAUCSL observation before 1994. Those
vintages are the first record of those values. They are not when the values became public. So
for a dataset in :data:`ESTIMATED`, :func:`estimate` estimates the first release of each
observation from before the series' first vintage. The estimate is its own time plus the
series' usual lag: the median lag of the observations from the first vintage on. A daily series
has a usual lag for each weekday of the observation (#2321), because FRED posts on business
days: a Friday value comes out on Monday, not on Sunday. This is a model of the past, not a
record. The estimate is never before the observation's own time, and
never after the first vintage that holds it. A series with fewer than :data:`MIN_LAGS`
observations from its first vintage on keeps the strict reading: no value before its first
vintages.

The one estimate decides two things (#1133). :func:`released` gives the history on the bars
from it. The harness also gives the strategy's feed the estimated lines. So at a time ``now``,
the strategy reads each value from its estimated release (``harness.strategy_policy``). The
tick reads at the real ``now``, when every stored value is public, so its latest values are
the same.

The harness reads its own FRED series by the same estimate (#1130, #1144): the bill rate and
the currency pairs' short rates (``cash.known_rates``). These reads and the strategy's feed
take their lines from :func:`estimated`.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, datetime, timedelta
from itertools import pairwise
from statistics import median
from typing import Any

from open_familyoffice.feed import SCHEDULED, _ahead
from open_familyoffice.store import KNOWN, known_times

# The datasets whose first vintage holds back-filled history: ALFRED's (#1102).
ESTIMATED = frozenset({"fred"})
# The fewest observations from the first vintage on that measure a series' usual lag: a year of
# a monthly series.
MIN_LAGS = 12
# The largest median gap between the observations of a daily series: the gaps of a series of
# business days are mostly one day, and three days over each weekend.
DAILY = timedelta(days=1).total_seconds()


def released(records: Sequence[dict[str, Any]], delay: timedelta | None,
             scheduled: bool = False, estimated: bool = False) -> dict[float, float]:  # fmt: skip
    """When each time of a series first became visible to a strategy, from its vintages (#1074).

    A line is visible from when it became public (:func:`store.known_times`), but not before
    its own time. A scheduled line known ahead of its time is the exception, as in
    :class:`feed.Scheduled`. A time's first visibility is the earliest of its lines. A revision
    later does not move it. With ``estimated``, the times before the first vintage get the
    estimate of :func:`estimate`.

    Args:
        records: A series' lines, in the order written (``Store.records``).
        delay: The dataset's back-fill delay (``fetchers.BACKFILL``), or None.
        scheduled: True for a dataset in :data:`SCHEDULED`.
        estimated: True for a dataset in :data:`ESTIMATED`.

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
    for at, line in known_times(estimate(records) if estimated else list(records), delay):
        time = datetime.fromisoformat(line["time"])
        ahead = scheduled and _ahead(line["values"], time)
        visible = at if ahead else max(at, time.timestamp())
        key = time.timestamp()
        out[key] = min(out.get(key, visible), visible)
    return out


def estimate(records: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    """A series' lines, with an estimated first release before its first vintage (#1102).

    The times from the first vintage on give the lags: each one's first vintage less its own
    time. :func:`usual_lags` gives the series' usual lag from them, and for a daily series the
    usual lag of the time's weekday. Take a time before the first vintage. The line of its
    first vintage gets :data:`KNOWN` at the time plus that lag, if that is earlier. So
    the estimate is never after the first vintage that holds the time. It is never before the
    time itself either. The later vintages of the time, its revisions, keep their
    :data:`KNOWN`. This is a model of the past, not a record. The store does not change: each
    changed line is a new dict.

    Apply it once only. The estimated lines have an earlier first vintage, so a second
    estimate measures a different lag.

    Args:
        records: A series' lines, in the order written (``Store.records``).

    Returns:
        The lines, in the same order. With fewer than :data:`MIN_LAGS` lags, they are the
        same lines.

    Examples:
        >>> line = {"time": "2001-01-01T00:00:00+00:00", "values": {"value": 1.0, "known": 9e9},
        ...         "seen_at": "2026-12-01T00:00:00+00:00"}
        >>> estimate([line]) == [line]  # one line gives too few lags
        True
    """
    first: dict[float, int] = {}  # the index of each time's line of its first vintage
    for i, line in enumerate(records):
        if KNOWN in line["values"]:
            key = datetime.fromisoformat(line["time"]).timestamp()
            j = first.get(key)
            if j is None or line["values"][KNOWN] < records[j]["values"][KNOWN]:
                first[key] = i
    vintage = {t: float(records[i]["values"][KNOWN]) for t, i in first.items()}
    start = min(vintage.values(), default=0.0)  # pragma: no mutate, equivalent: no lags then
    # Only the times from the first vintage on were published as they came. An older time that
    # a later vintage first holds, such as a DGS day missing from the first, is back-filled too.
    lags = {t: at - t for t, at in vintage.items() if t >= start}
    out = list(records)
    if len(lags) < MIN_LAGS:
        return out
    lag, by_day = usual_lags(lags)
    for t, i in first.items():
        if t < start:
            values = out[i]["values"]
            usual = by_day.get(weekday(t), lag)
            out[i] = {**out[i], "values": {**values, KNOWN: min(vintage[t], t + usual)}}
    return out


def weekday(t: float) -> int:
    """The weekday of a time in UTC.

    Args:
        t: The time, in seconds since 1970.

    Returns:
        0 for Monday to 6 for Sunday.

    Examples:
        >>> weekday(datetime(2026, 12, 4, tzinfo=UTC).timestamp())  # a Friday
        4
    """
    return datetime.fromtimestamp(t, UTC).weekday()


def usual_lags(lags: Mapping[float, float]) -> tuple[float, dict[int, float]]:
    """A series' usual lag, and for a daily series the usual lag of each weekday (#2321).

    Each usual lag is a median, so that a few late first releases don't move it, and it is never
    below 0. FRED posts on business days, so a daily series' Friday value has a longer lag than
    its Monday value: about 4 days against 2. A series is daily when the median gap between its
    times is at most :data:`DAILY`. A weekly or monthly series has one usual lag only, because
    the weekday of its time does not decide when FRED posts it.

    Args:
        lags: Each time from the first vintage on, in seconds since 1970, and its first
            vintage less the time, in seconds.

    Returns:
        The usual lag of all the times, and the usual lag of each weekday (:func:`weekday`)
        that has at least :data:`MIN_LAGS` times. The dict is empty for a series that isn't
        daily. A time on another weekday takes the usual lag of all the times.

    Examples:
        >>> week = {86400.0 * d: 1.0 for d in range(0, 7 * 40, 7)}  # weekly: one usual lag
        >>> usual_lags(week)
        (1.0, {})
    """
    lag = max(median(lags.values()), 0.0)
    times = sorted(lags)
    if median(b - a for a, b in pairwise(times)) > DAILY:
        return lag, {}
    by_day: defaultdict[int, list[float]] = defaultdict(list)
    for t, at in lags.items():
        by_day[weekday(t)].append(at)
    return lag, {d: max(median(v), 0.0) for d, v in by_day.items() if len(v) >= MIN_LAGS}


def estimated(records: Sequence[dict[str, Any]], dataset: str) -> Sequence[dict[str, Any]]:
    """A series' lines as a backtest reads them: with :func:`estimate` for its dataset (#1144).

    Args:
        records: A series' lines, in the order written (``Store.records``).
        dataset: The series' dataset.

    Returns:
        :func:`estimate`'s lines for a dataset in :data:`ESTIMATED`. Else ``records`` itself.
    """
    return estimate(records) if dataset in ESTIMATED else records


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
            got = released(records, delays.get(dataset), dataset in SCHEDULED, dataset in ESTIMATED)
            held = kept[id(records)] = (records, got)
        return held[1]

    return of
