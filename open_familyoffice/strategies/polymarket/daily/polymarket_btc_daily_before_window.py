"""Buy the cheap side of Polymarket's daily Bitcoin market before its window opens.

Each market asks whether Bitcoin's price at noon New York time is above its price at noon the
day before. Its first outcome, yes, is "Up". Until the first noon, the price to beat is not
known, so each side is worth about 50c. Each day, the rule reads each market whose first noon
is at most :data:`AHEAD` after the decision. When a side last traded at ``high`` or less, it
buys that side with ``stake`` of the bankroll. :mod:`open_familyoffice.betting.event_replay`
fills the order as a taker until the first noon, and holds it to its payout.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order
from open_familyoffice.strategies.polymarket.polymarket_btc_daily_fair_value import window

__all__ = ["step"]

AHEAD = timedelta(days=1)  # the longest time from the decision to the first noon
HIGH = 0.47  # the highest price of a cheap side: 3c under a fair coin
STAKE = 0.05  # the share of the bankroll for each market


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The orders for one day.

    Args:
        at: The time of the decision, in UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``high`` and ``stake``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. A market has no order when it has no trade, when its first noon is
        not after ``at`` or is more than :data:`AHEAD` later, or when no side is cheap.
    """
    high = float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        noons = window(c.closes)
        if noons is None or not c.trades or not at < noons[0] <= at + AHEAD:
            continue
        up = c.trades[-1].price
        # The Down price is rounded to a cent, so 1 − 0.53 is 0.47 and not above it.
        cheap = YES if up <= high else NO if round(1.0 - up, 2) <= high else None
        if cheap is not None:
            orders.append(Order(c.market, cheap, stake, until=noons[0]))
    return orders, state
