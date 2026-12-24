"""Buy no in Kalshi's GDP markets after a month's tightening of US financial conditions.

Each Kalshi GDP market asks one question. Is the BEA's advance estimate of one quarter's real
GDP growth above a threshold? The threshold is in the market's id
(:func:`kalshi_gdp_nowcast.threshold`). The signal is FRED's ``NFCI``, the Chicago Fed's
National Financial Conditions Index. A rise is a tightening. The rule reads it as known at the
decision (``params["signals"]``), one bar for each week, from its newest vintage. It takes the
newest value less the newest value at least ``lookback`` days before it
(:func:`kalshi_fed_bill_lead.change`). Adrian, Boyarchenko and Giannone (2019) find that the
index predicts the low end of GDP growth much more than the high end. So the rule is one-sided.
After a rise of ``move`` or more, it buys no in each open GDP market that closes within
``days_to_close`` days. The no side's last traded price must be from ``low`` to ``high``. After
a smaller rise, or any fall, it buys nothing. Each order spends ``stake`` of the bankroll.
:mod:`open_familyoffice.betting.event_replay` fills it as a taker and holds it to its payout.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import NO, SIGNALS, Contract, Order
from open_familyoffice.strategies.kalshi.macro.kalshi_fed_bill_lead import change
from open_familyoffice.strategies.kalshi.macro.kalshi_gdp_nowcast import threshold
from open_familyoffice.units import Source

SIGNAL = Source("fred", "NFCI")  # the index, as the spec's datasets names it
DAYS_TO_CLOSE = 90  # the markets that the rule reads: those that close within this many days
LOOKBACK = 28  # the days back to the older value of the index: 4 weekly values
MOVE = 0.10  # the least rise of the index that counts as a tightening
LOW, HIGH = 0.15, 0.85  # the band of the no side's price in which the rule buys it
STAKE = 0.03  # the share of the bankroll for each market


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
            with the index's bars in ``params["signals"]``, by :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. There are none when the change is unknown or less than ``move``.
    """
    bars = params.get(SIGNALS, {}).get(SIGNAL)
    moved = change(bars, float(params.get("lookback", LOOKBACK)))
    if moved is None or moved < float(params.get("move", MOVE)):
        return [], state
    horizon = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        if not c.trades or threshold(c.market) is None or c.closes - at > horizon:
            continue
        price = c.trades[-1].side_price(NO)  # pragma: no mutate, equivalent: None reads as no
        if low <= price <= high:
            orders.append(Order(c.market, NO, stake))
    return orders, state
