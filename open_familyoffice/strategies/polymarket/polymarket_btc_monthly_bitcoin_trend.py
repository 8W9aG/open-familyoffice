"""Buy the side of Polymarket's monthly Bitcoin strikes that Bitcoin's four-week trend favours.

Each market asks whether Bitcoin touches one strike in one month. Each day, the rule reads
Coinbase's daily closes of Bitcoin, as known then (``params["signals"]``, from the spec's
``datasets``). The trend is the log change of the close over the last ``lookback`` days. The
rule trades only when the change is ``move`` or more, up or down. Moskowitz, Ooi and Pedersen
(2012) find that such a trend goes on. The data doesn't say whether a strike is above or below
Bitcoin's price. So :func:`link_of` finds it from the correlation of the market's daily price
changes with Bitcoin's daily returns. The rule buys the side that gains when the trend goes on.
It buys in each open market that closes within ``days_to_close`` days, when that side's last
traded price is from ``low`` to ``high``. Each order spends ``stake`` of the bankroll.
:mod:`open_familyoffice.betting.event_replay` fills it as a taker and holds it to its payout. The
replay buys a market at most once.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from itertools import pairwise
from statistics import StatisticsError, correlation
from typing import Any

from open_familyoffice.betting.event_contracts import (  # a moved module's name, #2158
    NO,
    SIGNALS,
    YES,
    Contract,
    Order,
    daily_closes,
)
from open_familyoffice.store.store import Bar
from open_familyoffice.units import Source

SIGNAL = Source("coinbase-exchange", "BTC-USD")  # as the spec's datasets names it
LOOKBACK = 28  # the days of the trend, and the most daily changes in the correlation
MOVE = 0.05  # the least log change over the lookback at which the rule trades
MIN_CHANGES = 5  # the fewest daily changes of a market's price in the correlation
LINK = 0.5  # the least correlation, up or down, that gives a strike's direction
DAYS_TO_CLOSE = 31  # trade only markets that close within this many days
LOW, HIGH = 0.15, 0.85  # the band of the side's price in which the rule buys
STAKE = 0.02  # the share of the bankroll for each market


def daily_returns(bars: Sequence[Bar], at: datetime, lookback: int) -> list[float] | None:
    """Bitcoin's last daily log returns, the newest of which ends at the decision's 00:00 UTC.

    Args:
        bars: Bitcoin's daily bars as known at ``at``, in time order, each at its start.
        at: The time of the decision.
        lookback: The count of returns.

    Returns:
        The returns, the oldest first. None when a day of the last ``lookback`` + 1 is missing.
    """
    kept = bars[-lookback - 1 :]
    days = [(at.date() - datetime.fromisoformat(b.time).date()).days for b in kept]
    if days != list(range(lookback + 1, 0, -1)):
        return None
    return [math.log(b.values["Close"] / a.values["Close"]) for a, b in pairwise(kept)]


def link_of(contract: Contract, at: datetime, returns: Sequence[float], least: int) -> float:
    """How a market's yes price moves with Bitcoin.

    Args:
        contract: The market, as known at ``at``.
        at: The time of the decision.
        returns: Bitcoin's daily log returns, from :func:`daily_returns`.
        least: The fewest daily changes that give a correlation.

    Returns:
        The correlation of the yes price's daily changes with Bitcoin's returns on the same
        days. 0 when there are fewer than ``least`` changes, or when either didn't vary.
    """
    closes = daily_closes(contract, at, len(returns) + 1)
    changes = [b - a for a, b in pairwise(closes)]
    if len(changes) < least:
        return 0.0
    try:
        return correlation(changes, returns[-len(changes) :])
    except StatisticsError:
        return 0.0


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The orders for one day.

    Args:
        at: The time of the decision, in UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``lookback``, ``move``, ``min_changes``, ``link``, ``days_to_close``, ``low``,
            ``high`` and ``stake``, with Bitcoin's daily bars in ``params["signals"]``, by
            :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. There are none while the trend is unknown or smaller than
        ``move``.
    """
    bars = params.get(SIGNALS, {}).get(SIGNAL, [])
    returns = daily_returns(bars, at, int(params.get("lookback", LOOKBACK)))
    if returns is None or abs(sum(returns)) < float(params.get("move", MOVE)):
        return [], state
    least, link = int(params.get("min_changes", MIN_CHANGES)), float(params.get("link", LINK))
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        if not c.trades or c.closes - at > window:
            continue
        found = link_of(c, at, returns, least)
        with_trend = found * sum(returns)  # pragma: no mutate, equivalent: a / has the same sign
        side = YES if with_trend > 0 else NO
        if abs(found) >= link and low <= c.trades[-1].side_price(side) <= high:
            orders.append(Order(c.market, side, stake))
    return orders, state
