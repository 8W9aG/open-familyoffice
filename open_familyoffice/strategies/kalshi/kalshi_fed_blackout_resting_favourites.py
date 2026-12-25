"""Buy the favourite side of Kalshi's Fed decision markets in the blackout, and rest each order.

A revision of ``kalshi-fed-blackout-favourites``. It chooses the markets and sides as that
unit does, with the ``step`` of :mod:`open_familyoffice.strategies.kalshi.macro.kalshi_macro_favourites`.
Then it sets each order's ``until`` to its contract's close. So the part of the order that is
not filled stays on the book. Each day, :mod:`open_familyoffice.betting.event_replay` fills it at the
later taker trades on its side, until the stake is spent or the market closes.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order
from open_familyoffice.strategies.kalshi.macro import kalshi_macro_favourites


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The orders for one day, each on the book until its contract closes.

    Args:
        at: The time of the decision.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``days_to_close``, ``low``, ``high`` and ``stake``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``.
    """
    orders, state = kalshi_macro_favourites.step(at, open_, params, state)
    closes = {c.market: c.closes for c in open_}
    return [replace(o, until=closes[o.market]) for o in orders], state
