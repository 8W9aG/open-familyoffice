"""Buy the side of a Kalshi Fed, CPI or payrolls market that fell 10c or more in one hour.

The thesis is that a thin market overreacts to one hour's flow. Each hour, the rule reads
each open market that closes within ``days_to_close`` days and traded in the last ``fresh``.
Its last yes price is p. Its yes price before is q, from its last trade strictly before
``fresh`` before the decision. That trade must be in the last ``base`` hours. When yes rose by
``move`` or more, the rule buys no, and when it fell by ``move`` or more, the rule buys yes.
It buys only a side priced from ``low`` to ``high``, with ``stake`` of the bankroll.
:mod:`open_familyoffice.betting.event_replay` fills it as a taker within the hour and holds it to its
payout. The replay buys a market at most once.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

import bisect
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order

DAYS_TO_CLOSE = 30  # buy only in a market's last month
FRESH = 1  # the oldest last trade, in hours, that is read as the price now
BASE = 24  # the oldest trade, in hours, that is read as the price before
MOVE = 0.10  # the smallest move of the yes price, in dollars, that is faded
LOW = 0.15  # the cheapest price of the side that is bought
HIGH = 0.85  # the dearest price of the side that is bought
STAKE = 0.02  # the share of the bankroll for each market


def jump(c: Contract, at: datetime, fresh: timedelta, base: timedelta, move: float) -> str | None:
    """The side of a contract that fell by ``move`` or more since ``fresh`` before ``at``.

    Args:
        c: The contract, with its trades up to ``at``.
        at: The time of the decision.
        fresh: How old the last trade can be. The price before is read from the last trade
            strictly before this long before ``at``.
        base: How old the trade that gives the price before can be.
        move: The smallest move of the yes price that counts.

    Returns:
        :data:`YES` when the yes price fell by ``move`` or more, and :data:`NO` when it rose
        by ``move`` or more. Each price is rounded to the cent first. Else None, and also None
        when the last trade is older than ``fresh`` or no trade gives the price before.
    """
    if not c.trades or at - c.trades[-1].time > fresh:
        return None
    kept = bisect.bisect_left(c.times, at - fresh)
    if not kept or at - c.trades[kept - 1].time > base:
        return None
    before = c.trades[kept - 1]
    # Prices are in cents, so the move is read in whole cents.
    change = round(c.trades[-1].price * 100) - round(before.price * 100)
    least = round(move * 100)
    if change <= -least:
        return YES
    if change >= least:
        return NO
    return None


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The orders for one hour.

    Args:
        at: The time of the decision.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``days_to_close``, ``fresh``, ``base``, ``move``, ``low``, ``high`` and
            ``stake``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``.
    """
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    fresh = timedelta(hours=float(params.get("fresh", FRESH)))
    base = timedelta(hours=float(params.get("base", BASE)))
    move = float(params.get("move", MOVE))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        if c.closes - at > window:
            continue
        side = jump(c, at, fresh, base, move)
        if side is None:
            continue
        price = round(c.trades[-1].side_price(side), 2)
        if low <= price <= high:
            orders.append(Order(c.market, side, stake))
    return orders, state
