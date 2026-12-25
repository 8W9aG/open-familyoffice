"""Buy the side of Kalshi's payrolls markets that the unemployment rate's trend favours.

Each Kalshi payrolls market asks whether nonfarm payrolls rose by more than a threshold in one
month. At each decision, the rule reads the unemployment rate (FRED's ``UNRATE``), as known
then (``params["signals"]``, from the spec's ``datasets``). It takes the mean of the last
``months`` monthly values, less the mean of the ``months`` values before them. When that trend
rose by ``move`` points or more, the side is no: a rising rate means weaker hiring. When it fell
by ``move`` points or more, the side is yes. Otherwise the rule buys nothing. It buys the side
in each market that closes within ``days_to_close`` days, when its last traded price is from
``low`` to ``high``. Each order spends ``stake`` of the bankroll.
:mod:`open_familyoffice.betting.event_replay` fills it as a taker and holds it to its payout. The
replay buys a market at most once.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from statistics import fmean
from typing import Any

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.kalshi_payrolls_claims import (
    DAYS_TO_CLOSE,
    HIGH,
    LOW,
    STAKE,
)
from open_familyoffice.strategies.kalshi.trading.kalshi_ladder_arbitrage import DIGITS
from open_familyoffice.units import Source

SIGNAL = Source("fred", "UNRATE")  # the unemployment rate, as the spec's datasets names it
MONTHS = 3  # the monthly values in each of the two means
MOVE = 0.10  # the least change between the two means, in percentage points


def trend(bars: Sequence[Bar] | None, months: int) -> float | None:
    """The change of the unemployment rate's mean over the last months.

    Args:
        bars: The rate's bars as known at the decision, in time order, one for each month.
        months: The number of values in each mean, at least 1.

    Returns:
        The mean of the last ``months`` values less the mean of the ``months`` values before
        them, rounded to :data:`DIGITS` digits. None when there are too few bars.
    """
    if not bars or len(bars) < 2 * months:
        return None
    values = [b.values["value"] for b in bars[-2 * months :]]
    return round(fmean(values[months:]) - fmean(values[:months]), DIGITS)


def side_of(moved: float | None, move: float) -> str | None:
    """The side that a trend of the unemployment rate favours.

    Args:
        moved: The trend in percentage points, or None when it is unknown.
        move: The least trend that counts.

    Returns:
        :data:`NO` after a rise of ``move`` or more, :data:`YES` after a fall of ``move`` or
        more, else None.
    """
    if moved is None:
        return None
    if moved >= move:
        return NO
    if moved <= -move:
        return YES
    return None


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
        params: ``days_to_close``, ``months``, ``move``, ``low``, ``high`` and ``stake``, with
            the rate's bars in ``params["signals"]``, by :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. There are none when the trend is unknown or small.
    """
    bars = params.get(SIGNALS, {}).get(SIGNAL)
    moved = trend(bars, int(params.get("months", MONTHS)))
    chosen = side_of(moved, float(params.get("move", MOVE)))
    if chosen is None:
        return [], state
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = [
        Order(c.market, chosen, stake)
        for c in open_
        if c.trades and c.closes - at <= window and low <= c.trades[-1].side_price(chosen) <= high
    ]
    return orders, state
