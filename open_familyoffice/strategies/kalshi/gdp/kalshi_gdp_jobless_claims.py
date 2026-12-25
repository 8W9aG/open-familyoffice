"""Buy the side of Kalshi's GDP markets that jobless claims in the quarter favour.

Draw-1219090033. Each Kalshi GDP market asks one question. Is the BEA's advance estimate of
one quarter's real GDP growth above a threshold? The threshold is in the market's id
(:func:`kalshi_gdp_nowcast.threshold`). The quarter is the one before the quarter in which the
market closes (:func:`kalshi_gdp_nowcast.quarter_of`). The signal is the weekly count of
initial claims for unemployment insurance (FRED's ``ICSA``), dated by each week's Saturday.
The rule reads it as known at the decision (``params["signals"]``). It reads each open market
that closes within ``days_to_close`` days. For each one, it finds the mean of the claims in the
market's quarter. It compares that with the mean of the ``base_weeks`` weeks before the quarter
(:func:`claims_rise`). After a fall of ``move`` or more, the side is yes. After a rise of
``move`` or more, the side is no (:func:`kalshi_gdp_stock_quarter.side_of`). The rule buys
that side when its last traded price is from ``low`` to ``high``. Each order spends ``stake``
of the bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a taker and holds it to its
payout.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from statistics import fmean
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.kalshi_gdp_stock_quarter import (
    DAYS_TO_CLOSE,
    HIGH,
    LOW,
    STAKE,
    next_quarter,
    side_of,
)
from open_familyoffice.strategies.kalshi.macro.kalshi_gdp_nowcast import (
    nowcasts,
    quarter_of,
    threshold,
)
from open_familyoffice.units import Source

SIGNAL = Source("fred", "ICSA")  # weekly initial claims, as the spec's datasets names it
BASE_WEEKS = 13  # the weeks before the quarter that the quarter's claims are compared with
MIN_WEEKS = 4  # the least weeks of the quarter that must be known
MOVE = 0.03  # the least change of the mean claims, as a fraction, up or down


def claims_rise(
    bars: Sequence[Bar] | None, first: str, base_weeks: int, min_weeks: int
) -> float | None:
    """The change of mean weekly claims from the weeks before a quarter to the quarter.

    Args:
        bars: The weekly claims as known at the decision, or None. A later bar of the same
            week replaces an earlier one, as a revision does.
        first: The quarter's first day, as ``YYYY-MM-DD``.
        base_weeks: The number of weeks before the quarter to compare with.
        min_weeks: The least number of known weeks in the quarter.

    Returns:
        The mean of the known weeks dated in the quarter, divided by the mean of the last
        ``base_weeks`` weeks dated before it, less 1. None when fewer than ``min_weeks`` weeks
        of the quarter or fewer than ``base_weeks`` weeks before it are known.
    """
    weeks = nowcasts(bars or ())
    end = next_quarter(first)
    inside = [weeks[day] for day in weeks if first <= day < end]
    before = [weeks[day] for day in sorted(weeks) if day < first][-base_weeks:]
    if len(inside) < min_weeks or len(before) < base_weeks:
        return None
    return fmean(inside) / fmean(before) - 1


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
        params: ``days_to_close``, ``base_weeks``, ``min_weeks``, ``move``, ``low``, ``high``
            and ``stake``, with the claims' bars in ``params["signals"]``, by :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. A market gets no order when its quarter's change is unknown or
        less than ``move``.
    """
    bars = params.get(SIGNALS, {}).get(SIGNAL)
    horizon = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    base_weeks = int(params.get("base_weeks", BASE_WEEKS))
    min_weeks = int(params.get("min_weeks", MIN_WEEKS))
    move = float(params.get("move", MOVE))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        if not c.trades or threshold(c.market) is None or c.closes - at > horizon:
            continue
        rise = claims_rise(bars, quarter_of(c.closes), base_weeks, min_weeks)
        side = side_of(None if rise is None else -rise, move)  # fewer claims favour growth
        if side is not None and low <= c.trades[-1].side_price(side) <= high:
            orders.append(Order(c.market, side, stake))
    return orders, state
