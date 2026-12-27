"""Fade a quiet-hour jump of a Polymarket daily Bitcoin market, and sell some hours later.

The orders are those of
:mod:`open_familyoffice.strategies.polymarket.polymarket_btc_daily_quiet_jump_fade`. Each one
also has a ``hold``. So :mod:`open_familyoffice.betting.event_replay` starts to sell the position
``exit_hours`` hours after the order's last fill, as a taker. It tries again each hour. What it
doesn't sell by the market's close is held to its payout.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order
from open_familyoffice.strategies.polymarket import polymarket_btc_daily_quiet_jump_fade as base

EXIT_HOURS = 3  # the hours after the last fill at which the sale starts


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The orders for one hour.

    Args:
        at: The time of the decision, on the hour, in UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``exit_hours``, and the parameters and signals of the base rule's ``step``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. ``Order.hold`` is in days.
    """
    orders, state = base.step(at, open_, params, state)
    hold = float(params.get("exit_hours", EXIT_HOURS)) / 24
    return [replace(o, hold=hold) for o in orders], state
