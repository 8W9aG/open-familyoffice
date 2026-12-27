"""Follow a Kalshi Fed or GDP market's move in the hours after another US data release.

The thesis is that a binary market's price underreacts to news (Ottaviani and Sørensen,
2015; draw-1227023530). CPI, payrolls, PPI and retail sales come out at 08:30 New York time,
and none of them settles a Fed or a GDP market. The releases' times come from the
``macro-calendar`` dataset, in ``params["signals"]``, by :data:`RELEASES`. Each hour, the
rule finds the last release before the decision. It acts only up to ``window`` hours after
it. A market's price before is its last trade by the release, at most ``base`` hours old
then. When its yes price has moved ``move`` or more since, the rule buys the side of the
move. It buys only a side priced from ``low`` to ``high``, in a market that closes within
``days_to_close`` days, with ``stake`` of the bankroll.
:mod:`open_familyoffice.betting.event_replay` fills it as a taker within the hour and holds
it to its payout. The replay buys a market at most once.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.kalshi_fed_post_decision_follow import follow
from open_familyoffice.units import Source

RELEASES = (  # the releases that the rule follows, as the spec's datasets names them
    Source("macro-calendar", "release.10"),  # CPI
    Source("macro-calendar", "release.50"),  # the Employment Situation (payrolls)
    Source("macro-calendar", "release.46"),  # PPI
    Source("macro-calendar", "release.9"),  # advance retail sales
)
DAYS_TO_CLOSE = 90  # buy only in a market's last quarter
WINDOW = 6  # the hours after a release in which the rule acts
BASE = 72  # the oldest trade, in hours before the release, that gives the price before
FRESH = 1  # the oldest last trade, in hours, that is read as the price now
MOVE = 0.05  # the smallest move of the yes price since the release, in dollars
LOW, HIGH = 0.10, 0.90  # the band of the side's price in which the rule buys it
STAKE = 0.05  # the share of the bankroll for each market


def last_release(signals: Mapping[Source, Sequence[Bar]], at: datetime) -> datetime | None:
    """The time of the last release of :data:`RELEASES` before a decision.

    Args:
        signals: Each release's bars known at the decision, by its :class:`Source`. The
            calendar is known in advance, so a bar's time can be after the decision.
        at: The time of the decision.

    Returns:
        The latest release time before ``at``, or None when there is none. A release at
        ``at`` itself doesn't count, because no trade has followed it yet.
    """
    times = (datetime.fromisoformat(b.time) for s in RELEASES for b in signals.get(s, ()))
    return max((t for t in times if t < at), default=None)


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The orders for one hour.

    Args:
        at: The time of the decision, in UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``days_to_close``, ``window``, ``base``, ``fresh``, ``move``, ``low``,
            ``high`` and ``stake``, with the releases' bars in ``params["signals"]``, by
            :data:`RELEASES`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``, with no order outside the window after a release.
    """
    released = last_release(params.get(SIGNALS, {}), at)
    if released is None or at - released > timedelta(hours=float(params.get("window", WINDOW))):
        return [], state
    near = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    base = timedelta(hours=float(params.get("base", BASE)))
    fresh = timedelta(hours=float(params.get("fresh", FRESH)))
    move, stake = float(params.get("move", MOVE)), float(params.get("stake", STAKE))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    orders = []
    for c in open_:
        before = c.last(released)
        if c.closes - at > near or before is None or released - before.time > base:
            continue
        # With no trade since the release, the price now is the price before: a move of 0.
        side = follow(c, at, released, fresh, move)
        if side is not None and low <= round(c.trades[-1].side_price(side), 2) <= high:
            orders.append(Order(c.market, side, stake))
    return orders, state
