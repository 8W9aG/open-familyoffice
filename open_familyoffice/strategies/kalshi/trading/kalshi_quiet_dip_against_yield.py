"""Buy a Kalshi Fed, CPI or payrolls side at its five-day low between releases, against the yield.

A revision of :mod:`open_familyoffice.strategies.kalshi.trading.kalshi_quiet_dip_buy` (draw-1218010809).
That rule bought each low from ``days_to_close`` to ``min_days`` days before a market closes,
and its lows were often news. Each market here asks whether a number is above a threshold.
So news that lifts the 2-year Treasury yield (FRED's DGS2) lifts its yes price too. This rule
buys a yes low only when the yield did not fall over the ``lookback`` days. It buys a no low
only when the yield did not rise. A low with no news in the bond market is more likely order
pressure. Markets with no threshold in their id are skipped.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, YES, Contract, Order
from open_familyoffice.strategies.kalshi.macro.kalshi_fed_bill_lead import change
from open_familyoffice.strategies.kalshi.trading import kalshi_hourly_dip_buy as dips
from open_familyoffice.strategies.kalshi.trading.kalshi_ladder_arbitrage import threshold
from open_familyoffice.strategies.kalshi.trading.kalshi_quiet_dip_buy import MIN_DAYS
from open_familyoffice.units import Source

SIGNAL = Source("fred", "DGS2")  # the 2-year yield, as the spec's datasets names it


def agrees(side: str, moved: float | None) -> bool:
    """Whether the yield's move leaves a low of ``side`` open to purchase.

    Args:
        side: :data:`YES` or :data:`NO`, the side at its low.
        moved: The yield's change over the lookback, in percentage points, or None.

    Returns:
        True for a yes low when the yield did not fall, and for a no low when it did not rise.
        False when the change is unknown.
    """
    if moved is None:
        return False
    return moved >= 0 if side == YES else moved <= 0


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The orders for one hour.

    Args:
        at: The time of the decision, in UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``min_days``, ``days_to_close``, ``lookback``, ``fresh``, ``low``, ``high``
            and ``stake``, with the 2-year yield's bars in ``params["signals"]``, by
            :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. There are none when the yield's change is unknown.
    """
    lookback_days = float(params.get("lookback", dips.LOOKBACK))
    # The yield's change over the same days as the low. Without it, no low can be judged.
    moved = change(params.get(SIGNALS, {}).get(SIGNAL), lookback_days)
    if moved is None:
        return [], state
    nearest = timedelta(days=float(params.get("min_days", MIN_DAYS)))
    farthest = timedelta(days=float(params.get("days_to_close", dips.DAYS_TO_CLOSE)))
    lookback = timedelta(days=lookback_days)
    fresh = timedelta(hours=float(params.get("fresh", dips.FRESH)))
    low, high = float(params.get("low", dips.LOW)), float(params.get("high", dips.HIGH))
    stake = float(params.get("stake", dips.STAKE))
    orders = []
    for c in open_:
        # Only an "above the threshold" market has a yes side that rises with the yield.
        if threshold(c.market) is None or not nearest <= c.closes - at <= farthest:
            continue
        # Buy the side at its low only when the yield's move does not explain the low.
        side = dips.dip(c, at, lookback, fresh)
        if side is None or not agrees(side, moved):
            continue
        if low <= round(c.trades[-1].side_price(side), 2) <= high:
            orders.append(Order(c.market, side, stake))
    return orders, state
