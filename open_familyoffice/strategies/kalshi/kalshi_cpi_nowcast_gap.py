"""Follow a week's large move in Kalshi's CPI markets while the price still trails the nowcast.

A revision of :mod:`open_familyoffice.strategies.kalshi.macro.kalshi_cpi_gasoline_momentum`
(draw-1208232948). That rule and
:mod:`open_familyoffice.strategies.kalshi.kalshi_cpi_nowcast_momentum` read only which way the
news moved. This rule reads whether the price has taken the news in. The Cleveland Fed's
nowcast of the market's month, with its usual ``error``, gives a chance for the market's
threshold. The rule follows a market's move only when that chance is above the price of the
favoured side by ``gap`` or more. The move, the side and the cap are those of
:mod:`open_familyoffice.strategies.kalshi.trading.kalshi_momentum`.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from statistics import NormalDist
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, YES, Contract, Order
from open_familyoffice.strategies.kalshi.kalshi_cpi_nowcast_momentum import NOWCAST, nowcast
from open_familyoffice.strategies.kalshi.macro.kalshi_cpi_gasoline_momentum import reference_month
from open_familyoffice.strategies.kalshi.trading.kalshi_ladder_arbitrage import (
    DIGITS,
    GAP,
    threshold,
)
from open_familyoffice.strategies.kalshi.trading.kalshi_momentum import (
    CAP,
    DAYS_TO_CLOSE,
    FRESH,
    LOOKBACK,
    MOVE,
    side,
)

# The nowcast's root mean square error, in percentage points, over the CPI releases for August
# 2013 to May 2021. All of them are before the first Kalshi CPI market of the test.
ERROR = 0.14
HALF_UNIT = 0.05  # half of the 0.1-point unit to which the published CPI change is rounded
STAKE = 0.04  # the share of the bankroll for each market


def chance(forecast: float, level: float, error: float) -> float:
    """The chance that the published CPI change is above a market's threshold.

    Args:
        forecast: The nowcast, in percent.
        level: The market's threshold, in percent, with one decimal.
        error: The nowcast's usual error, in percentage points.

    Returns:
        The chance of yes. The published change has one decimal, so it is above ``level`` when
        the change before rounding is :data:`HALF_UNIT` or more above it.
    """
    return NormalDist().cdf((forecast - level - HALF_UNIT) / error)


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
        params: ``days_to_close``, ``lookback``, ``fresh``, ``move``, ``cap``, ``stake``,
            ``error`` and ``gap``, and the nowcast's bars known at ``at`` under ``SIGNALS``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``.
    """
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    lookback = timedelta(days=float(params.get("lookback", LOOKBACK)))
    fresh = timedelta(days=float(params.get("fresh", FRESH)))
    move, cap = float(params.get("move", MOVE)), float(params.get("cap", CAP))
    stake, error = float(params.get("stake", STAKE)), float(params.get("error", ERROR))
    gap = float(params.get("gap", GAP))
    bars = params.get(SIGNALS, {}).get(NOWCAST, [])
    orders = []
    for c in open_:
        # The move rule of kalshi_momentum: in the window, fresh, with a price a lookback ago.
        if not c.trades or c.closes - at > window or at - c.trades[-1].time > fresh:
            continue
        month, level, before = reference_month(c.market), threshold(c.market), c.last(at - lookback)
        if month is None or level is None or before is None:
            continue
        last = c.trades[-1]
        chosen = side(last.price, before.price, move, cap)
        forecast = nowcast(bars, month, at)
        if chosen is None or forecast is None:
            continue
        # The filter: the nowcast's chance of the side must still be above the side's price.
        yes = chance(forecast, level, error)
        fair = yes if chosen == YES else 1.0 - yes
        if round(fair - last.side_price(chosen), DIGITS) >= gap:
            orders.append(Order(c.market, chosen, stake))
    return orders, state
