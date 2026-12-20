"""The simulation of the paper on OpenSkill ratings of trader skill (#3709).

Simulated traders buy contracts at known prices, with no skill or with planted skill. Each
score of :mod:`skill_rating_measures` then ranks them. This shows whether a score favours
traders at some prices. It also shows how well each score recovers the planted order.
"""

from __future__ import annotations

import math
import random
import statistics
import sys
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from skill_rating_measures import DAY, Rated, Shrunk, logit  # noqa: E402

from open_familyoffice.strategies.polymarket.wallet_book import Record  # noqa: E402

Score = Callable[[Sequence[tuple[float, bool, float]]], float]  # (price, won, return) -> score


def rate_price(games: Sequence[tuple[float, bool, float]]) -> float:
    """The cautious OpenSkill score of one trader, with the price as its opponent.

    Args:
        games: ``(price, won, return)`` of each game, in order.

    Returns:
        ``mu - 3 sigma`` after the games.
    """
    rated = Rated()
    for p, won, _ in games:
        rated.play(0, p, won)
    return rated.score(0)


def rate_plain(games: Sequence[tuple[float, bool, float]]) -> float:
    """The cautious OpenSkill score of one trader from a plain win or loss.

    This is the variant that the paper rejects. The opponent is a player at the prior mean in
    every game, so the price does not enter. In a market where every wallet buys at one
    price, a ranking by return per dollar is the same as this game.

    Args:
        games: ``(price, won, return)`` of each game, in order.

    Returns:
        ``mu - 3 sigma`` after the games.
    """
    rated = Rated()
    for _, won, _ in games:
        rated.play(0, 0.5, won)
    return rated.score(0)


def t_stat(games: Sequence[tuple[float, bool, float]]) -> float:
    """The t-statistic of one trader's returns.

    Args:
        games: ``(price, won, return)`` of each game.

    Returns:
        The t-statistic of the returns.
    """
    record = Record()
    for _, _, r in games:
        record.add(r)
    return record.t()


def shrunk_mean(games: Sequence[tuple[float, bool, float]]) -> float:
    """The shrunk mean return of one trader, with one game a day, the last one today.

    Args:
        games: ``(price, won, return)`` of each game, in order.

    Returns:
        The score of :class:`Shrunk` after the games.
    """
    shrunk = Shrunk()
    for i, (_, _, r) in enumerate(games):
        shrunk.add(0, r, i * DAY)
    return shrunk.score(0, (len(games) - 1) * DAY)


def mu_price(games: Sequence[tuple[float, bool, float]]) -> float:
    """The OpenSkill mu of one trader, with the price as its opponent.

    Args:
        games: ``(price, won, return)`` of each game, in order.

    Returns:
        The mu after the games.
    """
    rated = Rated()
    for p, won, _ in games:
        rated.play(0, p, won)
    return rated.of(0)[0]


SCORES: dict[str, Score] = {"OpenSkill, price as opponent": rate_price,
                            "OpenSkill mu, price as opponent": mu_price,
                            "OpenSkill, plain win or loss": rate_plain,
                            "t-statistic": t_stat, "shrunk mean": shrunk_mean}  # fmt: skip


def trader(rng: random.Random, price: float, skill: float, games: int
           ) -> list[tuple[float, bool, float]]:  # fmt: skip
    """One simulated trader's games, each a contract bought at ``price``.

    Args:
        rng: The random source.
        price: The price that the trader pays, the fair chance of a win with no skill.
        skill: The trader's skill, as a shift in the log-odds of a win.
        games: The games.

    Returns:
        ``(price, won, return per dollar)`` of each game.
    """
    chance = 1.0 / (1.0 + math.exp(-(logit(price) + skill)))
    out = []
    for _ in range(games):
        won = rng.random() < chance
        out.append((price, won, (float(won) - price) / price))
    return out


def no_skill(seed: int, traders: int, games: int, prices: Sequence[float],
             top: float = 0.1) -> list[dict[str, Any]]:  # fmt: skip
    """Each price group's share of the top of a ranking of traders with no skill.

    The traders of every price are ranked together by each score. With no bias, each price
    group has its own share of the traders in the top ``top`` of the ranking too.

    Args:
        seed: The random seed.
        traders: The traders at each price.
        games: The games of each trader.
        prices: The prices. Each trader buys at one price, which is fair.
        top: The share of all traders at the top of the ranking.

    Returns:
        One row a (score, price): the group's share of the top, and its median score.
    """
    rng = random.Random(seed)
    found = [(p, trader(rng, p, 0.0, games)) for p in prices for _ in range(traders)]
    cut = round(top * len(found))
    rows = []
    for name, score in SCORES.items():
        got = [(score(g), i) for i, (_, g) in enumerate(found)]
        best = {i for _, i in sorted(got, key=lambda x: (-x[0], x[1]))[:cut]}
        for p in prices:
            mine = [i for i, (q, _) in enumerate(found) if q == p]
            rows.append({"score": name, "price": p, "games": games, "traders": len(mine),
                         "share of top": sum(i in best for i in mine) / cut,
                         "fair share": len(mine) / len(found),
                         "median": statistics.median(got[i][0] for i in mine)})  # fmt: skip
    return rows


def spearman(a: Sequence[float], b: Sequence[float]) -> float:
    """The Spearman correlation of two sequences, with ties at their mean rank.

    Args:
        a: The first values.
        b: The second values, as many.

    Returns:
        The correlation of the ranks.
    """
    return statistics.correlation(ranks(a), ranks(b))


def ranks(values: Sequence[float]) -> list[float]:
    """The rank of each value from 1, with ties at their mean rank.

    Args:
        values: The values.

    Returns:
        The ranks, in the order of ``values``.
    """
    order = sorted(range(len(values)), key=lambda i: values[i])
    out = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2.0 + 1.0
        i = j + 1
    return out


def planted(seed: int, traders: int, games: int, spread: float = 0.5
            ) -> list[dict[str, Any]]:  # fmt: skip
    """How well each score recovers planted skill, at one record length.

    In each game, a trader buys at a price drawn uniformly from 0.05 to 0.95. Each trader
    has a skill drawn uniformly from ``-spread`` to ``spread`` in log-odds.

    Args:
        seed: The random seed.
        traders: The traders.
        games: The games of each trader.
        spread: The largest skill, in log-odds.

    Returns:
        One row a score: the Spearman correlation of the score with the planted skill.
    """
    rng = random.Random(seed)
    skills = [rng.uniform(-spread, spread) for _ in range(traders)]
    records = []
    for s in skills:
        g = []
        for _ in range(games):
            g += trader(rng, rng.uniform(0.05, 0.95), s, 1)
        records.append(g)
    rows = []
    for name, score in SCORES.items():
        got = [score(g) for g in records]
        got = [x if math.isfinite(x) else math.copysign(1e9, x) for x in got]
        rows.append({"score": name, "games": games, "traders": traders,
                     "spearman": spearman(got, skills)})  # fmt: skip
    return rows
