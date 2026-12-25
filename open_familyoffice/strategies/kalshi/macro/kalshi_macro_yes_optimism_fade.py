"""Buy no in Kalshi's mid-priced Fed, CPI, payrolls and GDP markets.

Bartlett and O'Hara (2026) find that Kalshi's takers buy yes more often than yes settles, in
macro markets too. So a mid-priced market's yes price may be too high. Each day, the rule reads
each open market that closes within ``days_to_close`` days. When its last traded yes price is
from ``low`` to ``high``, the rule buys no. Each order spends ``stake`` of the bankroll.
:mod:`open_familyoffice.betting.event_replay` fills it as a taker and holds it to its payout. The
replay buys a market at most once.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import NO, Contract, Order

DAYS_TO_CLOSE = 30  # buy only in a market's last 30 days
LOW, HIGH = 0.30, 0.70  # the band of the yes price in which the rule buys no
STAKE = 0.02  # the share of the bankroll for each market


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
        params: ``days_to_close``, ``low``, ``high`` and ``stake``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``.
    """
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        if not c.trades or c.closes - at > window:
            continue
        if low <= c.trades[-1].price <= high:
            orders.append(Order(c.market, NO, stake))
    return orders, state
