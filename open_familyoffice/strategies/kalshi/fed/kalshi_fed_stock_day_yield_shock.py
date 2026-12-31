"""Buy the side of the Fed threshold in doubt that a yield took on a day of a large stock move.

This revises :mod:`kalshi_fed_stock_selloff` (draw-1231163142). It reads two series from
``params["signals"]``, as known at each decision. The first is the close of the SPDR S&P 500
ETF (Yahoo Finance's ``SPY``). The second is the 2-year Treasury yield (FRED's ``DGS2``). It
takes the change of each over the last day that both have (:func:`last_changes`). It acts only
when the close's log change is ``move`` or more either way. The yield's change must also be
``yield_move`` or more either way. The side is yes, the side of a higher rate, when the yield
rose, and no when it fell. For each meeting that closes within ``days_to_close`` days, the rule
takes the threshold whose last trade is nearest 50c. It buys the side when its price is from
``low`` to ``high``, with ``stake`` of the bankroll.
:mod:`open_familyoffice.betting.event_replay` fills it as a taker and holds it to its payout.
The replay buys a market at most once.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.fed.kalshi_fed_doubt_bill_lead import HIGH, LOW, in_doubt
from open_familyoffice.strategies.kalshi.fed.kalshi_fed_stock_selloff import DAYS_TO_CLOSE, FIELD
from open_familyoffice.strategies.kalshi.fed.kalshi_fed_stock_selloff import SIGNAL as STOCKS
from open_familyoffice.strategies.kalshi.kalshi_payrolls_two_year_yield import SIGNAL as YIELD
from open_familyoffice.strategies.kalshi.macro.kalshi_fed_bill_lead import side_of

MOVE = 0.015  # the least log change of the close in the day, either way
YIELD_MOVE = 0.05  # the least change of the yield in the day, in percentage points
STAKE = 0.02  # the share of the bankroll for each meeting's market


def last_changes(
    stocks: Sequence[Bar] | None, yields: Sequence[Bar] | None
) -> tuple[float, float] | None:
    """The changes of both series over the last day that both have.

    Args:
        stocks: The fund's daily bars as known at the decision, in time order, or None.
        yields: The yield's daily bars as known at the decision, in time order, or None.

    Returns:
        The log change of the fund's close and the change of the yield in percentage points,
        each from the second-last day that both have to the last one. The yield is in
        hundredths of a point, so its change is rounded to them. None when the two have fewer
        than two days in common.
    """
    rates = {b.time[:10]: b.values["value"] for b in yields or ()}
    both = [(b.values[FIELD], rates[b.time[:10]]) for b in stocks or () if b.time[:10] in rates]
    if len(both) < 2:
        return None
    (old_close, old_rate), (close, rate) = both[-2:]
    return math.log(close / old_close), round(rate - old_rate, 2)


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
        params: ``days_to_close``, ``move``, ``yield_move``, ``low``, ``high`` and ``stake``,
            with the bars of both series in ``params["signals"]``, by :data:`STOCKS` and
            :data:`YIELD`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``: at most one order for each meeting. There are none when a change
        is unknown or less than its threshold.
    """
    signals = params.get(SIGNALS, {})
    moved = last_changes(signals.get(STOCKS), signals.get(YIELD))
    if moved is None or abs(moved[0]) < float(params.get("move", MOVE)):
        return [], state
    chosen = side_of(moved[1], float(params.get("yield_move", YIELD_MOVE)))
    if chosen is None:
        return [], state
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    doubt = in_doubt(open_, at, float(params.get("days_to_close", DAYS_TO_CLOSE)))
    return [Order(c.market, chosen, stake) for c in doubt
            if low <= round(c.trades[-1].side_price(chosen), 2) <= high], state  # fmt: skip
