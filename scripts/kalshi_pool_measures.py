"""The measures of the paper on ``kalshi-daily-fade-maker-yield-pool`` (#4021).

``scripts/kalshi_pool_study.py`` replays the pool's three members. It gives their runs and
their positions to these functions. Each function here reads only its arguments, so the tests
can check it without the local store.

All the markets of one release settle on one number. So the positions on one release are not
independent, in one member or across members. These functions report the pool by release.

A position's *points* are its profit over its member's bankroll on the day of the decision,
times 100. Every member runs at its full size in the pool, so its points add to the pool's.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from itertools import combinations
from typing import Any

import numpy as np

SERIES = {"PAYROLLS": "payrolls", "PROLLS": "payrolls", "CPI": "CPI", "FED": "Fed", "GDP": "GDP"}
BEST = (1, 3, 5)  # the counts of best releases that the concentration rows leave out


@dataclass(frozen=True)
class Stake:
    """One settled position of one member, sized against the member's bankroll.

    Attributes:
        member: The member's id.
        market: The market's id.
        side: The side bought.
        filled: The day of the decision, ``YYYY-MM-DD``.
        release: The day on which the market closes, ``YYYY-MM-DD``.
        quantity: The contracts, over the bankroll in dollars.
        points: The profit after fees, as a percentage of the bankroll.
        won: Whether the side paid.
    """

    member: str
    market: str
    side: str
    filled: str
    release: str
    quantity: float
    points: float
    won: bool

    @property
    def event(self) -> tuple[str, str]:
        """The series and the day of the release, which name the number that settles it."""
        return series_of(self.market), self.release


def series_of(market: str) -> str:
    """The economic series that a Kalshi market settles on.

    Args:
        market: The market's id.

    Returns:
        One of the values of :data:`SERIES`.

    Raises:
        ValueError: The id names none of the series.

    Examples:
        >>> series_of("KXPAYROLLS-26NOV-T50000"), series_of("CPI-21AUG-T0.4")
        ('payrolls', 'CPI')
    """
    head = market.split("-")[0].removeprefix("KX")
    if head not in SERIES:
        raise ValueError(f"no known series in the market {market}")
    return SERIES[head]


def stakes(member: str, positions: Sequence[Any], times: Sequence[str],
           returns: Sequence[float], capital: float) -> list[Stake]:  # fmt: skip
    """A member's settled positions, each over the member's bankroll at its decision.

    Args:
        member: The member's id.
        positions: The positions that ``gdp_stock_quarter_measures.Recorder`` kept.
        times: The end of each of the member's periods.
        returns: Its return in each period.
        capital: Its starting bankroll in dollars.

    Returns:
        The settled positions, in the order of their fills.
    """
    worth, value = {}, capital
    for t, r in zip(times, returns, strict=True):
        value *= 1 + r
        worth[t[:10]] = value  # the bankroll at 00:00 UTC, when the rule decides
    out = []
    for p in positions:
        if p.payout is None:
            continue
        day = p.decided.date().isoformat()
        bank = worth.get(day, capital)  # a decision before the first return
        out.append(Stake(member, p.market, p.side, day, p.closes.date().isoformat(),
                         p.quantity / bank, 100 * p.profit / bank, p.payout == 1.0))  # fmt: skip
    return out


def by_event(rows: Sequence[Stake]) -> dict[tuple[str, str], dict[str, float]]:
    """The points of each release, split by member.

    Args:
        rows: The positions of every member.

    Returns:
        Each release's points by member, in the order of the releases' days.
    """
    out: dict[tuple[str, str], dict[str, float]] = {}
    for s in sorted(rows, key=lambda s: (s.release, s.event)):
        parts = out.setdefault(s.event, {})
        parts[s.member] = parts.get(s.member, 0.0) + s.points
    return out


def evidence(points: Sequence[float]) -> dict[str, Any]:
    """What a set of releases shows, with the release as the unit.

    Args:
        points: Each release's points. There are at least two.

    Returns:
        The count, the releases that made money, the mean, its t-statistic, the total, and the
        total without the best releases (:data:`BEST`).
    """
    ordered = sorted(points, reverse=True)
    mean, sd = statistics.fmean(points), statistics.stdev(points)
    return {"releases": len(points), "made_money": sum(x > 0 for x in points), "mean": mean,
            "t": mean / sd * math.sqrt(len(points)) if sd else None, "total": sum(points),
            "without_best": {str(n): sum(ordered[n:]) for n in BEST}}  # fmt: skip


def overlap(rows: Sequence[Stake]) -> dict[str, Any]:
    """The markets that two members both held, and the contracts that cancel each other.

    One yes and one no contract of a market pay $1 together whatever happens. So a pair that
    two members hold is a sure payout, and it keeps only the difference of its costs.

    Args:
        rows: The positions of every member.

    Returns:
        The markets held, those that two or more members held, those held on opposite sides,
        the same counts by pair of members, and the share of all contracts that cancel.
    """
    held: dict[str, dict[str, Stake]] = {}
    for s in rows:
        held.setdefault(s.market, {})[s.member] = s
    shared = [d for d in held.values() if len(d) > 1]
    pairs = {}
    for a, b in combinations(sorted({s.member for s in rows}), 2):
        both = [d for d in held.values() if a in d and b in d]
        pairs[f"{a}|{b}"] = {"shared": len(both),
                             "opposite": sum(d[a].side != d[b].side for d in both)}  # fmt: skip
    cancelled = 0.0
    for d in shared:
        sides: dict[str, float] = {}
        for s in d.values():
            sides[s.side] = sides.get(s.side, 0.0) + s.quantity
        if len(sides) > 1:
            cancelled += 2 * min(sides.values())
    return {"markets": len(held), "shared": len(shared),
            "opposite": sum(len({s.side for s in d.values()}) > 1 for d in shared),
            "pairs": pairs,
            "cancelled": cancelled / sum(s.quantity for s in rows)}  # fmt: skip


def crossed(rows: Sequence[Stake], first: str, second: str) -> dict[str, Any]:
    """What two members' opposite positions do to the link between their results.

    Args:
        rows: The positions of every member.
        first: One member's id.
        second: The other's. The releases are the ones on which it has a position.

    Returns:
        The markets that the two hold on opposite sides, those that ``first`` bought on an
        earlier day, the releases, and the correlation of the two members' points by release,
        with those markets and without them.
    """
    held: dict[str, dict[str, Stake]] = {}
    for s in rows:
        held.setdefault(s.market, {})[s.member] = s
    against = {k: d for k, d in held.items()
               if first in d and second in d and d[first].side != d[second].side}  # fmt: skip
    events = list(by_event([s for s in rows if s.member == second]))

    def linked(kept: Sequence[Stake]) -> float:
        """The correlation of the two members' points over the releases.

        Args:
            kept: The positions to count.

        Returns:
            The correlation.
        """
        points = by_event(kept)
        pairs = [[points.get(e, {}).get(m, 0.0) for e in events] for m in (first, second)]
        return float(np.corrcoef(pairs)[0, 1])

    return {"opposite": len(against),
            "first_earlier": sum(d[first].filled < d[second].filled for d in against.values()),
            "releases": len(events), "correlation": linked(rows),
            "without_opposite": linked([s for s in rows if s.market not in against])}  # fmt: skip


def worse_fills(excess: np.ndarray, days: Sequence[str], rows: Sequence[Stake],
                cents: Mapping[str, float]) -> np.ndarray:  # fmt: skip
    """The pool's excess returns when each contract costs more than it did.

    The number of contracts stays the same, and the extra cost falls on the day after the
    decision, which is the day of the fill. So this needs no new replay.

    Args:
        excess: The pool's return over the bills in each period.
        days: The day on which each period ends, ``YYYY-MM-DD``, in order.
        rows: The positions of every member.
        cents: The extra cost of each contract in cents, by member. A member not in it pays
            what it paid.

    Returns:
        The excess returns after the extra cost.
    """
    out = np.array(excess, dtype=float)
    index = np.array(days)
    for s in rows:
        k = int(np.searchsorted(index, s.filled, side="right"))
        if k < len(out):
            out[k] -= s.quantity * cents.get(s.member, 0.0) / 100
    return out
