"""Buy the favourite side of Kalshi's Fed decision markets one to four months before close.

Page and Clemen (2013) find that prediction-market prices far from expiry are pulled toward
50c, so favourites are underpriced there. Each day, for each open market that closes from
``min_days`` to ``max_days`` days later, the rule reads the last traded yes price. From ``low``
to ``high`` it buys yes. From 1 − ``high`` to 1 − ``low`` it buys no. Each order spends
``stake`` of the bankroll, and :mod:`open_familyoffice.event_replay` fills it as a taker and
holds it to its payout. The replay buys a market at most once.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.event_contracts import Contract, Order
from open_familyoffice.strategies.kalshi_macro_favourites import side

MIN_DAYS, MAX_DAYS = 30, 120  # buy only from 120 to 30 days before the close
LOW, HIGH = 0.75, 0.95  # the band of a favourite's price
STAKE = 0.02  # the share of the bankroll for each market


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The orders for one day.

    Args:
        at: The time of the decision.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``min_days``, ``max_days``, ``low``, ``high`` and ``stake``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``.
    """
    near = timedelta(days=float(params.get("min_days", MIN_DAYS)))
    far = timedelta(days=float(params.get("max_days", MAX_DAYS)))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        if not c.trades or not near <= c.closes - at <= far:
            continue
        chosen = side(c.trades[-1].price, low, high)
        if chosen is not None:
            orders.append(Order(c.market, chosen, stake))
    return orders, state
