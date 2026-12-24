"""Bid at the last price after a week's large move in Kalshi's CPI markets when gasoline agreed.

A revision of :mod:`open_familyoffice.strategies.kalshi.kalshi_cpi_gasoline_month_momentum`
(draw-1216014128), in its family. It chooses the same markets and sides with that unit's
``step`` and the spec's parameters. That unit bought as a taker, at the prices of later trades.
One of its fills, at 5c after a last price of 37c, made almost half of its profit. Here each order
gets a limit: its side's price at the market's last trade. So
:func:`open_familyoffice.betting.event_replay.fill` fills it as a maker, at that limit, only when a
taker of the other side trades through it. No fill is at a price below the last trade's.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order
from open_familyoffice.strategies.kalshi.kalshi_cpi_gasoline_month_momentum import step as month


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The bids for one day.

    Args:
        at: The time of the decision.
        open_: The open contracts, each with its trades up to ``at``.
        params: The parameters of the revised unit's ``step``, and the gasoline bars known at
            ``at`` under ``SIGNALS``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. Each order has the limit of its side's last traded price.
    """
    orders, state = month(at, open_, params, state)
    # The revised unit's step orders only markets with a trade, so each order has a last trade.
    last = {c.market: c.trades[-1] for c in open_ if c.trades}
    return [replace(o, limit=last[o.market].side_price(o.side)) for o in orders], state
