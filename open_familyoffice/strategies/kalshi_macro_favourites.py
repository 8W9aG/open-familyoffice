"""Buy the favourite side of Kalshi's monthly CPI and payrolls markets in their last week.

Bürgi, Deng and Whelan (2025) find a favourite–longshot bias on Kalshi: cheap contracts win
too rarely, and dear ones slightly too often. Each day, for each open market that closes
within ``days_to_close`` days, the rule reads the last traded yes price. From ``low`` to
``high`` it buys yes. From 1 − ``high`` to 1 − ``low`` it buys no. Each order spends ``stake``
of the bankroll, and :mod:`open_familyoffice.betting.event_replay` fills it as a taker and holds it to
its payout. The replay buys a market at most once.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order

DAYS_TO_CLOSE = 7  # buy only in a market's last week
LOW, HIGH = 0.85, 0.97  # the band of a favourite's price
STAKE = 0.02  # the share of the bankroll for each market


def side(price: float, low: float, high: float) -> str | None:
    """The favourite side to buy at a yes price, or None outside the bands.

    Args:
        price: The last traded yes price.
        low: The lowest price of a favourite.
        high: The highest price of a favourite.

    Returns:
        :data:`YES` from ``low`` to ``high``, :data:`NO` from 1 − ``high`` to 1 − ``low``,
        else None.
    """
    if low <= price <= high:
        return YES
    # The no price, rounded to Kalshi's tick of a cent, so 1 − 0.97 is 0.03 and not above it.
    if low <= round(1.0 - price, 2) <= high:
        return NO
    return None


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
        params: ``days_to_close``, ``low``, ``high`` and ``stake``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``.
    """
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        if not c.trades or c.closes - at > window:
            continue
        chosen = side(c.trades[-1].price, low, high)
        if chosen is not None:
            orders.append(Order(c.market, chosen, stake))
    return orders, state
