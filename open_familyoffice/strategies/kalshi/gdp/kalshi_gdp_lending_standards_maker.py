"""Bid as a maker for the side of Kalshi's GDP markets that lending standards favour.

Draw-1217171119. A revision of ``kalshi-gdp-lending-standards``, in its family. It chooses the
same markets and sides with that unit's ``step`` and the spec's parameters. Each order gets a
limit: the chosen side's price at the market's last trade. So
:func:`open_familyoffice.betting.event_replay.fill` fills it as a maker, only when a taker of the other
side trades through that price. Each fill pays Kalshi's maker fee.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order
from open_familyoffice.strategies.kalshi.kalshi_gdp_lending_standards import step as taker


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The bids for one day.

    Args:
        at: The time of the decision, in UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``days_to_close``, ``move``, ``low``, ``high`` and ``stake``, with the
            survey's bars in ``params["signals"]``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. Each order has the limit of its side's last traded price.
    """
    orders, state = taker(at, open_, params, state)
    # The parent's step orders only markets with a trade, so each order has a last trade.
    last = {c.market: c.trades[-1] for c in open_ if c.trades}
    return [replace(o, limit=last[o.market].side_price(o.side)) for o in orders], state
