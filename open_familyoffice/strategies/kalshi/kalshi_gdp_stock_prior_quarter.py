"""Buy the side of Kalshi's GDP markets that the stock market's move in the quarter before favours.

A new trial in the ``kalshi-gdp-stock-quarter`` family (draw-1212113309). Each Kalshi GDP market
asks if the BEA's advance estimate of one quarter's real GDP growth is above a threshold
(:func:`kalshi_gdp_nowcast.threshold`). The resolved quarter is the one before the quarter in
which the market closes (:func:`kalshi_gdp_nowcast.quarter_of`). The family's first unit reads
the S&P 500's move in the resolved quarter. This rule reads the move in the quarter before the
resolved quarter (:func:`prior_quarter`), so the signal ends before the outcome's quarter starts.
The signal is the close of the SPDR S&P 500 ETF (Yahoo Finance's ``SPY``), as known at the
decision (``params["signals"]``). The rule reads each open market that closes within
``days_to_close`` days. The side is yes after a log change of ``move`` or more. The side is no
after a log change of ``-move`` or less (:func:`kalshi_gdp_stock_quarter.side_of`). The rule
buys that side when its last traded price is from ``low`` to ``high``. Each order spends
``stake`` of the bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a taker and holds
it to its payout.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.strategies.kalshi.kalshi_gdp_stock_quarter import (
    DAYS_TO_CLOSE,
    HIGH,
    LOW,
    MOVE,
    SIGNAL,
    STAKE,
    quarter_move,
    side_of,
)
from open_familyoffice.strategies.kalshi.macro.kalshi_gdp_nowcast import quarter_of, threshold

__all__ = ["DAYS_TO_CLOSE", "HIGH", "LOW", "MOVE", "SIGNAL", "STAKE", "prior_quarter", "step"]


def prior_quarter(first: str) -> str:
    """The first day of the quarter before a quarter.

    Args:
        first: The quarter's first day, as ``YYYY-MM-DD``.

    Returns:
        The first day of the quarter before it, as ``YYYY-MM-DD``.
    """
    year, month = int(first[:4]), int(first[5:7])
    return f"{year - 1}-10-01" if month == 1 else f"{year}-{month - 3:02d}-01"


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
            fund's bars in ``params["signals"]``, by :data:`SIGNAL`.
        state: Unused. The replay buys each market one time only.

    Returns:
        ``(orders, state)``. A market gets no order when the move in the quarter before its
        resolved quarter is unknown or less than ``move``.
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
        side = side_of(quarter_move(bars, prior_quarter(quarter_of(c.closes))), move)
        if side is not None and low <= c.trades[-1].side_price(side) <= high:
            orders.append(Order(c.market, side, stake))
    return orders, state
