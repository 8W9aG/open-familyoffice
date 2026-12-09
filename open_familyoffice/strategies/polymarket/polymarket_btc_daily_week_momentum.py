"""Buy the side of Polymarket's daily Bitcoin market that Bitcoin's last week moved toward.

Each market of the series asks whether Bitcoin's price at noon New York time is above its price
at noon the day before. Its first outcome, yes, is "Up". Each day at 00:00 UTC, the rule reads
Coinbase's daily closes of Bitcoin, as known then (``params["signals"]``, from the spec's
``datasets``). It takes the log return of the last ``lookback`` days. After a rise of ``move``
or more it buys Up, and after a fall of ``move`` or more it buys Down. It buys only in the
market that closes on the same UTC day as the decision, and only when the side's last traded
price is from ``low`` to ``high``. Each order spends ``stake`` of the bankroll.
:mod:`open_familyoffice.event_replay` fills it as a taker and holds it to its payout. The
replay buys a market at most once.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.event_contracts import NO, SIGNALS, YES, Contract, Order
from open_familyoffice.store import Bar
from open_familyoffice.units import Source

SIGNAL = Source("coinbase-exchange", "BTC-USD")  # as the spec's datasets names it
DAY = timedelta(days=1)
LOOKBACK = 7  # the days in Bitcoin's past return
MOVE = 0.05  # the least absolute log return over the lookback that gives a side
LOW, HIGH = 0.30, 0.70  # the band of the side's price in which the rule buys it
STAKE = 0.05  # the share of the bankroll for each market


def week_return(bars: Sequence[Bar], at: datetime, lookback: int) -> float | None:
    """Bitcoin's log return over the ``lookback`` days before ``at``, from its daily closes.

    Args:
        bars: Bitcoin's daily bars as known at ``at``, in time order, each at its start.
        at: The decision, at 00:00 UTC.
        lookback: The days in the return.

    Returns:
        The log of the last close over the close ``lookback`` days before it. The last close
        is the bar of the day before ``at``. None when that bar, or the bar ``lookback`` days
        before it, is not in ``bars``.
    """
    closes = {datetime.fromisoformat(b.time): b.values["Close"] for b in bars}
    last, first = at - DAY, at - (lookback + 1) * DAY
    if last not in closes or first not in closes:
        return None
    return math.log(closes[last] / closes[first])


def direction(change: float, move: float) -> str | None:
    """The side that a past return favours.

    Args:
        change: Bitcoin's log return over the lookback.
        move: The least absolute return that gives a side.

    Returns:
        :data:`YES` (Up) after a rise of ``move`` or more, :data:`NO` (Down) after a fall of
        ``move`` or more, else None.
    """
    if change >= move:
        return YES
    if change <= -move:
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
        at: The time of the decision, at 00:00 UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``lookback``, ``move``, ``low``, ``high`` and ``stake``, with Bitcoin's daily
            bars in ``params["signals"]``, by :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. There are none when the return is unknown or under ``move``.
    """
    bars = params.get(SIGNALS, {}).get(SIGNAL, [])
    change = week_return(bars, at, int(params.get("lookback", LOOKBACK)))
    if change is None:
        return [], state
    side = direction(change, float(params.get("move", MOVE)))
    if side is None:
        return [], state
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        if not c.trades or c.closes.date() != at.date():
            continue
        if low <= c.trades[-1].side_price(side) <= high:
            orders.append(Order(c.market, side, stake))
    return orders, state
