"""Buy no on each coming Fed meeting's threshold in doubt after a stock sell-off.

Draw-1217102521. At each decision, the rule reads SPY's daily closes from Yahoo Finance, as
known then (``params["signals"]``, from the spec's ``datasets``). It reads the log change of
the close over ``lookback`` days (:func:`log_change`). When the change is at or below
``-move``, the side is no, the side of a lower rate. Otherwise the rule buys nothing. A rise
buys nothing, because the rule tests only the Fed's answer to a fall. The rule reads each
meeting that closes within ``days_to_close`` days. For each, it takes the threshold whose
last trade is nearest 50c, as :func:`kalshi_fed_doubt_bill_lead.in_doubt` finds it.
It buys no when that price is from ``low`` to ``high``, with ``stake`` of the bankroll.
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
from open_familyoffice.strategies.kalshi.fed.kalshi_fed_doubt_bill_lead import (
    HIGH,
    LOW,
    STAKE,
    in_doubt,
)
from open_familyoffice.units import Source

SIGNAL = Source("yahoo-finance", "SPY")  # the S&P 500 fund, as the spec's datasets names it
FIELD = "Close"  # the value of each bar that the rule reads: the day's close
DAYS_TO_CLOSE = 60  # the meetings whose markets close within this many days
LOOKBACK = 14  # the days over which the close's change is read
MOVE = 0.05  # the least log fall of the close


def log_change(bars: Sequence[Bar] | None, days: float) -> float | None:
    """The log change of the close from ``days`` days before the last bar to the last bar.

    Args:
        bars: The fund's daily bars as known at the decision, in time order, or None.
        days: The days back from the last bar's time to the older bar.

    Returns:
        The log of the last close over the last close at or before the older time. None when
        there is no bar, or no bar that old.
    """
    if not bars:
        return None
    last = bars[-1]
    before = datetime.fromisoformat(last.time) - timedelta(days=days)
    older = [b for b in bars if datetime.fromisoformat(b.time) <= before]
    if not older:
        return None
    return math.log(last.values[FIELD] / older[-1].values[FIELD])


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
            with the fund's bars in ``params["signals"]``, by :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``: at most one order for each meeting. There are none when the
        close's change is unknown or above ``-move``.
    """
    moved = log_change(params.get(SIGNALS, {}).get(SIGNAL),
                       float(params.get("lookback", LOOKBACK)))  # fmt: skip
    if moved is None or moved > -float(params.get("move", MOVE)):
        return [], state
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    doubt = in_doubt(open_, at, float(params.get("days_to_close", DAYS_TO_CLOSE)))
    return [Order(c.market, NO, stake) for c in doubt
            if low <= round(1.0 - c.trades[-1].price, 2) <= high], state  # fmt: skip
