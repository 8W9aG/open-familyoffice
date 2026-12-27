"""Buy the side of the Fed threshold in doubt that the three-month less one-month gap favours.

A revision of :mod:`kalshi_fed_doubt_bill_path`, in the ``kalshi-fed-bill-lead`` family
(draw-1227040759). That rule bought in a meeting's last 14 days, when few decisions are still
in doubt. This rule buys from ``days_to_close`` to ``min_days`` days before the meeting.

Both yields are of the same day. A move of the policy rate at the meeting is in most of the
three-month bill's days. It is in few or none of the one-month bill's. So the gap between the
yields is the priced move times a share (:func:`priced`). The three-month bill also spans the
meeting after, about 42 days later. Above 24 days, a move there has less than half of that share. So
a move of 0.25 there can't change the side alone.

The implied rate is the target's upper bound now plus the priced move. The side, the band and
the choice of the threshold are those of :mod:`kalshi_fed_doubt_bill_path`. The replay
(:mod:`open_familyoffice.betting.event_replay`) fills each order as a taker and holds it to
its payout. It buys a market at most once.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.fed.kalshi_fed_doubt_bill_lead import (
    HIGH,
    LOW,
    STAKE,
    in_doubt,
)
from open_familyoffice.strategies.kalshi.fed.kalshi_fed_doubt_bill_path import (
    MONTH,
    MONTH_YIELD,
    STEP,
    upper_bound,
)
from open_familyoffice.strategies.kalshi.fed.kalshi_fed_hike_follow import (
    SPREAD,
    YIELD,
    funds_rate,
)
from open_familyoffice.strategies.kalshi.trading.kalshi_ladder_arbitrage import threshold

DAYS_TO_CLOSE = 42  # from here, the last meeting has passed
MIN_DAYS = 25  # nearer than this, the meeting after can change the side
QUARTER = 90  # the days that the three-month yield spans


def gap(longer: Sequence[Bar] | None, shorter: Sequence[Bar] | None) -> float | None:
    """One yield less another, on the last day that has both.

    Args:
        longer: The bars of the yield to subtract from, as known at the decision, or None.
        shorter: The bars of the yield to subtract, or None.

    Returns:
        The difference in percentage points, or None when no day has both.
    """
    first = {b.time: b.values["value"] for b in longer or ()}
    second = {b.time: b.values["value"] for b in shorter or ()}
    both = first.keys() & second.keys()
    return first[max(both)] - second[max(both)] if both else None


def priced(difference: float, left: timedelta, month: float, quarter: float) -> float | None:
    """The move of the policy rate at a meeting that a gap between two bills prices.

    Args:
        difference: The three-month yield less the one-month yield, from :func:`gap`.
        left: The time to the meeting's close.
        month: The days that the one-month yield spans.
        quarter: The days that the three-month yield spans.

    Returns:
        The gap divided by the share of the move that is in it: the share of the three-month
        bill's days after the meeting, less that of the one-month bill's days. None when that
        share is not above zero.
    """
    days = left / timedelta(days=1)
    share = (quarter - days) / quarter - max(0.0, month - days) / month
    return difference / share if share > 0 else None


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
        params: ``days_to_close``, ``min_days``, ``month``, ``quarter``, ``low``, ``high``
            and ``stake``, with the bars of :data:`MONTH_YIELD`, :data:`YIELD` and
            :data:`SPREAD` in ``params["signals"]``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``: at most one order, for the next meeting. There is none when that
        meeting is outside the window, or when a yield or the funds rate isn't known.
    """
    doubt = in_doubt(open_, at, float(params.get("days_to_close", DAYS_TO_CLOSE)))
    # Only the next meeting counts: the share assumes no meeting before it.
    if not doubt or doubt[0].closes - at < timedelta(days=float(params.get("min_days", MIN_DAYS))):
        return [], state
    c = doubt[0]
    signals = params.get(SIGNALS, {})
    rate = funds_rate(signals.get(YIELD), signals.get(SPREAD))
    difference = gap(signals.get(YIELD), signals.get(MONTH_YIELD))
    if not rate or difference is None:
        return [], state
    month, quarter = float(params.get("month", MONTH)), float(params.get("quarter", QUARTER))
    move = priced(difference, c.closes - at, month, quarter)
    above = threshold(c.market)
    if move is None or above is None:
        return [], state
    # The lowest outcome that pays is one step above the threshold. From half a step up, the
    # implied rate is nearer to that outcome than to the threshold.
    side = YES if upper_bound(rate[max(rate)]) + move - above >= STEP / 2 else NO
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    if not low <= round(c.trades[-1].side_price(side), 2) <= high:
        return [], state
    return [Order(c.market, side, float(params.get("stake", STAKE)))], state
