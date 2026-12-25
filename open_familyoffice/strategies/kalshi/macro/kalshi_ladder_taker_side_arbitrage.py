"""Take the gaps between Kalshi thresholds that takers have paid on both sides.

A revision of ``kalshi-ladder-arbitrage``, in its family. That unit read the last traded price
of each threshold, whichever side its taker bought. When a taker buys no, the trade prints at
the yes bid. When a taker buys yes, it prints at the yes ask. So a gap between two last trades
can be only the spread of each book. This rule buys yes on the lower
threshold and no on the higher. It reads the lower one's yes price only from its last trade in
which a taker bought yes. It reads the higher one's only from its last trade in which a taker
bought no. Each trade is at most ``fresh`` days old.

Within a ladder, the pairs are taken from the largest gap down, and each market is in at most
one pair a day. :mod:`open_familyoffice.betting.event_replay` fills each leg apart as a taker, and
holds it to its payout. The replay buys a market at most once.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any, NamedTuple

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order
from open_familyoffice.strategies.kalshi.trading.kalshi_ladder_arbitrage import DIGITS, threshold


class Quote(NamedTuple):
    """The two sides of one threshold's book, as its takers last hit them.

    Attributes:
        level: The threshold.
        market: The market id.
        ask: The yes price of the last trade in which a taker bought yes, or None.
        bid: The yes price of the last trade in which a taker bought no, or None.
    """

    level: float
    market: str
    ask: float | None
    bid: float | None


def sided(contract: Contract, yes_taker: bool, oldest: datetime) -> float | None:
    """The yes price of a contract's last trade with its taker on one side.

    Args:
        contract: The contract, as known at the decision.
        yes_taker: True for a taker who bought yes, and False for one who bought no.
        oldest: The earliest time of a trade that counts.

    Returns:
        The yes price, or None when no such trade is recent enough.
    """
    for trade in reversed(contract.trades):
        if trade.time < oldest:
            return None
        if trade.yes_taker is yes_taker:
            return trade.price
    return None


def pairs(ladder: Sequence[Quote], gap: float) -> list[tuple[str, str]]:
    """The pairs of one ladder whose sided prices break the order by ``gap`` or more.

    Args:
        ladder: The quote of each market of the ladder.
        gap: The least amount by which the higher threshold's bid is above the lower one's ask.

    Returns:
        ``(lower market, higher market)`` for each pair taken, from the largest gap down, with
        each market in at most one pair.
    """
    found = sorted(
        (-round(high.bid - low.ask, DIGITS), low.market, high.market)
        for low in ladder
        for high in ladder
        if low.level < high.level and low.ask is not None and high.bid is not None
    )
    taken: list[tuple[str, str]] = []
    used: set[str] = set()
    for size, low_m, high_m in found:
        if -size >= gap and used.isdisjoint((low_m, high_m)):
            used.update((low_m, high_m))
            taken.append((low_m, high_m))
    return taken


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The orders for one day.

    Args:
        at: The time of the decision.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``days_to_close``, ``fresh``, ``gap`` and ``stake``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``.
    """
    window = timedelta(days=float(params["days_to_close"]))
    oldest = at - timedelta(days=float(params["fresh"]))
    ladders: dict[tuple[str, datetime], list[Quote]] = defaultdict(list)
    for c in open_:
        level = threshold(c.market)
        if level is not None and c.closes - at <= window:
            quote = Quote(level, c.market, sided(c, True, oldest), sided(c, False, oldest))
            ladders[(c.series, c.closes)].append(quote)
    stake = float(params["stake"])
    orders = []
    for ladder in ladders.values():
        for low, high in pairs(ladder, float(params["gap"])):
            orders += [Order(low, YES, stake), Order(high, NO, stake)]
    return orders, state
