"""Buy the side of Kalshi's GDP markets that the lagged Treasury yield spread favours.

Draw-1228092514. Each Kalshi GDP market asks whether the BEA's advance estimate of one
quarter's real GDP growth is above a threshold (:func:`kalshi_gdp_nowcast.threshold`). The
target quarter is the quarter before the contract's close
(:func:`kalshi_gdp_nowcast.quarter_of`). The signal is FRED's 10-year minus 3-month Treasury
yield spread (``T10Y3M``), read as known at the decision (``params["signals"]``). For each
open market closing within ``days_to_close`` days, the rule reads ``T10Y3M`` in the calendar
quarter ``lag_quarters`` quarters earlier (:func:`quarter_mean`). It takes the arithmetic mean
of those daily spreads. When that mean spread is at or below ``invert``, the side is ``no``.
When it is at or above ``steep``, the side is ``yes`` (:func:`side_of`). The rule buys that
side when its last traded price is between ``low`` and ``high`` inclusive. Each order spends
``stake`` of the bankroll as a taker paying Kalshi's fee and holds to settlement.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.gdp.kalshi_gdp_consumer_spending import FIELD
from open_familyoffice.strategies.kalshi.kalshi_gdp_stock_quarter import (
    DAYS_TO_CLOSE,
    HIGH,
    LOW,
    STAKE,
    next_quarter,
)
from open_familyoffice.strategies.kalshi.macro.kalshi_gdp_nowcast import quarter_of, threshold
from open_familyoffice.units import Source

SIGNAL = Source("fred", "T10Y3M")  # 10-year minus 3-month Treasury spread, in percentage points
LAG_QUARTERS = 2  # Estrella and Hardouvelis (1991) lead: two quarters before the target quarter
INVERT = 0.0  # inverted curve threshold (percentage points) that selects no
STEEP = 1.5  # steep curve threshold (percentage points) that selects yes
MONTHS_PER_QUARTER = 3  # calendar months in one quarter
MONTHS_PER_YEAR = 12  # calendar months in one year


def lagged_quarter_start(first: str, lag_quarters: int) -> str:
    """Return the first day of the calendar quarter ``lag_quarters`` before ``first``.

    Args:
        first: The target quarter's first day, as ``YYYY-MM-DD``.
        lag_quarters: How many quarters to step back.

    Returns:
        The lagged quarter's first day, as ``YYYY-MM-DD``.
    """
    total_months = int(first[:4]) * MONTHS_PER_YEAR + (int(first[5:7]) - 1)
    shifted = total_months - lag_quarters * MONTHS_PER_QUARTER
    year, month = divmod(shifted, MONTHS_PER_YEAR)
    return f"{year:04d}-{month + 1:02d}-01"


def quarter_mean(bars: Sequence[Bar] | None, first: str, lag_quarters: int) -> float | None:
    """Compute the mean daily spread in the lagged calendar quarter.

    Args:
        bars: Daily spread bars as known at the decision, in time order, or None.
        first: The target quarter's first day, as ``YYYY-MM-DD``.
        lag_quarters: How many quarters before ``first`` to read.

    Returns:
        The arithmetic mean of ``FIELD`` across all bars dated in the lagged quarter, or None
        when no bar falls in that quarter.
    """
    start = lagged_quarter_start(first, lag_quarters)
    end = next_quarter(start)
    values = [
        b.values[FIELD]
        for b in bars or ()
        if start <= b.time[:10] < end  # pragma: no mutate, equivalent: [:11] sorts the same
    ]
    if not values:
        return None
    return sum(values) / len(values)


def side_of(mean_spread: float | None, invert: float, steep: float) -> str | None:
    """Choose the contract side from the lagged quarterly mean yield spread.

    Args:
        mean_spread: The lagged quarter's mean spread in percentage points, or None.
        invert: Maximum spread that triggers a ``no`` bet.
        steep: Minimum spread that triggers a ``yes`` bet.

    Returns:
        ``NO`` when ``mean_spread <= invert``, ``YES`` when ``mean_spread >= steep``, or None.
    """
    if mean_spread is None:
        return None
    if mean_spread <= invert:
        return NO
    if mean_spread >= steep:
        return YES
    return None


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """Generate daily orders for open Kalshi GDP contracts.

    Args:
        at: Decision timestamp in UTC.
        open_: Open contracts, each with its trades up to ``at``.
        params: Strategy parameters (``days_to_close``, ``lag_quarters``, ``invert``,
            ``steep``, ``low``, ``high``, ``stake``) and ``params["signals"]`` keyed by
            :data:`SIGNAL`.
        state: Unused; the replay limits each contract to one purchase.

    Returns:
        ``(orders, state)`` for the current day.
    """
    bars = params.get(SIGNALS, {}).get(SIGNAL)
    horizon = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    lag_quarters = int(params.get("lag_quarters", LAG_QUARTERS))
    invert = float(params.get("invert", INVERT))
    steep = float(params.get("steep", STEEP))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        if not c.trades or threshold(c.market) is None or c.closes - at > horizon:
            continue
        mean_spread = quarter_mean(bars, quarter_of(c.closes), lag_quarters)
        side = side_of(mean_spread, invert, steep)
        if side is not None and low <= c.trades[-1].side_price(side) <= high:
            orders.append(Order(c.market, side, stake))
    return orders, state
