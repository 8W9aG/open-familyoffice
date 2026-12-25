"""Follow a week's large move in Kalshi's CPI markets when the CPI nowcast moved the same way.

A revision of :mod:`open_familyoffice.strategies.kalshi.macro.kalshi_cpi_gasoline_momentum`
(draw-1208223629). That rule took the sign of gasoline's newest weekly change as the week's
news. This rule reads the Cleveland Fed's daily nowcast of the number that the market settles
on (:mod:`open_familyoffice.data.macro.cleveland_nowcast`). It follows a market's move only
when the nowcast of the market's month moved the same way over the same ``lookback`` days. The
nowcast must have moved by ``news`` percentage points or more. The move, the side, the cap
and the stake are those of :mod:`open_familyoffice.strategies.kalshi.trading.kalshi_momentum`.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, YES, Contract, Order
from open_familyoffice.data.macro.cleveland_nowcast import DATASET, DELAY, FIELDS
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.macro.kalshi_cpi_gasoline_momentum import reference_month
from open_familyoffice.strategies.kalshi.trading.kalshi_momentum import (
    CAP,
    DAYS_TO_CLOSE,
    FRESH,
    LOOKBACK,
    MOVE,
    STAKE,
    side,
)
from open_familyoffice.units import Source

NOWCAST = Source(DATASET, "CPI")  # the daily nowcast of the month's CPI change, in percent
NEWS = 0.01  # the least change of the nowcast, in percentage points, that counts as news


def nowcast(bars: Sequence[Bar], month: tuple[int, int], at: datetime) -> float | None:
    """The newest nowcast of a month's CPI change that was known at a time.

    Args:
        bars: The nowcast's bars, in time order.
        month: The reference month, as ``(year, month)``.
        at: The time. A bar counts as known :data:`DELAY` after its own time.

    Returns:
        The nowcast in percent, or None when no bar known at ``at`` has the month.
    """
    for bar in reversed(bars):
        day = datetime.fromisoformat(bar.time)
        # The bar's field for the month depends on how many months the month is behind its day.
        behind = 12 * (day.year - month[0]) + day.month - month[1]
        if behind < 0 or day + DELAY > at:
            continue
        if behind >= len(FIELDS):
            return None
        if FIELDS[behind] in bar.values:
            return bar.values[FIELDS[behind]]
    return None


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
            ``news``, and the nowcast's bars known at ``at`` under ``SIGNALS``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``.
    """
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    lookback = timedelta(days=float(params.get("lookback", LOOKBACK)))
    fresh = timedelta(days=float(params.get("fresh", FRESH)))
    move, cap = float(params.get("move", MOVE)), float(params.get("cap", CAP))
    stake, news = float(params.get("stake", STAKE)), float(params.get("news", NEWS))
    bars = params.get(SIGNALS, {}).get(NOWCAST, [])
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
        # The filter: the nowcast of the market's month must have moved the same way.
        now, then = nowcast(bars, month, at), nowcast(bars, month, at - lookback)
        if now is None or then is None:
            continue
        if (now - then if chosen == YES else then - now) >= news:
            orders.append(Order(c.market, chosen, stake))
    return orders, state
