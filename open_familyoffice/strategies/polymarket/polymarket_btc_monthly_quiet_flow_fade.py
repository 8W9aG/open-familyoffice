"""Fade one-sided taker buying in Polymarket's monthly Bitcoin markets when Bitcoin is quiet.

Each market of the series asks whether Bitcoin touches one strike in one month. The rule acts
each hour. It reads Coinbase's hourly closes of Bitcoin, as known then (``params["signals"]``,
from the spec's ``datasets``). :func:`.polymarket_btc_daily_quiet_flow_fade.quiet` tells whether
Bitcoin's move over the last ``lookback`` hours was small. Then the flow has no news behind it.
The rule then reads each open market that closes within ``days_to_close`` days. It adds the
contracts that takers bought on each side in the last ``lookback`` hours.
:func:`open_familyoffice.strategies.kalshi.trading.kalshi_taker_flow_fade.side` chooses the side against the
flow, with ``min_volume``, ``imbalance``, ``low`` and ``high``. Each order spends ``stake`` of the
bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a taker within the hour and holds it
to its payout. The replay buys a market at most once.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.strategies.kalshi.trading.kalshi_taker_flow_fade import imbalance, side
from open_familyoffice.strategies.polymarket.polymarket_btc_daily_quiet_flow_fade import (
    DAYS,
    LOOKBACK,
    QUIET,
    SIGNAL,
    quiet,
)

__all__ = ["SIGNAL", "step"]

DAYS_TO_CLOSE = 30  # the most days to a market's close at which the rule reads it
STAKE = 0.02  # the share of the bankroll for each market


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The orders for one hour.

    Args:
        at: The time of the decision, on the hour, in UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``days``, ``lookback``, ``quiet``, ``days_to_close``, ``min_volume``,
            ``imbalance``, ``low``, ``high`` and ``stake``, with Bitcoin's hourly bars in
            ``params["signals"]``, by :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. There are none when Bitcoin moved, or when its move is unknown.
    """
    hours = int(params.get("lookback", LOOKBACK))
    bars = params.get(SIGNALS, {}).get(SIGNAL, [])
    days, limit = int(params.get("days", DAYS)), float(params.get("quiet", QUIET))
    if not quiet(bars, at, hours, days, limit):
        return [], state
    since = at - timedelta(hours=hours)
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        if not c.trades or c.closes - at > window:
            continue
        flow, volume = imbalance([t for t in c.trades if t.time > since])
        chosen = side(flow, volume, c.trades[-1].price, params)
        if chosen is not None:
            orders.append(Order(c.market, chosen, stake))
    return orders, state
