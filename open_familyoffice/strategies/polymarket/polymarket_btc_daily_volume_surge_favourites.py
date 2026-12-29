"""Buy the settled favourite of Polymarket's daily Bitcoin market in a surge of Bitcoin's volume.

Each market asks whether Bitcoin's price at noon New York time is above its price at noon the
day before. Its first outcome, yes, is "Up". The rule reads Coinbase's hourly bars of Bitcoin, as
known then (``params["signals"]``, from the spec's ``datasets``). Da, Engelberg and Gao (2011)
measure abnormal attention as a log now less the log of a median. The median covers the last
eight weeks. Here the value is the volume of the last hour. The median is of the same hour 1 to
``weeks`` weeks before, which removes the cycle of the day and of the week. A surge is a volume of
at least ``surge`` times that median. In a surge, the rule gives the orders of
:func:`open_familyoffice.strategies.polymarket.polymarket_btc_weekend_settled_favourites.step`.
That function buys a favourite that has held for ``settled`` hours, so the surge didn't make it the
favourite. :mod:`open_familyoffice.betting.event_replay` fills each order as a taker within the
hour, and holds it to its payout. The replay buys a market at most once.

It revises :mod:`open_familyoffice.strategies.polymarket.polymarket_btc_daily_news_surge_favourites`,
which read the world's news. Those surges were rare and were not about Bitcoin.
"""  # noqa: E501  (a module's name)

from __future__ import annotations

import bisect
import math
import statistics
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.polymarket import polymarket_btc_weekend_settled_favourites
from open_familyoffice.strategies.polymarket.polymarket_btc_daily_fair_value import HOUR, SIGNAL

__all__ = ["SIGNAL", "abnormal", "step", "volume"]

WEEKS = 8  # the weeks of the same hour in the median, as in Da, Engelberg and Gao (2011)
MIN_WEEKS = 4  # the fewest weeks with a volume that give a median
SURGE = 2.0  # the least volume, as a multiple of the median, that is a surge
WEEK = timedelta(weeks=1)


def volume(bars: Sequence[Bar], end: datetime) -> float | None:
    """Bitcoin's volume in the hour before ``end``.

    Args:
        bars: Bitcoin's hourly bars, in time order, each at its start in ISO 8601 with an offset.
        end: The end of the hour, on the hour, in UTC.

    Returns:
        The ``Volume`` of the bar that starts at ``end`` − 1 hour, or None when there is no such
        bar.
    """
    start = (end - HOUR).isoformat()
    i = bisect.bisect_left(bars, start, key=lambda b: b.time)
    if i == len(bars) or bars[i].time != start:
        return None
    return bars[i].values["Volume"]


def abnormal(bars: Sequence[Bar], at: datetime, weeks: int, min_weeks: int) -> float | None:
    """The abnormal volume of the hour before ``at``, in log points.

    Args:
        bars: Bitcoin's hourly bars as known at ``at``, in time order.
        at: The decision, on the hour, in UTC.
        weeks: The weeks of the same hour in the median.
        min_weeks: The fewest weeks with a volume that give a median.

    Returns:
        ln(volume now) − ln(median of the volume of the same hour 1 to ``weeks`` weeks before).
        None when the last hour has no volume, or fewer than ``min_weeks`` weeks have a volume
        above zero.
    """
    now = volume(bars, at)
    if not now:
        return None
    past = [v for k in range(1, weeks + 1) if (v := volume(bars, at - k * WEEK))]
    if len(past) < min_weeks:
        return None
    return math.log(now) - math.log(statistics.median(past))


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The orders for one hour.

    Args:
        at: The time of the decision, on the hour, in UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``weeks``, ``min_weeks`` and ``surge``, with Bitcoin's hourly bars in
            ``params["signals"]``, by :data:`SIGNAL`. The settled rule reads the others:
            ``from_weekday``, ``before``, ``fresh``, ``settled``, ``low``, ``high`` and ``stake``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. There are none outside a surge, or when the volume is unknown.
    """
    bars = params.get(SIGNALS, {}).get(SIGNAL, [])
    weeks, min_weeks = int(params.get("weeks", WEEKS)), int(params.get("min_weeks", MIN_WEEKS))
    level = abnormal(bars, at, weeks, min_weeks)
    if level is None or level < math.log(float(params.get("surge", SURGE))):
        return [], state
    return polymarket_btc_weekend_settled_favourites.step(at, open_, params, state)
