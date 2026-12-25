"""Buy the side of Polymarket's daily Bitcoin markets that Bitcoin's own price says is too cheap.

Each market of the series asks whether Bitcoin's price at noon New York time is above its price
at noon the day before. Its first outcome, yes, is "Up". Each hour, the rule reads Coinbase's
hourly closes of Bitcoin, as known then (``params["signals"]``, from the spec's ``datasets``).
It takes the move since the first noon, the volatility of the last ``lookback`` hours and the
hours left. They give a chance of Up, from a normal distribution with no drift. The rule
compares it with the last traded price, which must be at most ``fresh`` hours old. It buys the
side whose chance is above its price by ``gap`` or more, when that price is from ``low`` to
``high``. Each order spends ``stake`` of the bankroll. :mod:`open_familyoffice.betting.event_replay`
fills it as a taker within the hour and holds it to its payout. The replay buys a market at most
once.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, datetime, timedelta
from itertools import pairwise
from statistics import NormalDist
from typing import Any
from zoneinfo import ZoneInfo

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.units import Source

SIGNAL = Source("coinbase-exchange", "BTC-USD")  # as the spec's datasets names it
NEW_YORK = ZoneInfo("America/New_York")  # the zone of the noon at which a market resolves
# The hour in New York at which each market starts and ends. In UTC, it is also the earliest
# recorded close whose date is the market's own.
NOON = 12
HOUR = timedelta(hours=1)
LOOKBACK = 168  # the hourly returns in the volatility
FRESH = 1  # the oldest last trade, in hours, that is read as the price now
GAP = 0.05  # the least chance less price, in dollars, at which a side is bought
LOW, HIGH = 0.10, 0.90  # the band of the side's price in which the rule buys it
STAKE = 0.05  # the share of the bankroll for each market


def window(closes: datetime) -> tuple[datetime, datetime] | None:
    """The two noons in New York that a market compares.

    Args:
        closes: The market's recorded close, in UTC. Early markets record 12:00 UTC, some
            hours before the noon in New York of the same date.

    Returns:
        The noon of the day before and the noon of the close's UTC date, in UTC. None when the
        close is before 12:00 UTC, because the market's date isn't clear then.
    """
    if closes.hour < NOON:
        return None
    end = datetime(closes.year, closes.month, closes.day, NOON, tzinfo=NEW_YORK)
    # Subtracting a day keeps the clock time at noon, also when the clocks change.
    return (end - timedelta(days=1)).astimezone(UTC), end.astimezone(UTC)


def chance(bars: Sequence[Bar], at: datetime, start: datetime, end: datetime,
           lookback: int) -> float | None:  # fmt: skip
    """The chance that Bitcoin ends above its price at ``start``, from its hourly closes.

    Args:
        bars: Bitcoin's hourly bars as known at ``at``, in time order, each at its start.
        at: The decision, on the hour, after ``start`` and before ``end``.
        start: The time of the price to beat, on the hour.
        end: The time at which the market resolves.
        lookback: The hourly returns in the volatility, at least the hours since ``start``.

    Returns:
        The chance of Up. None when an hour of the last ``lookback`` + 1 is missing, or when
        Bitcoin's price didn't move in them.
    """
    kept = bars[-lookback - 1 :]
    times = [datetime.fromisoformat(b.time) for b in kept]
    if times != [at - k * HOUR for k in range(lookback + 1, 0, -1)]:
        return None
    logs = [math.log(b.values["Close"]) for b in kept]
    variance = sum((b - a) ** 2 for a, b in pairwise(logs)) / lookback
    if variance == 0:
        return None
    move = logs[-1] - logs[-1 - (at - start) // HOUR]
    return NormalDist().cdf(move / math.sqrt(variance * ((end - at) / HOUR)))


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
        params: ``lookback``, ``fresh``, ``gap``, ``low``, ``high`` and ``stake``, with
            Bitcoin's hourly bars in ``params["signals"]``, by :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. A market has none when its chance is unknown or near its price.
    """
    bars = params.get(SIGNALS, {}).get(SIGNAL, [])
    lookback = int(params.get("lookback", LOOKBACK))
    return buys(at, open_, params, lambda s, e: chance(bars, at, s, e, lookback)), state


def buys(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    up: Callable[[datetime, datetime], float | None],
) -> list[Order]:
    """The orders for one hour, for a model of the chance of Up.

    Args:
        at: The time of the decision, on the hour, in UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``fresh``, ``gap``, ``low``, ``high`` and ``stake``.
        up: The chance of Up at ``at`` for a market from its start to its end, or None when
            it is unknown.

    Returns:
        The orders. A market has none when its chance is unknown or near its price.
    """
    fresh = timedelta(hours=float(params.get("fresh", FRESH)))
    gap, stake = float(params.get("gap", GAP)), float(params.get("stake", STAKE))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    orders = []
    for c in open_:
        noons = window(c.closes)
        if noons is None or not noons[0] + HOUR <= at <= noons[1] - HOUR:
            continue
        if not c.trades or at - c.trades[-1].time > fresh:
            continue
        chance_up = up(*noons)
        if chance_up is None:
            # Every market reads the same bars, so an unknown chance is unknown for all of them.
            continue  # pragma: no mutate, equivalent: a break skips only markets with no chance
        # The two gaps have opposite signs, so at most one side is bought.
        for side, fair in ((YES, chance_up), (NO, 1.0 - chance_up)):
            price = c.trades[-1].side_price(side)
            if fair - price >= gap and low <= price <= high:
                orders.append(Order(c.market, side, stake))
    return orders
