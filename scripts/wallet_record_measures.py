"""Rank Polymarket wallets on their records as arrays, with two skills (#3539).

``wallet_copy_measures`` keeps one object for each settled market. The whole records of some
thousand wallets have millions of markets, so here a :class:`Log` holds them as arrays. It has
one row for each wallet and market, in the order that the results were known.

Each skill is a t-statistic over a wallet's markets, so it is clustered by market:

- :data:`EQUAL` is the skill of ``wallet_book``. It is the mean of the returns per dollar over
  its standard error, with each market counted once.
- :data:`STAKE` is the pooled return over its standard error. The pooled return is a ratio of two
  sums, all the profit over all the dollars. So each market counts by its stake.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, fields
from datetime import datetime
from typing import Any

import numpy as np
import wallet_copy_measures as wm

from open_familyoffice.betting.event_contracts import NO, YES, Contract
from open_familyoffice.strategies.polymarket.wallet_book import HIGH, LOW, TOP, Record, hashed_rank

EQUAL, STAKE = "equal", "stake"  # the two skills
MOST = 1e8  # the most dollars that a wallet can have paid in one market
LOSS = 1.05  # the largest loss per dollar paid: all of it, and 5% for fees and rounding
Skills = dict[float, float]  # each eligible wallet's skill
Array = np.ndarray[Any, Any]


@dataclass(frozen=True)
class Log:
    """Each wallet's result in each market, in the order that the results were known.

    Attributes:
        known: When each result was known, in seconds since 1970.
        wallet: The wallet's id.
        profit: Its profit in the market, in dollars, before fees.
        dollars: The dollars that it paid there, above 0.
        crypto: Whether the market is on a crypto asset.
        market: The market's id.
    """

    known: Array
    wallet: Array
    profit: Array
    dollars: Array
    crypto: Array
    market: Array

    def where(self, keep: Array) -> Log:
        """The rows of a mask, in the same order.

        Args:
            keep: True for each row to keep.

        Returns:
            The log.
        """
        return Log(*(getattr(self, f.name)[keep] for f in fields(self)))


def log_of(rows: Array) -> Log:
    """A log from a table of its six fields, with the rows put in the order of ``known``.

    Args:
        rows: One row a wallet and market, with the columns in the order of the fields.

    Returns:
        The log. Rows known at one time keep their order.
    """
    table = np.asarray(rows, dtype=float).reshape(-1, len(fields(Log)))
    table = table[np.argsort(table[:, 0], kind="stable")]
    return Log(*table.T)


def settled_log(markets: Iterable[wm.Settled]) -> Log:
    """The log of settled markets (``wallet_copy_measures.settled_markets``).

    Args:
        markets: The settled markets.

    Returns:
        The log. Each market's id is its place in ``markets``, and each is marked as crypto.
    """
    return log_of(np.array([(m.settled.timestamp(), w, p, d, 1.0, i)
                            for i, m in enumerate(markets)
                            for w, (p, d) in m.flows.items()]))  # fmt: skip


def merged(bars: Iterable[tuple[float, Mapping[str, float]]], wallet: float, least: float
           ) -> list[tuple[float, float, float, float, float, float]]:  # fmt: skip
    """One wallet's rows of a log, from the bars of ``polymarket-wallet-positions``.

    A wallet can hold both outcomes of a market, in two positions. They make one row, known
    when the later one was final. The entry fees are added back, so the profit is before fees.

    Args:
        bars: Each position's time and values, in time order.
        wallet: The wallet's id.
        least: The fewest dollars of a row. A smaller row is dust, with no useful return.

    Returns:
        The rows, with the fields of :class:`Log` in order.
    """
    last: dict[tuple[float, float], tuple[float, Mapping[str, float]]] = {}
    for when, v in bars:  # a position that was traded again has a later bar, with its sums
        last[(v["market"], v["outcome"])] = (when, v)
    found: dict[float, list[float]] = {}
    for (market, _), (when, v) in last.items():
        row = found.setdefault(market, [when, 0.0, 0.0, 0.0])
        row[0] = max(row[0], when)
        row[1] += v["profit"] + v["fees"]
        row[2] += v["cost"]
        row[3] = max(row[3], v["crypto"])
    return [(when, wallet, profit, dollars, crypto, market)
            for market, (when, profit, dollars, crypto) in found.items()
            if dollars >= least]  # fmt: skip


def possible(log: Log, most: float = MOST, loss: float = LOSS) -> Log:
    """The rows that a wallet which buys contracts can have.

    A contract costs at most what it can lose. So a loss far above the dollars paid is an error
    of the source, or a position that the wallet did not only buy.

    Args:
        log: The log.
        most: The most dollars paid in one market.
        loss: The largest loss, as a share of the dollars paid.

    Returns:
        The log without the other rows.
    """
    return log.where((log.dollars <= most) & (log.profit >= -loss * log.dollars))


class Sums:
    """Each wallet's sums over its markets known so far, for both skills.

    The log is read forward only, so a ranking at each of many times reads each row once.
    """

    def __init__(self, log: Log) -> None:
        """Start before the first row.

        Args:
            log: The log.
        """
        self.log = log
        self.wallets, self.place = np.unique(log.wallet, return_inverse=True)
        self.read = 0
        r, p, d = log.profit / log.dollars, log.profit, log.dollars
        self.terms = (np.ones_like(r), r, r * r, p, d, p * p, p * d, d * d)
        self.sums = [np.zeros(len(self.wallets)) for _ in self.terms]

    def upto(self, at: datetime) -> None:
        """Add the rows known by ``at``.

        Args:
            at: The time, not before that of the last call.
        """
        end = int(np.searchsorted(self.log.known, at.timestamp(), side="right"))
        rows = slice(self.read, end)
        for total, term in zip(self.sums, self.terms, strict=True):
            total += np.bincount(self.place[rows], term[rows], minlength=len(total))
        self.read = max(self.read, end)

    def counts(self) -> dict[float, int]:
        """Each wallet's markets known so far.

        Returns:
            The counts, without the wallets that have none.
        """
        n = self.sums[0]
        return {float(w): int(k) for w, k in zip(self.wallets, n, strict=True) if k}

    def skills(self, kind: str, min_markets: int) -> Skills:
        """The skill of each wallet with enough markets.

        Args:
            kind: :data:`EQUAL` or :data:`STAKE`.
            min_markets: The fewest markets, 2 or more.

        Returns:
            The skills. With no spread across the markets, a skill is infinite with the sign of
            the mean, or 0 for a mean of 0, as in ``wallet_book.Record.t``.
        """
        enough = self.sums[0] >= min_markets
        n, r, rr, p, d, pp, pd, dd = (s[enough] for s in self.sums)
        if kind == EQUAL:
            mean = r / n
            spread = np.maximum(rr - n * mean * mean, 0.0) / (n - 1) / n
        else:
            mean = p / d
            left = np.maximum(pp - 2 * mean * pd + mean * mean * dd, 0.0)
            spread = left * n / (n - 1) / (d * d)
        with np.errstate(divide="ignore", invalid="ignore"):
            t = np.where(spread > 0, mean / np.sqrt(spread), np.copysign(math.inf, mean))
        t = np.where((spread == 0) & (mean == 0), 0.0, t)
        return dict(zip(self.wallets[enough].tolist(), t.tolist(), strict=True))


def persistence(markets: Sequence[wm.Settled], cutoffs: Sequence[datetime], log: Log,
                kind: str, min_markets: int,
                pool: Callable[[datetime], set[float]] | None = None
                ) -> list[dict[str, Any]]:  # fmt: skip
    """``wallet_copy_measures.persistence`` with the ranking from a log.

    Args:
        markets: The settled markets of the outcome, in order.
        cutoffs: The cut-offs, in order.
        log: The wallets' results that rank them.
        kind: The skill.
        min_markets: The fewest markets of a ranked wallet in ``log``.
        pool: Gives the wallets to rank at a cut-off. None ranks every one with enough markets.

    Returns:
        One row a cut-off and decile (``wallet_copy_measures.window_rows``). A cut-off with
        fewer ranked wallets than deciles has none.
    """
    sums, rows = Sums(log), []
    for cut in cutoffs:
        sums.upto(cut)
        skills = sums.skills(kind, min_markets)
        if pool is not None:
            among = pool(cut)
            skills = {w: t for w, t in skills.items() if w in among}
        if len(skills) >= wm.DECILES:
            after = [m for m in markets if m.settled > cut]
            rows += wm.window_rows(after, cut, wm.deciles_of(skills))
    return rows


def pool_of(log: Log, min_markets: int, cutoffs: Sequence[datetime]
            ) -> Callable[[datetime], set[float]]:  # fmt: skip
    """The wallets with enough markets in a log, at each cut-off.

    Args:
        log: The log.
        min_markets: The fewest markets.
        cutoffs: The cut-offs, in order.

    Returns:
        Gives the wallets at one of the cut-offs.
    """
    sums, found = Sums(log), {}
    for cut in cutoffs:
        sums.upto(cut)
        found[cut] = {w for w, n in sums.counts().items() if n >= min_markets}
    return found.__getitem__


def spreads(rows: Sequence[Mapping[str, Any]]) -> dict[str, float]:
    """The top decile's return less the bottom one's, at each cut-off.

    Args:
        rows: The rows of :func:`persistence`.

    Returns:
        The spread by cut-off, for each cut-off where both deciles traded.
    """
    by = {(r["cutoff"], r["decile"]): r["mean"] for r in rows}
    return {c: by[(c, wm.DECILES)] - by[(c, 1)] for c in dict.fromkeys(c for c, _ in by)
            if by[(c, wm.DECILES)] is not None and by[(c, 1)] is not None}  # fmt: skip


def paired(one: Sequence[Mapping[str, Any]], other: Sequence[Mapping[str, Any]]
           ) -> dict[str, Any]:  # fmt: skip
    """How much one ranking's spread is above another's, over the cut-offs that both have.

    Args:
        one: The first ranking's rows.
        other: The second ranking's rows.

    Returns:
        The mean difference, its standard error and t (``wallet_copy_measures.summary``).
    """
    a, b = spreads(one), spreads(other)
    return wm.summary([a[c] - b[c] for c in a if c in b])


def stayed(rows: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Each decile's share of wallets that traded in the next window, over every cut-off.

    Args:
        rows: The rows of :func:`persistence`.

    Returns:
        One line a decile: the wallets, those that traded, and the share.
    """
    out = []
    for d in range(1, wm.DECILES + 1):
        mine = [r for r in rows if r["decile"] == d]
        wallets, traded = sum(r["wallets"] for r in mine), sum(r["traded"] for r in mine)
        out.append({"decile": d, "wallets": wallets, "traded": traded,
                    "share": traded / wallets if wallets else None})  # fmt: skip
    return out


def halves(log: Log, split: datetime, kind: str, min_markets: int,
           least: float = wm.T_SKILLED) -> dict[str, Any]:  # fmt: skip
    """How often a wallet that is skilled before a date is skilled after it.

    Args:
        log: The log.
        split: The date.
        kind: The skill.
        min_markets: The fewest markets of a ranked wallet, on each side of the date.
        least: The least skill of a skilled wallet.

    Returns:
        The ranked and the skilled wallets before the date. Of the skilled ones, those that
        are ranked after it and those that are skilled after it. Also the same for every
        wallet ranked before it, for comparison.
    """
    late = log.known > split.timestamp()
    tables = []
    for part in (log.where(~late), log.where(late)):
        sums = Sums(part)
        if len(part.known):
            sums.upto(datetime.fromtimestamp(float(part.known[-1]), split.tzinfo))
        tables.append(sums.skills(kind, min_markets))
    before, after = tables
    skilled = {w for w, t in before.items() if t >= least}
    again = {w for w, t in after.items() if t >= least}
    return {"split": split.date().isoformat(), "skill": kind, "ranked": len(before),
            "skilled": len(skilled), "skilled, ranked after": len(skilled & after.keys()),
            "skilled, skilled after": len(skilled & again),
            "ranked, ranked after": len(before.keys() & after.keys()),
            "ranked, skilled after": len(before.keys() & again)}  # fmt: skip


def groups(skills: Skills, top: int = TOP) -> dict[str, frozenset[float]]:
    """The groups of leaders that ``wallet_copy_measures.Followed`` follows, from skills.

    Args:
        skills: Each eligible wallet's skill.
        top: The wallets in the ranked groups.

    Returns:
        Each group's wallets.
    """
    best = sorted((w for w, t in skills.items() if t > 0), key=lambda w: (-skills[w], w))
    return {
        "top 20 by skill": frozenset(best[:top]),
        "skilled, t at least 3": frozenset(w for w, t in skills.items() if t >= wm.T_SKILLED),
        "20 by hash": hashed_rank(dict.fromkeys(skills, Record()), top),
        "every eligible wallet": frozenset(skills),
    }


def follow(contracts: Sequence[Contract], fee_of: wm.FeeOf, log: Log, kind: str,
           min_markets: int, pool: Log | None = None, top: int = TOP
           ) -> dict[tuple[str, str], dict[str, list[float]]]:  # fmt: skip
    """Each group's follower gains at each delay, with the groups ranked once a day.

    ``wallet_copy_measures.follow_gains`` ranks again after each settlement. With every market
    that would be millions of rankings. So here each day's groups come from the results known
    at its start, 00:00 UTC.

    Args:
        contracts: The contracts of the outcome, each with all its trades.
        fee_of: The fee of one share of a contract, at a time and a price.
        log: The wallets' results that rank them.
        kind: The skill.
        min_markets: The fewest markets of a ranked wallet.
        pool: A ranked wallet must also have ``min_markets`` results in this log. None adds
            no such rule.
        top: The wallets in the ranked groups.

    Returns:
        For each (group, delay), each market's list of gains.
    """
    done = [c for c in contracts if c.payout is not None and c.settled is not None]
    days = sorted({t.time.date() for c in done for t in c.trades})
    sums, among = Sums(log), Sums(pool) if pool is not None else None
    of: dict[Any, dict[str, frozenset[float]]] = {}
    # Rank every day first, so that the log is read forward once. A trade then only looks up
    # its day, and never sees a result from later in that day.
    for day in days:
        start = datetime(day.year, day.month, day.day, tzinfo=done[0].opened.tzinfo)
        sums.upto(start)
        skills = sums.skills(kind, min_markets)
        if among is not None:
            among.upto(start)
            n = among.counts()
            skills = {w: t for w, t in skills.items() if n.get(w, 0) >= min_markets}
        of[day] = groups(skills, top)
    found: dict[tuple[str, str], dict[str, list[float]]] = {}
    for c in done:
        for t in c.trades:
            if LOW <= t.side_price(YES if t.yes_taker else NO) <= HIGH:
                names = [g for g, ws in of[t.time.date()].items() if t.wallet in ws]
                wm.add_gains(found, c, t, names, fee_of)
    return found
