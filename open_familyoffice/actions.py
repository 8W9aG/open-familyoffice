"""Splits and dividends, applied at read time from what was known then (#272).

The tick stores each bar as Yahoo gave it, with ``seen_at`` (:mod:`open_familyoffice.store`).
Yahoo's ``Close`` and ``Dividends`` are adjusted for every split up to the pull. So a stored
series mixes share bases. Bars seen before a split keep the prices that traded, and Yahoo has
divided the bars seen after it by the split. With no correction, a 4-for-1 split looks like a
75% crash.

An ex-date's bar carries the event: ``Stock Splits`` or ``Dividends``
(:data:`open_familyoffice.fetchers.YAHOO_ACTIONS`). :func:`consistent` puts every bar on the
share basis of a time t. It uses only the bars and events seen by t, so a backtest at t sees no
later split.

Yahoo gives a dividend's ex-date and amount only: no record date, pay date, type or withholding.
So :func:`total_returns` is gross of tax. Yahoo misses spin-offs, mergers, symbol changes and
delistings (``registry/datasets/yahoo-finance.yaml``).
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from itertools import pairwise
from typing import Any

SPLIT, DIVIDEND, CLOSE = "Stock Splits", "Dividends", "Close"  # Yahoo's field names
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


def known_at(records: Sequence[dict[str, Any]], t: datetime) -> list[Known]:
    """Each bar up to ``t`` as it was known at ``t``, in time order.

    Args:
        records: A series' lines, in the order written (``Store.records``).
        t: The time of the read. It must have a time zone.

    Returns:
        For each bar time up to ``t``, its last line seen by ``t``.
    """
    latest: dict[datetime, Known] = {}
    for line in records:
        seen, time = datetime.fromisoformat(line["seen_at"]), datetime.fromisoformat(line["time"])
        if seen <= t and time <= t:
            latest[time] = Known(time, line["values"], seen)
    return [latest[time] for time in sorted(latest)]


def consistent(records: Sequence[dict[str, Any]], t: datetime) -> list[Adjusted]:
    """Every close and dividend up to ``t`` on the share basis of ``t``.

    A value seen at s is already adjusted for the splits that went ex by s. So it is divided
    by each split known at ``t`` that went ex after both its bar and s.

    Args:
        records: A series' lines, in the order written (``Store.records``).
        t: The time of the read. It must have a time zone.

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
    bars = known_at(records, t)
    splits = [(b.time, b.values[SPLIT]) for b in bars if b.values.get(SPLIT)]
    adjusted = []
    for bar in bars:
        # The splits that Yahoo hadn't applied to this value when the tick saw it.
        later = [r for ex, r in splits if ex > max(bar.time, bar.seen_at)]
        factor = math.prod(later)
        close = bar.values.get(CLOSE)
        adjusted.append(Adjusted(bar.time, None if close is None else close / factor,
                                 bar.values.get(DIVIDEND, 0.0) / factor))  # fmt: skip
    return adjusted


def total_returns(records: Sequence[dict[str, Any]], t: datetime) -> list[tuple[datetime, float]]:
    """Each bar's total return, (Pₜ + Dₜ)/Pₜ₋₁ − 1, on the share basis of ``t``.

    The dividend counts on its ex-date, gross of any withholding. A bar with no positive close
    is skipped, and the next return runs from the last close before it.

    Args:
        records: A series' lines, in the order written (``Store.records``).
        t: The time of the read. It must have a time zone.

    Returns:
        Each bar's time and return, from the second bar with a close.
    """
    returns = []
    previous = None
    for bar in consistent(records, t):
        if bar.close is None or bar.close <= 0:
            continue
        if previous is not None:
            returns.append((bar.time, (bar.close + bar.dividend) / previous - 1))
        previous = bar.close
    return returns


def suspect_splits(records: Sequence[dict[str, Any]], t: datetime) -> list[datetime]:
    """The bars whose move, after the known splits, looks like a split that no event records.

    Let k be one of :data:`SPLIT_RATIOS`. A move is suspect when its ratio Pₜ/Pₜ₋₁ is within
    a share :data:`TOLERANCE` of k or 1/k. It flags missed events and bad ticks for a person
    to check.

    Args:
        records: A series' lines, in the order written (``Store.records``).
        t: The time of the read. It must have a time zone.

    Returns:
        The suspect bars' times.
    """
    targets = [r for k in SPLIT_RATIOS for r in (k, 1 / k)]
    closes = [
        (b.time, b.close) for b in consistent(records, t) if b.close is not None and b.close > 0
    ]
    suspects = []
    for (_, before), (time, after) in pairwise(closes):
        ratio = after / before
        if any(abs(ratio - target) <= TOLERANCE * target for target in targets):
            suspects.append(time)
    return suspects
