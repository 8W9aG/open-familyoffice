"""Fade a week of one-sided taker buying in Polymarket's monthly Bitcoin markets, and sell later.

The orders are those of
:mod:`open_familyoffice.strategies.polymarket.trading.polymarket_btc_monthly_taker_flow_fade`.
Each one also has a ``hold``. So :mod:`open_familyoffice.betting.event_replay` starts to sell the
position ``exit_days`` days after the order's last fill, as a taker. It tries again each day.
What it doesn't sell by the market's close is held to its payout.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order
from open_familyoffice.strategies.polymarket.trading import (
    polymarket_btc_monthly_taker_flow_fade as base,
)

EXIT_DAYS = 7  # the days after the last fill at which the sale starts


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
        params: ``exit_days``, and the parameters of the base rule's ``step``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. ``Order.hold`` is in days.
    """
    orders, state = base.step(at, open_, params, state)
    hold = float(params.get("exit_days", EXIT_DAYS))
    return [replace(o, hold=hold) for o in orders], state
