"""Bid as a maker against a week of one-sided taker buying in Kalshi's macro markets.

A revision of :mod:`open_familyoffice.strategies.kalshi.trading.kalshi_taker_flow_fade` (draw-1212032227).
That rule bought the side against the takers' flow as a taker. Takers rarely buy that side, so
most of its orders found no fill. This rule chooses the same markets and sides with
that rule's ``step`` and the spec's parameters. Each order gets a limit: the chosen side's
price at the market's last trade, rounded to the cent. So
:mod:`open_familyoffice.betting.event_replay` fills it as a maker, for one day. It fills only when a taker who
buys the crowded side trades through that price. The replay holds each fill to its payout.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order
from open_familyoffice.strategies.kalshi.trading import kalshi_taker_flow_fade as parent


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
        params: The parameters of
            :func:`open_familyoffice.strategies.kalshi.trading.kalshi_taker_flow_fade.step`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``: the parent rule's orders, each with the limit of its side's price
        at the market's last trade, rounded to the cent.
    """
    orders, state = parent.step(at, open_, params, state)
    # The parent orders only markets with a trade, so each order has a last trade.
    last = {c.market: c.trades[-1] for c in open_ if c.trades}
    return [replace(o, limit=round(last[o.market].side_price(o.side), 2)) for o in orders], state
