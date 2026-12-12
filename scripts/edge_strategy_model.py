"""The pure measures of the paper on graph edges between strategies (#2599).

``scripts/edge_strategy_study.py`` reads the backdated builds and each strategy's recorded
returns, and gives these functions plain lists and mappings. So the tests can check each one
on small inputs. The tests of a link and the weightings are those of #2458, in
``scripts/edge_diversity_model.py``.

A persistent edge links two tickers. Two strategies are linked when an edge joins a ticker
of one to a different ticker of the other. Does such a pair of strategies move together more
than its earlier correlation says, as a pair of tickers does?
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping, Sequence
from datetime import date, timedelta
from itertools import combinations
from typing import Any

import numpy as np
from edge_diversity_model import Pair

FRIDAY = 4  # the last weekday, as ``date.weekday`` counts


def weekday(day: date) -> date:
    """The weekday that a day's return counts on: the day itself, or the Monday after it.

    Args:
        day: The day of a return.

    Returns:
        The day, or for a Saturday or a Sunday, the next Monday.
    """
    return day + timedelta(days=max(0, 7 - day.weekday())) if day.weekday() > FRIDAY else day


def daily(series: Iterable[Sequence[Any]]) -> dict[date, float]:
    """A record's net returns as one log return a weekday.

    Each row's day is the date of its time stamp. A weekend's returns count on the next
    Monday, so that a strategy that trades every day has the same weekdays as the others.

    Args:
        series: The record's rows: an ISO time, the net simple return, and more.

    Returns:
        The sum of the log returns on each weekday that has a row.
    """
    out: dict[date, float] = {}
    for row in series:
        day = weekday(date.fromisoformat(str(row[0])[:10]))
        out[day] = out.get(day, 0.0) + math.log1p(float(row[1]))
    return out


def on_days(returns: Mapping[date, float], days: Sequence[date]) -> list[float | None]:
    """A strategy's log returns on a grid of weekdays.

    A weekday inside the record's span with no row is a day with no trade, so its return
    is 0. A weekday outside the span has no return.

    Args:
        returns: The strategy's log return on each weekday with a row (:func:`daily`).
        days: The grid.

    Returns:
        The return on each day of the grid, or None outside the record's span.
    """
    if not returns:
        return [None] * len(days)
    first, last = min(returns), max(returns)
    return [returns.get(d, 0.0) if first <= d <= last else None for d in days]


def weekly(values: Sequence[float | None], days: Sequence[date]) -> list[float | None]:
    """The sum of the daily log returns in each ISO week of the grid.

    Args:
        values: The daily log returns on ``days`` (:func:`on_days`).
        days: The grid of weekdays, in order.

    Returns:
        One value for each week that the grid touches, in order. A week is None when any of
        its days is None, so that a part week at a record's edge is not compared.
    """
    out: dict[tuple[int, int], float | None] = {}
    for v, d in zip(values, days, strict=True):
        key = d.isocalendar()[:2]
        before = out.get(key, 0.0)
        out[key] = None if v is None or before is None else before + v
    return list(out.values())


def links(tickers: Mapping[str, Sequence[str]], linked: set[Pair],
          ) -> tuple[set[Pair], set[Pair]]:  # fmt: skip
    """The pairs of strategies that an edge links, and those that share a ticker.

    Args:
        tickers: Each strategy's tickers, as the graph's member keys.
        linked: The pairs of tickers that an edge links.

    Returns:
        The pairs whose strategies have an edge between a ticker of one and a different
        ticker of the other, and the pairs whose strategies trade a common ticker. A pair can
        be in both.
    """
    joined, shared = set(), set()
    for a, b in combinations(sorted(tickers), 2):
        x, y = set(tickers[a]), set(tickers[b])
        pair = frozenset((a, b))
        if x & y:
            shared.add(pair)
        if any(frozenset((s, t)) in linked for s in x for t in y if s != t):
            joined.add(pair)
    return joined, shared


def matrix(pairs: set[Pair], names: Sequence[str]) -> np.ndarray:
    """A boolean matrix that is True where two named strategies form one of the pairs.

    Args:
        pairs: The pairs.
        names: The strategies, in the order of the rows and the columns.

    Returns:
        The matrix, False on the diagonal.
    """
    return np.array([[a != b and frozenset((a, b)) in pairs for b in names] for a in names])


def varied(returns: np.ndarray, starts: Sequence[int], window: int) -> bool:
    """Whether each column has a spread in each window before a rebalance.

    A strategy that is flat for a whole window has no variance, and no weighting can read it.

    Args:
        returns: Daily log returns, one row a day and one column a strategy.
        starts: The rows where the book rebalances.
        window: The rows that a weighting reads before each start.

    Returns:
        True when every column has a positive variance in every window.
    """
    return all(bool((returns[s - window : s].std(axis=0) > 0).all()) for s in starts)
