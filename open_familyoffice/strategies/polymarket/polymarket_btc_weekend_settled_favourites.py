"""Buy the weekend favourite of Polymarket's daily Bitcoin market when it has held for hours.

Each market asks whether Bitcoin's price at noon New York time is above its price at noon the
day before. Its first outcome, yes, is "Up". The rule acts each hour on ``from_weekday`` (5 is
Saturday) and each later day of the week, in UTC. It reads a market from 1 hour after its first
noon to ``before`` hours before its second noon. So every hour from the decision to the close is
in the weekend, when Bitcoin moves less. It reads the last traded Up price, which must be at
most ``fresh`` hours old. Then :func:`open_familyoffice.strategies.kalshi.macro.kalshi_macro_favourites.side`
chooses the favourite side in the band from ``low`` to ``high``. The last trade at or before
``settled`` hours before the decision must choose the same side in the same band. So the rule
doesn't buy a side that a move has just pushed into the band. Each order spends ``stake`` of the
bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a taker within the hour and
holds it to its payout. The replay buys a market at most once, so the rule buys at the first
hour at which both prices choose the side.

It revises :mod:`open_familyoffice.strategies.polymarket.polymarket_btc_weekend_fresh_favourites`.
That rule bought at the first fresh price in the band, and its buys just after a move lost money.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from bisect import bisect_right
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order, Trade
from open_familyoffice.strategies.kalshi.macro.kalshi_macro_favourites import side
from open_familyoffice.strategies.polymarket.polymarket_btc_daily_fair_value import HOUR, window

__all__ = ["step"]

FROM_WEEKDAY = 5  # the first day of the decisions, as datetime.weekday() counts it: Saturday
BEFORE = 4  # the last decision, in hours before the second noon
FRESH = 1  # the oldest last trade, in hours, that is read as the price now
SETTLED = 3  # the hours before the decision at which the side must already be the favourite
LOW, HIGH = 0.70, 0.95  # the band of a favourite's price, from the family's first member
STAKE = 0.10  # the share of the bankroll for each market, as in the weekend unit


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
        params: ``from_weekday``, ``before``, ``fresh``, ``settled``, ``low``, ``high`` and
            ``stake``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. There are none before ``from_weekday``. A market has none outside
        its window, with no trade in the last ``fresh`` hours, with no side in the band, or with no
        trade ``settled`` hours before that chooses the same side.
    """
    if at.weekday() < int(params.get("from_weekday", FROM_WEEKDAY)):
        return [], state
    before = int(params.get("before", BEFORE))
    fresh = timedelta(hours=float(params.get("fresh", FRESH)))
    settled = at - timedelta(hours=float(params.get("settled", SETTLED)))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        noons = window(c.closes)
        if noons is None or not noons[0] + HOUR <= at <= noons[1] - before * HOUR:
            continue
        if not c.trades or at - c.trades[-1].time > fresh:
            continue
        chosen = side(c.trades[-1].price, low, high)
        earlier = _last_at(c.trades, settled)
        if chosen is not None and earlier is not None and side(earlier.price, low, high) == chosen:
            orders.append(Order(c.market, chosen, stake))
    return orders, state


def _last_at(trades: Sequence[Trade], at: datetime) -> Trade | None:
    """The last trade at or before a time.

    Args:
        trades: The trades, in time order.
        at: The time.

    Returns:
        The last of ``trades`` at or before ``at``, or None when there is none.
    """
    i = bisect_right(trades, at, key=lambda t: t.time)
    return trades[i - 1] if i else None
