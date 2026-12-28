"""Buy equal contracts on both sides of a crossed Kalshi strike pair.

A revision of ``kalshi-strike-ladder-arbitrage``, in its family. It finds the same crossed
strike pairs with that unit's ``step`` and the spec's parameters. The parent spent equal
dollars on each leg, so a cheaper leg bought more contracts than a dearer leg. Here each pair
splits ``pair_stake`` in proportion to each leg's last traded price. Both legs then target the
same number of contracts at the signal prices. Each leg fills as a taker and holds to
settlement.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order
from open_familyoffice.strategies.kalshi.trading.kalshi_strike_ladder_arbitrage import (
    step as parent_step,
)

PAIR_STAKE = 0.04  # total bankroll share split across the two legs of one pair


def stakes(low_price: float, high_price: float, pair_stake: float) -> tuple[float, float] | None:
    """Split a pair's stake so both legs buy equal contracts at the signal prices.

    Args:
        low_price: Last traded yes price of the lower strike.
        high_price: Last traded yes price of the higher strike.
        pair_stake: Total bankroll share allocated to the pair.

    Returns:
        ``(low_stake, high_stake)``, or None when either leg has a non-positive price.
    """
    low_cost = low_price
    high_cost = 1.0 - high_price
    if low_cost <= 0.0 or high_cost <= 0.0:
        return None
    total = low_cost + high_cost
    return pair_stake * low_cost / total, pair_stake * high_cost / total


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The equal-contract pair orders for one day.

    Args:
        at: The time of the decision.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``days_to_close``, ``fresh``, ``gap`` and ``pair_stake``.
        state: Unused; passed through to the parent rule.

    Returns:
        ``(orders, state)``.
    """
    pair_stake = float(params.get("pair_stake", PAIR_STAKE))
    raw, state = parent_step(at, open_, params, state)
    # The parent emits pairs only for contracts with at least one trade.
    last = {c.market: c.trades[-1].price for c in open_ if c.trades}
    orders: list[Order] = []
    for i in range(0, len(raw), 2):
        low, high = raw[i], raw[i + 1]
        sized = stakes(last[low.market], last[high.market], pair_stake)
        if sized is None:
            continue
        orders += [replace(low, stake=sized[0]), replace(high, stake=sized[1])]
    return orders, state
