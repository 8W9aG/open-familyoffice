"""Fade a week of one-sided taker buying in Polymarket's yearly Bitcoin markets, far from the close.

The series ``bitcoin-hit-price-monthly`` holds one event a month and one event for each of 2025
and 2026. Each market asks whether Bitcoin touches one strike before its event closes. The data
give no event id, so the rule takes the markets that close at one time as one event. An event
is yearly when its first market opened more than ``min_event_days`` days before its close.

Each day, the rule reads each open market of a yearly event that closes more than
``min_days_to_close`` days later. It uses the flow test of
:mod:`open_familyoffice.strategies.kalshi.trading.kalshi_taker_flow_fade`, with the spec's parameters. The
flow is the contracts that takers bought on each side over the last ``lookback`` days. Some
days, ``imbalance`` or more of the flow is on one side. If the last yes price is from ``low``
to ``high`` then, the rule buys the other side with ``stake`` of the bankroll. The monthly
unit trades only markets that close within 30 days, so the two units' trades do not overlap.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order
from open_familyoffice.strategies.kalshi.trading.kalshi_taker_flow_fade import (
    DAYS_TO_CLOSE,
    LOOKBACK,
    STAKE,
    imbalance,
    side,
)

MIN_EVENT_DAYS = 90  # an event whose first market opened longer before its close is yearly
# Trade only markets that close later than this, so no trade overlaps the monthly unit's.
MIN_DAYS_TO_CLOSE = DAYS_TO_CLOSE


def starts(
    open_: Sequence[Contract], seen: Mapping[datetime, datetime]
) -> dict[datetime, datetime]:
    """The first open time of each event, keyed by the event's close time.

    Args:
        open_: The open contracts.
        seen: The first open times from earlier days. A market that settled early leaves
            ``open_``, so this keeps its open time.

    Returns:
        ``seen`` with the open times of ``open_`` added, each the earliest of its event.
    """
    found = dict(seen)
    for c in open_:
        found[c.closes] = min(found.get(c.closes, c.opened), c.opened)
    return found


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
        params: ``min_event_days``, ``min_days_to_close``, ``lookback``, ``min_volume``,
            ``imbalance``, ``low``, ``high`` and ``stake``.
        state: The first open time of each event seen so far, keyed by its close time, or
            None on the first day.

    Returns:
        ``(orders, state)``.
    """
    first = starts(open_, state or {})
    span = timedelta(days=float(params.get("min_event_days", MIN_EVENT_DAYS)))
    far = timedelta(days=float(params.get("min_days_to_close", MIN_DAYS_TO_CLOSE)))
    since = at - timedelta(days=float(params.get("lookback", LOOKBACK)))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        if not c.trades or c.closes - first[c.closes] <= span or c.closes - at <= far:
            continue
        flow, volume = imbalance([t for t in c.trades if t.time > since])
        chosen = side(flow, volume, c.trades[-1].price, params)
        if chosen is not None:
            orders.append(Order(c.market, chosen, stake))
    return orders, first
