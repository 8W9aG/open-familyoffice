"""Buy the favourite of Polymarket's daily Bitcoin market in an hour of a surge in the news.

Each market asks whether Bitcoin's price at noon New York time is above its price at noon the
day before. Its first outcome, yes, is "Up". The rule reads GDELT's series ``_all``, as known
then, in ``params["signals"]``. Each bar holds the world's news articles in 15 minutes. The news
of an hour is the sum of its four batches. Da, Engelberg and Gao (2011) measure abnormal
attention in this way. The abnormal news is the log of the last hour's news less the log of a
median. The median is of the news of the same hour 1 to ``weeks`` weeks before. A surge is
abnormal news of at least ``surge``. In a surge, the rule acts from 1 hour after a market's first
noon to 1 hour before its second. It reads the last traded Up price, which must be at most
``fresh`` hours old. Then
:func:`open_familyoffice.strategies.kalshi.macro.kalshi_macro_favourites.side` chooses the favourite side in
the band from ``low`` to ``high``. Each order spends ``stake`` of the bankroll.
:mod:`open_familyoffice.betting.event_replay` fills it as a taker within the hour and holds it to its
payout. The replay buys a market at most once.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

import bisect
import math
import statistics
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.macro.kalshi_macro_favourites import side
from open_familyoffice.strategies.polymarket.polymarket_btc_daily_fair_value import HOUR, window
from open_familyoffice.units import Source

__all__ = ["SIGNAL", "abnormal", "news", "step"]

SIGNAL = Source("gdelt", "_all")  # as the spec's datasets names it
BATCHES = 4  # the batches of 15 minutes in an hour of news
WEEKS = 8  # the weeks of the same hour in the median, as in Da, Engelberg and Gao (2011)
MIN_WEEKS = 4  # the fewest weeks with a count that give a median
SURGE = 0.2  # the least abnormal news, in log points, that is a surge
FRESH = 1  # the oldest last trade, in hours, that is read as the price now
LOW, HIGH = 0.70, 0.95  # the band of a favourite's price, from the family's first member
STAKE = 0.05  # the share of the bankroll for each market
WEEK = timedelta(weeks=1)


def news(bars: Sequence[Bar], end: datetime) -> float | None:
    """The world's news articles in the hour before ``end``.

    Args:
        bars: GDELT's ``_all`` bars, in time order, each at its time in ISO 8601 with an offset.
        end: The end of the hour, in UTC. The end itself is not in the hour.

    Returns:
        The sum of ``articles`` of the bars from ``end`` − 1 hour to ``end``, or None when the
        hour hasn't exactly :data:`BATCHES` bars.
    """
    first = bisect.bisect_left(bars, (end - HOUR).isoformat(), key=lambda b: b.time)
    last = bisect.bisect_left(bars, end.isoformat(), key=lambda b: b.time)
    if last - first != BATCHES:
        return None
    return sum(b.values["articles"] for b in bars[first:last])


def abnormal(bars: Sequence[Bar], at: datetime, weeks: int, min_weeks: int) -> float | None:
    """The abnormal news of the hour before ``at``, in log points.

    Args:
        bars: GDELT's ``_all`` bars as known at ``at``, in time order.
        at: The decision, on the hour, in UTC.
        weeks: The weeks of the same hour in the median.
        min_weeks: The fewest weeks with a count that give a median.

    Returns:
        ln(news now) − ln(median of the news of the same hour 1 to ``weeks`` weeks before). None
        when the last hour has no count or no article, or fewer than ``min_weeks`` weeks have a
        count above zero.
    """
    now = news(bars, at)
    if not now:
        return None
    past = [n for k in range(1, weeks + 1) if (n := news(bars, at - k * WEEK))]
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
        params: ``weeks``, ``min_weeks``, ``surge``, ``fresh``, ``low``, ``high`` and ``stake``,
            with GDELT's bars in ``params["signals"]``, by :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. There are none outside a surge, or when the news is unknown. A
        market has none outside its window, with no trade in the last ``fresh`` hours, or with
        no side in the band.
    """
    bars = params.get(SIGNALS, {}).get(SIGNAL, [])
    weeks, min_weeks = int(params.get("weeks", WEEKS)), int(params.get("min_weeks", MIN_WEEKS))
    level = abnormal(bars, at, weeks, min_weeks)
    if level is None or level < float(params.get("surge", SURGE)):
        return [], state
    fresh = timedelta(hours=float(params.get("fresh", FRESH)))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        noons = window(c.closes)
        if noons is None or not noons[0] + HOUR <= at <= noons[1] - HOUR:
            continue
        if not c.trades or at - c.trades[-1].time > fresh:
            continue
        chosen = side(c.trades[-1].price, low, high)
        if chosen is not None:
            orders.append(Order(c.market, chosen, stake))
    return orders, state
