"""Buy the favourite of Kalshi's Fed decision markets one to four months out, and rest each order.

A revision of ``kalshi-fed-favourites-maker``, in the ``kalshi-fed-far-favourites`` family. It
chooses the markets and sides with that family's ``step`` and the spec's parameters, as a taker.
Then it sets each order's ``until`` to ``min_days_to_close`` days before its contract's close.
So the part of the order that is not filled stays on the book while the market is in the
window. :mod:`open_familyoffice.betting.event_replay` fills it at later taker trades on its side. It stops
when the stake is spent, when the window ends, or at the series' next scheduled event.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order
from open_familyoffice.strategies.kalshi.macro.kalshi_fed_far_favourites import MIN_DAYS_TO_CLOSE
from open_familyoffice.strategies.kalshi.macro.kalshi_fed_far_favourites import step as favourites


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The orders for one day, each on the book until its market leaves the window.

    Args:
        at: The time of the decision.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``min_days_to_close``, ``days_to_close``, ``low``, ``high`` and ``stake``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. Each order rests until ``min_days_to_close`` days before its
        contract's close.
    """
    orders, state = favourites(at, open_, params, state)
    nearest = timedelta(days=float(params.get("min_days_to_close", MIN_DAYS_TO_CLOSE)))
    closes = {c.market: c.closes for c in open_}
    return [replace(o, until=closes[o.market] - nearest) for o in orders], state
