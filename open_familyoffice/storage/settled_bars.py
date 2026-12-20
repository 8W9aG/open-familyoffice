"""A continuous future's daily bar counts once a later weekday bar exists (#3741).

The tick pulls at 00:07 UTC, about an hour after New York's 18:00 reopening. At that time, the
newest daily bar of a continuous future (``=F``) has a wrong Close on Yahoo. It is the live price
of the next session. It can also be the price of another contract. Over 267 bars of 22
futures from 2026-11-24, 11 first Closes were the last known one. Once the store had a later
weekday bar, 262 were.

So :func:`settled` leaves out what was seen of a bar before the first pull that had a later bar.
The value known at that pull becomes the bar's first. The store's files keep every line as Yahoo
sent it, and ``Store.records`` applies this rule to each daily read. :func:`pending` gives the
date of the newest bar, which isn't settled, so that the tick can wait for it.

Both take the lines that ``false_bars.without`` gives. A Sunday bar holds the start of Monday's
session (#3275), so it must not settle Friday's.
"""

from __future__ import annotations

from datetime import date, datetime
from itertools import pairwise
from typing import TYPE_CHECKING, Any

from open_familyoffice.data.markets.align import trading_date
from open_familyoffice.storage.false_bars import DATASET, FUTURE

if TYPE_CHECKING:
    from open_familyoffice.units import Source


def _provisional(source: Source) -> bool:
    """Whether the newest daily bar of a series is provisional: a Yahoo continuous future's.

    Args:
        source: The series.

    Returns:
        True for a continuous future on Yahoo.
    """
    return source.dataset == DATASET and source.symbol.endswith(FUTURE)


def settled(source: Source, lines: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The lines of a daily series, with no value that was seen before its bar settled.

    Args:
        source: The series.
        lines: Its lines with no false bar, in the order the tick wrote them.

    Returns:
        The other lines, in the same order. A bar with no later bar has none. Any series but
        a continuous future's gives ``lines`` itself.
    """
    if not _provisional(source):
        return lines
    seen = [datetime.fromisoformat(line["seen_at"]) for line in lines]
    first: dict[str, datetime] = {}  # when the tick first saw each bar
    for line, at in zip(lines, seen, strict=True):  # pragma: no mutate, equivalent: one length
        first.setdefault(line["time"], at)
    # When each bar settled: the first pull that had any later bar. The newest bar has none.
    settles: dict[str, datetime] = {}
    for later, time in pairwise(sorted(first, reverse=True)):
        settles[time] = min(first[later], settles.get(later, first[later]))
    # The value known at that pull is the last line by then. A pull writes no line for a value
    # that didn't change, so that line can be older than the pull. A bar that came late, after
    # a later bar, was settled when it was first seen.
    start: dict[str, int] = {}
    for i, line in enumerate(lines):
        time = line["time"]
        if time in settles and (time not in start or seen[i] <= settles[time]):
            start[time] = i
    return [line for i, line in enumerate(lines) if i >= start.get(line["time"], len(lines))]


def pending(source: Source, lines: list[dict[str, Any]]) -> date | None:
    """The trading date of a continuous future's newest daily bar, which isn't settled yet.

    Args:
        source: The series.
        lines: Its lines with no false bar.

    Returns:
        The date, or None for any other series or with no line.
    """
    if not _provisional(source) or not lines:
        return None
    return trading_date(max(datetime.fromisoformat(line["time"]) for line in lines))
