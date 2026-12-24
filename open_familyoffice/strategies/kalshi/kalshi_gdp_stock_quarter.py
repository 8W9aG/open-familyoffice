"""Buy the side of Kalshi's GDP markets that the stock market's move in the quarter favours.

Each Kalshi GDP market asks one question. Is the BEA's advance estimate of one quarter's real
GDP growth above a threshold? The threshold is in the market's id
(:func:`kalshi_gdp_nowcast.threshold`). The quarter is the one before the quarter in which the
market closes (:func:`kalshi_gdp_nowcast.quarter_of`). The signal is the S&P 500, as the close
of the SPDR S&P 500 ETF (Yahoo Finance's ``SPY``). The rule reads it as known at the decision
(``params["signals"]``). It reads each open market that closes within ``days_to_close`` days.
For each one, it reads the fund's log change over the market's quarter so far
(:func:`quarter_move`).
After a rise of ``move`` or more, the side is yes. After a fall of ``move`` or more, the side
is no. The rule buys that side when its last traded price is from ``low`` to ``high``. Each
order spends ``stake`` of the bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a
taker and holds it to its payout.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.macro.kalshi_gdp_nowcast import quarter_of, threshold
from open_familyoffice.units import Source

SIGNAL = Source("yahoo-finance", "SPY")  # the S&P 500 fund, as the spec's datasets names it
FIELD = "Close"  # the value of each bar that the rule reads: the day's close, not adjusted
DAYS_TO_CLOSE = 90  # the markets that the rule reads: those that close within this many days
MOVE = 0.05  # the least log change of the fund in the quarter, up or down
LOW, HIGH = 0.15, 0.85  # the band of the side's price in which the rule buys it
STAKE = 0.03  # the share of the bankroll for each market


def next_quarter(first: str) -> str:
    """The first day of the quarter after a quarter.

    Args:
        first: The quarter's first day, as ``YYYY-MM-DD``.

    Returns:
        The first day of the next quarter, as ``YYYY-MM-DD``.
    """
    year, month = int(first[:4]), int(first[5:7])
    return f"{year + 1}-01-01" if month == 10 else f"{year}-{month + 3:02d}-01"


def quarter_move(bars: Sequence[Bar] | None, first: str) -> float | None:
    """The fund's log change over one quarter, up to the newest close known in it.

    Args:
        bars: The fund's daily bars as known at the decision, in time order, or None.
        first: The quarter's first day, as ``YYYY-MM-DD``.

    Returns:
        The log of the newest close dated in the quarter, less the log of the last close
        dated before the quarter. None when either close is missing.
    """
    end = next_quarter(first)
    before = inside = None
    for b in bars or ():
        day = b.time[:10]
        if day < first:
            before = b.values[FIELD]
        elif day < end:
            inside = b.values[FIELD]
    if before is None or inside is None:
        return None
    return math.log(inside / before)


def side_of(moved: float | None, move: float) -> str | None:
    """The side of a GDP market that the fund's move in its quarter favours.

    Args:
        moved: The fund's log change in the quarter, or None when it is unknown.
        move: The least change, up or down, that gives a side.

    Returns:
        :data:`YES` after a rise of ``move`` or more, :data:`NO` after a fall of ``move`` or
        more, else None.
    """
    if moved is None:
        return None
    if moved >= move:
        return YES
    if moved <= -move:
        return NO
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
        params: ``days_to_close``, ``move``, ``low``, ``high`` and ``stake``, with the
            fund's bars in ``params["signals"]``, by :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. A market gets no order when its quarter's move is unknown or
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
        side = side_of(quarter_move(bars, quarter_of(c.closes)), move)
        if side is not None and low <= c.trades[-1].side_price(side) <= high:
            orders.append(Order(c.market, side, stake))
    return orders, state
