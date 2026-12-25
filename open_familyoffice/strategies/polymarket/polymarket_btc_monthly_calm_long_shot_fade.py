"""Buy no on the far strikes of Polymarket's monthly Bitcoin markets while Bitcoin is calm.

Each market asks whether Bitcoin touches one strike in one month. Each day, the rule reads
Coinbase's daily closes of Bitcoin, as known then (``params["signals"]``, from the spec's
``datasets``). It takes the standard deviation of the last ``recent`` daily log returns and of
the last ``base``. Volatility persists (Corsi, 2009). So while the first is at most ``ratio``
times the second, a far strike is less likely to be touched than in a usual month. Then the
rule buys no in each open market that closes within ``days_to_close`` days and whose last
traded yes price is from ``low`` to ``high``. Each order spends ``stake`` of the bankroll.
:mod:`open_familyoffice.betting.event_replay` fills it as a taker and holds it to its payout. The
replay buys a market at most once.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from datetime import date, datetime, timedelta
from itertools import pairwise
from statistics import pstdev
from typing import Any

from open_familyoffice.betting.event_contracts import NO, SIGNALS, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.units import Source

SIGNAL = Source("coinbase-exchange", "BTC-USD")  # as the spec's datasets names it
RECENT = 30  # the daily returns in the recent volatility
BASE = 365  # the daily returns in the volatility that the recent one is compared with
RATIO = 0.8  # the most recent volatility, as a share of the base one, at which the rule buys
STALE = timedelta(days=2)  # the oldest last close that is read as Bitcoin's price now
DAYS_TO_CLOSE = 31  # trade only markets that close within this many days
LOW, HIGH = 0.05, 0.35  # the band of the yes price in which the rule buys no
STAKE = 0.02  # the share of the bankroll for each market


def _day(bar: Bar) -> date:
    """The date of a bar's start.

    Args:
        bar: A daily bar.

    Returns:
        The date of its time.
    """
    return datetime.fromisoformat(bar.time).date()


def calm(bars: Sequence[Bar], at: datetime, recent: int, base: int) -> float | None:
    """Bitcoin's recent volatility as a share of its base volatility, at a decision.

    Args:
        bars: Bitcoin's daily bars as known at ``at``, in time order, each at its start.
        at: The time of the decision.
        recent: The daily log returns in the recent volatility.
        base: The daily log returns in the base volatility, at least ``recent``.

    Returns:
        The standard deviation of the last ``recent`` daily log returns over that of the last
        ``base``. None when a day of the last ``base`` + 1 is missing, when the last bar
        started more than :data:`STALE` before ``at``, or when the price didn't move.
    """
    kept = bars[-base - 1 :]
    if len(kept) < base + 1 or at.date() - _day(kept[-1]) > STALE:
        return None
    if any((_day(b) - _day(a)).days != 1 for a, b in pairwise(kept)):
        return None
    returns = [math.log(b.values["Close"] / a.values["Close"]) for a, b in pairwise(kept)]
    usual = pstdev(returns)
    if usual == 0:
        return None
    return pstdev(returns[-recent:]) / usual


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
            ``stake``, with Bitcoin's daily bars in ``params["signals"]``, by :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. There are none while the volatility ratio is unknown or above
        ``ratio``.
    """
    bars = params.get(SIGNALS, {}).get(SIGNAL, [])
    recent, base = int(params.get("recent", RECENT)), int(params.get("base", BASE))
    level = calm(bars, at, recent, base)
    if level is None or level > float(params.get("ratio", RATIO)):
        return [], state
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = [
        Order(c.market, NO, stake)
        for c in open_
        if c.trades and c.closes - at <= window and low <= c.trades[-1].price <= high
    ]
    return orders, state
