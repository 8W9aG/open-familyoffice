"""Buy the cheap side of Polymarket's daily Bitcoin markets, with a volatility for each hour.

A revision of :mod:`.polymarket_btc_daily_fair_value` (draw-1209203541). The markets, the
price, the gap, the band, the stake and the fill are the same, from its :func:`buys`. Only the
chance of Up changes. Its variance to the end is the sum, over the hours left, of the variance
of each hour of the day in UTC. The variance of an hour of the day is the mean of its squared
hourly log returns over the last ``days`` days. The returns are from Coinbase's hourly closes
(``params["signals"]``).
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from datetime import datetime
from itertools import pairwise
from statistics import NormalDist
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.polymarket.polymarket_btc_daily_fair_value import (
    HOUR,
    SIGNAL,
    buys,
)

DAYS = 28  # the days of hourly returns in each hour of the day's variance
HOURS = 24  # the hours of a day


def chance(bars: Sequence[Bar], at: datetime, start: datetime, end: datetime,
           days: int) -> float | None:  # fmt: skip
    """The chance that Bitcoin ends above its price at ``start``, with a variance for each hour.

    Args:
        bars: Bitcoin's hourly bars as known at ``at``, in time order, each at its start.
        at: The decision, on the hour, after ``start`` and before ``end``.
        start: The time of the price to beat, on the hour, at most ``days`` days before ``at``.
        end: The time at which the market resolves, on the hour.
        days: The days of returns in each hour of the day's variance.

    Returns:
        The chance of Up. None when an hour of the last ``days`` × 24 + 1 is missing, or when
        the variance of the hours left is zero.
    """
    count = days * HOURS
    kept = bars[-count - 1 :]
    times = [datetime.fromisoformat(b.time) for b in kept]
    if times != [at - k * HOUR for k in range(count + 1, 0, -1)]:
        return None
    logs = [math.log(b.values["Close"]) for b in kept]
    by_hour = [0.0] * HOURS
    # The returns are one fewer than the closes, so a mutant of strict is equivalent.
    for t, (a, b) in zip(times[1:], pairwise(logs), strict=True):  # pragma: no mutate
        by_hour[t.hour] += (b - a) ** 2 / days
    left = (end - at) // HOUR
    variance = sum(by_hour[(at + k * HOUR).hour] for k in range(left))
    if variance == 0:
        return None
    move = logs[-1] - logs[-1 - (at - start) // HOUR]
    return NormalDist().cdf(move / math.sqrt(variance))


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
        params: ``days``, ``fresh``, ``gap``, ``low``, ``high`` and ``stake``, with Bitcoin's
            hourly bars in ``params["signals"]``, by :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. A market has none when its chance is unknown or near its price.
    """
    bars = params.get(SIGNALS, {}).get(SIGNAL, [])
    days = int(params.get("days", DAYS))
    return buys(at, open_, params, lambda s, e: chance(bars, at, s, e, days)), state
