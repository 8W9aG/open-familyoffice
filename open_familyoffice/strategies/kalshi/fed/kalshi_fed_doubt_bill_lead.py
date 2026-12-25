"""Buy the side of the Fed threshold in doubt that a month's move in bill yields favours.

The idea is from section 8 of the research report on ``KALSHI-FED`` (draw-1216151357). It
revises :mod:`open_familyoffice.strategies.kalshi.macro.kalshi_fed_bill_lead`. At each decision, the rule
reads the 3-month Treasury bill yield (FRED's DTB3), as known then (``params["signals"]``,
from the spec's ``datasets``). It reads the yield's change over ``lookback`` days. When the
yield rose by ``move`` points or more, the side is yes. When it fell by ``move`` points or
more, the side is no. Otherwise the rule buys nothing. A meeting is the open markets with a
threshold in their id that close on one UTC day, from now to ``days_to_close`` days later.
For each meeting, the rule takes only the market whose last trade is nearest 50c in whole
cents. The market id breaks a tie. It buys the side when its last traded price is from
``low`` to ``high``, with ``stake`` of the bankroll. :mod:`open_familyoffice.betting.event_replay`
fills it as a taker and holds it to its payout. The replay buys a market at most once.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping, Sequence
from datetime import date, datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.strategies.kalshi.macro.kalshi_fed_bill_lead import SIGNAL, change, side_of
from open_familyoffice.strategies.kalshi.trading.kalshi_ladder_arbitrage import threshold

DAYS_TO_CLOSE = 7  # buy in the last days before the close
LOOKBACK = 28  # the days over which the yield's change is read
MOVE = 0.15  # the least change of the yield, in percentage points
LOW, HIGH = 0.15, 0.85  # the band of the side's price in which the rule buys it
STAKE = 0.05  # the share of the bankroll for each meeting's market


def in_doubt(open_: Sequence[Contract], at: datetime, days: float) -> list[Contract]:
    """The market of each near meeting whose last trade is nearest 50c.

    Args:
        open_: The open contracts, each with its trades up to ``at``.
        at: The time of the decision.
        days: The most days from ``at`` to a market's close.

    Returns:
        One market for each UTC day of close, in the order of the days. Only markets with a
        threshold in their id, a trade, and a close after ``at`` and at most ``days`` days
        later count. A day with no such market has none.
    """
    farthest = timedelta(days=days)
    meetings: dict[date, list[Contract]] = defaultdict(list)
    for c in open_:
        if c.trades and threshold(c.market) is not None and at < c.closes <= at + farthest:
            meetings[c.closes.date()].append(c)
    # Prices are in cents, so the distance from 50c is read in whole cents.
    return [min(meetings[day], key=lambda c: (abs(round(c.trades[-1].price * 100) - 50),
                                              c.market))
            for day in sorted(meetings)]  # fmt: skip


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
            with the bill yield's bars in ``params["signals"]``, by :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``: at most one order for each meeting. There are none when the
        yield's change is unknown or small.
    """
    bars = params.get(SIGNALS, {}).get(SIGNAL)
    chosen = side_of(change(bars, float(params.get("lookback", LOOKBACK))),
                     float(params.get("move", MOVE)))  # fmt: skip
    if chosen is None:
        return [], state
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    doubt = in_doubt(open_, at, float(params.get("days_to_close", DAYS_TO_CLOSE)))
    return [Order(c.market, chosen, stake) for c in doubt
            if low <= round(c.trades[-1].side_price(chosen), 2) <= high], state  # fmt: skip
