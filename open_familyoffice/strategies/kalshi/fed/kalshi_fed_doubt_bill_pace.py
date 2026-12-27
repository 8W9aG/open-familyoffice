"""Buy the side of the Fed threshold in doubt that an equal move at each meeting implies.

A revision of :mod:`kalshi_fed_doubt_bill_spread`, in the ``kalshi-fed-bill-lead`` family
(draw-1227182206). That rule read only a direction from the three-month yield less the funds
rate (``T3MFF``). This rule turns the same spread into a rate for each meeting.

The three-month yield is about the mean of the policy rate over its days. A move at a meeting
is in the share of those days that comes after it. When each meeting in the span brings the
same move, that move is the spread divided by the sum of the shares (:func:`pace`). The
implied rate after the second meeting ahead is the target's upper bound now plus two moves.

The meetings are the scheduled statements in the contracts' ``events``. The side, the band and
the choice of the threshold are those of :mod:`kalshi_fed_doubt_bill_path`. The replay
(:mod:`open_familyoffice.betting.event_replay`) fills each order as a taker and holds it to
its payout. It buys a market at most once.
"""

from __future__ import annotations

import bisect
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order
from open_familyoffice.strategies.kalshi.fed.kalshi_fed_doubt_bill_lead import (
    HIGH,
    LOW,
    STAKE,
    in_doubt,
)
from open_familyoffice.strategies.kalshi.fed.kalshi_fed_doubt_bill_path import STEP, upper_bound
from open_familyoffice.strategies.kalshi.fed.kalshi_fed_hike_follow import (
    SPREAD,
    YIELD,
    funds_rate,
)
from open_familyoffice.strategies.kalshi.trading.kalshi_ladder_arbitrage import threshold

DAYS_TO_CLOSE = 60  # further away, an error in the spread is multiplied by more than two
QUARTER = 90  # the days that the three-month yield spans


def pace(spread: float, at: datetime, events: Sequence[datetime], quarter: float) -> float | None:
    """The equal move of the policy rate at each meeting ahead that a spread prices.

    Args:
        spread: The three-month yield less the funds rate, in percentage points.
        at: The time of the decision.
        events: The times of the scheduled statements, in order.
        quarter: The days that the three-month yield spans.

    Returns:
        The spread divided by the sum of each meeting's share: the part of the yield's days
        that comes after it. None when the yield spans no meeting.
    """
    days = [(e - at) / timedelta(days=1) for e in events[bisect.bisect_right(events, at) :]]
    shares = sum(max(0.0, quarter - d) / quarter for d in days)
    return spread / shares if shares > 0 else None


def ahead(c: Contract, at: datetime) -> int | None:
    """How many meetings ahead a market's own meeting is.

    Args:
        c: The contract, with its series' statements in ``events``.
        at: The time of the decision, before the contract's close.

    Returns:
        1 for the next statement after ``at``, 2 for the one after it, and so on. The
        market's own statement is the first at or after its close. None when there is none.
    """
    own = bisect.bisect_left(c.events, c.closes)
    return own - bisect.bisect_right(c.events, at) + 1 if own < len(c.events) else None


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The orders for one day.

    Args:
        at: The time of the decision, in UTC.
        open_: The open contracts, each with its trades up to ``at`` and its series' events.
        params: ``days_to_close``, ``quarter``, ``low``, ``high`` and ``stake``, with the bars
            of :data:`YIELD` and :data:`SPREAD` in ``params["signals"]``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``: at most one order for each meeting. There are none when the funds
        rate isn't known, or when the three-month yield spans no statement.
    """
    signals = params.get(SIGNALS, {})
    rate = funds_rate(signals.get(YIELD), signals.get(SPREAD))
    if not rate:
        return [], state
    day = max(rate)
    spread = {datetime.fromisoformat(b.time).date(): b.values["value"] for b in signals[SPREAD]}
    upper = upper_bound(rate[day])
    quarter = float(params.get("quarter", QUARTER))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in in_doubt(open_, at, float(params.get("days_to_close", DAYS_TO_CLOSE))):
        move, meeting = pace(spread[day], at, c.events, quarter), ahead(c, at)
        above = threshold(c.market)
        if move is None or meeting is None or above is None:
            continue
        # The lowest outcome that pays is one step above the threshold. From half a step up,
        # the implied rate is nearer to that outcome than to the threshold.
        side = YES if upper + meeting * move - above >= STEP / 2 else NO
        if low <= round(c.trades[-1].side_price(side), 2) <= high:
            orders.append(Order(c.market, side, stake))
    return orders, state
