"""Buy the side of Kalshi's GDP markets that industrial production in the quarter favours.

Draw-1217111052. Each Kalshi GDP market asks one question. Is the BEA's advance estimate of
one quarter's real GDP growth above a threshold? The threshold is in the market's id
(:func:`kalshi_gdp_nowcast.threshold`). The quarter is the one before the quarter in which the
market closes (:func:`kalshi_gdp_nowcast.quarter_of`). The signal is the Federal Reserve's
index of industrial production (FRED's ``INDPRO``), one bar for each month. The rule reads it
as known at the decision (``params["signals"]``). It reads each open market that closes within
``days_to_close`` days. For each one, it reads the index's log change over the market's
quarter so far (:func:`quarter_change`). After a rise of ``move`` or more, the side is yes.
After a fall of ``move`` or more, the side is no (:func:`kalshi_gdp_stock_quarter.side_of`).
The rule buys that side when its last traded price is from ``low`` to ``high``. Each order
spends ``stake`` of the bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a taker
and holds it to its payout.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.kalshi_gdp_stock_quarter import next_quarter, side_of
from open_familyoffice.strategies.kalshi.macro.kalshi_gdp_nowcast import quarter_of, threshold
from open_familyoffice.units import Source

SIGNAL = Source("fred", "INDPRO")  # the index, as the spec's datasets names it
FIELD = "value"  # the value of each bar that the rule reads: the month's index
DAYS_TO_CLOSE = 90  # the markets that the rule reads: those that close within this many days
MOVE = 0.01  # the least log change of the index in the quarter, up or down
LOW, HIGH = 0.15, 0.85  # the band of the side's price in which the rule buys it
STAKE = 0.03  # the share of the bankroll for each market


def quarter_change(bars: Sequence[Bar] | None, first: str) -> float | None:
    """The index's log change over one quarter, up to the newest month known in it.

    Args:
        bars: The index's monthly bars as known at the decision, in time order, or None.
            Each bar's time is its month's first day.
        first: The quarter's first day, as ``YYYY-MM-DD``.

    Returns:
        The log of the newest month's value dated in the quarter, less the log of the last
        month's value dated before the quarter. None when either value is missing.
    """
    end = next_quarter(first)
    before = inside = None
    for b in bars or ():
        day = b.time[:10]  # pragma: no mutate, equivalent: [:11] adds "T", which sorts the same
        if day < first:
            before = b.values[FIELD]
        elif day < end:
            inside = b.values[FIELD]
    if before is None or inside is None:
        return None
    return math.log(inside / before)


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
        params: ``days_to_close``, ``move``, ``low``, ``high`` and ``stake``, with the
            index's bars in ``params["signals"]``, by :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. A market gets no order when its quarter's change is unknown or
        less than ``move``.
    """
    bars = params.get(SIGNALS, {}).get(SIGNAL)
    horizon = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    move = float(params.get("move", MOVE))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        if not c.trades or threshold(c.market) is None or c.closes - at > horizon:
            continue
        side = side_of(quarter_change(bars, quarter_of(c.closes)), move)
        if side is not None and low <= c.trades[-1].side_price(side) <= high:
            orders.append(Order(c.market, side, stake))
    return orders, state
