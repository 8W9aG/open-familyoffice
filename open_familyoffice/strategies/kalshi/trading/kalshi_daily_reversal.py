"""Fade a day's large price move in Kalshi's Fed, CPI and payrolls markets.

Sung et al. (2019) find that a prediction market's price overreacts to its own recent moves:
its forecasts are less accurate after some moves, and a correction against the move improves
them. Each day, the rule reads each open market that closes within ``days_to_close`` days. It
compares the last traded yes price with the last one ``lookback`` days earlier or before. After
a rise of ``move`` or more, it buys no. After a fall of ``move`` or more, it buys yes. It buys
only when the yes price now is from 1 − ``cap`` to ``cap``, so the side bought costs at most
``cap``. A market whose last trade is older than ``fresh`` days is skipped. Each order spends
``stake`` of the bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a taker and holds
it to its payout. The replay buys a market at most once.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order

DAYS_TO_CLOSE = 30  # buy only in a market's last month
LOOKBACK = 1  # the days over which the move is read
FRESH = 1  # the oldest last trade, in days, that is read as the price now
MOVE = 0.10  # the smallest move of the yes price that is faded
CAP = 0.85  # the dearest price of either side when the rule buys
STAKE = 0.02  # the share of the bankroll for each market


def side(now: float, before: float, move: float, cap: float) -> str | None:
    """The side against a move, or None when the move is too small or the price is out of band.

    Args:
        now: The last traded yes price.
        before: The last traded yes price at the start of the lookback.
        move: The smallest move that is faded.
        cap: The dearest price of either side.

    Returns:
        :data:`NO` after a rise, :data:`YES` after a fall, each only when the yes price is
        from 1 − ``cap`` to ``cap``, else None.
    """
    # Prices are in cents, so each value is rounded to the cent: 0.60 − 0.50 is not below 0.10.
    if not round(1.0 - cap, 2) <= round(now, 2) <= cap:
        return None
    change = round(now - before, 2)
    if change >= move:
        return NO
    if -change >= move:
        return YES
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
