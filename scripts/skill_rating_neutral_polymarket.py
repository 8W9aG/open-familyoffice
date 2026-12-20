"""The Polymarket test of the second rating design (#3761).

The setup is that of :mod:`skill_rating_polymarket`: the same six series, the same 21
cut-offs, the same wallets and the same outcome in the next 30 days of the daily Bitcoin
markets. Here each rating variant of :data:`skill_rating_simulation.VARIANTS` ranks the wallets
by the neutral score within bands of price (:func:`skill_rating_neutral.banded`). The games of
one wallet that settle at the same moment make one group.

The prior sigma and rho of the fitted variants are fitted on the games that settled before the
first cut-off, so no score reads a later result.
"""

from __future__ import annotations

import heapq
import sys
from collections.abc import Iterable, Mapping, Sequence
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import skill_rating_measures as sm  # noqa: E402
import skill_rating_neutral as sn  # noqa: E402
import skill_rating_simulation as ss  # noqa: E402
import wallet_copy_measures as wm  # noqa: E402
from labinacan.progress import Progress  # noqa: E402
from skill_rating_polymarket import Played, Point, played_markets  # noqa: E402

from open_familyoffice.event_contracts import NO, YES, Contract  # noqa: E402
from open_familyoffice.strategies.polymarket.wallet_book import (  # noqa: E402
    HIGH,
    LOW,
    MIN_MARKETS,
    TOP,
    Record,
)

Groups = list[tuple[datetime, dict[float, list[tuple[float, bool]]]]]  # (settled, wallet games)
T_SAME = "t-statistic, same wallets"  # the ranking that each variant is paired with
PRIMARY = ss.VARIANTS[1][0]  # R1, which the plan fixed as the primary variant


def groups_of(wide: Sequence[Played]) -> Groups:
    """Each wallet's games that settled at the same moment, in time order.

    A market that paid half is no game, so it is left out.

    Args:
        wide: The games of every series, in settlement order.

    Returns:
        For each moment, each wallet's ``(price, won)`` games.
    """
    out: Groups = []
    for m in wide:
        if not out or out[-1][0] != m.settled:
            out.append((m.settled, {}))
        for w, (_, p, won) in m.games.items():
            if won is not None:
                out[-1][1].setdefault(w, []).append((p, won))
    return out


def history(groups: Groups, cut: datetime) -> list[list[list[tuple[float, bool]]]]:
    """Each wallet's groups of games that settled by ``cut``, for the fits.

    Args:
        groups: The groups of :func:`groups_of`.
        cut: The last moment that the fit may read.

    Returns:
        Each wallet's groups.
    """
    by: dict[float, list[list[tuple[float, bool]]]] = {}
    for when, games in groups:
        if when > cut:
            break
        for w, g in games.items():
            by.setdefault(w, []).append(g)
    return list(by.values())


def ratings(groups: Groups, first: datetime) -> tuple[dict[str, sn.Grouped], dict[str, Any]]:
    """The empty rating of each variant, with its prior fitted before the first cut-off.

    Args:
        groups: The groups of :func:`groups_of`.
        first: The first cut-off.

    Returns:
        Each variant's rating, and each variant's fit.
    """
    past = history(groups, first)
    out, fits = {}, {}
    for name, rule, grouped, fit in ss.VARIANTS:
        out[name], fits[name] = ss.rating_of(rule, grouped, fit, past)
    return out, fits


def rank(rated: sn.Grouped, pool: Iterable[float]) -> dict[float, int]:
    """Each wallet's decile of the neutral score, ranked within bands of its mean price.

    A wallet with no game, because each of its markets paid half, is in the middle band with
    the prior's score.

    Args:
        rated: The rating.
        pool: The wallets.

    Returns:
        Each wallet's decile, from 0.
    """
    pool = list(pool)
    z = {w: rated.neutral(w) for w in pool}
    bands = {w: rated.band(w) if w in rated.prices else sn.BANDS // 2 for w in pool}
    return wm.deciles_of(sn.banded(z, bands))


def persistence(narrow: Sequence[wm.Settled], wide: Sequence[Played], cutoffs: Sequence[datetime],
                min_markets: int = MIN_MARKETS
                ) -> tuple[dict[str, list[dict[str, Any]]], dict[str, list[Point]],
                           dict[str, Any]]:  # fmt: skip
    """Each variant's deciles at each cut-off, and the points of its calibration slope.

    Args:
        narrow: The settled markets of the outcome
            (:func:`wallet_copy_measures.settled_markets`).
        wide: The games of every series, in settlement order.
        cutoffs: The cut-offs, in order.
        min_markets: The fewest settled outcome markets of a ranked wallet.

    Returns:
        The rows of :func:`wallet_copy_measures.window_rows` of each ranking, the t-statistic's
        first. Then each variant's calibration points, as in
        :func:`skill_rating_polymarket.calibration`. Then each variant's fit.
    """
    groups = groups_of(wide)
    rated, fits = ratings(groups, cutoffs[0])
    records: dict[float, Record] = {}
    own: dict[float, int] = {}
    rows: dict[str, list[dict[str, Any]]] = {T_SAME: [], **{n: [] for n in rated}}
    points: dict[str, list[Point]] = {n: [] for n in rated}
    names = {m.market for m in narrow}
    later = [p for p in wide if p.market in names]
    k = j = g = i = 0
    progress = Progress("cut-offs ranked", len(cutoffs))
    for cut in cutoffs:
        progress.step()
        while k < len(narrow) and narrow[k].settled <= cut:
            for w in narrow[k].flows:
                own[w] = own.get(w, 0) + 1
            k += 1
        while j < len(wide) and wide[j].settled <= cut:
            for w, (r, _, _) in wide[j].games.items():
                records.setdefault(w, Record()).add(r)
            j += 1
        g = play_until(groups, g, cut, rated.values())
        while i < len(later) and later[i].settled <= cut:
            i += 1
        # The calibration reads every cut-off, as in the paper's first design, so the windows
        # are the same even where too few wallets are ranked.
        for name, r in rated.items():
            points[name] += calibration(later[i:], r, cut)
        pool = [w for w, n in own.items() if n >= min_markets and w in records]
        if len(pool) < wm.DECILES:
            continue
        window = narrow[k:]
        t = wm.deciles_of({w: records[w].t() for w in pool})
        rows[T_SAME] += wm.window_rows(window, cut, t)
        for name, r in rated.items():
            rows[name] += wm.window_rows(window, cut, rank(r, pool))
    return rows, points, fits


def play_until(groups: Groups, start: int, cut: datetime, rated: Iterable[sn.Grouped]) -> int:
    """Rate the groups from ``start`` that settled by ``cut``, in each rating.

    Args:
        groups: The groups of :func:`groups_of`.
        start: The first group not yet rated.
        cut: The cut-off.
        rated: The ratings, changed in place.

    Returns:
        The first group not yet rated after this.
    """
    rated = list(rated)
    while start < len(groups) and groups[start][0] <= cut:
        for w, games in groups[start][1].items():
            for r in rated:
                r.play(w, games)
        start += 1
    return start


def calibration(later: Sequence[Played], rated: sn.Grouped, cut: datetime,
                horizon: Any = wm.HORIZON) -> list[Point]:  # fmt: skip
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
                q = min(max(p, sm.CLIP), 1.0 - sm.CLIP)
                out.append((m.settled, rated.chance(w, p) - q, float(won) - q))
    return out


class Leaders:
    """The top wallets by the neutral score ranked within bands, kept as games are rated.

    A wallet's share within its band is ``1 - r / (n - 1)``, where ``r`` is its place from the
    top of the band and ``n`` the band's wallets. So the top wallets overall are among the top
    ``top`` wallets of each band. Each band keeps those, and only the wallets just rated can
    change them.

    Attributes:
        rated: The rating.
        top: The wallets followed.
        best: Each band's top wallets, by score.
    """

    def __init__(self, rated: sn.Grouped, top: int = TOP) -> None:
        """Start with no wallet.

        Args:
            rated: The rating, which the caller updates.
            top: The wallets followed.
        """
        self.rated = rated
        self.top = top
        self.best: dict[int, list[float]] = {}
        self.size: dict[int, int] = {}
        self.where: dict[float, int] = {}

    def changed(self, wallets: Iterable[float]) -> None:
        """Take in the wallets whose ratings just changed.

        Args:
            wallets: The wallets.
        """
        moved: dict[int, set[float]] = {}
        for w in wallets:
            b = self.rated.band(w)
            old = self.where.get(w)
            if old != b:
                if old is not None:
                    self.size[old] -= 1
                self.size[b] = self.size.get(b, 0) + 1
                self.where[w] = b
            moved.setdefault(b, set()).add(w)
        for b in set(self.size):
            pool = {w for w in self.best.get(b, []) if self.where[w] == b} | moved.get(b, set())
            if pool or b in self.best:
                self.best[b] = heapq.nlargest(self.top, pool, key=self._key)

    def _key(self, w: float) -> tuple[float, float]:
        """The order of the wallets within a band: by score, then the lower id first.

        Args:
            w: The wallet.

        Returns:
            The key.
        """
        return self.rated.neutral(w), -w

    def leaders(self) -> set[float]:
        """The top wallets overall, by their share within their band.

        Returns:
            The wallets.
        """
        found = []
        for b, ws in self.best.items():
            n = self.size[b]
            for r, w in enumerate(ws):
                found.append((1.0 - r / (n - 1) if n > 1 else 0.5, self.rated.neutral(w), -w, w))
        return {x[-1] for x in heapq.nlargest(self.top, found)}


def follow(contracts: Sequence[Contract], wide: Sequence[Played], fee_of: wm.FeeOf,
           rated: sn.Grouped, top: int = TOP
           ) -> dict[tuple[str, str], dict[str, list[float]]]:  # fmt: skip
    """A follower's gains after the top wallets of one variant, at each delay, by market.

    As in :func:`skill_rating_polymarket.follow_rated`, the trades and the settlements are
    read in time order, and the leaders at a trade come only from games that settled by then.

    Args:
        contracts: The outcome series' contracts, each with all its trades.
        wide: The games that rank the wallets, in settlement order.
        fee_of: The fee of one share of a contract, at a time and a price.
        rated: The empty rating of the variant.
        top: The wallets followed.

    Returns:
        For each (group, delay), each market's list of gains.
    """
    groups = groups_of(wide)
    done = [c for c in contracts if c.payout is not None and c.settled is not None]
    events = sorted([(when, 0, i, -1) for i, (when, _) in enumerate(groups)]
                    + [(t.time, 1, i, j) for i, c in enumerate(done)
                       for j, t in enumerate(c.trades) if t.wallet is not None])  # fmt: skip
    keep = Leaders(rated, top)
    best: set[float] = set()
    found: dict[tuple[str, str], dict[str, list[float]]] = {}
    progress = Progress("trades and settlements read", len(events))
    for _, kind, i, j in events:
        progress.step()
        if kind == 0:
            for w, games in groups[i][1].items():
                rated.play(w, games)
            keep.changed(groups[i][1])
            best = keep.leaders()
            continue
        c = done[i]
        leader = c.trades[j]
        side = YES if leader.yes_taker else NO
        if leader.wallet in best and LOW <= leader.side_price(side) <= HIGH:
            wm.add_gains(found, c, leader, [f"top 20 by {PRIMARY}"], fee_of)
    return found


def lines(contracts: Sequence[Contract], others: Sequence[Contract],
          cutoffs: Sequence[datetime], fee_of: wm.FeeOf) -> list[dict[str, Any]]:  # fmt: skip
    """The lines of the second design's Polymarket test.

    Args:
        contracts: The daily Bitcoin series' contracts.
        others: The other series' contracts.
        cutoffs: The cut-offs.
        fee_of: The fee of one share of a contract, at a time and a price.

    Returns:
        The lines: each ranking's deciles, each variant's paired spread difference from the
        t-statistic, its calibration slope and its fit, and the follower's gains of R1.
    """
    narrow = wm.settled_markets(contracts)
    wide = played_markets([*contracts, *others])
    rows, points, fits = persistence(narrow, wide, cutoffs)
    fresh = ratings(groups_of(wide), cutoffs[0])[0][PRIMARY]
    found = follow(contracts, wide, fee_of, fresh)
    return [
        *summary_lines(rows, points, fits, wide),
        *({**x, "part": "neutral", "ranking": PRIMARY} for x in wm.gain_lines(found)),
    ]


def summary_lines(rows: Mapping[str, list[dict[str, Any]]], points: Mapping[str, list[Point]],
                  fits: Mapping[str, Any], wide: Sequence[Played]
                  ) -> list[dict[str, Any]]:  # fmt: skip
    """The lines of the deciles, the paired spreads, the slopes and the groups.

    Args:
        rows: Each ranking's rows of :func:`persistence`.
        points: Each variant's calibration points.
        fits: Each variant's fit.
        wide: The games of every series, for the size of the groups.

    Returns:
        The lines.
    """
    out: list[dict[str, Any]] = []
    spread = {}
    for name, found in rows.items():
        out.append({"part": "neutral", "experiment": "deciles", "ranking": name,
                    "rows": wm.by_decile(found)})  # fmt: skip
        spread[name] = sm.spreads(found, wm.DECILES)
    for name in points:
        out.append({"part": "neutral", "experiment": "paired", "ranking": name,
                    "against": T_SAME, **sm.paired(spread[name], spread[T_SAME])})  # fmt: skip
        out.append({"part": "neutral", "experiment": "calibration", "ranking": name,
                    **sm.slope(points[name]), **fits[name]})  # fmt: skip
    sizes = [len(g) for _, games in groups_of(wide) for g in games.values()]
    out.append({"part": "neutral", "experiment": "groups", "groups": len(sizes),
                "games": sum(sizes), "largest": max(sizes, default=0),
                "in a group of 2 or more": sum(s for s in sizes if s > 1)})  # fmt: skip
    return out
