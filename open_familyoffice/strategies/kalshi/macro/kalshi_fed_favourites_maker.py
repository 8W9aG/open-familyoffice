"""Bid for the favourite side of Kalshi's Fed decision markets one to four months out, as a maker.

A revision of ``kalshi-fed-long-dated-favourites``, in the ``kalshi-fed-far-favourites``
family. It chooses the same markets and sides with that family's ``step`` and the spec's
parameters. Each order gets a limit: the chosen side's price at the market's last trade. So
:func:`open_familyoffice.betting.event_replay.fill` fills it as a maker, only when a taker of the other
side trades through that price.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order
from open_familyoffice.strategies.kalshi.macro.kalshi_fed_far_favourites import step as favourites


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
        params: ``min_days_to_close``, ``days_to_close``, ``low``, ``high`` and ``stake``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. Each order has the limit of its side's last traded price.
    """
    orders, state = favourites(at, open_, params, state)
    # The family's step orders only markets with a trade, so each order has a last trade.
    last = {c.market: c.trades[-1] for c in open_ if c.trades}
    return [replace(o, limit=last[o.market].side_price(o.side)) for o in orders], state
