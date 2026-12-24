"""Follow the next Fed meeting's repricing in the day after an FOMC statement.

The idea is from section 8 of the research report on ``KALSHI-FED`` (draw-1215195852). Each
hour, the rule finds the last FOMC statement at or before the decision, from the contracts'
``events``. It acts only less than ``window`` hours after that statement. The next meeting is
the open markets with a threshold in their id that close on the earliest UTC day of any such
market. The threshold in doubt is the one of these whose last trade by the statement is
nearest 50c in whole cents. The market id breaks a tie. That market must have traded in the
last ``fresh`` hours. When its yes price moved ``move`` or more since the statement, the rule
buys the side of the move. It buys only a side priced from ``low`` to
``high``, with ``stake`` of the bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a
taker within the hour, and sells it as a taker ``hold`` days after its last fill. The replay
buys a market at most once.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

import bisect
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order
from open_familyoffice.strategies.kalshi.trading.kalshi_ladder_arbitrage import threshold

WINDOW = 24  # the hours after a statement in which the rule acts
FRESH = 1  # the oldest last trade, in hours, that is read as the price now
MOVE = 0.10  # the smallest move of the yes price since the statement, in dollars
LOW, HIGH = 0.05, 0.95  # the band of the side's price in which the rule buys it
STAKE = 0.10  # the share of the bankroll for the one market of each meeting
HOLD = 5  # the days after the last fill at which the replay sells the position


def statement(open_: Sequence[Contract], at: datetime) -> datetime | None:
    """The last scheduled event of the contracts' series at or before ``at``.

    Args:
        open_: The open contracts. Each one carries its series' event times.
        at: The time of the decision.

    Returns:
        The latest event time at or before ``at`` over all the contracts, or None when no
        contract has one.
    """
    passed = [c.events[i - 1] for c in open_ if (i := bisect.bisect_right(c.events, at))]
    return max(passed, default=None)


def in_doubt(open_: Sequence[Contract], at: datetime, said: datetime) -> Contract | None:
    """The next meeting's market whose price at the statement was nearest 50c.

    Args:
        open_: The open contracts, each with its trades up to ``at``.
        at: The time of the decision.
        said: The time of the statement.

    Returns:
        The market, or None when no market of the next meeting traded by ``said``. The next
        meeting is the markets with a threshold in their id that close after ``at``, on the
        earliest UTC day of any of them.
    """
    ladder = [c for c in open_ if threshold(c.market) is not None and c.closes > at]
    if not ladder:
        return None
    day = min(c.closes for c in ladder).date()
    priced = [(c, c.last(said)) for c in ladder if c.closes.date() == day]
    known = {c.market: (abs(round(t.price * 100) - 50), c) for c, t in priced if t is not None}
    if not known:
        return None
    return known[min(known, key=lambda m: (known[m][0], m))][1]


def follow(c: Contract, at: datetime, said: datetime, fresh: timedelta,
           move: float) -> str | None:  # fmt: skip
    """The side of a contract's move since the statement.

    Args:
        c: The contract, with its trades up to ``at``.
        at: The time of the decision.
        said: The time of the statement.
        fresh: How old the last trade can be.
        move: The smallest move of the yes price that counts.

    Returns:
        :data:`YES` when the yes price rose by ``move`` or more since its last trade at or
        before ``said``, and :data:`NO` when it fell by ``move`` or more. Each price is
        rounded to the cent first. Else None, and also None when the last trade is older than
        ``fresh``, or no trade was at or before ``said``.
    """
    before = c.last(said)
    if before is None or not c.trades or at - c.trades[-1].time > fresh:
        return None
    # Prices are in cents, so the move is read in whole cents.
    change = round(c.trades[-1].price * 100) - round(before.price * 100)
    least = round(move * 100)
    if change >= least:
        return YES
    if change <= -least:
        return NO
    return None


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
        params: ``window``, ``fresh``, ``move``, ``low``, ``high``, ``stake`` and ``hold``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``: at most one order, and none outside the window after a statement.
    """
    said = statement(open_, at)
    if said is None or at - said >= timedelta(hours=float(params.get("window", WINDOW))):
        return [], state
    c = in_doubt(open_, at, said)
    if c is None:
        return [], state
    fresh = timedelta(hours=float(params.get("fresh", FRESH)))
    side = follow(c, at, said, fresh, float(params.get("move", MOVE)))
    if side is None:
        return [], state
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    if not low <= round(c.trades[-1].side_price(side), 2) <= high:
        return [], state
    stake = float(params.get("stake", STAKE))
    return [Order(c.market, side, stake, hold=float(params.get("hold", HOLD)))], state
