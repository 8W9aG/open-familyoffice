"""Follow new wallets' large bets in Polymarket's daily Bitcoin markets.

Each market asks if Bitcoin's price at noon New York time is above its price a day before.
Mitts and Ofir (2026) flag Polymarket's informed bets by screens such as a bet's size and a
new wallet. This rule tests those two screens alone, as a follower can read them before the
outcome.

Each day at 00:00 UTC, the rule reads each open market's new trades, each with its taker's
wallet, in time order. It keeps the first market in which it saw each wallet trade. A wallet
is new in a market when that market is the first in which the rule saw it. For each new
wallet, it sums the dollars that the wallet paid in that market: + for yes (Up), - for no
(Down).

The rule trades only from ``burn_in`` days after its first decision. Then it takes each market
that closes within ``days_to_close`` days. It adds the sums of the new wallets whose sum is at
least ``min_dollars`` either way. When the total is above 0 it buys yes, and below 0 it buys no,
if that side last traded from ``low`` to ``high``. Each order spends ``stake`` of the
bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a taker and holds it to its
payout. The replay buys a market at most once.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade

__all__ = ["Newcomers", "step"]

BURN_IN = 30  # the days of trades that the rule reads before it can call a wallet new
DAYS_TO_CLOSE = 1  # trade only markets that close within this many days
MIN_DOLLARS = 500.0  # a new wallet's smallest net position, Mitts and Ofir's floor
LOW, HIGH = 0.05, 0.95  # the band of the side's last price, in which the rule buys
STAKE = 0.05  # the share of the bankroll for each market


@dataclass
class Newcomers:
    """What the rule has read: each wallet's first market, and new wallets' sums.

    Attributes:
        start: The time of the first decision, or None before it.
        seen: The trades read of each market.
        first: The first market in which each wallet traded, by wallet.
        nets: Each open market's new wallets' net dollars, by wallet: + for yes.
    """

    start: datetime | None = None
    seen: dict[str, int] = field(default_factory=dict)
    first: dict[float, str] = field(default_factory=dict)
    nets: dict[str, dict[float, float]] = field(default_factory=dict)

    def read(self, contracts: Sequence[Contract]) -> None:
        """Read each contract's new trades in time order, and forget the closed markets.

        Args:
            contracts: The open contracts, each with its trades up to the decision.
        """
        new: list[tuple[datetime, str, Trade]] = []
        for c in contracts:
            start = self.seen.get(c.market, 0)  # pragma: no mutate, equivalent: [None:] is [0:]
            new.extend((t.time, c.market, t) for t in c.trades[start:])
            self.seen[c.market] = len(c.trades)
        for _, market, trade in sorted(new, key=lambda x: (x[0], x[1])):
            if trade.wallet is None:
                continue
            if self.first.setdefault(trade.wallet, market) != market:
                continue
            side = YES if trade.yes_taker else NO
            paid = trade.size * trade.side_price(side)
            nets = self.nets.setdefault(market, {})
            nets[trade.wallet] = nets.get(trade.wallet, 0.0) + (paid if side == YES else -paid)
        held = {c.market for c in contracts}
        for market in [m for m in self.nets if m not in held]:
            del self.nets[market]

    def side(self, market: str, min_dollars: float) -> str | None:
        """The side that the market's large new wallets bought on net.

        Args:
            market: The market.
            min_dollars: The smallest net position, either way, of a wallet that counts.

        Returns:
            :data:`YES`, :data:`NO`, or None when no new wallet holds ``min_dollars`` or the
            large ones' sum is 0.
        """
        total = sum(v for v in self.nets.get(market, {}).values() if abs(v) >= min_dollars)
        return YES if total > 0 else NO if total < 0 else None


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Newcomers | None = None,
) -> tuple[list[Order], Newcomers]:
    """The orders for one day.

    Args:
        at: The time of the decision, in UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``burn_in``, ``days_to_close``, ``min_dollars``, ``low``, ``high`` and
            ``stake``.
        state: The :class:`Newcomers`, or None at the first decision.

    Returns:
        ``(orders, newcomers)``. There are none in the first ``burn_in`` days.
    """
    book = state if state is not None else Newcomers()
    book.read(open_)
    if book.start is None:
        book.start = at
    if at - book.start < timedelta(days=float(params.get("burn_in", BURN_IN))):
        return [], book
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    min_dollars = float(params.get("min_dollars", MIN_DOLLARS))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        if not c.trades or c.closes - at > window:
            continue
        side = book.side(c.market, min_dollars)
        if side is not None and low <= c.trades[-1].side_price(side) <= high:
            orders.append(Order(c.market, side, stake))
    return orders, book
