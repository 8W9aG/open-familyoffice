"""A rating that is neutral across prices, with grouped games (#3761).

The paper on OpenSkill ratings of trader skill (#3709) found two faults in its rating:

- The cautious score ``mu - 3 sigma`` is not neutral across prices. With no skill, it puts
  most of the top decile on traders who buy at middle prices.
- ``sigma`` falls too fast, because many markets settle at the same moment on related events,
  and the rating counts each of them as an independent game.

This module gives the second design:

- :func:`update` is the two-player Bradley-Terry update of Weng and Lin (2011), as the package
  ``openskill`` computes it in ``BradleyTerryFull``. Each game has a weight ``w``. The weight
  multiplies the change in ``mu`` and the fall in the variance, as a tempered likelihood does.
  With one game of weight 1 and the package's settings, the result is the package's result.
- :class:`Grouped` rates the games of one player that settle at the same moment as one update.
  Each game of a group of ``m`` games has the weight ``1 / m``, so the group counts as one game.
- :func:`neutral` is ``(mu - mu0) / sigma``, and :func:`banded` ranks it within bands of the
  player's mean price. With no skill, each band then has its own share of the top of a
  ranking, whatever the prices.
- :func:`fitted_rho` fits the correlation of the results of one group by moments, so that a
  group can count as its effective number of games.
- :func:`fitted_sigma` fits the prior ``sigma`` by moments, from cross-products of the results
  of different groups only, so that the correlation within a group does not enter.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from skill_rating_measures import CLIP, MODEL, OPPONENT_SIGMA, logit

BANDS = 5  # the price bands of the banded score, each 1 / BANDS wide
KAPPA = MODEL.kappa  # the least factor of the variance after one update, as in the package


@dataclass(frozen=True)
class Rule:
    """The settings of one rating.

    Attributes:
        mu: The prior mean.
        sigma: The prior sigma.
        beta: The scale of one game's noise.
        tau: The drift that is added to a variance before each update.
        gamma_one: Use ``gamma = 1``, the rule of Weng and Lin (2011). Otherwise use the
            package's default ``gamma = sqrt(sigma^2) / c``.
    """

    mu: float = MODEL.mu
    sigma: float = MODEL.sigma
    beta: float = MODEL.beta
    tau: float = MODEL.tau
    gamma_one: bool = False


PACKAGE = Rule()  # the package's defaults, as in the paper of #3709


def scale(rule: Rule, sigma2: float) -> float:
    """The scale ``c`` of a game against the opponent, after the drift.

    Args:
        rule: The rating's settings.
        sigma2: The player's variance after the drift.

    Returns:
        ``sqrt(sigma^2 + sigma_o^2 + tau^2 + 2 beta^2)``.
    """
    return math.sqrt(sigma2 + OPPONENT_SIGMA**2 + rule.tau**2 + 2 * rule.beta**2)


def chance(rule: Rule, mu: float, sigma: float, p: float) -> float:
    """The chance of a win that the update uses, against the opponent of price ``p``.

    The opponent's mu is ``mu0 - c logit(p)``. So a player at the prior mean wins with the
    chance ``p``, and its expected change is zero when ``p`` is fair.

    Args:
        rule: The rating's settings.
        mu: The player's mu.
        sigma: The player's sigma before the drift.
        p: The price. It is clipped to [CLIP, 1 - CLIP].

    Returns:
        The logistic of ``(mu - mu0) / c + logit(p)``.
    """
    p = min(max(p, CLIP), 1.0 - CLIP)
    c = scale(rule, sigma**2 + rule.tau**2)
    return 1.0 / (1.0 + math.exp(-((mu - rule.mu) / c + logit(p))))


def update(rule: Rule, mu: float, sigma: float, games: Sequence[tuple[float, bool]],
           weight: float = 1.0) -> tuple[float, float]:  # fmt: skip
    """One update of a player from games against opponents of known strength.

    The drift is added once. Then each game's change is computed from the rating before the
    update, and the changes are added. Each game's change in ``mu`` and its fall in the
    variance are multiplied by ``weight``.

    Args:
        rule: The rating's settings.
        mu: The player's mu.
        sigma: The player's sigma.
        games: ``(price, won)`` of each game.
        weight: The weight of each game.

    Returns:
        The player's new mu and sigma.
    """
    sigma2 = sigma**2 + rule.tau**2
    c = scale(rule, sigma2)
    gamma = 1.0 if rule.gamma_one else math.sqrt(sigma2) / c
    omega = delta = 0.0
    for p, won in games:
        q = chance(rule, mu, sigma, p)
        omega += weight * sigma2 / c * (float(won) - q)
        delta += weight * gamma * sigma2 / c**2 * q * (1.0 - q)
    return mu + omega, math.sqrt(sigma2 * max(1.0 - delta, KAPPA))


@dataclass
class Grouped:
    """Each player's rating, from groups of games that settle at the same moment.

    Attributes:
        rule: The rating's settings.
        grouped: Whether a group is one update. Otherwise each game is its own update.
        rho: The correlation of the results of one group. Each game of a group of ``m`` has
            the weight ``1 / (1 + (m - 1) rho)``, so a group of ``m`` counts as its effective
            number of games. With ``rho = 1``, a group counts as one game.
        ratings: Each player's ``(mu, sigma)``.
        prices: Each player's sum of prices and count of games.
    """

    rule: Rule = PACKAGE
    grouped: bool = True
    rho: float = 1.0
    ratings: dict[Any, tuple[float, float]] = field(default_factory=dict)
    prices: dict[Any, tuple[float, int]] = field(default_factory=dict)

    def of(self, player: Any) -> tuple[float, float]:
        """A player's ``(mu, sigma)``: the prior for a player with no game.

        Args:
            player: The player.

        Returns:
            Its mu and sigma.
        """
        return self.ratings.get(player, (self.rule.mu, self.rule.sigma))

    def play(self, player: Any, games: Sequence[tuple[float, bool]]) -> None:
        """Rate one group of games of ``player``, which settled at the same moment.

        Args:
            player: The player.
            games: ``(price, won)`` of each game of the group.
        """
        mu, sigma = self.of(player)
        if self.grouped:
            weight = 1.0 / (1.0 + (len(games) - 1) * self.rho)
            mu, sigma = update(self.rule, mu, sigma, games, weight)
        else:
            for game in games:
                mu, sigma = update(self.rule, mu, sigma, [game])
        self.ratings[player] = (mu, sigma)
        total, n = self.prices.get(player, (0.0, 0))
        self.prices[player] = (total + sum(p for p, _ in games), n + len(games))

    def chance(self, player: Any, p: float) -> float:
        """The rating's chance that a player beats the opponent of price ``p``.

        Args:
            player: The player.
            p: The price.

        Returns:
            The chance.
        """
        return chance(self.rule, *self.of(player), p)

    def neutral(self, player: Any) -> float:
        """A player's neutral score (:func:`neutral`).

        Args:
            player: The player.

        Returns:
            The score.
        """
        return neutral(self.rule, *self.of(player))

    def band(self, player: Any) -> int:
        """The band of a player's mean price (:func:`band`).

        Args:
            player: The player. It has played at least one game.

        Returns:
            The band.
        """
        total, n = self.prices[player]
        return band(total / n)


def neutral(rule: Rule, mu: float, sigma: float) -> float:
    """The neutral score, ``(mu - mu0) / sigma``.

    Args:
        rule: The rating's settings.
        mu: The player's mu.
        sigma: The player's sigma.

    Returns:
        The score.
    """
    return (mu - rule.mu) / sigma


def band(price: float, bands: int = BANDS) -> int:
    """The band of a mean price, from 0 to ``bands - 1``.

    Args:
        price: The mean price, from 0 to 1.
        bands: The bands, each ``1 / bands`` wide.

    Returns:
        The band.
    """
    return min(int(price * bands), bands - 1)


def banded(scores: Mapping[Any, float], bands: Mapping[Any, int]) -> dict[Any, float]:
    """Each player's rank within its band, as a share from 0 to 1.

    The lowest score of a band has the share 0 and its highest has 1. A band with one player
    gives it 0.5. Ties share the mean rank of the tie.

    Args:
        scores: Each player's score.
        bands: Each player's band.

    Returns:
        Each player's share.
    """
    members: dict[int, list[Any]] = {}
    for w in scores:
        members.setdefault(bands[w], []).append(w)
    out: dict[Any, float] = {}
    for found in members.values():
        found.sort(key=lambda w: scores[w])
        i = 0
        while i < len(found):
            j = i
            while j + 1 < len(found) and scores[found[j + 1]] == scores[found[i]]:
                j += 1
            share = (i + j) / 2.0 / (len(found) - 1) if len(found) > 1 else 0.5
            for k in range(i, j + 1):
                out[found[k]] = share
            i = j + 1
    return out


def top_shares(scores: Sequence[float], groups: Sequence[Any], top: int) -> dict[Any, float]:
    """Each group's share of the top ``top`` players, with ties split evenly.

    A tie at the edge of the top shares the places that are left. So a group is not favoured
    because its players come first.

    Args:
        scores: Each player's score.
        groups: Each player's group.
        top: The players at the top.

    Returns:
        Each group's share of the top places.
    """
    got = {g: 0.0 for g in groups}
    left = float(top)
    by: dict[float, list[int]] = {}
    for i, s in enumerate(scores):
        by.setdefault(s, []).append(i)
    for s in sorted(by, reverse=True):
        if left <= 0:
            break
        tied = by[s]
        take = min(1.0, left / len(tied))
        for i in tied:
            got[groups[i]] += take
        left -= take * len(tied)
    return {g: x / top for g, x in got.items()}


def fitted_sigma(players: Iterable[Sequence[Sequence[tuple[float, bool]]]],
                 rule: Rule = PACKAGE) -> dict[str, Any]:  # fmt: skip
    """The prior sigma fitted by moments, from each player's groups of games.

    With skill ``d`` in the log-odds of a win, a game at price ``p`` has the expected excess
    win ``E[s - p] = p (1 - p) d`` to first order. For a group ``g``, let ``x_g`` be the sum of
    ``s - p`` and ``a_g`` the sum of ``p (1 - p)``. Then, for two different groups of one
    player, ``E[x_g x_h] = a_g a_h E[d^2]``. Groups are independent given ``d``, so the
    correlation within a group does not enter. The fit is

        ``var(d) = sum over players of sum_{g != h} x_g x_h / the same sum of a_g a_h``.

    A skill ``d`` in log-odds is ``(mu - mu0) / c`` in the rating. So the prior sigma solves
    ``sigma = sd(d) * c``, with ``c^2 = sigma^2 + K``. That gives
    ``sigma = sd(d) * sqrt(K / (1 - var(d)))``.

    Args:
        players: Each player's groups, each a sequence of ``(price, won)``.
        rule: The settings of beta and tau.

    Returns:
        ``players``, ``var``, the fitted variance of skill in log-odds, and ``sigma``. The
        sigma is None when the variance is not between 0 and 1.
    """
    num = den = 0.0
    n = 0
    for groups in players:
        xs = [sum(float(won) - p for p, won in g) for g in groups]
        as_ = [sum(p * (1.0 - p) for p, _ in g) for g in groups]
        if len(xs) < 2:
            continue
        n += 1
        num += sum(xs) ** 2 - sum(x * x for x in xs)
        den += sum(as_) ** 2 - sum(a * a for a in as_)
    var = num / den if den > 0 else None
    k = OPPONENT_SIGMA**2 + 2 * rule.tau**2 + 2 * rule.beta**2
    sigma = math.sqrt(var * k / (1.0 - var)) if var is not None and 0.0 < var < 1.0 else None
    return {"players": n, "var": var, "sigma": sigma}


def fitted_rho(players: Iterable[Sequence[Sequence[tuple[float, bool]]]]) -> dict[str, Any]:
    """The correlation of the results of one group, fitted by moments.

    For two games ``i`` and ``j`` of one group, ``E[(s_i - p_i)(s_j - p_j)]`` is near
    ``rho sqrt(p_i (1 - p_i) p_j (1 - p_j))``, when skill is small. The fit is the sum of the
    cross-products over the pairs of every group, over the same sum of the root variances.

    Args:
        players: Each player's groups, each a sequence of ``(price, won)``.

    Returns:
        ``pairs``, the pairs of games in one group, and ``rho``, clipped to [0, 1]. The rho
        is None with no pair.
    """
    num = den = 0.0
    pairs = 0
    for groups in players:
        for g in groups:
            if len(g) < 2:
                continue
            rs = [float(won) - p for p, won in g]
            ss = [math.sqrt(p * (1.0 - p)) for p, _ in g]
            num += sum(rs) ** 2 - sum(r * r for r in rs)
            den += sum(ss) ** 2 - sum(x * x for x in ss)
            pairs += len(g) * (len(g) - 1) // 2
    rho = min(max(num / den, 0.0), 1.0) if den > 0 else None
    return {"pairs": pairs, "rho": rho}
