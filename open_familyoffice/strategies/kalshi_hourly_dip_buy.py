"""Buy the side of a Kalshi Fed, CPI or payrolls market that has just fallen to its five-day low.

Dujava (2026) finds mean reversion in Polymarket binary contracts: a price at its X-day
rolling minimum tends to rise. Each hour, the rule reads each open market that closes within
``days_to_close`` days and traded in the last ``fresh``. The side that the last trade priced
is read at that trade's price, p. Its lowest price over the market's earlier trades, from
``lookback`` before the decision to ``fresh`` before it, is m. When p ≤ m and p is from
``low`` to ``high``, the rule buys that side with ``stake`` of the bankroll.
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
LOOKBACK = 5  # the days over which the low is read
FRESH = 1  # the oldest last trade, in hours, that is read as the price now
LOW = 0.15  # the cheapest price of the side that is bought
HIGH = 0.85  # the dearest price of the side that is bought
STAKE = 0.02  # the share of the bankroll for each market


def dip(c: Contract, at: datetime, lookback: timedelta, fresh: timedelta) -> str | None:
    """The side of a contract that traded in the last ``fresh`` at its low since ``lookback``.

    Args:
        c: The contract, with its trades up to ``at``.
        at: The time of the decision.
        lookback: How far back the low is read.
        fresh: How old the last trade can be.

    Returns:
        :data:`YES` when the last yes price is at or below each earlier one in the window.
        :data:`NO` when it is at or above each. The window holds the trades from ``lookback``
        before ``at`` to strictly before ``fresh`` before it. Else None, and also None when the
        last trade is older than ``fresh`` or the window is empty.
    """
    if not c.trades or at - c.trades[-1].time > fresh:
        return None
    first = bisect.bisect_left(c.times, at - lookback)
    window = [t.price for t in c.trades[first : bisect.bisect_left(c.times, at - fresh)]]
    if not window:
        return None
    # Prices are in cents, so a tie with the low counts as the low.
    now = round(c.trades[-1].price, 2)
    if now <= round(min(window), 2):
        return YES
    if now >= round(max(window), 2):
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
        params: ``days_to_close``, ``lookback``, ``fresh``, ``low``, ``high`` and ``stake``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``.
    """
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    lookback = timedelta(days=float(params.get("lookback", LOOKBACK)))
    fresh = timedelta(hours=float(params.get("fresh", FRESH)))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        if c.closes - at > window:
            continue
        side = dip(c, at, lookback, fresh)
        if side is None:
            continue
        price = round(c.trades[-1].side_price(side), 2)
        if low <= price <= high:
            orders.append(Order(c.market, side, stake))
    return orders, state
