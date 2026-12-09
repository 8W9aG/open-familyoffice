"""Splits and dividends, applied at read time from what was known then (#272).

The tick stores each bar as Yahoo gave it, with ``seen_at`` (:mod:`open_familyoffice.store`).
Yahoo's ``Close`` and ``Dividends`` are adjusted for every split up to the pull. So a stored
series mixes share bases. Bars seen before a split keep the prices that traded, and Yahoo has
divided the bars seen after it by the split. With no correction, a 4-for-1 split looks like a
75% crash.

An ex-date's bar carries the event: ``Stock Splits`` or ``Dividends``
(:data:`open_familyoffice.yahoo_rows.YAHOO_ACTIONS`). :func:`consistent` puts every bar on the
share basis of a time t. It uses only the bars and events seen by t, so a backtest at t sees no
later split.

Its first pull can back-fill a series. Each back-filled bar is visible from its own time plus
the dataset's delay, which is in fetchers.BACKFILL (#302). Its values are on the share basis
of that pull. Before the pull, prices across a later split are on the later basis. The
returns stay consistent, but a strategy that reads the price level sees that later basis.

Yahoo gives a dividend's ex-date and amount only: no record date, pay date, type or withholding.
So :func:`total_returns` is gross of tax. Yahoo misses spin-offs, mergers, symbol changes and
delistings (``registry/datasets/yahoo-finance.yaml``).
"""

from __future__ import annotations

import bisect
import math
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta
from itertools import pairwise
from typing import Any

from open_familyoffice.store import Bar, known_lines, known_times

SPLIT, DIVIDEND, CLOSE = "Stock Splits", "Dividends", "Close"  # Yahoo's field names
PER_SHARE = ("Open", "High", "Low", "Close", "Adj Close", DIVIDEND)  # divided by a split
SPLIT_RATIOS = (2, 3, 4, 5, 10)  # common split ratios, which the guard checks both ways
TOLERANCE = 2.0**-6  # about 1.6%: how near a split ratio a one-bar move is suspect, exact in binary


@dataclass(frozen=True)
class Known:
    """One bar as it was known at a time: its latest values seen by then.

    Attributes:
        time: The bar's own time.
        values: Its fields.
        seen_at: When the tick saw these values.
    """

    time: datetime
    values: dict[str, float]
    seen_at: datetime


@dataclass(frozen=True)
class Adjusted:
    """One bar on a single share basis.

    Attributes:
        time: The bar's own time.
        close: Its close, or None when it has none.
        dividend: The dividend that went ex on it, or 0.
    """

    time: datetime
    close: float | None
    dividend: float


def known_at(
    records: Sequence[dict[str, Any]], t: datetime, delay: timedelta | None = None
) -> list[Known]:
    """Each bar up to ``t`` as it was known at ``t``, in time order.

    Which line was known when is :func:`store.known_lines`'s rule, which ``Store.as_of``
    uses too.

    Args:
        records: A series' lines, in the order written (``Store.records``).
        t: The time of the read. It must have a time zone.
        delay: The dataset's back-fill delay (``fetchers.BACKFILL``), or None.

    Returns:
        For each bar time up to ``t``, the line known at ``t``, with its real ``seen_at``.
    """
    bars = []
    for line in known_lines(list(records), t, delay).values():
        time = datetime.fromisoformat(line["time"])
        if time <= t:
            bars.append(Known(time, line["values"], datetime.fromisoformat(line["seen_at"])))
    return sorted(bars, key=lambda b: b.time)


def consistent(
    records: Sequence[dict[str, Any]], t: datetime, delay: timedelta | None = None
) -> list[Adjusted]:
    """Every close and dividend up to ``t`` on the share basis of ``t``.

    A value seen at s is already adjusted for the splits that went ex by s. So it is divided
    by each split known at ``t`` that went ex after both its bar and s.

    Args:
        records: A series' lines, in the order written (``Store.records``).
        t: The time of the read. It must have a time zone.
        delay: The dataset's back-fill delay (``fetchers.BACKFILL``), or None.

    Returns:
        Each bar's close and dividend, in time order.

    Examples:
        A 4-for-1 split on day 2, seen on day 2. Day 1's close was seen before the split.

        >>> lines = [
        ...     {"time": "2020-08-28T04:00:00+00:00", "values": {"Close": 499.23},
        ...      "seen_at": "2020-08-28T22:00:00+00:00"},
        ...     {"time": "2020-08-31T04:00:00+00:00",
        ...      "values": {"Close": 129.04, "Stock Splits": 4.0},
        ...      "seen_at": "2020-08-31T22:00:00+00:00"},
        ... ]
        >>> t = datetime.fromisoformat("2020-09-01T00:00:00+00:00")
        >>> [round(a.close, 4) for a in consistent(lines, t)]
        [124.8075, 129.04]
    """
    bars = known_at(records, t, delay)
    adjusted = []
    factors = _factors(bars)
    for i, bar in enumerate(bars):
        factor = factors[i]
        close = bar.values.get(CLOSE)
        adjusted.append(Adjusted(bar.time, None if close is None else close / factor,
                                 bar.values.get(DIVIDEND, 0.0) / factor))  # fmt: skip
    return adjusted


def _factors(bars: Sequence[Known]) -> list[float]:
    """Each bar's split factor: the splits Yahoo hadn't applied to it when the tick saw it.

    Args:
        bars: The bars known at a time (:func:`known_at`).

    Returns:
        The product of the splits seen that went ex after both the bar and its ``seen_at``.
    """
    splits = [(b.time, b.values[SPLIT]) for b in bars if b.values.get(SPLIT)]
    return [math.prod(r for ex, r in splits if ex > max(b.time, b.seen_at)) for b in bars]


def basis(
    records: Sequence[dict[str, Any]], t: datetime, delay: timedelta | None = None
) -> list[Bar]:
    """The bars up to ``t``, as known at ``t``, with every price on the share basis of ``t``.

    A strategy reads these (#87). Each per-share field (:data:`PER_SHARE`) is divided by the
    bar's split factor, and ``Volume`` is multiplied by it.

    Args:
        records: A series' lines, in the order written (``Store.records``).
        t: The time of the read. It must have a time zone.
        delay: The dataset's back-fill delay (``fetchers.BACKFILL``), or None.

    Returns:
        The bars, in time order.
    """
    bars = known_at(records, t, delay)
    factors = _factors(bars)
    return [scaled(bar, factors[i]) for i, bar in enumerate(bars)]


def scaled(bar: Known, factor: float) -> Bar:
    """A bar on the share basis of a later time: per-share fields over ``factor``.

    Args:
        bar: The bar as it was known.
        factor: Its split factor (:func:`_factors`).

    Returns:
        The bar, with ``Volume`` times the factor.
    """
    values = {k: v / factor if k in PER_SHARE else v for k, v in bar.values.items()}
    if "Volume" in values:
        values["Volume"] = bar.values["Volume"] * factor
    return Bar(bar.time.isoformat(), values)


Splits = tuple[tuple[datetime, float], ...]  # splits, each with its ex-date, in that order


class Carried:
    """The splits that a price series' closes carry when a rule reads them (#2311).

    At a time t, :func:`basis` divides each close by the splits seen by t. A back-filled close
    was seen at its pull, after t, and Yahoo had divided it by each split up to that pull. So
    the close also carries the later splits, which no bar up to t shows. A per-share value from
    a filing carries only the splits before its filing. The two are on one basis only when the
    value is divided by every split that the close carries and that went ex after the filing.

    The index reads the lines once. Each read then costs a bisect.
    """

    def __init__(self, records: Sequence[dict[str, Any]], delay: timedelta | None) -> None:
        """Index each bar's lines by when they became public, and every split of the series.

        Args:
            records: A series' lines, in the order written (``Store.records``).
            delay: The dataset's back-fill delay (``fetchers.BACKFILL``), or None.
        """
        lines: dict[datetime, list[tuple[float, int, datetime]]] = {}
        splits: dict[datetime, float] = {}
        for order, (at, line) in enumerate(known_times(list(records), delay)):
            time = datetime.fromisoformat(line["time"])
            lines.setdefault(time, []).append((at, order, datetime.fromisoformat(line["seen_at"])))
            if line["values"].get(SPLIT, 0.0) > 0.0:
                splits[time] = float(line["values"][SPLIT])
        self.times = sorted(lines)
        # Each bar's lines in the order that store.known_lines takes them: the last one wins.
        self.lines = [sorted(lines[time]) for time in self.times]
        self.first = min((found[0][0] for found in self.lines), default=math.inf)
        self.splits = sorted(splits.items())

    def at(self, t: datetime) -> Splits:
        """The splits that the closes known at ``t`` carry, each with its ex-date.

        The last bar known at ``t`` has the basis of its own time or of when it was seen,
        whichever is later. Every split that went ex by then is on that basis. In a live tick, a
        bar is seen by ``t``, so these are the splits seen by ``t``.

        Args:
            t: The time of the read, with a time zone.

        Returns:
            The splits, in ex-date order. None when no bar is known at ``t``.
        """
        cutoff = t.timestamp()
        if cutoff < self.first:
            return ()
        for i in range(bisect.bisect_right(self.times, t) - 1, -1, -1):
            public = [seen for at, _, seen in self.lines[i] if at <= cutoff]
            if public:
                end = bisect.bisect_right(self.splits, (max(self.times[i], public[-1]), math.inf))
                return tuple(self.splits[:end])
        return ()


def total_returns(
    records: Sequence[dict[str, Any]], t: datetime, delay: timedelta | None = None
) -> list[tuple[datetime, float]]:
    """Each bar's total return, (Pₜ + Dₜ)/Pₜ₋₁ − 1, on the share basis of ``t``.

    The dividend counts on its ex-date, gross of any withholding. A bar with no positive close
    is skipped, and the next return runs from the last close before it.

    Args:
        records: A series' lines, in the order written (``Store.records``).
        t: The time of the read. It must have a time zone.
        delay: The dataset's back-fill delay (``fetchers.BACKFILL``), or None.

    Returns:
        Each bar's time and return, from the second bar with a close.
    """
    returns = []
    previous = None
    for bar in consistent(records, t, delay):
        if bar.close is None or bar.close <= 0:
            continue
        if previous is not None:
            returns.append((bar.time, (bar.close + bar.dividend) / previous - 1))
        previous = bar.close
    return returns


def suspect_splits(
    records: Sequence[dict[str, Any]], t: datetime, delay: timedelta | None = None
) -> list[datetime]:
    """The bars whose move, after the known splits, looks like a split that no event records.

    Let k be one of :data:`SPLIT_RATIOS`. A move is suspect when its ratio Pₜ/Pₜ₋₁ is within
    a share :data:`TOLERANCE` of k or 1/k. It flags missed events and bad ticks for a person
    to check.

    Args:
        records: A series' lines, in the order written (``Store.records``).
        t: The time of the read. It must have a time zone.
        delay: The dataset's back-fill delay (``fetchers.BACKFILL``), or None.

    Returns:
        The suspect bars' times.
    """
    targets = [r for k in SPLIT_RATIOS for r in (k, 1 / k)]
    closes = [
        (b.time, b.close)
        for b in consistent(records, t, delay)
        if b.close is not None and b.close > 0
    ]
    suspects = []
    for (_, before), (time, after) in pairwise(closes):
        ratio = after / before
        if any(abs(ratio - target) <= TOLERANCE * target for target in targets):
            suspects.append(time)
    return suspects


def total_index(closes: Sequence[float], dividends: Sequence[float],
                earlier: list[float] | None = None) -> list[float]:  # fmt: skip
    """A total-return level for each close: its dividends reinvested on their ex-dates (#1251).

    The level starts at the first close, and then moves by each bar's total return,
    (Pₜ + Dₜ)/Pₜ₋₁, the return :func:`total_returns` charges. So a rule that reads it ranks
    on the same returns that the harness pays it.

    Args:
        closes: Each bar's close, on one share basis.
        dividends: Each bar's dividend on its ex-date, else 0, on the same bars.
        earlier: The levels of an earlier call on the same closes, which this one extends
            in place, or None to build them from the start.

    Returns:
        One level for each close: ``earlier``, extended, when it is given and no longer than
        the closes, else a new list.
    """
    levels = earlier if earlier is not None and len(earlier) <= len(closes) else []
    for i in range(len(levels), len(closes)):
        if not levels:
            levels.append(closes[0])
        else:
            levels.append(levels[-1] * (closes[i] + dividends[i]) / closes[i - 1])
    return levels
