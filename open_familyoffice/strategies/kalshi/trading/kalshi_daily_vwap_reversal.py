"""Fade a day's large move in Kalshi's Fed, CPI and payrolls markets, by volume-weighted prices.

This revises :mod:`open_familyoffice.strategies.kalshi.trading.kalshi_daily_reversal`, which read a day's
move from two single trades. Each day, the rule reads each open market that closes within
``days_to_close`` days. It takes the volume-weighted mean yes price of the trades in the last
``lookback`` days. It also takes that price for the ``lookback`` days before them. It skips a market
where either span traded fewer than ``min_contracts`` contracts. After a rise of ``move`` or
more, it buys no. After a fall of ``move`` or more, it buys yes. It buys only when the yes
price now is from 1 − ``cap`` to ``cap``. Each order spends ``stake`` of the bankroll.
:mod:`open_familyoffice.betting.event_replay` fills it as a taker and holds it to its payout. The
replay buys a market at most once.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order, Trade
from open_familyoffice.strategies.kalshi.trading.kalshi_daily_reversal import (
    CAP,
    DAYS_TO_CLOSE,
    MOVE,
    STAKE,
    side,
)

LOOKBACK = 1  # the days in each of the two spans whose prices are compared
MIN_CONTRACTS = 100  # the fewest contracts that each span must trade


def vwap(trades: Sequence[Trade], start: datetime, end: datetime, least: float) -> float | None:
    """The volume-weighted mean yes price of the trades after ``start`` and at or before ``end``.

    Args:
        trades: The market's trades, in time order.
        start: The start of the span. A trade at this time is not in the span.
        end: The end of the span. A trade at this time is in the span.
        least: The fewest contracts that the span must trade.

    Returns:
        The mean price, or None when the span traded fewer than ``least`` contracts.
    """
    spanned = [t for t in trades if start < t.time <= end]
    size = sum(t.size for t in spanned)
    if size < least:
        return None
    return sum(t.price * t.size for t in spanned) / size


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
        params: ``days_to_close``, ``lookback``, ``min_contracts``, ``move``, ``cap`` and
            ``stake``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``.
    """
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    lookback = timedelta(days=float(params.get("lookback", LOOKBACK)))
    least = float(params.get("min_contracts", MIN_CONTRACTS))
    move, cap = float(params.get("move", MOVE)), float(params.get("cap", CAP))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        if c.closes - at > window:
            continue
        now = vwap(c.trades, at - lookback, at, least)
        before = vwap(c.trades, at - 2 * lookback, at - lookback, least)
        if now is None or before is None:
            continue
        chosen = side(now, before, move, cap)
        if chosen is not None:
            orders.append(Order(c.market, chosen, stake))
    return orders, state
