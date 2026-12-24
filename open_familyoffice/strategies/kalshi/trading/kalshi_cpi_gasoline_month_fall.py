"""Buy no after a week's large fall in Kalshi's CPI markets when the month's gasoline price fell.

A revision of :mod:`open_familyoffice.strategies.kalshi.kalshi_cpi_gasoline_month_momentum`
(draw-1219035822), in its family. It chooses the markets and sides with that unit's ``step``
and the spec's parameters, and it keeps only the orders for no. That unit's yes side made almost
half of its profit on one fill at 5c. In the family's earlier trials on CPI markets, the no side
earned more on each dollar than the yes side.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import NO, Contract, Order
from open_familyoffice.strategies.kalshi.kalshi_cpi_gasoline_month_momentum import step as month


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
        params: The parameters of the revised unit's ``step``, and the gasoline bars known at
            ``at`` under ``SIGNALS``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. Each order buys no.
    """
    orders, state = month(at, open_, params, state)
    return [o for o in orders if o.side == NO], state
