"""Buy the side of Kalshi's GDP markets that payroll growth in the quarter favours.

Draw-1227005412. Each Kalshi GDP market asks one question. Is the BEA's advance estimate of
one quarter's real GDP growth above a threshold? The threshold is in the market's id
(:func:`kalshi_gdp_nowcast.threshold`). The quarter is the one before the quarter in which the
market closes (:func:`kalshi_gdp_nowcast.quarter_of`). The signal is nonfarm payrolls (FRED's
``PAYEMS``), one bar for each month. The rule reads it as known at the decision
(``params["signals"]``). It reads each open market that closes within ``days_to_close`` days.
For each one, it finds the yearly rate at which payrolls grew in the market's quarter
(:func:`kalshi_gdp_consumer_spending.quarter_growth`), and adds ``productivity`` points for
the growth of output per worker. When the sum is ``margin`` points or more above the
threshold, the side is yes. When it is ``margin`` points or more below, the side is no. The
rule buys that side when its last traded price is from ``low`` to ``high``. Each order spends
``stake`` of the bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a taker
and holds it to its payout.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.strategies.kalshi.gdp.kalshi_gdp_consumer_spending import (
    DAYS_TO_CLOSE,
    HIGH,
    LOW,
    MARGIN,
    STAKE,
    quarter_growth,
)
from open_familyoffice.strategies.kalshi.kalshi_fed_employment_premium import SIGNAL
from open_familyoffice.strategies.kalshi.kalshi_gdp_stock_quarter import side_of
from open_familyoffice.strategies.kalshi.macro.kalshi_gdp_nowcast import quarter_of, threshold

PRODUCTIVITY = 1.5  # the assumed yearly growth of output per worker, in percentage points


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
        params: ``days_to_close``, ``productivity``, ``margin``, ``low``, ``high`` and
            ``stake``, with the payrolls' bars in ``params["signals"]``, by :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. A market gets no order when its quarter's payroll growth is
        unknown, or when the implied growth is less than ``margin`` from its threshold.
    """
    bars = params.get(SIGNALS, {}).get(SIGNAL)
    horizon = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    productivity = float(params.get("productivity", PRODUCTIVITY))
    margin = float(params.get("margin", MARGIN))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        level = threshold(c.market)
        if not c.trades or level is None or c.closes - at > horizon:
            continue
        jobs = quarter_growth(bars, quarter_of(c.closes))
        side = side_of(None if jobs is None else jobs + productivity - level, margin)
        if side is not None and low <= c.trades[-1].side_price(side) <= high:
            orders.append(Order(c.market, side, stake))
    return orders, state
