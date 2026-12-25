"""Follow a week's large move in Kalshi's CPI markets when retail gasoline moved the same way.

A revision of :mod:`open_familyoffice.strategies.kalshi.trading.kalshi_momentum` (draw-1204125924). That rule
could not tell a move on news from a move on one order. Of the month-to-month change in
headline CPI, gasoline's part is the largest that is known before the release. So this rule
reads the newest weekly change of FRED's retail gasoline price (``GASREGW``). It follows a CPI
market's move only when that change has the same sign. The gasoline value must be dated in the
market's reference month or before, and at most ``gas_age`` days before the decision. Else the
market is skipped. The move, the side, the cap and the stake are those of ``kalshi_momentum``.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import UTC, datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, YES, Contract, Order
from open_familyoffice.store.store import Bar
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

GASOLINE = Source("fred", "GASREGW")  # the weekly US regular retail gasoline price
GAS_AGE = 8  # the oldest gasoline value, in days, whose change is read as news of the week


def reference_month(market: str) -> tuple[int, int] | None:
    """The year and month whose CPI a market settles on, from its id.

    Args:
        market: The market's id, such as ``KXCPI-25MAR-T0.3`` or ``CPI-22JUN-T0.6``.

    Returns:
        ``(year, month)``, or None when the id names no month.
    """
    parts = market.split("-")
    if len(parts) < 2:
        return None
    try:
        when = datetime.strptime(parts[1], "%y%b")
    except ValueError:
        return None
    return when.year, when.month


def gasoline_change(
    bars: Sequence[Bar], month: tuple[int, int], at: datetime, gas_age: float
) -> float:
    """The newest weekly change of the gasoline price that is news of the week for a month.

    Args:
        bars: The gasoline price's bars known at ``at``, in time order.
        month: The reference month, as ``(year, month)``.
        at: The time of the decision.
        gas_age: The oldest bar, in days before ``at``, whose change is read.

    Returns:
        The newest bar dated in ``month`` or before, less the bar before it. 0 when there are
        not two such bars, or when the newest is more than ``gas_age`` days old.
    """
    kept = [b for b in bars if (int(b.time[:4]), int(b.time[5:7])) <= month]
    if len(kept) < 2:
        return 0.0
    newest = datetime.fromisoformat(kept[-1].time)
    if newest.tzinfo is None:
        newest = newest.replace(tzinfo=UTC)
    if at - newest > timedelta(days=gas_age):
        return 0.0
    return kept[-1].values["value"] - kept[-2].values["value"]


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
            ``gas_age``, and the gasoline bars known at ``at`` under ``SIGNALS``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``.
    """
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    lookback = timedelta(days=float(params.get("lookback", LOOKBACK)))
    fresh = timedelta(days=float(params.get("fresh", FRESH)))
    move, cap = float(params.get("move", MOVE)), float(params.get("cap", CAP))
    stake = float(params.get("stake", STAKE))
    gas_age = float(params.get("gas_age", GAS_AGE))
    bars = params.get(SIGNALS, {}).get(GASOLINE, [])
    orders = []
    for c in open_:
        # The move rule of kalshi_momentum: in the window, fresh, with a price a lookback ago.
        if not c.trades or c.closes - at > window or at - c.trades[-1].time > fresh:
            continue
        month = reference_month(c.market)
        before = c.last(at - lookback)
        if month is None or before is None:
            continue
        chosen = side(c.trades[-1].price, before.price, move, cap)
        if chosen is None:
            continue
        # The filter: gasoline's newest weekly change for the month must have the move's sign.
        gas = gasoline_change(bars, month, at, gas_age)
        if (gas > 0) if chosen == YES else (gas < 0):
            orders.append(Order(c.market, chosen, stake))
    return orders, state
