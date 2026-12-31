"""Buy the side of a Polymarket Fed market that fell because one wallet bought the other side.

News about the Fed reaches many traders at once. So a jump that one wallet made is more
likely to be the price of that wallet's haste. Each hour, the rule reads each open market
that closes from ``min_days_to_close`` to ``days_to_close`` days later. It finds a price change of
``move`` or more in the last ``fresh`` hours, with the ``jump`` of ``kalshi_hourly_jump_fade``.
Then it adds the dollars that each taker wallet spent in those hours on the side that rose.
The largest wallet must have spent at least ``share`` of them, and at least ``min_dollars``.
Then the rule buys the side that fell, priced from ``low`` to ``high``. Each order spends
``stake`` of the bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a taker
within the hour and holds it to its payout. The replay buys a market at most once.
"""

from __future__ import annotations

import bisect
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order
from open_familyoffice.strategies.kalshi.trading.kalshi_hourly_jump_fade import jump

__all__ = ["lone_push", "step"]

MIN_DAYS_TO_CLOSE = 1  # skip a market's last day, when the decision itself moves the price
DAYS_TO_CLOSE = 90  # buy only in a market's last three months
FRESH = 1  # the length of the move, in hours
BASE = 24  # the oldest trade, in hours, that is read as the price before
MOVE = 0.05  # the smallest move of the first outcome's price, in dollars, that is faded
SHARE = 0.80  # the smallest share of the dollars on the risen side from one wallet
MIN_DOLLARS = 100.0  # the fewest dollars that the one wallet spent on the risen side
LOW, HIGH = 0.15, 0.85  # the band of the bought side's last price
STAKE = 0.02  # the share of the bankroll for each market


def lone_push(c: Contract, side: str, since: datetime, share: float, min_dollars: float) -> bool:
    """Whether one wallet made most of the taker buying of one side.

    Args:
        c: The contract, with its trades up to the decision.
        side: The side whose taker buying is read, the one that rose.
        since: The start of the window. A trade at this time counts.
        share: The smallest share of the side's dollars that the largest wallet spent.
        min_dollars: The fewest dollars that the largest wallet spent.

    Returns:
        True when the largest wallet reaches both limits. Dollars with no wallet count in
        the side's total, but never as the largest wallet's.
    """
    spent: dict[float, float] = {}
    total = 0.0
    for trade in c.trades[bisect.bisect_left(c.times, since) :]:
        if trade.yes_taker != (side == YES):
            continue
        paid = trade.size * trade.side_price(side)
        total += paid
        if trade.wallet is not None:
            spent[trade.wallet] = spent.get(trade.wallet, 0.0) + paid
    largest = max(spent.values(), default=0.0)
    return largest > 0 and largest >= min_dollars and largest >= share * total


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
        params: ``min_days_to_close``, ``days_to_close``, ``fresh``, ``base``, ``move``,
            ``share``, ``min_dollars``, ``low``, ``high`` and ``stake``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``.
    """
    nearest = timedelta(days=float(params.get("min_days_to_close", MIN_DAYS_TO_CLOSE)))
    furthest = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    fresh = timedelta(hours=float(params.get("fresh", FRESH)))
    base = timedelta(hours=float(params.get("base", BASE)))
    move = float(params.get("move", MOVE))
    share = float(params.get("share", SHARE))
    min_dollars = float(params.get("min_dollars", MIN_DOLLARS))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        if not nearest <= c.closes - at <= furthest:
            continue
        fell = jump(c, at, fresh, base, move)
        if fell is None or not low <= round(c.trades[-1].side_price(fell), 2) <= high:
            continue
        if lone_push(c, NO if fell == YES else YES, at - fresh, share, min_dollars):
            orders.append(Order(c.market, fell, stake))
    return orders, state
