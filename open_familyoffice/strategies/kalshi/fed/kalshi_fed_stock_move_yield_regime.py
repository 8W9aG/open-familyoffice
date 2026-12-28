"""Buy the side of the Fed threshold in doubt that a stock move and its link to yields imply.

This revises :mod:`kalshi_fed_stock_selloff` (draw-1227202323). It reads two series from
``params["signals"]``, as known at each decision. They are the closes of the SPDR S&P 500 ETF
(Yahoo Finance's ``SPY``) and the 2-year Treasury yield (FRED's ``DGS2``). It takes the log
change of the close over ``lookback`` days. When that is less than ``move`` either way, it buys
nothing. Else it takes the correlation of the close's daily log change with the yield's daily
change, over the last ``window`` changes (:func:`link`). A positive correlation means that
growth drives both, so stocks and the Fed's rate go the same way. A negative one means that
rates drive stocks, so they go opposite ways. The side is yes, the side of a higher rate, when
the move and the correlation have the same sign, and no when they differ. For each meeting that
closes within ``days_to_close`` days, the rule takes the threshold whose last trade is nearest
50c. It buys the side when its price is from ``low`` to ``high``, with ``stake`` of the
bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a taker and holds it to its
payout. The replay buys a market at most once.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Mapping, Sequence
from datetime import datetime
from itertools import pairwise
from typing import Any

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.fed.kalshi_fed_doubt_bill_lead import (
    HIGH,
    LOW,
    STAKE,
    in_doubt,
)
from open_familyoffice.strategies.kalshi.fed.kalshi_fed_stock_selloff import (
    DAYS_TO_CLOSE,
    FIELD,
    LOOKBACK,
    MOVE,
    log_change,
)
from open_familyoffice.strategies.kalshi.fed.kalshi_fed_stock_selloff import SIGNAL as STOCKS
from open_familyoffice.strategies.kalshi.kalshi_payrolls_two_year_yield import SIGNAL as YIELD

WINDOW = 63  # the daily changes that the correlation reads, about three months


def link(stocks: Sequence[Bar] | None, yields: Sequence[Bar] | None, window: int) -> float | None:
    """The correlation of the fund's daily log changes with the yield's daily changes.

    Args:
        stocks: The fund's daily bars as known at the decision, in time order, or None.
        yields: The yield's daily bars as known at the decision, in time order, or None.
        window: The number of changes to read, up to the last day that both series have. Each
            change runs from one day that both have to the next.

    Returns:
        The correlation. None when the two have fewer than ``window`` changes in common, or
        when either did not change at all.
    """
    rates = {b.time[:10]: b.values["value"] for b in yields or ()}
    both = [(b.values[FIELD], rates[b.time[:10]]) for b in stocks or () if b.time[:10] in rates]
    if len(both) <= window:
        return None
    pairs = list(pairwise(both[-window - 1:]))  # fmt: skip
    try:
        return statistics.correlation([math.log(new[0] / old[0]) for old, new in pairs],
                                      [new[1] - old[1] for old, new in pairs])  # fmt: skip
    except statistics.StatisticsError:  # one of the two is constant
        return None


def implied_side(params: Mapping[str, Any]) -> str | None:
    """The side that the fund's move and its link to the yield imply together.

    Args:
        params: ``lookback``, ``move`` and ``window``, with the bars of both series in
            ``params["signals"]``, by :data:`STOCKS` and :data:`YIELD`.

    Returns:
        Yes when the move and the correlation have the same sign, no when they differ. None
        when the move is unknown or less than ``move``, or the correlation is unknown or 0.
    """
    signals = params.get(SIGNALS, {})
    moved = log_change(signals.get(STOCKS), float(params.get("lookback", LOOKBACK)))
    if moved is None or abs(moved) < float(params.get("move", MOVE)):
        return None
    linked = link(signals.get(STOCKS), signals.get(YIELD), int(params.get("window", WINDOW)))
    if not linked:
        return None
    return YES if (moved > 0) == (linked > 0) else NO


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
        params: ``days_to_close``, ``low``, ``high`` and ``stake``, with those that
            :func:`implied_side` reads.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``: at most one order for each meeting. There are none when
        :func:`implied_side` gives no side.
    """
    chosen = implied_side(params)
    if chosen is None:
        return [], state
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    doubt = in_doubt(open_, at, float(params.get("days_to_close", DAYS_TO_CLOSE)))
    return [Order(c.market, chosen, stake) for c in doubt
            if low <= round(c.trades[-1].side_price(chosen), 2) <= high], state  # fmt: skip
