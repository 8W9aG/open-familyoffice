"""Buy the side of Kalshi's GDP markets that copper's move in the quarter favours.

Draw-1219103610. Each Kalshi GDP market asks one question. Is the BEA's advance estimate of one
quarter's real GDP growth above a threshold? The threshold is in the market's id
(:func:`kalshi_gdp_nowcast.threshold`). The quarter is the one before the quarter in which the
market closes (:func:`kalshi_gdp_nowcast.quarter_of`). The signal is copper, the daily close of
COMEX's front-month future (Yahoo Finance's ``HG=F``). The rule reads it as known at the
decision (``params["signals"]``). It reads each open market that closes within
``days_to_close`` days. For each one, it reads copper's log change over the market's quarter so
far (:func:`kalshi_gdp_stock_quarter.quarter_move`). After a rise of ``move`` or more, the side
is yes. After a fall of ``move`` or more, the side is no
(:func:`kalshi_gdp_stock_quarter.side_of`). The rule buys that side when its last traded price
is from ``low`` to ``high``. Each order spends ``stake`` of the bankroll.
:mod:`open_familyoffice.betting.event_replay` fills it as a taker and holds it to its payout.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.strategies.kalshi.kalshi_gdp_stock_quarter import (
    DAYS_TO_CLOSE,
    HIGH,
    LOW,
    STAKE,
    quarter_move,
    side_of,
)
from open_familyoffice.strategies.kalshi.macro.kalshi_gdp_nowcast import quarter_of, threshold
from open_familyoffice.units import Source

__all__ = ["DAYS_TO_CLOSE", "HIGH", "LOW", "MOVE", "SIGNAL", "STAKE", "step"]

SIGNAL = Source("yahoo-finance", "HG=F")  # copper's front month, as the spec's datasets names it
MOVE = 0.075  # the least log change of copper in the quarter, up or down: 1.5 times stocks' 5%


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
        params: ``days_to_close``, ``move``, ``low``, ``high`` and ``stake``, with copper's
            daily bars in ``params["signals"]``, by :data:`SIGNAL`.
        state: Unused. The replay buys each market one time only.

    Returns:
        ``(orders, state)``. A market gets no order when copper's move in its quarter is
        unknown or less than ``move``.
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
        side = side_of(quarter_move(bars, quarter_of(c.closes)), move)
        if side is not None and low <= c.trades[-1].side_price(side) <= high:
            orders.append(Order(c.market, side, stake))
    return orders, state
