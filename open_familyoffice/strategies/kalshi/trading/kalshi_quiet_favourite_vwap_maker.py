"""Bid as a maker for a favourite Kalshi macro side after a quiet day's 10c fall.

This revises :mod:`open_familyoffice.strategies.kalshi.trading.kalshi_lone_rung_vwap_reversal`
(draw-1227202630), in the ``kalshi-daily-reversal`` family. It drops the refuted ladder filter
and starts from :mod:`open_familyoffice.strategies.kalshi.kalshi_quiet_day_vwap_reversal`. For
each parent order, it reads the chosen side's last traded price rounded to the cent. It keeps
the order only when that price lies from ``low`` to ``cap``, and rests a maker bid at that
price for ``rest`` hours. :mod:`open_familyoffice.betting.event_replay` ends the bid at the
market's close when that is sooner, and holds each fill to its payout.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order
from open_familyoffice.strategies.kalshi import kalshi_quiet_day_vwap_reversal as parent
from open_familyoffice.strategies.kalshi.trading.kalshi_daily_reversal import CAP

LOW = 0.50  # buy only the favourite side, at 50c and over
REST = 24  # hours that a maker bid stays on the book


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The resting maker bids for one day.

    Args:
        at: The time of the decision, in UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``low``, ``rest``, and the parameters of
            :func:`open_familyoffice.strategies.kalshi.kalshi_quiet_day_vwap_reversal.step`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``: maker bids for qualifying favourite fades, each resting at its
        side's last traded price for ``rest`` hours.
    """
    orders, state = parent.step(at, open_, params, state)
    if not orders:
        return orders, state
    low = float(params.get("low", LOW))
    cap = float(params.get("cap", CAP))
    until = at + timedelta(hours=float(params.get("rest", REST)))
    # The parent orders only markets with trades in both spans, so each ordered market has a trade.
    last = {c.market: c.trades[-1] for c in open_ if c.trades}
    kept = []
    for order in orders:
        price = round(last[order.market].side_price(order.side), 2)
        if low <= price <= cap:
            kept.append(replace(order, limit=price, until=until))
    return kept, state
