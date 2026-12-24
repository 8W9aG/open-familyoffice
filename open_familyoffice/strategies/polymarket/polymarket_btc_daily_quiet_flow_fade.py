"""Fade one-sided taker buying in Polymarket's daily Bitcoin markets when Bitcoin is quiet.

Each market of the series asks whether Bitcoin's price at noon New York time is above its price
at noon the day before. Its first outcome, yes, is "Up". The rule acts each hour, from
``lookback`` hours after the first noon to 1 hour before the second. It adds the contracts that
takers bought on each side in the last ``lookback`` hours. It reads Coinbase's hourly closes of
Bitcoin, as known then (``params["signals"]``, from the spec's ``datasets``). Bitcoin is quiet
when its log move over the same hours is at most ``quiet`` times the volatility of those hours.
The volatility is from the last ``days`` × 24 hourly returns. When Bitcoin is quiet, the flow
has no news behind it. Then :func:`open_familyoffice.strategies.kalshi.trading.kalshi_taker_flow_fade.side`
chooses the side against the flow, with ``min_volume``, ``imbalance``, ``low`` and ``high``.
Each order spends ``stake`` of the bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a
taker within the hour and holds it to its payout. The replay buys a market at most once.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from itertools import pairwise
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.trading.kalshi_taker_flow_fade import imbalance, side
from open_familyoffice.strategies.polymarket.polymarket_btc_daily_fair_value import (
    HOUR,
    SIGNAL,
    window,
)

__all__ = ["SIGNAL", "quiet", "step"]

DAYS = 7  # the days of hourly returns in the volatility
LOOKBACK = 3  # the hours of taker flow, and of Bitcoin's move, that the rule reads
QUIET = 0.5  # the largest move, in the volatility of the lookback's hours, that is quiet
STAKE = 0.05  # the share of the bankroll for each market


def quiet(bars: Sequence[Bar], at: datetime, hours: int, days: int, limit: float) -> bool:
    """Whether Bitcoin's move over the last ``hours`` hours is small for its volatility.

    Args:
        bars: Bitcoin's hourly bars as known at ``at``, in time order, each at its start.
        at: The decision, on the hour.
        hours: The hours of the move.
        days: The days of hourly returns in the volatility.
        limit: The largest size of the move, in standard deviations of a move over ``hours``.

    Returns:
        True when the size of the move is at most ``limit`` × σ × √``hours``, where σ² is the
        mean squared hourly log return of the last ``days`` × 24 hours. False when an hour of
        them is missing, or when Bitcoin's price didn't move in them.
    """
    count = days * 24
    kept = bars[-count - 1 :]
    times = [datetime.fromisoformat(b.time) for b in kept]
    if times != [at - k * HOUR for k in range(count + 1, 0, -1)]:
        return False
    logs = [math.log(b.values["Close"]) for b in kept]
    variance = sum((b - a) ** 2 for a, b in pairwise(logs)) / count
    if variance == 0:
        return False
    return abs(logs[-1] - logs[-1 - hours]) <= limit * math.sqrt(variance * hours)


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
        params: ``days``, ``lookback``, ``quiet``, ``min_volume``, ``imbalance``, ``low``,
            ``high`` and ``stake``, with Bitcoin's hourly bars in ``params["signals"]``, by
            :data:`SIGNAL`.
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
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        noons = window(c.closes)
        if noons is None or not noons[0] + hours * HOUR <= at <= noons[1] - HOUR:
            continue
        if not c.trades:
            continue
        flow, volume = imbalance([t for t in c.trades if t.time > since])
        chosen = side(flow, volume, c.trades[-1].price, params)
        if chosen is not None:
            orders.append(Order(c.market, chosen, stake))
    return orders, state
