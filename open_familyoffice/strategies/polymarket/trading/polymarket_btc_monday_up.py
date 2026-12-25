"""Buy Up on Monday in Polymarket's daily Bitcoin up-or-down markets.

Caporale and Plastun (2017) find that Bitcoin's returns on Mondays are higher than on the other
days of the week. Each market of the series asks a question about Bitcoin's price at noon New
York time. Is it above the price at noon the day before? Its first outcome, yes, is "Up". At each
decision on a ``weekday`` (0 is Monday), the rule reads each open market that closes on the
same UTC day as the decision. When its last traded Up price is from ``low`` to ``high``, the
rule buys Up. On the other days it buys nothing. Each order spends ``stake`` of the bankroll.
:mod:`open_familyoffice.betting.event_replay` fills it as a taker and holds it to its payout.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import YES, Contract, Order

WEEKDAY = 0  # the day of the decisions, as datetime.weekday() counts it: 0 is Monday
LOW, HIGH = 0.35, 0.65  # the band of the Up price in which the rule buys Up
STAKE = 0.10  # the share of the bankroll for each market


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
        params: ``weekday``, ``low``, ``high`` and ``stake``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``.
    """
    if at.weekday() != int(params.get("weekday", WEEKDAY)):
        return [], state
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        if not c.trades or c.closes.date() != at.date():
            continue
        if low <= c.trades[-1].price <= high:
            orders.append(Order(c.market, YES, stake))
    return orders, state
