"""Fade a quiet day's large move in a Kalshi threshold that its ladder neighbours did not share.

This revises :mod:`open_familyoffice.strategies.kalshi.kalshi_quiet_day_vwap_reversal`
(draw-1224231155). News about the number that settles a ladder moves neighbouring thresholds
together. An order in one threshold moves only that threshold. The rule takes that rule's
orders. For each one, it reads the nearest lower and the nearest higher threshold of the same
ladder that have a volume-weighted price in both spans. It keeps the order only when the mean
change of those neighbours is less than ``shared`` of the market's own change. It drops an
order for a market with no such neighbour.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order
from open_familyoffice.strategies.kalshi import kalshi_quiet_day_vwap_reversal as parent
from open_familyoffice.strategies.kalshi.trading.kalshi_daily_vwap_reversal import (
    LOOKBACK,
    MIN_CONTRACTS,
    vwap,
)
from open_familyoffice.strategies.kalshi.trading.kalshi_ladder_arbitrage import DIGITS, threshold
from open_familyoffice.strategies.kalshi.trading.kalshi_ladder_vwap_momentum import ladder

SHARED = 0.5  # the share of a move at which the neighbours' move makes it news


def neighbours(rungs: Mapping[float, float], at: float) -> list[float]:
    """The changes of the nearest rung below and the nearest rung above a threshold.

    Args:
        rungs: Each threshold's change in price.
        at: The threshold.

    Returns:
        The changes, the lower rung's first. It is empty when the ladder has no other rung.
    """
    below = [t for t in rungs if t < at]
    above = [t for t in rungs if t > at]
    nearest = ([max(below)] if below else []) + ([min(above)] if above else [])
    return [rungs[t] for t in nearest]


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The orders for one day.

    Args:
        at: The time of the decision, in UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``shared``, and the parameters of :func:`kalshi_quiet_day_vwap_reversal.step`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``: the parent rule's orders for moves that the neighbours did not
        share.
    """
    orders, state = parent.step(at, open_, params, state)
    if not orders:
        return orders, state
    lookback = timedelta(days=float(params.get("lookback", LOOKBACK)))
    least = float(params.get("min_contracts", MIN_CONTRACTS))
    shared = float(params.get("shared", SHARED))
    ladders: dict[str | None, dict[float, float]] = {}
    for c in open_:
        rung = threshold(c.market)
        now = vwap(c.trades, at - lookback, at, least)
        before = vwap(c.trades, at - 2 * lookback, at - lookback, least)
        if rung is not None and now is not None and before is not None:
            ladders.setdefault(ladder(c.market), {})[rung] = now - before
    kept = []
    for order in orders:
        rung = threshold(order.market)
        if rung is None:
            continue
        # The parent orders only a market with both prices, so its own change is in its ladder.
        rungs = ladders[ladder(order.market)]
        others = neighbours(rungs, rung)
        if others and round(sum(others) / len(others) / rungs[rung], DIGITS) < shared:
            kept.append(order)
    return kept, state
