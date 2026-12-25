"""Follow a week's large move in Kalshi's CPI markets when the month's gasoline price agreed.

A revision of :mod:`open_familyoffice.strategies.kalshi.macro.kalshi_cpi_gasoline_momentum`
(draw-1211192507). That rule read the sign of gasoline's newest weekly change. The CPI's motor
fuel index is the mean price over the calendar month, and the headline change is seasonally
adjusted. So this rule compares the reference month's mean ``GASREGW`` value with the mean of
the month before. From that change, it subtracts the mean change of the same calendar month in
the ``years`` years before. It follows a market's move only when that change has the move's sign.
The move, the side, the cap and the stake are those of
:mod:`open_familyoffice.strategies.kalshi.trading.kalshi_momentum`.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from statistics import fmean
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, YES, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.macro.kalshi_cpi_gasoline_momentum import (
    GASOLINE,
    reference_month,
)
from open_familyoffice.strategies.kalshi.trading.kalshi_momentum import (
    CAP,
    DAYS_TO_CLOSE,
    FRESH,
    LOOKBACK,
    MOVE,
    STAKE,
    side,
)

YEARS = 10  # the past years whose mean change for the calendar month is the seasonal part


def _previous(month: tuple[int, int]) -> tuple[int, int]:
    """The month before a month.

    Args:
        month: The month, as ``(year, month)``.

    Returns:
        The month before it, as ``(year, month)``.
    """
    year, number = month
    return (year - 1, 12) if number == 1 else (year, number - 1)


def monthly_means(bars: Sequence[Bar]) -> dict[tuple[int, int], float]:
    """The mean gasoline price of each month that has a bar.

    Args:
        bars: The gasoline price's bars.

    Returns:
        The mean of each month's ``value`` fields, by ``(year, month)`` of the bar's date.
    """
    values: dict[tuple[int, int], list[float]] = defaultdict(list)
    for bar in bars:
        values[(int(bar.time[:4]), int(bar.time[5:7]))].append(bar.values["value"])
    return {month: fmean(v) for month, v in values.items()}


def gasoline_change(bars: Sequence[Bar], month: tuple[int, int], years: int) -> float | None:
    """A month's seasonally adjusted change in the mean gasoline price.

    Args:
        bars: The gasoline price's bars known at the decision.
        month: The reference month, as ``(year, month)``.
        years: The number of past years whose change for the same calendar month is averaged.

    Returns:
        The month's mean over the month before's, less 1, less the mean of that change for
        the same calendar month in each of the ``years`` years before. None when the month or
        the month before has no bar, or when no past year has both months.
    """
    means = monthly_means(bars)
    before = _previous(month)
    if month not in means or before not in means:
        return None
    past = []
    for back in range(1, years + 1):
        then = (month[0] - back, month[1])
        then_before = _previous(then)
        if then in means and then_before in means:
            past.append(means[then] / means[then_before] - 1)
    if not past:
        return None
    return means[month] / means[before] - 1 - fmean(past)


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The orders for one day.

    Args:
        at: The time of the decision.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``days_to_close``, ``lookback``, ``fresh``, ``move``, ``cap``, ``stake`` and
            ``years``, and the gasoline bars known at ``at`` under ``SIGNALS``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``.
    """
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    lookback = timedelta(days=float(params.get("lookback", LOOKBACK)))
    fresh = timedelta(days=float(params.get("fresh", FRESH)))
    move, cap = float(params.get("move", MOVE)), float(params.get("cap", CAP))
    stake, years = float(params.get("stake", STAKE)), int(params.get("years", YEARS))
    bars = params.get(SIGNALS, {}).get(GASOLINE, [])
    orders = []
    for c in open_:
        # The move rule of kalshi_momentum: in the window, fresh, with a price a lookback ago.
        if not c.trades or c.closes - at > window or at - c.trades[-1].time > fresh:
            continue
        month, before = reference_month(c.market), c.last(at - lookback)
        if month is None or before is None:
            continue
        chosen = side(c.trades[-1].price, before.price, move, cap)
        if chosen is None:
            continue
        # The filter: the month's adjusted gasoline change must have the move's sign.
        gas = gasoline_change(bars, month, years)
        if gas is not None and ((gas > 0) if chosen == YES else (gas < 0)):
            orders.append(Order(c.market, chosen, stake))
    return orders, state
