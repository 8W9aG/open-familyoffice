"""Follow a week's large price move in Kalshi's Fed, CPI and payrolls markets.

Ottaviani and Sørensen (2015) show that a binary market's price underreacts to news. The cause
is a bound on the money that each trader can invest. So the price keeps moving the same way.
Each day, the rule reads each open market that closes within ``days_to_close`` days. It
compares the last traded yes price with the last one ``lookback`` days earlier or before. A rise
of ``move`` or more to at most ``cap`` buys yes. A fall of ``move`` or more to at least
1 − ``cap`` buys no. A market whose last trade is older than ``fresh`` days is skipped. Each
order spends ``stake`` of the bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a
taker and holds it to its payout. The replay buys a market at most once.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order

DAYS_TO_CLOSE = 30  # buy only in a market's last month
LOOKBACK = 7  # the days over which the move is read
FRESH = 1  # the oldest last trade, in days, that is read as the price now
MOVE = 0.15  # the smallest move of the yes price that is followed
CAP = 0.85  # the dearest price of the side that is bought
STAKE = 0.02  # the share of the bankroll for each market


def side(now: float, before: float, move: float, cap: float) -> str | None:
    """The side that a move favours, or None when the move is too small or the side too dear.

    Args:
        now: The last traded yes price.
        before: The last traded yes price at the start of the lookback.
        move: The smallest move that is followed.
        cap: The dearest price of the side that is bought.

    Returns:
        :data:`YES` after a rise to at most ``cap``, :data:`NO` after a fall to at least
        1 − ``cap``, else None.
    """
    # Prices are in cents, so the move is rounded to the cent: 0.65 − 0.50 is not below 0.15.
    change = round(now - before, 2)
    if change >= move and now <= cap:
        return YES
    if -change >= move and round(1.0 - now, 2) <= cap:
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
        params: ``days_to_close``, ``lookback``, ``fresh``, ``move``, ``cap`` and ``stake``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``.
    """
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    lookback = timedelta(days=float(params.get("lookback", LOOKBACK)))
    fresh = timedelta(days=float(params.get("fresh", FRESH)))
    move, cap = float(params.get("move", MOVE)), float(params.get("cap", CAP))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        if not c.trades or c.closes - at > window or at - c.trades[-1].time > fresh:
            continue
        before = c.last(at - lookback)
        if before is None:
            continue
        chosen = side(c.trades[-1].price, before.price, move, cap)
        if chosen is not None:
            orders.append(Order(c.market, chosen, stake))
    return orders, state
