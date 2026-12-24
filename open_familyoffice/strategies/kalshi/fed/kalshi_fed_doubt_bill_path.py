"""Buy the side of the Fed threshold in doubt that the rate implied by one-month bills favours.

A revision of :mod:`kalshi_fed_doubt_bill_lead`, in the ``kalshi-fed-bill-lead`` family
(draw-1223232338). That rule read a direction from the 3-month bill. This rule compares the
policy rate that the bill market implies after one meeting with the threshold itself.

The effective funds rate is FRED's ``DGS3MO`` less ``T3MFF``. The target's upper bound is that
rate rounded up to the next multiple of :data:`STEP`. The day after a statement, the one-month
yield (``DGS1MO``) spans no meeting. Within ``days_to_close`` days of the next meeting, it spans
that one. The yield's change between the two days is the priced change of the rate, times a
share. The share is the part of the month that comes after the meeting (:func:`implied`).

For each near meeting, the rule takes the market whose last trade is nearest 50c. It buys yes
when the implied rate is half a step or more above the threshold, and else no. The side's last
price must be from ``low`` to ``high``. :mod:`open_familyoffice.betting.event_replay` fills each order as
a taker and holds it to its payout. The replay buys a market at most once.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

import math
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
from open_familyoffice.strategies.kalshi.fed.kalshi_fed_hike_follow import (
    SPREAD,
    YIELD,
    funds_rate,
)
from open_familyoffice.strategies.kalshi.kalshi_fed_post_decision_follow import statement
from open_familyoffice.strategies.kalshi.trading.kalshi_ladder_arbitrage import threshold
from open_familyoffice.units import Source

MONTH_YIELD = Source("fred", "DGS1MO")  # the one-month Treasury yield, in percent
DAYS_TO_CLOSE = 14  # buy in the last days before the close
MONTH = 30  # the days that the one-month yield spans
STEP = 0.25  # the points between two outcomes of a meeting, and between two thresholds


def upper_bound(rate: float) -> float:
    """The upper bound of the target range that holds an effective funds rate.

    Args:
        rate: The effective funds rate, in percent.

    Returns:
        The rate rounded up to the next multiple of :data:`STEP`. The rate has two decimals,
        so it is read in whole basis points first.
    """
    return math.ceil(round(rate * 100) / (STEP * 100)) * STEP


def moved(bars: Sequence[Bar] | None, said: datetime) -> float | None:
    """The change of a daily yield since the first day after a statement.

    Args:
        bars: The yield's bars as known at the decision, in time order, or None.
        said: The time of the statement.

    Returns:
        The last value less the value on the first day after the statement's UTC day. None
        when there is no bar after that day.
    """
    after = [b for b in bars or () if datetime.fromisoformat(b.time).date() > said.date()]
    if not after:
        return None
    return after[-1].values["value"] - after[0].values["value"]


def implied(upper: float, change: float, left: timedelta, month: float) -> float | None:
    """The upper bound that the one-month yield implies after a meeting.

    Args:
        upper: The upper bound now, in percent.
        change: The yield's change since the last statement, from :func:`moved`.
        left: The time to the meeting's close.
        month: The days that the yield spans.

    Returns:
        ``upper`` plus the change divided by the share of the month after the meeting. None
        when the yield doesn't span the meeting.
    """
    share = (month - left / timedelta(days=1)) / month
    return upper + change / share if share > 0 else None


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
        params: ``days_to_close``, ``month``, ``low``, ``high`` and ``stake``, with the bars of
            :data:`MONTH_YIELD`, :data:`YIELD` and :data:`SPREAD` in ``params["signals"]``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``: at most one order for each meeting. There are none when no
        statement has passed, or when a yield or the funds rate isn't known.
    """
    said = statement(open_, at)
    if said is None:
        return [], state
    signals = params.get(SIGNALS, {})
    rate = funds_rate(signals.get(YIELD), signals.get(SPREAD))
    change = moved(signals.get(MONTH_YIELD), said)
    if not rate or change is None:
        return [], state
    upper = upper_bound(rate[max(rate)])
    month = float(params.get("month", MONTH))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in in_doubt(open_, at, float(params.get("days_to_close", DAYS_TO_CLOSE))):
        after, above = implied(upper, change, c.closes - at, month), threshold(c.market)
        if after is not None and above is not None:
            # The lowest outcome that pays is one step above the threshold. From half a step
            # up, the implied rate is nearer to that outcome than to the threshold.
            side = YES if after - above >= STEP / 2 else NO
            if low <= round(c.trades[-1].side_price(side), 2) <= high:
                orders.append(Order(c.market, side, stake))
    return orders, state
