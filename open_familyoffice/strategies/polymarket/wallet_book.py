"""Each wallet's record in settled markets, as known at each decision, for copy trading (#3041).

A copy-trading rule follows the wallets that did well before. Here a wallet's record comes
only from markets that settled by the decision (``event_contracts.SETTLED``). So the rule
never reads a later winner, as a leaderboard read today would.

:class:`Book` reads each open contract's trades once, as they come. For each market and each
wallet, it keeps three sums over the wallet's taker trades, each signed + for a buy of yes and
- for a buy of no:

- ``a``: the shares, so that the payout's value is ``a * payout``.
- ``b``: the shares times the yes price, which is what the yes side cost.
- ``d``: the dollars that the wallet paid, ``size * price`` of the side it bought, unsigned.

When the market settles at ``payout``, the wallet's profit there is ``a * payout - b``, and its
return is that profit over ``d``. A wallet's skill is the t-statistic of its returns across the
settled markets: their mean over their standard error. A wallet with fewer than
``min_markets`` settled markets has no skill. Each settled market counts once for a wallet, so
the statistic is clustered by market (#2144).

A trade's wallet is ``polymarket_wallets.wallet_id``. A trade with no wallet is skipped.
"""

from __future__ import annotations

import math
from collections import deque
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import NO, SETTLED, YES, Contract, Order

__all__ = ["Book", "Record", "follow", "hashed_rank", "skill_rank"]

# The fewest settled markets that give a wallet a skill, as in Reichenbach and Walther (2026).
MIN_MARKETS = 25
TOP = 20  # the wallets that the rule follows
WINDOW = 1.0  # the hours of trades that the rule reads before a decision
LOW, HIGH = 0.05, 0.95  # the band of the side's last price, in which the rule buys
STAKE = 0.05  # the share of the bankroll for each market
GOLDEN = 0.6180339887498949  # the fractional part of the golden ratio, for hashed_rank


@dataclass
class Record:
    """A wallet's returns in its settled markets, as sums.

    Attributes:
        n: The settled markets.
        total: The sum of the returns.
        squares: The sum of their squares.
    """

    n: int = 0
    total: float = 0.0
    squares: float = 0.0

    def add(self, r: float) -> None:
        """Add one market's return.

        Args:
            r: The return: the profit over the dollars paid.
        """
        self.n += 1
        self.total += r
        self.squares += r * r

    def t(self) -> float:
        """The t-statistic of the mean return.

        Returns:
            The mean over its standard error. 0 with fewer than 2 markets. With no spread
            across the markets, it is infinite with the sign of the mean, or 0 for a mean of 0.
        """
        if self.n < 2:
            return 0.0
        mean = self.total / self.n
        var = max(self.squares - self.n * mean * mean, 0.0) / (self.n - 1)
        if var == 0.0:
            return math.copysign(math.inf, mean) if mean else 0.0
        return mean / math.sqrt(var / self.n)


Flow = list[float]  # a wallet's sums in one market: [a, b, d]


@dataclass
class Book:
    """What the rule has read: each market's flows by wallet, and each wallet's record.

    Attributes:
        seen: The trades read of each market.
        flows: Each market's sums by wallet, until the market settles.
        recent: Each market's recent trades: (time, wallet, signed dollars), oldest first.
        records: Each wallet's record in its settled markets.
        scored: The settled markets read so far, in the order that they settled.
        ranked: The wallets that the rule follows, from the last ranking.
        ranked_at: The settled markets that the last ranking read.
    """

    seen: dict[str, int] = field(default_factory=dict)
    flows: dict[str, dict[float, Flow]] = field(default_factory=dict)
    recent: dict[str, deque[tuple[datetime, float, float]]] = field(default_factory=dict)
    records: dict[float, Record] = field(default_factory=dict)
    scored: int = 0
    ranked: frozenset[float] = frozenset()
    ranked_at: int = -1

    def read(self, contracts: Iterable[Contract], at: datetime, window: timedelta) -> None:
        """Read each contract's new trades, and drop recent trades older than ``window``.

        Args:
            contracts: The open contracts, as known at ``at``.
            at: The time of the decision.
            window: How far back a trade stays recent.
        """
        for c in contracts:
            start = self.seen.get(c.market, 0)  # pragma: no mutate, equivalent: [None:] is [0:]
            flows = self.flows.setdefault(c.market, {})
            recent = self.recent.setdefault(c.market, deque())
            for trade in c.trades[start:]:
                if trade.wallet is None:
                    continue
                sign = 1.0 if trade.yes_taker else -1.0
                paid = trade.size * trade.side_price(YES if trade.yes_taker else NO)
                flow = flows.setdefault(trade.wallet, [0.0, 0.0, 0.0])
                flow[0] += sign * trade.size
                flow[1] += sign * trade.size * trade.price
                flow[2] += paid
                recent.append((trade.time, trade.wallet, sign * paid))
            self.seen[c.market] = len(c.trades)
            while recent and recent[0][0] <= at - window:
                recent.popleft()

    def settle(self, settled: Mapping[str, float]) -> None:
        """Add each newly settled market's returns to its wallets' records.

        Args:
            settled: Each payout known now, by market, in the order that they settled
                (``event_contracts.SETTLED``).
        """
        markets = list(settled)
        for market in markets[self.scored :]:
            payout = settled[market]
            for wallet, (a, b, d) in self.flows.pop(market, {}).items():
                if d > 0:
                    self.records.setdefault(wallet, Record()).add((a * payout - b) / d)
            self.recent.pop(market, None)
        self.scored = len(markets)

    def eligible(self, min_markets: int) -> dict[float, Record]:
        """The wallets with at least ``min_markets`` settled markets.

        Args:
            min_markets: The fewest settled markets.

        Returns:
            Their records.
        """
        return {w: r for w, r in self.records.items() if r.n >= min_markets}

    def net(self, market: str, wallets: frozenset[float]) -> dict[float, float]:
        """Each followed wallet's net dollars in a market's recent trades: + for yes.

        Args:
            market: The market.
            wallets: The followed wallets.

        Returns:
            Each one's net dollars, for each that traded.
        """
        found: dict[float, float] = {}
        for _, wallet, dollars in self.recent.get(market, ()):
            if wallet in wallets:
                found[wallet] = found.get(wallet, 0.0) + dollars
        return found


Rank = Callable[[dict[float, Record], int], frozenset[float]]  # the wallets to follow


def skill_rank(eligible: dict[float, Record], top: int) -> frozenset[float]:
    """The ``top`` wallets by skill, of those whose skill is above 0.

    Args:
        eligible: The wallets with enough settled markets, and their records.
        top: How many to follow.

    Returns:
        The wallets. Ties go to the lower id, so the choice is the same on every run.
    """
    above = (w for w, r in eligible.items() if r.t() > 0)
    best = sorted(above, key=lambda w: (-eligible[w].t(), w))
    return frozenset(best[:top])


def _hash(wallet: float) -> float:
    """The fractional part of ``wallet * GOLDEN``, the control's fixed order.

    Args:
        wallet: The wallet's id, an integer.

    Returns:
        A number from 0 to 1.
    """
    return (wallet * GOLDEN) % 1.0  # pragma: no mutate, equivalent: 1 / GOLDEN = GOLDEN - 1


def hashed_rank(eligible: dict[float, Record], top: int) -> frozenset[float]:
    """``top`` wallets chosen by a hash of their id, not by their record: the control.

    Args:
        eligible: The wallets with enough settled markets, and their records.
        top: How many to follow.

    Returns:
        The wallets whose ``id * GOLDEN`` has the smallest fractional part.
    """
    return frozenset(sorted(eligible, key=lambda w: (_hash(w), w))[:top])


def chosen(net: Mapping[float, float], agree: int) -> str | None:
    """The side that the followed wallets bought on net, when at least ``agree`` agree.

    Args:
        net: Each followed wallet's net dollars in the market: + for yes.
        agree: The fewest wallets on the side. With more than 1, no followed wallet may be on
            the other side.

    Returns:
        :data:`YES`, :data:`NO`, or None.
    """
    yes = sum(1 for v in net.values() if v > 0)
    no = sum(1 for v in net.values() if v < 0)
    if agree <= 1:
        total = sum(net.values())
        return YES if total > 0 else NO if total < 0 else None
    if yes >= agree and no == 0:
        return YES
    if no >= agree and yes == 0:
        return NO
    return None


def follow(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Book | None,
    rank: Rank,
) -> tuple[list[Order], Book]:
    """The orders for one decision: buy the side that the followed wallets bought.

    Args:
        at: The time of the decision.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``min_markets``, ``top``, ``window`` (hours), ``agree``, ``low``, ``high``,
            ``stake``, and the replay's ``settled``.
        state: The :class:`Book`, or None at the first decision.
        rank: Chooses the wallets to follow from the eligible ones.

    Returns:
        ``(orders, book)``. A market has no order when no followed wallet traded it in the
        window, when they don't agree, or when the side's last price is outside the band.
    """
    book = state if state is not None else Book()
    min_markets = int(params.get("min_markets", MIN_MARKETS))
    top = int(params.get("top", TOP))
    window = timedelta(hours=float(params.get("window", WINDOW)))
    agree = int(params.get("agree", 1))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    # Score the markets that settled since the last hour first, so that the ranking below
    # reads every payout known now and nothing later.
    book.settle(params.get(SETTLED, {}))
    book.read(open_, at, window)
    # A ranking changes only when a market settles, so rank again only then.
    if book.ranked_at != book.scored:
        book.ranked = rank(book.eligible(min_markets), top)
        book.ranked_at = book.scored
    orders = []
    for c in open_:
        if not c.trades:
            continue
        side = chosen(book.net(c.market, book.ranked), agree)
        if side is not None and low <= c.trades[-1].side_price(side) <= high:
            orders.append(Order(c.market, side, stake))
    return orders, book
