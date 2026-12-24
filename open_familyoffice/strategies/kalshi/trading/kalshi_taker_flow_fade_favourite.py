"""Fade a week of one-sided Kalshi taker buying only when it leaves the other side the favourite.

A revision of :mod:`open_familyoffice.strategies.kalshi.trading.kalshi_taker_flow_fade` (draw-1212223311).
Bürgi, Deng and Whelan (2025) find that cheap contracts on Kalshi win too rarely, and that
takers lose most on them. So takers who crowd into the cheap side pay twice: for immediacy and
for the longshot. This rule chooses the markets and sides with that rule's ``step`` and the
spec's parameters. It keeps an order only when the chosen side's price at the market's last
trade is ``favourite`` or more. :mod:`open_familyoffice.betting.event_replay` fills it as a taker and
holds it to its payout.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order
from open_familyoffice.strategies.kalshi.trading import kalshi_taker_flow_fade as parent

FAVOURITE = 0.5  # the least price of the chosen side at the last trade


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
        params: ``favourite`` and the parameters of
            :func:`open_familyoffice.strategies.kalshi.trading.kalshi_taker_flow_fade.step`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``: the parent rule's orders whose side's price at the market's last
        trade is ``favourite`` or more.
    """
    orders, state = parent.step(at, open_, params, state)
    least = float(params.get("favourite", FAVOURITE))
    # The parent orders only markets with a trade, so each order has a last trade.
    last = {c.market: c.trades[-1] for c in open_ if c.trades}
    return [o for o in orders if last[o.market].side_price(o.side) >= least], state
