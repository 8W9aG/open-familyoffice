"""Buy the favourite side of Kalshi's Fed decision markets one to three months before the close.

Page and Clemen (2013) find that a prediction market underprices favourites far from expiry.
Traders who discount the future won't tie up money for months. Each day, for each open
market that closes from ``min_days_to_close`` to ``days_to_close`` days later, the rule reads
the last traded yes price. From ``low`` to ``high`` it buys yes. From 1 − ``high`` to
1 − ``low`` it buys no. Each order spends ``stake`` of the bankroll, and
:mod:`open_familyoffice.betting.event_replay` fills it as a taker and holds it to its payout. The replay
buys a market at most once.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order
from open_familyoffice.strategies.kalshi.macro.kalshi_macro_favourites import side

MIN_DAYS_TO_CLOSE, DAYS_TO_CLOSE = 30, 100  # buy from 100 to 30 days before the close
LOW, HIGH = 0.80, 0.95  # the band of a favourite's price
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
        params: ``min_days_to_close``, ``days_to_close``, ``low``, ``high`` and ``stake``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``.
    """
    nearest = timedelta(days=float(params.get("min_days_to_close", MIN_DAYS_TO_CLOSE)))
    farthest = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        if not c.trades or not nearest <= c.closes - at <= farthest:
            continue
        chosen = side(c.trades[-1].price, low, high)
        if chosen is not None:
            orders.append(Order(c.market, chosen, stake))
    return orders, state
