"""Buy Kalshi's Fed favourites in the blackout, only where one-month bills agree, and rest them.

Draw-1224003753. A revision of ``kalshi-fed-blackout-favourites``, in the
``kalshi-fed-final-week-favourites`` family. It chooses the markets, the sides and the resting
orders with the ``step`` of :mod:`kalshi_fed_blackout_resting_favourites`. Then it keeps only
the orders on the side that the bill market favours. That side comes from the policy rate that
the one-month Treasury yield implies after the meeting, as :mod:`kalshi_fed_doubt_bill_path`
works it out. A market whose implied rate isn't known gets no order.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order
from open_familyoffice.strategies.kalshi.fed.kalshi_fed_doubt_bill_path import (
    MONTH,
    MONTH_YIELD,
    STEP,
    implied,
    moved,
    upper_bound,
)
from open_familyoffice.strategies.kalshi.fed.kalshi_fed_hike_follow import (
    SPREAD,
    YIELD,
    funds_rate,
)
from open_familyoffice.strategies.kalshi.kalshi_fed_blackout_resting_favourites import (
    step as favourites,
)
from open_familyoffice.strategies.kalshi.kalshi_fed_post_decision_follow import statement
from open_familyoffice.strategies.kalshi.trading.kalshi_ladder_arbitrage import threshold


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The orders for one day: the family's resting favourites that one-month bills agree with.

    Args:
        at: The time of the decision, in UTC.
        open_: The open contracts, each with its trades up to ``at`` and its series' events.
        params: ``days_to_close``, ``low``, ``high``, ``stake`` and ``month``, with the bars of
            :data:`MONTH_YIELD`, :data:`YIELD` and :data:`SPREAD` in ``params["signals"]``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. There are no orders when no statement has passed, or when a yield
        or the funds rate isn't known.
    """
    orders, state = favourites(at, open_, params, state)
    said = statement(open_, at)
    if said is None:
        return [], state
    signals = params.get(SIGNALS, {})
    rates = funds_rate(signals.get(YIELD), signals.get(SPREAD))
    change = moved(signals.get(MONTH_YIELD), said)
    if not rates or change is None:
        return [], state
    upper = upper_bound(rates[max(rates)])
    month = float(params.get("month", MONTH))
    closes = {c.market: c.closes for c in open_}
    kept = []
    for o in orders:
        after, above = implied(upper, change, closes[o.market] - at, month), threshold(o.market)
        if after is None or above is None:
            continue
        # From half a step above the threshold, the implied rate is nearer to the lowest
        # outcome that pays yes than to the threshold.
        if o.side == (YES if after - above >= STEP / 2 else NO):
            kept.append(o)
    return kept, state
