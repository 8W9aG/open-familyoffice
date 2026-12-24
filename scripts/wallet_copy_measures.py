"""The measures of the paper on the wallet-copy family (#3041).

The paper asks two questions of Polymarket's daily Bitcoin markets, beside the family's three
backtests. First, does a wallet's skill at a date predict its return in the next 30 days
(:func:`persistence`)? Second, a follower buys the side that a followed wallet bought. What
does it earn at the leader's price, the next trade, a minute later or an hour later
(:func:`follow_gains`)?

A wallet's return in one market is its profit over the dollars that it paid, as in
:mod:`open_familyoffice.strategies.polymarket.wallet_book`. Its skill is the t-statistic of
those returns, from markets that settled by the time of the measure only.
"""

from __future__ import annotations

import bisect
import math
import statistics
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Trade
from open_familyoffice.strategies.polymarket.wallet_book import (
    HIGH,
    LOW,
    MIN_MARKETS,
    TOP,
    Record,
    hashed_rank,
    skill_rank,
)

DECILES = 10
HORIZON = timedelta(days=30)  # the out-of-sample window after each cut-off
NEXT = "next trade"  # the delay of the first trade after the leader's
# The follower's delays after the leader's trade. None is the leader's own price.
DELAYS: tuple[tuple[str, timedelta | None], ...] = (
    ("leader's price", None),
    (NEXT, timedelta(0)),
    ("1 minute", timedelta(minutes=1)),
    ("1 hour", timedelta(hours=1)),
)
T_SKILLED = 3.0  # the least t of a skilled wallet, as in Reichenbach and Walther (2026)

PerMarket = dict[float, tuple[float, float]]  # each wallet's (profit, dollars) in one market
FeeOf = Callable[[Contract, datetime, float], float]  # the fee of one share at a price


def market_flows(trades: Iterable[Trade], payout: float) -> PerMarket:
    """Each wallet's profit and dollars paid as a taker in one settled market.

    Args:
        trades: The market's trades.
        payout: What one yes contract paid.

    Returns:
        Each wallet's (profit, dollars). A trade with no wallet is skipped.
    """
    found: dict[float, list[float]] = {}
    for t in trades:
        if t.wallet is None:
            continue
        side = YES if t.yes_taker else NO
        price = t.side_price(side)
        won = payout if side == YES else 1.0 - payout
        flow = found.setdefault(t.wallet, [0.0, 0.0])
        flow[0] += t.size * (won - price)
        flow[1] += t.size * price
    return {w: (p, d) for w, (p, d) in found.items() if d > 0}


@dataclass(frozen=True)
class Settled:
    """One settled market, as the measures read it.

    Attributes:
        market: Its id.
        settled: When it settled.
        flows: Each wallet's (profit, dollars) in it.
    """

    market: str
    settled: datetime
    flows: PerMarket


def settled_markets(contracts: Iterable[Contract]) -> list[Settled]:
    """The settled contracts, in the order that they settled.

    Args:
        contracts: The contracts.

    Returns:
        Each settled one's flows. A contract with no payout is skipped.
    """
    found = [Settled(c.market, c.settled, market_flows(c.trades, c.payout))
             for c in contracts if c.payout is not None and c.settled is not None]  # fmt: skip
    return sorted(found, key=lambda s: (s.settled, s.market))


def add(records: dict[float, Record], market: Settled) -> None:
    """Add one settled market's returns to the wallets' records.

    Args:
        records: Each wallet's record, changed in place.
        market: The settled market.
    """
    for wallet, (profit, dollars) in market.flows.items():
        records.setdefault(wallet, Record()).add(profit / dollars)


def deciles(records: Mapping[float, Record], count: int = DECILES) -> dict[float, int]:
    """Each wallet's decile of skill: 0 for the lowest t, ``count - 1`` for the highest.

    Args:
        records: The eligible wallets' records.
        count: The number of groups.

    Returns:
        Each wallet's group. Ties go to the lower id first.
    """
    return deciles_of({w: r.t() for w, r in records.items()}, count)


def deciles_of(skills: Mapping[float, float], count: int = DECILES) -> dict[float, int]:
    """Each wallet's decile of a skill that is already a number (:func:`deciles`).

    Args:
        skills: Each eligible wallet's skill.
        count: The number of groups.

    Returns:
        Each wallet's group. Ties go to the lower id first.
    """
    ranked = sorted(skills, key=lambda w: (skills[w], w))
    return {w: i * count // len(ranked) for i, w in enumerate(ranked)}


def persistence(markets: Sequence[Settled], cutoffs: Sequence[datetime],
                min_markets: int = MIN_MARKETS, horizon: timedelta = HORIZON,
                ranked_on: Sequence[Settled] | None = None, same_wallets: bool = False
                ) -> list[dict[str, Any]]:  # fmt: skip
    """Each cut-off's mean return in the next ``horizon``, by decile of skill at the cut-off.

    The return in the window always comes from ``markets``. The skill that sorts the wallets
    into deciles comes from ``ranked_on``, so a ranking across many series can be tested on
    one series (#3386).

    Args:
        markets: The settled markets of the outcome, from :func:`settled_markets`.
        cutoffs: The cut-offs, in order.
        min_markets: The fewest settled markets of an eligible wallet.
        horizon: The window after each cut-off.
        ranked_on: The settled markets that give each wallet its skill, in the order that
            they settled. None ranks on ``markets``.
        same_wallets: When True, a wallet is eligible when it has ``min_markets`` settled
            markets in ``markets``, as with no ``ranked_on``. Then a wider ranking sorts the
            same wallets as the narrow one. When False, the markets of ``ranked_on`` count.

    Returns:
        One row a cut-off and decile: the eligible wallets, those that traded in the window,
        and the mean over them of each one's mean return in the window's markets.
    """
    ranking = markets if ranked_on is None else ranked_on
    records: dict[float, Record] = {}  # each wallet's record in ``ranking``
    own: dict[float, Record] = {}  # each wallet's record in ``markets``
    rows, k, j = [], 0, 0
    for cut in cutoffs:
        while k < len(markets) and markets[k].settled <= cut:
            add(own, markets[k])
            k += 1
        while j < len(ranking) and ranking[j].settled <= cut:
            add(records, ranking[j])
            j += 1
        pool = own if same_wallets else records
        eligible = {w: records[w] for w, r in pool.items()
                    if r.n >= min_markets and w in records}  # fmt: skip
        if len(eligible) < DECILES:
            continue
        rows += window_rows(markets[k:], cut, deciles(eligible), horizon)
    return rows


def window_rows(markets: Iterable[Settled], cut: datetime, group: Mapping[float, int],
                horizon: timedelta = HORIZON) -> list[dict[str, Any]]:  # fmt: skip
    """One cut-off's rows of :func:`persistence`: each decile's return in the next ``horizon``.

    Args:
        markets: The settled markets of the outcome after ``cut``, in order.
        cut: The cut-off.
        group: Each eligible wallet's decile, from 0 (:func:`deciles`).
        horizon: The window after the cut-off.

    Returns:
        One row a decile.
    """
    later: dict[float, Record] = {}
    for m in markets:
        if m.settled > cut + horizon:
            break
        add(later, Settled(m.market, m.settled, {w: f for w, f in m.flows.items()
                                                 if w in group}))  # fmt: skip
    rows = []
    for d in range(DECILES):
        means = [r.total / r.n for w, r in later.items() if group[w] == d]
        mean = statistics.fmean(means) if means else None
        positive = sum(x > 0 for x in means) / len(means) if means else None
        rows.append({"cutoff": cut.date().isoformat(), "decile": d + 1,
                     "wallets": sum(1 for g in group.values() if g == d),
                     "traded": len(means), "mean": mean, "positive": positive})  # fmt: skip
    return rows


def summary(values: Sequence[float]) -> dict[str, Any]:
    """The mean of ``values``, its standard error and its t-statistic.

    Args:
        values: The values, one a cluster.

    Returns:
        ``n``, ``mean``, ``se`` and ``t``. The standard error and t are None with fewer than 2.
    """
    n = len(values)
    mean = statistics.fmean(values) if values else None
    if n < 2:
        return {"n": n, "mean": mean, "se": None, "t": None}
    se = statistics.stdev(values) / math.sqrt(n)
    return {"n": n, "mean": mean, "se": se, "t": mean / se if se else None}


def by_decile(rows: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Each decile's mean return over the cut-offs, and the top less the bottom decile.

    Args:
        rows: The rows of :func:`persistence`.

    Returns:
        One line a decile, then one for the spread. Each cut-off is one observation.
    """
    out = []
    for d in range(1, DECILES + 1):
        got = [r["mean"] for r in rows if r["decile"] == d and r["mean"] is not None]
        out.append({"decile": d, **summary(got)})
    top = {r["cutoff"]: r["mean"] for r in rows if r["decile"] == DECILES}
    low = {r["cutoff"]: r["mean"] for r in rows if r["decile"] == 1}
    spread = [top[c] - low[c] for c in top if top[c] is not None and low.get(c) is not None]
    return [*out, {"decile": "top less bottom", **summary(spread)}]


def follower_price(contract: Contract, at: datetime, delay: timedelta | None,
                   leader: Trade) -> Trade | None:  # fmt: skip
    """The trade at which a follower of ``leader`` buys.

    Args:
        contract: The market.
        at: The leader's trade time.
        delay: None for the leader's own trade. Else the first trade after ``at + delay``.
        leader: The leader's trade.

    Returns:
        The trade, or None when the market has none after the delay.
    """
    if delay is None:
        return leader
    i = bisect.bisect_right(contract.times, at + delay)
    return contract.trades[i] if i < len(contract.trades) else None


def gain(side: str, trade: Trade, payout: float, fee: float) -> float:
    """A follower's return on each dollar paid for ``side`` at ``trade``'s price, after fees.

    Args:
        side: :data:`YES` or :data:`NO`.
        trade: The trade at which it buys.
        payout: What one yes contract paid.
        fee: The fee of one share.

    Returns:
        ``(won - price - fee) / (price + fee)``.
    """
    price = trade.side_price(side)
    won = payout if side == YES else 1.0 - payout
    return (won - price - fee) / (price + fee)


@dataclass
class Followed:
    """The wallets that each group follows, as known at a time.

    Attributes:
        records: Each wallet's record in the markets settled so far.
        groups: Each group's wallets, from the last ranking.
    """

    records: dict[float, Record]
    groups: dict[str, frozenset[float]]

    def rank(self, min_markets: int, top: int) -> None:
        """Rank the eligible wallets again into the groups.

        Args:
            min_markets: The fewest settled markets of an eligible wallet.
            top: The wallets in the ranked groups.
        """
        eligible = {w: r for w, r in self.records.items() if r.n >= min_markets}
        self.groups = {
            "top 20 by skill": skill_rank(eligible, top),
            "skilled, t at least 3": frozenset(
                w for w, r in eligible.items() if r.t() >= T_SKILLED
            ),  # fmt: skip
            "20 by hash": hashed_rank(eligible, top),
            "every eligible wallet": frozenset(eligible),
        }


def follow_gains(contracts: Sequence[Contract], fee_of: FeeOf, min_markets: int = MIN_MARKETS,
                 top: int = TOP, ranked_on: Sequence[Settled] | None = None
                 ) -> dict[tuple[str, str], dict[str, list[float]]]:  # fmt: skip
    """Each group's follower gains at each delay, by market.

    The trades and the settlements are read in time order. A wallet's group at a trade comes
    only from markets that settled by its time. Only a trade whose side's price is from
    :data:`LOW` to :data:`HIGH` is followed.

    Args:
        contracts: The settled contracts, each with all its trades.
        fee_of: The fee of one share of a contract, at a time and a price.
        min_markets: The fewest settled markets of an eligible wallet.
        top: The wallets in the ranked groups.
        ranked_on: The settled markets that rank the wallets, from :func:`settled_markets`.
            None ranks on ``contracts``. A wider set ranks across series (#3386).

    Returns:
        For each (group, delay), each market's list of gains.
    """
    done = [c for c in contracts if c.payout is not None and c.settled is not None]
    ranking = settled_markets(done) if ranked_on is None else ranked_on
    events = sorted([(m.settled, 0, i, -1) for i, m in enumerate(ranking)]
                    + [(t.time, 1, i, j) for i, c in enumerate(done)
                       for j, t in enumerate(c.trades) if t.wallet is not None])  # fmt: skip
    followed = Followed({}, {})
    found: dict[tuple[str, str], dict[str, list[float]]] = {}
    stale = False
    for _, kind, i, j in events:
        if kind == 0:
            add(followed.records, ranking[i])
            stale = True
            continue
        c = done[i]
        if stale:
            followed.rank(min_markets, top)
            stale = False
        leader = c.trades[j]
        side = YES if leader.yes_taker else NO
        if not LOW <= leader.side_price(side) <= HIGH:
            continue
        names = [g for g, ws in followed.groups.items() if leader.wallet in ws]
        add_gains(found, c, leader, names, fee_of)
    return found


def add_gains(found: dict[tuple[str, str], dict[str, list[float]]], contract: Contract,
              leader: Trade, names: Sequence[str], fee_of: FeeOf) -> None:  # fmt: skip
    """Add what a follower of one trade earns at each delay, for each group of its leader.

    Args:
        found: For each (group, delay), each market's list of gains, changed in place.
        contract: The settled market.
        leader: The trade that is followed.
        names: The leader's groups. With none, nothing is added.
        fee_of: The fee of one share of a contract, at a time and a price.
    """
    side = YES if leader.yes_taker else NO
    for label, delay in DELAYS if names else ():
        got = follower_price(contract, leader.time, delay, leader)
        if got is None:
            continue
        fee = fee_of(contract, got.time, got.side_price(side))
        g = gain(side, got, contract.payout or 0.0, fee)
        for name in names:
            found.setdefault((name, label), {}).setdefault(contract.market, []).append(g)


def gain_lines(found: Mapping[tuple[str, str], Mapping[str, list[float]]]
               ) -> list[dict[str, Any]]:  # fmt: skip
    """Each group's mean gain at each delay, clustered by market (#2144).

    Args:
        found: The gains of :func:`follow_gains`.

    Returns:
        One line a (group, delay): the trades, and the mean over markets of each market's
        mean gain, with its standard error and t.
    """
    out = []
    for (group, delay), markets in found.items():
        means = [statistics.fmean(v) for v in markets.values()]
        out.append({"experiment": "latency", "group": group, "delay": delay,
                    "trades": sum(len(v) for v in markets.values()), **summary(means)})  # fmt: skip
    return out
