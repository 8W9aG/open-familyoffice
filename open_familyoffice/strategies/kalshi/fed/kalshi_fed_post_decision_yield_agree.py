"""Follow a Fed meeting's repricing after a statement only when the 2-year yield agrees.

This revises :mod:`kalshi_fed_post_decision_follow` (draw-1227235646). Each hour, it finds the
last FOMC statement at or before the decision, from the contracts' ``events``. It acts only
less than ``window`` hours after that statement. It reads the 2-year Treasury yield (FRED's
``DGS2``) from ``params["signals"]``, as known at the decision. The yield's change on the day
of the statement gives the side. A rise of ``yield_move`` or more gives yes, the side of a
higher rate, and such a fall gives no.

The rule then reads the next ``meetings`` meetings. In each one, it takes the markets that
traded in the ``base`` hours before the statement. The threshold in doubt is the one whose
last trade by the statement was nearest 50c. That market's last trade must be at most
``fresh`` hours old. The rule buys the side when the price moved ``move`` or more the same way
since the statement. It buys only a side priced from ``low`` to ``high``, with ``stake`` of
the bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a taker for ``rest``
hours and holds it to its payout. The replay buys a market at most once.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.kalshi_fed_post_decision_follow import follow, statement
from open_familyoffice.strategies.kalshi.trading.kalshi_ladder_arbitrage import threshold
from open_familyoffice.units import Source

YIELD = Source("fred", "DGS2")  # the 2-year Treasury yield, in percent
WINDOW = 72  # the hours after a statement in which the rule acts
YIELD_MOVE = 0.03  # the smallest change of the yield on the statement's day, in points
MEETINGS = 2  # the number of coming meetings that it reads
BASE = 72  # the age limit of the price before, in hours at the statement
FRESH = 1  # the oldest last trade, in hours, that is read as the price now
MOVE = 0.05  # the smallest move of the yes price since the statement, in dollars
LOW, HIGH = 0.10, 0.90  # the band of the side's price in which the rule buys it
STAKE = 0.10  # the share of the bankroll for each market
REST = 24  # the hours for which an order stays on the book


def yield_side(yields: Sequence[Bar] | None, said: datetime, least: float) -> str | None:
    """The side that the yield's change on the day of a statement gives.

    Args:
        yields: The yield's daily bars as known at the decision, in time order, or None.
        said: The time of the statement. Its UTC day is its New York day, because a statement
            comes in the New York afternoon.
        least: The smallest change that counts, in percentage points.

    Returns:
        :data:`YES` when the yield rose by ``least`` or more from the last day before the
        statement's day, and :data:`NO` when it fell by that. Else None, and also None while
        the yield of the statement's day is not known.
    """
    day = said.date().isoformat()
    seen = [b for b in yields or () if b.time[:10] <= day]
    if len(seen) < 2 or seen[-1].time[:10] != day:
        return None
    # The yield is in hundredths of a point, so the change is rounded to them.
    change = round(seen[-1].values["value"] - seen[-2].values["value"], 2)
    if abs(change) < least:
        return None
    return YES if change > 0 else NO


def in_doubt(open_: Sequence[Contract], at: datetime, said: datetime, meetings: int,
             base: timedelta) -> list[Contract]:  # fmt: skip
    """Each coming meeting's market whose price at the statement was nearest 50c.

    Args:
        open_: The open contracts, each with its trades up to ``at``.
        at: The time of the decision.
        said: The time of the statement.
        meetings: The number of meetings to read, the earliest first. A meeting is the
            markets with a threshold in their id that close on one UTC day.
        base: How old a market's last trade can be at the statement.

    Returns:
        At most one market for each meeting, the earliest meeting first. A meeting with no
        trade in the ``base`` before the statement gives none.
    """
    ladder = [c for c in open_ if threshold(c.market) is not None and c.closes > at]
    chosen = []
    for day in sorted({c.closes.date() for c in ladder})[:meetings]:
        priced = [(c, c.last(said)) for c in ladder if c.closes.date() == day]
        near = {c.market: (abs(round(t.price * 100) - 50), c) for c, t in priced
                if t is not None and said - t.time <= base}  # fmt: skip
        if near:
            chosen.append(near[min(near, key=lambda m: (near[m][0], m))][1])
    return chosen


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The orders for one hour.

    Args:
        at: The time of the decision, in UTC.
        open_: The open contracts, each with its trades up to ``at`` and its series' events.
        params: ``window``, ``yield_move``, ``meetings``, ``base``, ``fresh``, ``move``,
            ``low``, ``high``, ``stake`` and ``rest``, with the bars of :data:`YIELD` in
            ``params["signals"]``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``: at most one order for each meeting. There are none outside the
        window after a statement, or when :func:`yield_side` gives no side.
    """
    said = statement(open_, at)
    if said is None or at - said >= timedelta(hours=float(params.get("window", WINDOW))):
        return [], state
    least = float(params.get("yield_move", YIELD_MOVE))
    side = yield_side(params.get(SIGNALS, {}).get(YIELD), said, least)
    if side is None:
        return [], state
    base = timedelta(hours=float(params.get("base", BASE)))
    fresh = timedelta(hours=float(params.get("fresh", FRESH)))
    move, stake = float(params.get("move", MOVE)), float(params.get("stake", STAKE))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    until = at + timedelta(hours=float(params.get("rest", REST)))
    doubt = in_doubt(open_, at, said, int(params.get("meetings", MEETINGS)), base)
    return [Order(c.market, side, stake, until=until) for c in doubt
            if follow(c, at, said, fresh, move) == side
            and low <= round(c.trades[-1].side_price(side), 2) <= high], state  # fmt: skip
