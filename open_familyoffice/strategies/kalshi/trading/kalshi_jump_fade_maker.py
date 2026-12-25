"""Bid as a maker for a day for the Kalshi macro side that fell 10c or more in one hour.

A revision of :mod:`open_familyoffice.strategies.kalshi.trading.kalshi_hourly_jump_fade` (draw-1208185118).
That rule bought the side that fell as a taker, within one hour, and most of its orders found
no fill. This rule chooses the same markets and sides with that rule's ``step``. Each order
rests as a maker's bid at the side's last traded price, rounded to the cent, for ``rest``
hours. :mod:`open_familyoffice.betting.event_replay` ends the bid at the market's close when that is
sooner, and holds each fill to its payout.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order
from open_familyoffice.strategies.kalshi.trading import kalshi_hourly_jump_fade as parent

STAKE = 0.05  # the share of the bankroll for each market
REST = 24  # the hours that a bid stays on the book


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The resting bids for one hour.

    Args:
        at: The time of the decision.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``rest``, and the parameters of
            :func:`open_familyoffice.strategies.kalshi.trading.kalshi_hourly_jump_fade.step`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``: the parent rule's orders, each with the limit of its side's last
        traded price, on the book until ``rest`` hours after ``at``.
    """
    until = at + timedelta(hours=float(params.get("rest", REST)))
    orders, state = parent.step(at, open_, {"stake": STAKE, **params}, state)
    # The parent orders only markets with a trade in the last hour, so each has a last trade.
    last = {c.market: c.trades[-1] for c in open_ if c.trades}
    return [
        replace(o, limit=round(last[o.market].side_price(o.side), 2), until=until) for o in orders
    ], state
