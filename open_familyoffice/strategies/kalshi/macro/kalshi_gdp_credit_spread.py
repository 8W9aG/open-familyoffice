"""Buy the side of Kalshi's GDP markets that a month's move in high-yield credit spreads favours.

Each Kalshi GDP contract asks whether quarterly US real GDP growth exceeds a threshold.
The threshold sits in the id, such as ``KXGDP-25JUL30-T3.5`` or ``GDP-23OCT26-TN0.6``.
Each day, the rule reads FRED's high-yield spread (``BAMLH0A0HYM2``) from ``params["signals"]``.
It computes the spread's change over ``lookback`` days.
Following Gilchrist and Zakrajšek (2012), widening spreads predict slower growth (side ``no``).
Tightening spreads predict stronger growth (side ``yes``).
A move of ``move`` points or more selects ``no`` on widening or ``yes`` on tightening.
It buys each open GDP threshold market closing within ``days_to_close`` days.
The chosen side's last trade must sit between ``low`` and ``high``.
Each taker order risks ``stake`` of the bankroll.
:mod:`open_familyoffice.betting.event_replay` holds each fill to settlement.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order
from open_familyoffice.strategies.kalshi.macro.kalshi_fed_bill_lead import change
from open_familyoffice.strategies.kalshi.macro.kalshi_gdp_nowcast import threshold
from open_familyoffice.units import Source

SIGNAL = Source("fred", "BAMLH0A0HYM2")  # US high-yield OAS, as the spec's datasets names it
DAYS_TO_CLOSE = 90  # trade GDP contracts closing within one quarter
LOOKBACK = 28  # four-week window over which the spread move is measured
MOVE = 0.50  # minimum spread move in percentage points (50 bps)
LOW, HIGH = 0.15, 0.85  # allowed last-trade price band for the chosen side
STAKE = 0.03  # share of the bankroll risked on each contract


def side_of(moved: float | None, move: float) -> str | None:
    """The GDP contract side that a change in high-yield credit spreads favours.

    Args:
        moved: The credit-spread change in percentage points, or None when unavailable.
        move: The minimum absolute spread change that triggers a trade.

    Returns:
        :data:`NO` after a widening of ``move`` or more, :data:`YES` after a tightening of
        ``move`` or more, else None.
    """
    if moved is None:
        return None
    if moved >= move:
        return NO
    if moved <= -move:
        return YES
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
        params: ``days_to_close``, ``lookback``, ``move``, ``low``, ``high`` and ``stake``,
            with the credit-spread bars in ``params["signals"]`` under :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. Empty when the credit-spread change is unavailable or small.
    """
    bars = params.get(SIGNALS, {}).get(SIGNAL)
    chosen = side_of(
        change(bars, float(params.get("lookback", LOOKBACK))),
        float(params.get("move", MOVE)),
    )
    if chosen is None:
        return [], state
    horizon = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    # Buy each open GDP threshold market within the horizon whose side sits in the price band.
    for c in open_:
        if not c.trades or threshold(c.market) is None or c.closes - at > horizon:
            continue
        if low <= c.trades[-1].side_price(chosen) <= high:
            orders.append(Order(c.market, chosen, stake))
    return orders, state
