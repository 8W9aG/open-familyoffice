"""Follow large-dollar wallets against the crowd in Polymarket far Fed markets.

Each day at 00:00 UTC, the rule reads each open Fed market closing from
``min_days_to_close`` to ``days_to_close`` days later. It reads taker trades from the last
``window`` days with a wallet address and sums each wallet's net dollars spent. At least
``min_wallets`` directional wallets must spend at least ``min_dollars`` in all. When at
least ``dollar_share`` of those dollars oppose most wallets, it buys the dollar-majority
side at ``low`` to ``high``. Each order spends ``stake`` of the bankroll.
:mod:`open_familyoffice.betting.event_replay` fills it as a taker within the day and holds
it to payout. The replay buys each market at most once.
"""

from __future__ import annotations

import bisect
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order
from open_familyoffice.strategies.polymarket.wallets.polymarket_btc_daily_whale_vs_crowd import (
    DOLLAR_SHARE,
    HIGH,
    LOW,
    MIN_DOLLARS,
    MIN_WALLETS,
    signal,
)

__all__ = ["step"]

MIN_DAYS_TO_CLOSE = 30  # skip markets within a month of the close
DAYS_TO_CLOSE = 120  # buy only markets closing within four months
WINDOW = 7  # the lookback window of taker trades, in days
STAKE = 0.02  # the share of the bankroll for each market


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
        params: ``min_days_to_close``, ``days_to_close``, ``window``, ``min_wallets``,
            ``min_dollars``, ``dollar_share``, ``low``, ``high`` and ``stake``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``.
    """
    nearest = timedelta(days=float(params.get("min_days_to_close", MIN_DAYS_TO_CLOSE)))
    furthest = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    since = at - timedelta(days=float(params.get("window", WINDOW)))
    min_wallets = int(params.get("min_wallets", MIN_WALLETS))
    min_dollars = float(params.get("min_dollars", MIN_DOLLARS))
    dollar_share = float(params.get("dollar_share", DOLLAR_SHARE))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        if not c.trades or not nearest <= c.closes - at <= furthest:
            continue
        # Slice to recent trades; signal also skips trade.time <= since.
        i = bisect.bisect_right(c.times, since)  # pragma: no mutate, equivalent: signal filters
        chosen = signal(c.trades[i:], since, min_wallets, min_dollars, dollar_share)
        if chosen is None:
            continue
        price = round(c.trades[-1].side_price(chosen), 2)
        if low <= price <= high:
            orders.append(Order(c.market, chosen, stake))
    return orders, state
