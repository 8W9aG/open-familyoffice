"""Fade a week of one-sided taker buying in the strikes that Polymarket adds to a monthly event.

The series ``bitcoin-hit-price-monthly`` holds one event a month and one event for each of 2025
and 2026. Each market asks whether Bitcoin touches one strike before its event closes. The data
give no event id, so the rule takes the markets that close at one time as one event, as
:mod:`.polymarket_btc_yearly_taker_flow_fade` does. An event is monthly when its first market
opened at most ``max_event_days`` days before its close.

A market is added when it opened ``added_days`` or more after its event's first market. Each
day, the rule reads each open added market of a monthly event. It reads a market only while the
market is at most ``young_days`` old. It uses the flow test of
:mod:`open_familyoffice.strategies.kalshi.trading.kalshi_taker_flow_fade`, with the spec's parameters, on the
markets that close within ``days_to_close`` days. The flow is the contracts that takers bought
on each side over the last ``lookback`` days. Some days, ``imbalance`` or more of the flow is on
one side. If the last yes price is from ``low`` to ``high`` then, the rule buys the other side
with ``stake`` of the bankroll.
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
from open_familyoffice.strategies.polymarket.polymarket_btc_yearly_taker_flow_fade import starts

MAX_EVENT_DAYS = 45  # the longest monthly event, in days
ADDED_DAYS = 1  # the least delay, in days, of an added market
YOUNG_DAYS = 7  # the oldest added market traded, in days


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
        params: ``max_event_days``, ``added_days``, ``young_days``, ``days_to_close``,
            ``lookback``, ``min_volume``, ``imbalance``, ``low``, ``high`` and ``stake``.
        state: The first open time of each event seen so far, keyed by its close time, or
            None on the first day.

    Returns:
        ``(orders, state)``.
    """
    first = starts(open_, state or {})
    span = timedelta(days=float(params.get("max_event_days", MAX_EVENT_DAYS)))
    added = timedelta(days=float(params.get("added_days", ADDED_DAYS)))
    young = timedelta(days=float(params.get("young_days", YOUNG_DAYS)))
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    since = at - timedelta(days=float(params.get("lookback", LOOKBACK)))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        start = first[c.closes]
        if not c.trades or c.closes - start > span or c.opened - start < added:
            continue
        if at - c.opened > young or c.closes - at > window:
            continue
        flow, volume = imbalance([t for t in c.trades if t.time > since])
        chosen = side(flow, volume, c.trades[-1].price, params)
        if chosen is not None:
            orders.append(Order(c.market, chosen, stake))
    return orders, first
