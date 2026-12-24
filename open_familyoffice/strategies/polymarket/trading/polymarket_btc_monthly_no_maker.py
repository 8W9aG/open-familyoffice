"""Bid for no on mid-priced strikes of Polymarket's monthly Bitcoin markets, as a maker.

A revision of ``polymarket-btc-monthly-yes-optimism-fade``, whose taker orders lost the fee
and the spread. It chooses the same markets with the ``step`` of
:mod:`open_familyoffice.strategies.kalshi.macro.kalshi_macro_yes_optimism_fade` and the spec's parameters.
Each order gets a limit: the no side's price at the market's last trade. So
:func:`open_familyoffice.betting.event_replay.fill` fills it as a maker, only when a taker who buys
yes trades through that price.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order
from open_familyoffice.strategies.kalshi.macro.kalshi_macro_yes_optimism_fade import step as fade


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
        params: ``days_to_close``, ``low``, ``high`` and ``stake``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. Each order has the limit of the no side's last traded price.
    """
    orders, state = fade(at, open_, params, state)
    # The fade's step orders only markets with a trade, so each order has a last trade.
    last = {c.market: c.trades[-1] for c in open_ if c.trades}
    # pragma: no mutate, equivalent: side_price gives the no price for each side that isn't
    # yes, and each order of the fade is for no, so a mutant that drops the side bids the same
    return [replace(o, limit=last[o.market].side_price(o.side))  # pragma: no mutate
            for o in orders], state  # fmt: skip
