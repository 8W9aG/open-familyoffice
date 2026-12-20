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

import skill_rating_neutral as sn  # noqa: E402
from skill_rating_measures import DAY, Rated, Shrunk, logit, slope  # noqa: E402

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


# --- The neutral score and the grouped games (#3761) ------------------------------------------


def neutral_no_skill(seed: int, traders: int, games: int, prices: Sequence[float],
                     top: float = 0.1) -> list[dict[str, Any]]:  # fmt: skip
    """Each price group's share of the top of a ranking of traders with no skill (#3761).

    This is :func:`no_skill` for the scores of the second design. Ties at the edge of the top
    share the places that are left (:func:`skill_rating_neutral.top_shares`), so the order of
    the traders does not favour a price.

    Args:
        seed: The random seed.
        traders: The traders at each price.
        games: The games of each trader.
        prices: The prices. Each trader buys at one price, which is fair.
        top: The share of all traders at the top of the ranking.

    Returns:
        One row a (score, price): the group's share of the top, and the standard error of a
        fair share.
    """
    rng = random.Random(seed)
    found = [(p, trader(rng, p, 0.0, games)) for p in prices for _ in range(traders)]
    rated = sn.Grouped(grouped=False)
    for i, (_, g) in enumerate(found):
        for p, won, _ in g:
            rated.play(i, [(p, won)])
    ids = range(len(found))
    z = {i: rated.neutral(i) for i in ids}
    within = sn.banded(z, {i: rated.band(i) for i in ids})
    by = {"OpenSkill, price as opponent": [Rated(rated.ratings).score(i) for i in ids],
          "neutral (mu - mu0) / sigma": [z[i] for i in ids],
          "neutral, ranked within price bands": [within[i] for i in ids],
          "excess wins over their error": [score_test(g) for _, g in found]}  # fmt: skip
    cut = round(top * len(found))
    groups = [p for p, _ in found]
    rows = []
    for name, scores in by.items():
        shares = sn.top_shares(scores, groups, cut)
        for p in prices:
            fair = groups.count(p) / len(found)
            rows.append({"score": name, "price": p, "games": games, "traders": groups.count(p),
                         "share of top": shares[p], "fair share": fair,
                         "se": math.sqrt(fair * (1 - fair) / cut)})  # fmt: skip
    return rows


def score_test(games: Sequence[tuple[float, bool, float]]) -> float:
    """A trader's excess wins over the price, over their error with no skill.

    Args:
        games: ``(price, won, return)`` of each game.

    Returns:
        ``sum(s - p) / sqrt(sum(p (1 - p)))``.
    """
    return sum(won - p for p, won, _ in games) / math.sqrt(sum(p * (1 - p) for p, _, _ in games))


def neutral_planted(seed: int, traders: int, games: int, spread: float = 0.5
                    ) -> list[dict[str, Any]]:  # fmt: skip
    """How well the scores of the second design recover planted skill (#3761).

    The traders are those of :func:`planted`, with the same seed.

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
    rated = sn.Grouped(grouped=False)
    for i, s in enumerate(skills):
        for _ in range(games):
            [(p, won, _)] = trader(rng, rng.uniform(0.05, 0.95), s, 1)
            rated.play(i, [(p, won)])
    z = {i: rated.neutral(i) for i in range(traders)}
    by = {"neutral (mu - mu0) / sigma": z,
          "neutral, ranked within price bands":
              sn.banded(z, {i: rated.band(i) for i in range(traders)})}  # fmt: skip
    return [{"score": name, "games": games, "traders": traders,
             "spearman": spearman([got[i] for i in range(traders)], skills)}
            for name, got in by.items()]  # fmt: skip


def event(rng: random.Random, skill: float, size: int, rho: float
          ) -> list[tuple[float, bool]]:  # fmt: skip
    """One event's games of one trader, whose results move together.

    Each game has a price drawn from 0.05 to 0.95. Its result is a win when a latent normal
    is below the trader's chance. The latents of one event have the correlation ``rho``.

    Args:
        rng: The random source.
        skill: The trader's skill, as a shift in the log-odds of a win.
        size: The games of the event.
        rho: The correlation of the latents.

    Returns:
        ``(price, won)`` of each game.
    """
    shock = rng.gauss(0.0, 1.0)
    out = []
    for _ in range(size):
        p = rng.uniform(0.05, 0.95)
        chance = 1.0 / (1.0 + math.exp(-(logit(p) + skill)))
        latent = math.sqrt(rho) * shock + math.sqrt(1.0 - rho) * rng.gauss(0.0, 1.0)
        out.append((p, NORMAL.cdf(latent) < chance))
    return out


NORMAL = statistics.NormalDist()
# The ratings of the second design: (name, rule, grouped, what is fitted). R4 was added after
# the simulation showed that a weight of 1 / m overcorrects for games that are not perfectly
# correlated, and before any run on real data.
VARIANTS = (("R0: one update a game", sn.PACKAGE, False, ""),
            ("R1: grouped", sn.PACKAGE, True, ""),
            ("R2: grouped, gamma 1, tau 0", sn.Rule(tau=0.0, gamma_one=True), True, ""),
            ("R3: grouped, fitted prior sigma", sn.PACKAGE, True, "sigma"),
            ("R4: grouped by fitted rho, fitted prior sigma", sn.PACKAGE, True,
             "sigma and rho"))  # fmt: skip


def rating_of(rule: sn.Rule, grouped: bool, fit: str,
              history: Sequence[Sequence[Sequence[tuple[float, bool]]]]
              ) -> tuple[sn.Grouped, dict[str, Any]]:  # fmt: skip
    """An empty rating of one variant, with its prior fitted on ``history`` if asked.

    Args:
        rule: The settings.
        grouped: Whether a group is one update.
        fit: ``""``, ``"sigma"`` (:func:`skill_rating_neutral.fitted_sigma`), or
            ``"sigma and rho"``, which also fits rho (:func:`skill_rating_neutral.fitted_rho`).
        history: Each player's groups of games, for the fit.

    Returns:
        The rating, and the fitted sigma and rho, each None when not fitted. A fit with no
        value keeps the default.
    """
    sigma = rho = None
    if fit:
        sigma = sn.fitted_sigma(history, rule)["sigma"]
    if sigma is not None:
        rule = sn.Rule(rule.mu, sigma, rule.beta, rule.tau, rule.gamma_one)
    if fit == "sigma and rho":
        rho = sn.fitted_rho(history)["rho"]
    rated = sn.Grouped(rule, grouped, 1.0 if rho is None else rho)
    return rated, {"fitted sigma": sigma, "fitted rho": rho}


def calibration_sim(seed: int, traders: int, events: int, size: int, rho: float,
                    skill_sd: float) -> list[dict[str, Any]]:  # fmt: skip
    """The calibration slope of each rating variant on simulated correlated games (#3761).

    Each trader has a skill drawn from a normal with sd ``skill_sd`` in log-odds. It plays
    ``events`` events of ``size`` games to be rated, and as many more to test the rating. The
    slope is that of the excess win over the price on the rating's predicted edge, with errors
    clustered by event. A calibrated rating has the slope 1.

    Args:
        seed: The random seed.
        traders: The traders.
        events: The events of each trader, in each half.
        size: The games of each event.
        rho: The correlation of the results of one event.
        skill_sd: The sd of skill, in log-odds.

    Returns:
        One row a variant: the slope, its clustered error, and the fitted sigma and rho.
    """
    rng = random.Random(seed)
    skills = [rng.gauss(0.0, skill_sd) for _ in range(traders)]
    first = [[event(rng, s, size, rho) for _ in range(events)] for s in skills]
    later = [[event(rng, s, size, rho) for _ in range(events)] for s in skills]
    rows = []
    for name, rule, grouped, fit in VARIANTS:
        rated, got = rating_of(rule, grouped, fit, first)
        for i, groups in enumerate(first):
            for g in groups:
                rated.play(i, g)
        points = [((i, e), rated.chance(i, p) - p, float(won) - p)
                  for i, groups in enumerate(later) for e, g in enumerate(groups)
                  for p, won in g]  # fmt: skip
        rows.append({"variant": name, "rho": rho, "size": size, "events": events,
                     "skill sd": skill_sd, "traders": traders, **slope(points),
                     **got})  # fmt: skip
    return rows
