"""The Polymarket part of the paper on OpenSkill ratings of trader skill (#3709).

The setup is that of ``papers/polymarket-wallet-wide-ranking``. It has the same six series,
cut-offs, outcome and run time. At each cut-off, three scores rank the wallets: the
t-statistic of their returns, an OpenSkill rating and a shrunk mean
(:mod:`skill_rating_measures`). Then each ranking's deciles are measured on the next 30 days
of the daily Bitcoin markets, as in the earlier papers.

**The game.** Each wallet plays one game in each settled market that it traded. Its side is
the side on which it paid more dollars, and its price is its dollar-weighted mean price on
that side. Its opponent is that price (:func:`skill_rating_measures.opponent_mu`). It wins when
its side won. Each game is rated when its market settles.
"""

from __future__ import annotations

import heapq
import sys
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import skill_rating_measures as sm  # noqa: E402
import wallet_copy_measures as wm  # noqa: E402
from labinacan.progress import Progress  # noqa: E402

from open_familyoffice.betting.event_contracts import NO, YES, Contract  # noqa: E402
from open_familyoffice.strategies.polymarket.wallet_book import (  # noqa: E402
    HIGH,
    LOW,
    MIN_MARKETS,
    TOP,
    Record,
)

Game = tuple[float, float, bool | None]  # (return per dollar, price, won); None: paid half
Point = tuple[Any, float, float]  # a calibration point: (cluster, edge, excess win)
FOLLOWED = "top 20 by OpenSkill"  # the follower's group of leaders
# The rankings of the persistence test: (name, score, same wallets as the t-statistic).
RANKINGS = (("t-statistic, same wallets", "t", True),
            ("OpenSkill, same wallets", "openskill", True),
            ("shrunk mean, same wallets", "shrunk", True),
            ("t-statistic, every wallet", "t", False),
            ("OpenSkill, every wallet", "openskill", False),
            ("shrunk mean, every wallet", "shrunk", False))  # fmt: skip


@dataclass(frozen=True)
class Played:
    """One settled market's games.

    Attributes:
        market: Its id.
        series: Its series.
        settled: When it settled.
        games: Each wallet's game.
        both: The wallets that paid dollars on both sides.
    """

    market: str
    series: str
    settled: datetime
    games: dict[float, Game]
    both: int


def games_of(contract: Contract) -> Played | None:
    """The games of one market, or None when it hasn't settled.

    A market that paid half has no winner. Its returns still count, but it is no game.

    Args:
        contract: The market, with all its trades.

    Returns:
        The games. A trade with no wallet is skipped.
    """
    if contract.payout is None or contract.settled is None:
        return None
    sums: dict[float, list[float]] = {}  # dollars and shares on yes, then on no, and profit
    for t in contract.trades:
        if t.wallet is None:
            continue
        side = YES if t.yes_taker else NO
        price = t.side_price(side)
        won = contract.payout if side == YES else 1.0 - contract.payout
        s = sums.setdefault(t.wallet, [0.0, 0.0, 0.0, 0.0, 0.0])
        at = 0 if side == YES else 2
        s[at] += t.size * price
        s[at + 1] += t.size
        s[4] += t.size * (won - price)
    games: dict[float, Game] = {}
    for w, (dy, qy, dn, qn, profit) in sums.items():
        if dy + dn <= 0:
            continue
        yes = dy >= dn
        dollars, shares = (dy, qy) if yes else (dn, qn)
        won = None if contract.payout == 0.5 else (contract.payout > 0.5) == yes
        games[w] = (profit / (dy + dn), dollars / shares, won)
    both = sum(1 for s in sums.values() if s[0] > 0 and s[2] > 0)
    return Played(contract.market, contract.series, contract.settled, games, both)


def played_markets(contracts: Iterable[Contract]) -> list[Played]:
    """The settled markets' games, in the order that they settled.

    Args:
        contracts: The contracts.

    Returns:
        The games of each settled market.
    """
    found = [p for c in contracts if (p := games_of(c)) is not None]
    return sorted(found, key=lambda p: (p.settled, p.market))


@dataclass
class Scores:
    """Each wallet's three scores, from the markets read so far.

    Attributes:
        records: Each wallet's returns, for the t-statistic.
        rated: Each wallet's OpenSkill rating.
        shrunk: Each wallet's shrunk mean.
    """

    records: dict[float, Record]
    rated: sm.Rated
    shrunk: sm.Shrunk

    @classmethod
    def empty(cls) -> Scores:
        """No market read yet.

        Returns:
            The empty scores.
        """
        return cls({}, sm.Rated(), sm.Shrunk())

    def add(self, market: Played) -> None:
        """Read one settled market.

        Args:
            market: Its games.
        """
        when = market.settled.timestamp()
        for w, (r, p, won) in market.games.items():
            self.records.setdefault(w, Record()).add(r)
            if won is not None:
                self.rated.play(w, p, won)
            self.shrunk.add(w, r, when)

    def of(self, kind: str, wallets: Iterable[float], when: datetime) -> dict[float, float]:
        """One score of each wallet.

        Args:
            kind: ``t``, ``openskill`` or ``shrunk``.
            wallets: The wallets.
            when: The time of the score, for the shrunk mean.

        Returns:
            Each wallet's score.
        """
        if kind == "t":
            return {w: self.records[w].t() for w in wallets}
        if kind == "openskill":
            return {w: self.rated.score(w) for w in wallets}
        at = when.timestamp()
        return {w: self.shrunk.score(w, at) for w in wallets}


def persistence(narrow: Sequence[wm.Settled], wide: Sequence[Played], cutoffs: Sequence[datetime],
                min_markets: int = MIN_MARKETS, rankings: Sequence[tuple[str, str, bool]] = RANKINGS
                ) -> tuple[dict[str, list[dict[str, Any]]], list[Point]]:  # fmt: skip
    """Each ranking's deciles at each cut-off, and the points of the calibration slope.

    Args:
        narrow: The settled markets of the outcome
            (:func:`wallet_copy_measures.settled_markets`).
        wide: The games of every series, the outcome's series included, in settlement order.
        cutoffs: The cut-offs, in order.
        min_markets: The fewest settled outcome markets of a wallet in a same-wallets ranking.
            An every-wallet ranking of the t-statistic needs as many in any series. One of the
            other scores needs one.
        rankings: ``(name, score, same wallets)`` of each ranking.

    Returns:
        The rows of :func:`wallet_copy_measures.window_rows` of each ranking. Then, for each
        rated wallet's game in an outcome market of the next window: its market's settlement,
        the rating's chance of a win less the price, and the result less the price.
    """
    scores = Scores.empty()
    own: dict[float, int] = {}
    rows: dict[str, list[dict[str, Any]]] = {name: [] for name, _, _ in rankings}
    points: list[tuple[Any, float, float]] = []
    names = {m.market for m in narrow}
    later = [p for p in wide if p.market in names]
    # k, j and i walk the outcome markets, the ranking markets and the outcome games. Each
    # stops at the cut-off, so a score reads only the markets that settled by then.
    k = j = i = 0
    progress = Progress("cut-offs ranked", len(cutoffs))
    for cut in cutoffs:
        progress.step()
        while k < len(narrow) and narrow[k].settled <= cut:
            for w in narrow[k].flows:
                own[w] = own.get(w, 0) + 1
            k += 1
        while j < len(wide) and wide[j].settled <= cut:
            scores.add(wide[j])
            j += 1
        while i < len(later) and later[i].settled <= cut:
            i += 1
        # Each ranking sorts its own pool of wallets into deciles, and measures the window.
        for name, kind, same in rankings:
            pool = eligible(scores, own, kind, same, min_markets)
            if len(pool) < wm.DECILES:
                continue
            group = wm.deciles_of(scores.of(kind, pool, cut))
            rows[name] += wm.window_rows(narrow[k:], cut, group)
        points += calibration(later[i:], scores.rated, cut)
    return rows, points


def eligible(scores: Scores, own: Mapping[float, int], kind: str, same: bool,
             min_markets: int) -> list[float]:  # fmt: skip
    """The wallets that a ranking sorts at a cut-off.

    Args:
        scores: The scores so far.
        own: Each wallet's settled markets in the outcome's series.
        kind: ``t``, ``openskill`` or ``shrunk``.
        same: Whether the wallets are those of the t-statistic on the outcome's series.
        min_markets: The fewest settled markets of an eligible wallet.

    Returns:
        The wallets.
    """
    if same:
        return [w for w, n in own.items() if n >= min_markets and w in scores.records]
    least = min_markets if kind == "t" else 1
    return [w for w, r in scores.records.items() if r.n >= least]


def calibration(later: Sequence[Played], rated: sm.Rated, cut: datetime,
                horizon: Any = wm.HORIZON) -> list[tuple[Any, float, float]]:  # fmt: skip
    """The calibration points of one window: each rated wallet's games after the cut-off.

    Args:
        later: The outcome markets' games after ``cut``, in order.
        rated: The ratings at ``cut``.
        cut: The cut-off.
        horizon: The window.

    Returns:
        ``(settlement, chance - price, won - price)`` of each game of a wallet with a rating.
    """
    out = []
    for m in later:
        if m.settled > cut + horizon:
            break
        for w, (_, p, won) in m.games.items():
            if w in rated.ratings and won is not None:
                mu, sigma = rated.ratings[w]
                q = min(max(p, sm.CLIP), 1.0 - sm.CLIP)
                out.append((m.settled, sm.win_chance(mu, sigma, p) - q, float(won) - q))
    return out


def follow_rated(contracts: Sequence[Contract], wide: Sequence[Played], fee_of: wm.FeeOf,
                 top: int = TOP) -> dict[tuple[str, str], dict[str, list[float]]]:  # fmt: skip
    """A follower's gains after the top wallets by OpenSkill, at each delay, by market.

    The trades and the settlements are read in time order. The top wallets at a trade come
    only from markets that settled by its time. A wallet whose rating did not change keeps
    its score. So the new top is the best of the old top and the wallets just rated.

    Args:
        contracts: The outcome series' contracts, each with all its trades.
        wide: The games that rank the wallets, in settlement order.
        fee_of: The fee of one share of a contract, at a time and a price.
        top: The wallets followed.

    Returns:
        For each (group, delay), each market's list of gains.
    """
    done = [c for c in contracts if c.payout is not None and c.settled is not None]
    events = sorted([(m.settled, 0, i, -1) for i, m in enumerate(wide)]
                    + [(t.time, 1, i, j) for i, c in enumerate(done)
                       for j, t in enumerate(c.trades) if t.wallet is not None])  # fmt: skip
    rated = sm.Rated()
    best: list[float] = []
    changed: set[float] = set()
    found: dict[tuple[str, str], dict[str, list[float]]] = {}
    progress = Progress("trades and settlements read", len(events))
    for _, kind, i, j in events:
        progress.step()
        if kind == 0:
            for w, (_, p, won) in wide[i].games.items():
                if won is not None:
                    rated.play(w, p, won)
                    changed.add(w)
            continue
        if changed:
            pool = set(best) | changed
            best = heapq.nlargest(top, pool, key=lambda w: (rated.score(w), -w))
            changed = set()
        c = done[i]
        leader = c.trades[j]
        side = YES if leader.yes_taker else NO
        if leader.wallet in best and LOW <= leader.side_price(side) <= HIGH:
            wm.add_gains(found, c, leader, [FOLLOWED], fee_of)
    return found


def lines(contracts: Sequence[Contract], others: Sequence[Contract],
          cutoffs: Sequence[datetime], fee_of: wm.FeeOf) -> list[dict[str, Any]]:  # fmt: skip
    """The Polymarket lines of the results.

    Args:
        contracts: The daily Bitcoin series' contracts.
        others: The other series' contracts.
        cutoffs: The cut-offs of the persistence test.
        fee_of: The fee of one share of a contract, at a time and a price.

    Returns:
        The lines: each ranking's deciles and spreads, the paired spread differences, the
        calibration slope, the follower's gains and the sample.
    """
    narrow = wm.settled_markets(contracts)
    wide = played_markets([*contracts, *others])
    rows, points = persistence(narrow, wide, cutoffs)
    out: list[dict[str, Any]] = []
    spread = {}
    for name, found in rows.items():
        out.append({"part": "polymarket", "experiment": "deciles", "ranking": name,
                    "rows": wm.by_decile(found)})  # fmt: skip
        spread[name] = sm.spreads(found, wm.DECILES)
    for base in ("t-statistic, same wallets", "t-statistic, every wallet"):
        scope = base.split(", ")[1]
        for name in (f"OpenSkill, {scope}", f"shrunk mean, {scope}"):
            out.append({"part": "polymarket", "experiment": "paired", "ranking": name,
                        "against": base, **sm.paired(spread[name], spread[base])})  # fmt: skip
    out.append({"part": "polymarket", "experiment": "calibration", **sm.slope(points)})
    found = follow_rated(contracts, wide, fee_of)
    out += [{**x, "part": "polymarket", "ranking": "OpenSkill, every wallet"}
            for x in wm.gain_lines(found)]  # fmt: skip
    games = sum(len(p.games) for p in wide)
    out.append({"part": "polymarket", "experiment": "sample", "markets": len(wide),
                "games": games, "both sides": sum(p.both for p in wide),
                "wallets": len({w for p in wide for w in p.games}),
                "cutoffs": len(cutoffs)})  # fmt: skip
    return out
