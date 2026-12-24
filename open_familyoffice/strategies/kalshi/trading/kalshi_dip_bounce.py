"""Bid for a Kalshi Fed, CPI or payrolls side at its five-day low, and sell it five days later.

A revision of :mod:`open_familyoffice.strategies.kalshi.trading.kalshi_hourly_dip_buy` (draw-1204213705).
That rule bought the dip as a taker and held it to the payout. This rule chooses the same
markets and sides with that rule's ``step``. Each order gets a limit: the side's price at the
market's last trade, the low. So :func:`open_familyoffice.betting.event_replay.fill` fills it as a
maker, only when a taker sells the side below that price. Each order also gets ``hold``, so
the replay sells the position as a taker ``hold`` days after its last fill. This is Dujava's
(2026) rule: buy at the X-day low and sell Y days later.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order
from open_familyoffice.strategies.kalshi.trading import kalshi_hourly_dip_buy as parent

HOLD = 5  # the days after the last fill at which the position is sold


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The bids for one hour.

    Args:
        at: The time of the decision.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``hold``, and the parameters of
            :func:`open_familyoffice.strategies.kalshi.trading.kalshi_hourly_dip_buy.step`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``: the parent rule's orders, each with the limit of its side's last
        traded price and a sale ``hold`` days after its last fill.
    """
    orders, state = parent.step(at, open_, params, state)
    hold = float(params.get("hold", HOLD))
    # The parent orders only markets with a trade in the last hour, so each has a last trade.
    last = {c.market: c.trades[-1] for c in open_ if c.trades}
    return [
        replace(o, limit=round(last[o.market].side_price(o.side), 2), hold=hold) for o in orders
    ], state
