"""Rest maker bids at the gaps between thresholds of Kalshi's Fed, CPI and payrolls ladders.

A revision of ``kalshi-ladder-arbitrage``, in its family. It chooses the same pairs with that
unit's ``step`` and the spec's parameters. Each pair is yes on the lower threshold and no on
the higher. The higher threshold's last trade is ``gap`` or more above the lower one's. That unit
bought each leg as a taker, and the next takers' prices had already closed the gap. Here each
order gets a limit: its side's price at the market's last trade. So
:func:`open_familyoffice.betting.event_replay.fill` fills it as a maker, only when a taker of the other
side trades through that price. A pair whose two legs fill costs at most 1 less the gap, with
the maker fee.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order
from open_familyoffice.strategies.kalshi.trading.kalshi_ladder_arbitrage import step as ladder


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
        params: ``days_to_close``, ``fresh``, ``gap`` and ``stake``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. Each order has the limit of its side's last traded price.
    """
    orders, state = ladder(at, open_, params, state)
    # The family's step orders only markets with a trade, so each order has a last trade.
    last = {c.market: c.trades[-1] for c in open_ if c.trades}
    return [replace(o, limit=last[o.market].side_price(o.side)) for o in orders], state
