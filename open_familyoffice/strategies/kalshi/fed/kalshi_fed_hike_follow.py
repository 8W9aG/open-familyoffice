"""Bet on one more Fed hike after a hike, in Kalshi's Fed markets.

The idea is from section 8 of the research report on ``KALSHI-FED`` (draw-1216114622). Each
day, the rule finds the last FOMC statement at or before the decision, from the contracts'
``events``. ``T3MFF`` is FRED's 3-month Treasury yield less the federal funds rate. So the
daily funds rate is FRED's ``DGS3MO`` less ``T3MFF``, on each day that has both, as known
then. The statement was a hike when the rate rose by ``rise`` or more over it. The rule
compares the first day after the statement's UTC day with the last day up to it. After a
hike, the rule reads one market at each of the two meetings that close next. It is the
market of the lowest threshold above the new rate, which pays when the Fed hikes again. When
its last yes trade is from ``low`` to ``high``, the rule buys yes with ``stake`` of the bankroll.
:mod:`open_familyoffice.betting.event_replay` fills it as a taker within the day and holds it to its
payout. The replay buys a market at most once, and the next statement ends the window.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import date, datetime
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, YES, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.kalshi_fed_post_decision_follow import statement
from open_familyoffice.strategies.kalshi.trading.kalshi_ladder_arbitrage import threshold
from open_familyoffice.units import Source

YIELD = Source("fred", "DGS3MO")  # the 3-month Treasury yield, in percent
SPREAD = Source("fred", "T3MFF")  # the 3-month Treasury yield less the federal funds rate
RISE = 0.15  # the least rise of the funds rate over a statement that is a hike, in points
MEETINGS = 2  # the meetings, by close day, whose market the rule buys after a hike
LOW, HIGH = 0.20, 0.60  # the band of the yes price in which the rule buys
STAKE = 0.10  # the share of the bankroll for each market


def funds_rate(yields: Sequence[Bar] | None, spreads: Sequence[Bar] | None) -> dict[date, float]:
    """The daily effective federal funds rate, from the yield and the spread.

    Args:
        yields: The bars of ``DGS3MO`` as known at the decision, or None.
        spreads: The bars of ``T3MFF`` as known at the decision, or None.

    Returns:
        The yield less the spread on each UTC day that has both, by day.
    """
    by_day = {datetime.fromisoformat(b.time).date(): b.values["value"] for b in spreads or ()}
    rate = {}
    for b in yields or ():
        day = datetime.fromisoformat(b.time).date()
        if day in by_day:
            rate[day] = b.values["value"] - by_day[day]
    return rate


def hiked(rate: Mapping[date, float], said: datetime, rise: float) -> float | None:
    """The new funds rate when a statement raised it.

    Args:
        rate: The daily funds rate, by day.
        said: The time of the statement.
        rise: The least rise that is a hike.

    Returns:
        The rate on the first day after the statement's UTC day, when it is ``rise`` or more
        above the rate on the last day up to that day. Else None, and also None when either
        day is not known.
    """
    before = [d for d in rate if d <= said.date()]
    after = [d for d in rate if d > said.date()]
    if not before or not after:
        return None
    new = rate[min(after)]
    # The rates have two decimals, so the rise is read in whole basis points.
    if round((new - rate[max(before)]) * 100) < round(rise * 100):
        return None
    return new


def targets(open_: Sequence[Contract], at: datetime, new: float, meetings: int) -> list[Contract]:
    """The market of the lowest threshold above the new rate, at each of the next meetings.

    Args:
        open_: The open contracts.
        at: The time of the decision.
        new: The funds rate after the hike.
        meetings: How many meetings, from the next one, to read.

    Returns:
        One market for each of the ``meetings`` earliest UTC close days of the markets with a
        threshold in their id that close after ``at``, in the order of their days. A meeting
        with no threshold above ``new`` gives none. When two markets of one meeting have the
        threshold, the market id breaks the tie.
    """
    ladder = [(c, t) for c in open_ if (t := threshold(c.market)) is not None and c.closes > at]
    days = sorted({c.closes.date() for c, _ in ladder})[:meetings]
    chosen = []
    for day in days:
        above = {(t, c.market): c for c, t in ladder if c.closes.date() == day and t > new}
        if above:
            chosen.append(above[min(above)])
    return chosen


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
        params: ``rise``, ``meetings``, ``low``, ``high`` and ``stake``, with the bars of
            :data:`YIELD` and :data:`SPREAD` in ``params["signals"]``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``: none when the last statement was not a hike.
    """
    said = statement(open_, at)
    if said is None:
        return [], state
    signals = params.get(SIGNALS, {})
    rate = funds_rate(signals.get(YIELD), signals.get(SPREAD))
    new = hiked(rate, said, float(params.get("rise", RISE)))
    if new is None:
        return [], state
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in targets(open_, at, new, int(params.get("meetings", MEETINGS))):
        if c.trades and low <= round(c.trades[-1].price, 2) <= high:
            orders.append(Order(c.market, YES, stake))
    return orders, state
