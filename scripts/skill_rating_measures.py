"""The measures of the paper on OpenSkill ratings of trader skill (#3709).

The earlier papers measure a trader's skill as the t-statistic of its past returns. This
module gives two other scores of skill, and the measures that compare them:

- :class:`Rated` keeps an OpenSkill rating (Joshy, 2024) of each player. Each result is one
  game against an opponent of known strength. In a prediction market, the opponent is the
  price (:func:`opponent_mu`). Then a trader with no skill who buys at fair prices has an
  expected rating change of zero at any price.
- :class:`Shrunk` keeps the baseline of the issue: the mean return, shrunk towards zero, with
  recent results weighted more.

A score reads only the results that it was given, and the callers give them in the order in
which each result became known.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from openskill.models import BradleyTerryFull

MODEL = BradleyTerryFull()  # the package's defaults: mu 25, sigma 25/3, beta 25/6, tau 25/300
CAUTION = 3.0  # the cautious score is mu - CAUTION * sigma
CLIP = 0.01  # a price is clipped to [CLIP, 1 - CLIP] before it is an opponent
OPPONENT_SIGMA = 1e-3  # the opponent's uncertainty: its strength is known
HALF_LIFE = 90.0  # the shrunk baseline's half-life of a result, in days
SHRINK = 10.0  # the shrunk baseline's pseudo-results at zero
DAY = 86_400.0  # the seconds in a day


def logit(p: float) -> float:
    """The log-odds of a probability.

    Args:
        p: The probability, from 0 to 1, both excluded.

    Returns:
        ``log(p / (1 - p))``.
    """
    return math.log(p / (1.0 - p))


def scale(sigma: float) -> float:
    """The scale ``c`` of the model's win probability, for a player against the opponent.

    The package adds ``tau`` squared to each variance before it rates a game, so ``c`` uses
    the variances after that step.

    Args:
        sigma: The player's sigma before the game.

    Returns:
        ``sqrt(sigma^2 + tau^2 + sigma_o^2 + tau^2 + 2 beta^2)``.
    """
    tau2 = MODEL.tau**2
    return math.sqrt(sigma**2 + OPPONENT_SIGMA**2 + 2 * tau2 + 2 * MODEL.beta**2)


def opponent_mu(p: float, sigma: float) -> float:
    """The mu of an opponent that a player at the prior mean beats with probability ``p``.

    The update of a two-player game moves mu by ``sigma^2 / c * (s - q)``, where ``q`` is the
    logistic of ``(mu - mu_o) / c``. With ``mu_o = mu0 - c logit(p)``, ``q`` is ``p`` for a
    player at ``mu0``. A player above ``mu0`` has its log-odds raised by ``(mu - mu0) / c``.

    Args:
        p: The price: the chance of a win with no skill. It is clipped to [CLIP, 1 - CLIP].
        sigma: The player's sigma before the game.

    Returns:
        The opponent's mu.
    """
    p = min(max(p, CLIP), 1.0 - CLIP)
    return MODEL.mu - scale(sigma) * logit(p)


def win_chance(mu: float, sigma: float, p: float) -> float:
    """The model's chance that a player beats the opponent of price ``p``.

    Args:
        mu: The player's mu.
        sigma: The player's sigma.
        p: The price.

    Returns:
        The logistic of ``(mu - mu_o) / c``, the chance that the update uses.
    """
    c = scale(sigma)
    return 1.0 / (1.0 + math.exp(-(mu - opponent_mu(p, sigma)) / c))


@dataclass
class Rated:
    """Each player's OpenSkill rating, from games against opponents of known strength.

    Attributes:
        ratings: Each player's ``(mu, sigma)``.
        games: Each player's count of rated games.
    """

    ratings: dict[Any, tuple[float, float]] = field(default_factory=dict)
    games: dict[Any, int] = field(default_factory=dict)

    def of(self, player: Any) -> tuple[float, float]:
        """A player's ``(mu, sigma)``: the prior for a player with no game.

        Args:
            player: The player.

        Returns:
            Its mu and sigma.
        """
        return self.ratings.get(player, (MODEL.mu, MODEL.sigma))

    def play(self, player: Any, p: float, won: bool) -> None:
        """Rate one game of ``player`` against the opponent of price ``p``.

        Args:
            player: The player.
            p: The price: the chance of a win with no skill.
            won: Whether the player won.
        """
        mu, sigma = self.of(player)
        me = MODEL.rating(mu=mu, sigma=sigma)
        them = MODEL.rating(mu=opponent_mu(p, sigma), sigma=OPPONENT_SIGMA)
        [[me], _] = MODEL.rate([[me], [them]], ranks=[0, 1] if won else [1, 0])
        self.ratings[player] = (me.mu, me.sigma)
        self.games[player] = self.games.get(player, 0) + 1

    def score(self, player: Any) -> float:
        """A player's cautious score, ``mu - CAUTION * sigma``.

        Args:
            player: The player.

        Returns:
            The score.
        """
        mu, sigma = self.of(player)
        return mu - CAUTION * sigma


@dataclass
class Shrunk:
    """Each player's mean result, shrunk towards zero, with recent results weighted more.

    A result ``r_i`` at time ``t_i`` has the weight ``w_i = 2^(-(t - t_i) / half_life)`` at
    time ``t``. The score is ``sum(w_i r_i) / (sum(w_i) + shrink)``.

    Attributes:
        half_life: The half-life of a result, in days.
        shrink: The pseudo-results at zero.
        sums: Each player's weighted sum of results, weight sum and time of the two sums.
    """

    half_life: float = HALF_LIFE
    shrink: float = SHRINK
    sums: dict[Any, tuple[float, float, float]] = field(default_factory=dict)

    def _at(self, player: Any, when: float) -> tuple[float, float]:
        """A player's two sums, decayed to ``when``.

        Args:
            player: The player.
            when: The time, in POSIX seconds.

        Returns:
            The weighted sum of results and the sum of weights.
        """
        total, weight, then = self.sums.get(player, (0.0, 0.0, when))
        decay = 2.0 ** (-(when - then) / (self.half_life * DAY))
        return total * decay, weight * decay

    def add(self, player: Any, r: float, when: float) -> None:
        """Add one result.

        Args:
            player: The player.
            r: The result, such as a return.
            when: When the result became known, in POSIX seconds.
        """
        total, weight = self._at(player, when)
        self.sums[player] = (total + r, weight + 1.0, when)

    def score(self, player: Any, when: float) -> float:
        """A player's score at ``when``.

        Args:
            player: The player.
            when: The time, in POSIX seconds.

        Returns:
            The shrunk mean, 0 with no result.
        """
        total, weight = self._at(player, when)
        return total / (weight + self.shrink)


def spreads(rows: Iterable[Mapping[str, Any]], top: int, key: str = "mean") -> dict[str, float]:
    """Each cut-off's top-less-bottom spread, from rows of one cut-off and group each.

    Args:
        rows: Rows with ``cutoff``, ``decile`` (the group, from 1) and ``key``.
        top: The top group.
        key: The field of the value.

    Returns:
        The spread at each cut-off where both groups have a value.
    """
    high, low = {}, {}
    for r in rows:
        if r[key] is None:
            continue
        if r["decile"] == top:
            high[r["cutoff"]] = r[key]
        elif r["decile"] == 1:
            low[r["cutoff"]] = r[key]
    return {c: high[c] - low[c] for c in sorted(high) if c in low}


def paired(a: Mapping[str, float], b: Mapping[str, float]) -> dict[str, Any]:
    """The mean of ``a - b`` over their common keys, with its standard error and t.

    Args:
        a: One spread at each cut-off.
        b: Another, at each cut-off.

    Returns:
        ``n``, ``mean``, ``se`` and ``t``. The standard error and t are None with fewer than 2.
    """
    diffs = [a[k] - b[k] for k in sorted(a) if k in b]
    return summary(diffs)


def summary(values: Sequence[float]) -> dict[str, Any]:
    """The mean of ``values``, its standard error and its t-statistic.

    Args:
        values: The values, one a cluster.

    Returns:
        ``n``, ``mean``, ``se`` and ``t``. The standard error and t are None with fewer than 2,
        and t is None with no spread.
    """
    n = len(values)
    mean = statistics.fmean(values) if values else None
    if n < 2:
        return {"n": n, "mean": mean, "se": None, "t": None}
    se = statistics.stdev(values) / math.sqrt(n)
    return {"n": n, "mean": mean, "se": se, "t": mean / se if se else None}


def slope(points: Sequence[tuple[Any, float, float]]) -> dict[str, Any]:
    """The least-squares slope of ``y`` on ``x``, with errors clustered by the first field.

    Args:
        points: ``(cluster, x, y)``.

    Returns:
        ``n``, ``clusters``, ``slope``, its clustered ``se`` and the t of ``slope - 1``. The
        last two are None with fewer than 2 clusters or no spread in ``x``.
    """
    n = len(points)
    xbar = statistics.fmean(x for _, x, _ in points)
    ybar = statistics.fmean(y for _, _, y in points)
    sxx = sum((x - xbar) ** 2 for _, x, _ in points)
    groups: dict[Any, float] = {}
    out: dict[str, Any] = {"n": n, "clusters": len({c for c, _, _ in points}), "slope": None,
                           "se": None, "t of slope - 1": None}  # fmt: skip
    if sxx == 0.0:
        return out
    b = sum((x - xbar) * (y - ybar) for _, x, y in points) / sxx
    for c, x, y in points:
        e = (y - ybar) - b * (x - xbar)
        groups[c] = groups.get(c, 0.0) + (x - xbar) * e
    out["slope"] = b
    g = len(groups)
    if g < 2:
        return out
    var = g / (g - 1) * sum(s * s for s in groups.values()) / sxx**2
    out["se"] = math.sqrt(var)
    out["t of slope - 1"] = (b - 1.0) / out["se"] if var else None
    return out
