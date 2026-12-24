"""Buy the long shots of Polymarket's monthly Bitcoin markets while attention to Bitcoin runs high.

Each market asks whether Bitcoin touches one strike in one month. Each day, the rule reads the
daily views of English Wikipedia's Bitcoin article, as known then (``params["signals"]``, from
the spec's ``datasets``). It takes the mean of the last ``recent`` days and the median of the
``base`` days before them. The log of their ratio is the abnormal attention of Da, Engelberg and
Gao (2011). When it is log(``ratio``) or more, the rule buys yes in each open market that closes
within ``days_to_close`` days. It buys only when the last traded yes price is from ``low`` to
``high``. Each order spends ``stake`` of the bankroll. :mod:`open_familyoffice.betting.event_replay`
fills it as a taker and holds it to its payout. The replay buys a market at most once.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from statistics import mean, median
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, YES, Contract, Order
from open_familyoffice.data.macro.wikipedia import VIEWS
from open_familyoffice.store.store import Bar
from open_familyoffice.units import Source

SIGNAL = Source("wikipedia-pageviews", "Bitcoin")  # as the spec's datasets names it
RECENT = 7  # the days in the recent mean
BASE = 56  # the days before them in the median
RATIO = 1.25  # the least ratio of the recent mean to the median at which the rule buys
STALE = timedelta(days=2)  # the oldest last bar that is read as attention now
DAYS_TO_CLOSE = 31  # trade only markets that close within this many days
LOW, HIGH = 0.05, 0.35  # the band of the yes price in which the rule buys yes
STAKE = 0.02  # the share of the bankroll for each market


def attention(bars: Sequence[Bar], at: datetime, recent: int, base: int) -> float | None:
    """The abnormal attention at a decision.

    Args:
        bars: The article's daily bars as known at ``at``, in time order.
        at: The time of the decision.
        recent: The days in the recent mean.
        base: The days before them in the median.

    Returns:
        log(the mean views of the last ``recent`` bars) less log(the median views of the
        ``base`` bars before them). None when there are too few bars, when the last bar is
        older than :data:`STALE`, or when a mean or a median is 0.
    """
    if len(bars) < recent + base or at - datetime.fromisoformat(bars[-1].time) > STALE:
        return None
    views = [b.values[VIEWS] for b in bars[-recent - base :]]
    now, usual = mean(views[base:]), median(views[:base])
    if now <= 0 or usual <= 0:
        return None
    return math.log(now / usual)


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
        params: ``recent``, ``base``, ``ratio``, ``days_to_close``, ``low``, ``high`` and
            ``stake``, with the article's bars in ``params["signals"]``, by :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. There are none while attention is unknown or below log(``ratio``).
    """
    bars = params.get(SIGNALS, {}).get(SIGNAL, [])
    recent, base = int(params.get("recent", RECENT)), int(params.get("base", BASE))
    level = attention(bars, at, recent, base)
    if level is None or level < math.log(float(params.get("ratio", RATIO))):
        return [], state
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = [
        Order(c.market, YES, stake)
        for c in open_
        if c.trades and c.closes - at <= window and low <= c.trades[-1].price <= high
    ]
    return orders, state
