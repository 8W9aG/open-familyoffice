"""Bid for no in Kalshi's mid-priced macro markets as a maker, but not in their last week.

A revision of ``kalshi-macro-yes-optimism-maker``, whose bids were filled by informed yes
takers. This rule makes the same bids with that unit's ``step``. Then it removes some bids.
A market that closes less than ``min_days_to_close`` days after the decision gets none. In
those last days, the data that decide the result arrive. So a yes taker who trades through
the bid then is most likely to be informed.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order
from open_familyoffice.strategies.kalshi.kalshi_macro_yes_optimism_maker import step as maker

MIN_DAYS_TO_CLOSE = 7  # make no bid on a market that closes less than 7 days later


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
        ``(orders, state)``. Each order is a maker's bid on a market that closes at least
        ``min_days_to_close`` days after ``at``.
    """
    bids, state = maker(at, open_, params, state)
    soonest = at + timedelta(days=float(params.get("min_days_to_close", MIN_DAYS_TO_CLOSE)))
    closes = {c.market: c.closes for c in open_}
    return [b for b in bids if closes[b.market] >= soonest], state
