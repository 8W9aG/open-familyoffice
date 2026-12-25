"""Bid for no in Kalshi's mid-priced Fed, CPI, payrolls and GDP markets, as a maker.

A revision of ``kalshi-macro-yes-optimism-fade``, whose taker orders paid the taker fee and
the spread, and rarely filled. It chooses the same markets with that unit's ``step`` and the
spec's parameters. Each order gets a limit: the no price at the market's last trade. So
:mod:`open_familyoffice.betting.event_replay` fills it as a maker, only when a taker who buys yes
trades through that price. The bid sells yes to those takers.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import NO, Contract, Order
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
        ``(orders, state)``. Each order has the limit of the no price at its last trade.
    """
    orders, state = fade(at, open_, params, state)
    # The family's step orders only markets with a trade, so each order has a last trade.
    last = {c.market: c.trades[-1] for c in open_ if c.trades}
    # The family's step buys only no. side_price reads any side but yes as no, so a mutant
    # that passes another side is equivalent.
    prices = {m: t.side_price(NO) for m, t in last.items()}  # pragma: no mutate
    bids = [replace(o, limit=prices[o.market]) for o in orders]
    return bids, state
