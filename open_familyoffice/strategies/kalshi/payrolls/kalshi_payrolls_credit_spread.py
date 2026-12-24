"""Buy the side of Kalshi's payrolls markets that a month's move in high-yield spreads favours.

Draw-1222012728. Each Kalshi payrolls market asks whether US nonfarm payrolls rose above a
threshold in one month. Each day, the rule reads FRED's US high-yield option-adjusted spread
(``BAMLH0A0HYM2``) as known then (``params["signals"]``, from the spec's ``datasets``). It
computes the spread's change over ``lookback`` days. Following Gilchrist and Zakrajšek (2012),
a widening of ``move`` points or more chooses ``no``, and a tightening of ``move`` points or
more chooses ``yes``. Otherwise the rule submits no orders. It buys the chosen side in each
open payrolls market closing within ``days_to_close`` days. That side's last traded price
must sit from ``low`` to ``high``. Each order spends ``stake`` of the bankroll as a taker who pays
Kalshi's fee. :mod:`open_familyoffice.betting.event_replay` holds each fill to settlement and buys each
market at most once.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.strategies.kalshi.kalshi_payrolls_claims import HIGH, LOW, STAKE
from open_familyoffice.strategies.kalshi.kalshi_payrolls_two_year_yield import (
    DAYS_TO_CLOSE,
    LOOKBACK,
)
from open_familyoffice.strategies.kalshi.macro.kalshi_fed_bill_lead import change
from open_familyoffice.strategies.kalshi.macro.kalshi_gdp_credit_spread import SIGNAL, side_of

MOVE = 0.25  # minimum 28-day credit-spread move in percentage points (25 bps)


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """Return the orders for one day.

    Args:
        at: The decision time, in UTC.
        open_: The open payrolls contracts, each with its trades up to ``at``.
        params: ``days_to_close``, ``lookback``, ``move``, ``low``, ``high`` and ``stake``,
            with the credit-spread bars in ``params["signals"]`` under :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. Empty when the credit-spread move is unavailable or small.
    """
    bars = params.get(SIGNALS, {}).get(SIGNAL)
    moved = change(bars, float(params.get("lookback", LOOKBACK)))
    chosen = side_of(moved, float(params.get("move", MOVE)))
    if chosen is None:
        return [], state
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = [
        Order(c.market, chosen, stake)
        for c in open_
        if c.trades and c.closes - at <= window and low <= c.trades[-1].side_price(chosen) <= high
    ]
    return orders, state
