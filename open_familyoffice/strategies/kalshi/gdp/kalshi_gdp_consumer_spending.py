"""Buy the side of Kalshi's GDP markets that real consumer spending in the quarter favours.

Draw-1226194609. Each Kalshi GDP market asks one question. Is the BEA's advance estimate of
one quarter's real GDP growth above a threshold? The threshold is in the market's id
(:func:`kalshi_gdp_nowcast.threshold`). The quarter is the one before the quarter in which the
market closes (:func:`kalshi_gdp_nowcast.quarter_of`). The signal is the BEA's real consumer
spending (FRED's ``PCEC96``), one bar for each month. The rule reads it as known at the
decision (``params["signals"]``). It reads each open market that closes within
``days_to_close`` days. For each one, it finds the yearly rate at which spending grew in the
market's quarter (:func:`quarter_growth`). When the growth is ``margin`` points or more above
the threshold, the side is yes. When it is ``margin`` points or more below, the side is no.
The rule buys that side when its last traded price is from ``low`` to ``high``. Each order
spends ``stake`` of the bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a
taker and holds it to its payout.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.kalshi_gdp_stock_quarter import side_of
from open_familyoffice.strategies.kalshi.macro.kalshi_gdp_nowcast import quarter_of, threshold
from open_familyoffice.units import Source

SIGNAL = Source("fred", "PCEC96")  # real consumer spending, as the spec's datasets names it
FIELD = "value"  # the value of each bar that the rule reads: the month's spending
MONTHS = 3  # the months in a quarter
QUARTERS = 4  # the quarters in a year, to make a quarter's growth a yearly rate
DAYS_TO_CLOSE = 90  # the markets that the rule reads: those that close within this many days
MARGIN = 1.0  # the least distance, in percentage points, from the growth to the threshold
LOW, HIGH = 0.15, 0.85  # the band of the side's price in which the rule buys it
STAKE = 0.03  # the share of the bankroll for each market


def quarter_months(first: str) -> list[str]:
    """The months of the quarter before one quarter, then the months of that quarter.

    Args:
        first: The quarter's first day, as ``YYYY-MM-DD``.

    Returns:
        Six months in time order, each as ``YYYY-MM``.
    """
    start = int(first[:4]) * 12 + int(first[5:7]) - 1  # months since year 0, from 0
    return [f"{n // 12}-{n % 12 + 1:02d}" for n in range(start - MONTHS, start + MONTHS)]


def quarter_growth(bars: Sequence[Bar] | None, first: str) -> float | None:
    """The yearly rate at which spending grew in one quarter, as far as it is known.

    A month of the quarter that isn't known yet takes the value of the month before it.

    Args:
        bars: The monthly bars as known at the decision, or None. Each bar's time is its
            month's first day.
        first: The quarter's first day, as ``YYYY-MM-DD``.

    Returns:
        The growth of the quarter's mean over the mean of the quarter before, at a yearly
        rate in percent. None when the quarter's first month, or a month of the quarter
        before, is missing.
    """
    known = {b.time[:7]: b.values[FIELD] for b in bars or ()}
    months = quarter_months(first)
    if any(month not in known for month in months[: MONTHS + 1]):
        return None
    values: list[float] = []
    for month in months:
        values.append(known[month] if month in known else values[-1])
    ratio = sum(values[MONTHS:]) / sum(values[:MONTHS])
    return 100 * (ratio**QUARTERS - 1)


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
        params: ``days_to_close``, ``margin``, ``low``, ``high`` and ``stake``, with the
            spending's bars in ``params["signals"]``, by :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. A market gets no order when its quarter's growth is unknown or
        less than ``margin`` from its threshold.
    """
    bars = params.get(SIGNALS, {}).get(SIGNAL)
    horizon = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    margin = float(params.get("margin", MARGIN))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        level = threshold(c.market)
        if not c.trades or level is None or c.closes - at > horizon:
            continue
        growth = quarter_growth(bars, quarter_of(c.closes))
        side = side_of(None if growth is None else growth - level, margin)
        if side is not None and low <= c.trades[-1].side_price(side) <= high:
            orders.append(Order(c.market, side, stake))
    return orders, state
