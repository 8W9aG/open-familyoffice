"""Buy no on Kalshi's far Fed markets while employment growth is weak.

Each Kalshi Fed decision market asks one question. Will the upper bound of the federal funds
target be above a threshold after one FOMC meeting? Piazzesi and Swanson (2008) find that fed
funds futures priced the policy rate too high, and by more when employment growth was low. At
each decision, the rule reads nonfarm payroll employment (FRED's ``PAYEMS``), as known then
(``params["signals"]``, from the spec's ``datasets``). It reads the log change over 12 months.
When that is below ``growth``, it reads each open market that closes from
``min_days_to_close`` to ``days_to_close`` days later. It buys no when the last traded price
of no is from ``low`` to ``high``. Each order spends ``stake`` of the bankroll.
:mod:`open_familyoffice.betting.event_replay` fills it as a taker and holds it to its payout. The
replay buys a market at most once.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import NO, SIGNALS, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.trading.kalshi_ladder_arbitrage import threshold
from open_familyoffice.units import Source

SIGNAL = Source("fred", "PAYEMS")  # nonfarm payrolls, as the spec's datasets names it
MIN_DAYS_TO_CLOSE, DAYS_TO_CLOSE = 60, 180  # buy from 180 to 60 days before the close
GROWTH = 0.0135  # the rule is on below this growth, the mean in the paper's sample
LOW, HIGH = 0.15, 0.85  # the band of no's price in which the rule buys it
STAKE = 0.03  # the share of the bankroll for each market


def yearly_growth(bars: Sequence[Bar] | None) -> float | None:
    """The log change of a monthly series over the 12 months to its newest value.

    Args:
        bars: The series' bars as known at the decision, in time order, each dated on the
            first day of its month, or None.

    Returns:
        The log of the newest value less the log of the value of the same month a year
        before. None when there is no bar, or that month has none.
    """
    if not bars:
        return None
    values = {b.time[:7]: b.values["value"] for b in bars}
    newest = bars[-1].time[:7]
    before = values.get(f"{int(newest[:4]) - 1}{newest[4:]}")
    return None if before is None else math.log(values[newest] / before)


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
        params: ``min_days_to_close``, ``days_to_close``, ``growth``, ``low``, ``high`` and
            ``stake``, with the payrolls' bars in ``params["signals"]``, by :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. There are none when employment growth is unknown, or not below
        ``growth``.
    """
    grew = yearly_growth(params.get(SIGNALS, {}).get(SIGNAL))
    if grew is None or grew >= float(params.get("growth", GROWTH)):
        return [], state
    nearest = timedelta(days=float(params.get("min_days_to_close", MIN_DAYS_TO_CLOSE)))
    farthest = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        if not c.trades or threshold(c.market) is None:
            continue
        # side_price gives no's price for any side but yes, so a mutant of NO is equivalent.
        price = c.trades[-1].side_price(NO)  # pragma: no mutate
        if nearest <= c.closes - at <= farthest and low <= price <= high:
            orders.append(Order(c.market, NO, stake))
    return orders, state
