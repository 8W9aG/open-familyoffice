"""Follow a day's large taker trades in Kalshi's Fed, CPI and payrolls markets.

Easley and O'Hara (1987) show that informed traders prefer large trades. So the side that large
takers bought should win more often than its price says. Each day, the rule reads each open market
that closes within ``days_to_close`` days. It reads the trades of the last ``lookback`` days. A
trade's notional is its contracts times the price of the side that the taker bought. The rule keeps
each trade with a notional of ``large`` dollars or more. It adds their notional on each side: L_yes
and L_no. The rule buys the side with the larger sum. It buys nothing when the sums are equal,
which includes no large trade. It trades only when the last traded price of that side is from
``low`` to ``high``. Each order spends ``stake`` of the bankroll.
:mod:`open_familyoffice.betting.event_replay` fills it as a taker and holds it to its payout. The replay
buys a market at most once.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade

DAYS_TO_CLOSE = 30  # buy only in a market's last month
LOOKBACK = 1  # the days of trades that are read
LARGE = 1000.0  # the smallest notional, in dollars, of a large trade: ten times the mean trade
LOW, HIGH = 0.15, 0.85  # the band of the bought side's last price in which the rule trades
STAKE = 0.02  # the share of the bankroll for each market


def notional(t: Trade) -> float:
    """The dollars that the taker of a trade paid, before fees.

    Args:
        t: The trade.

    Returns:
        The contracts times the price of the side that the taker bought.
    """
    return t.size * t.side_price(YES if t.yes_taker else NO)


def large_side(trades: Sequence[Trade], large: float) -> str | None:
    """The side that large takers bought more of.

    Args:
        trades: The trades to read.
        large: The smallest notional of a large trade.

    Returns:
        :data:`YES` when the large trades' notional on yes is larger than on no, :data:`NO` when
        it is smaller, and None when they are equal, which includes no large trade.
    """
    large_trades = [t for t in trades if notional(t) >= large]
    yes = sum(notional(t) for t in large_trades if t.yes_taker)
    no = sum(notional(t) for t in large_trades if not t.yes_taker)
    if yes > no:
        return YES
    if no > yes:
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
        params: ``days_to_close``, ``lookback``, ``large``, ``low``, ``high`` and ``stake``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``.
    """
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    since = at - timedelta(days=float(params.get("lookback", LOOKBACK)))
    large = float(params.get("large", LARGE))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        if not c.trades or c.closes - at > window:
            continue
        side = large_side([t for t in c.trades if t.time > since], large)
        if side is None:
            continue
        if low <= round(c.trades[-1].side_price(side), 2) <= high:
            orders.append(Order(c.market, side, stake))
    return orders, state
