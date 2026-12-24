"""Back the side that a goal-based Elo rating rates well above its odds (Hvattum and Arntzen 2010).

A goal-based Elo rating reads only each pool's past results and goal margins. It gives the home
team an expected score ``E``. The mean odds across the individual bookmakers give a second
expected score, ``E_m = p_home + 0.5 p_draw``. When ``E - E_m`` is ``threshold`` or more, a unit
bet is placed on the home team. When ``E_m - E`` is ``threshold`` or more, it is placed on the
away team. The bet is at the best price among the individual bookmakers. The draw is not bet.

**Pools.** D1 and D2 are one pool, and SP1 and SP2 are one pool, so a promoted or relegated team
keeps its rating. Every other division is a pool of its own. A team new to its pool starts at
the mean of the :data:`ENTRANTS` lowest ratings of the pool's last completed season. In the
pool's first season, it starts at :data:`START`.

**Home advantage.** ``H = 400 log10(s / (1 - s))`` rating points. ``s`` is the pool's mean home
score over all its earlier matches, where a win is 1 and a draw 0.5. Then
``E = 1 / (1 + 10^(-(R_home - R_away + H) / 400))``. After a match, the home rating moves by
``k (S - E)`` and the away rating by the opposite, with ``k = k0 (1 + |goal difference|)``.

The forecast for the scoring checks is the mean odds across the same bookmakers, as
probabilities scaled to sum to 1.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS

START = 1500.0  # the rating of a team in a pool's first season
ENTRANTS = 3  # a new team starts at the mean of this many lowest ratings of the last season
SCALE = 400.0  # the Elo scale: 400 points is odds of 10 to 1
K0 = 10.0  # the base k, before the goal margin
THRESHOLD = 0.10  # the least gap between the two expected home scores for a bet
MIN_MATCHES = 20  # the fewest rated matches of each team in its pool for a bet
POOLS = {"D1": "D", "D2": "D", "SP1": "SP", "SP2": "SP"}  # the divisions that share ratings
HOME, AWAY = 0, 2  # the outcomes of the home team and the away team


def pool(division: str) -> str:
    """The rating pool of a division.

    Args:
        division: The division code.

    Returns:
        The pool's name: a shared name from :data:`POOLS`, else the division itself.
    """
    return POOLS.get(division, division)


@dataclass
class Ratings:
    """The Elo state of every pool, from the matches read so far.

    Attributes:
        rating: The rating of each ``(pool, team)``.
        played: The count of rated matches of each ``(pool, team)``.
        home_score: The sum of the home scores of each pool's matches.
        matches: The count of each pool's matches.
        seasons: Each pool's seasons in the order seen, with the teams of each.
    """

    rating: dict[tuple[str, str], float] = field(default_factory=dict)
    played: dict[tuple[str, str], int] = field(default_factory=dict)
    home_score: dict[str, float] = field(default_factory=dict)
    matches: dict[str, int] = field(default_factory=dict)
    seasons: dict[str, dict[str, set[str]]] = field(default_factory=dict)

    def entry(self, name: str, season: str) -> float:
        """The rating of a team new to a pool in a season.

        Args:
            name: The pool.
            season: The season of the team's first match in the pool.

        Returns:
            The mean of the :data:`ENTRANTS` lowest ratings of the pool's last season before
            ``season``, or :data:`START` when the pool has no earlier season.
        """
        seen = list(self.seasons.get(name, {}))
        earlier = seen[: seen.index(season)] if season in seen else seen
        if not earlier:
            return START
        teams = self.seasons[name][earlier[-1]]
        lowest = sorted(self.rating[(name, t)] for t in teams)[:ENTRANTS]
        return statistics.fmean(lowest)

    def of(self, name: str, season: str, team: str) -> float:
        """A team's rating, or its entry rating when the pool has not rated it yet.

        Args:
            name: The pool.
            season: The match's season.
            team: The team.

        Returns:
            The rating.
        """
        got = self.rating.get((name, team))
        return self.entry(name, season) if got is None else got

    def advantage(self, name: str) -> float:
        """The pool's home advantage in rating points, from its earlier home scores.

        Args:
            name: The pool.

        Returns:
            ``400 log10(s / (1 - s))`` for the mean home score ``s``, or 0 with no earlier match
            or a mean of 0 or 1.
        """
        n = self.matches.get(name, 0)
        if n == 0:
            return 0.0
        s = self.home_score[name] / n
        if not 0.0 < s < 1.0:
            return 0.0
        return SCALE * math.log10(s / (1.0 - s))

    def expected(self, match: betting.Match) -> float:
        """The Elo expected home score of a match, from the ratings before it.

        Args:
            match: The match.

        Returns:
            ``E``, from 0 to 1.
        """
        name = pool(match.division)
        gap = (
            self.of(name, match.season, match.home)
            - self.of(name, match.season, match.away)
            + self.advantage(name)
        )
        return 1.0 / (1.0 + math.pow(10.0, -gap / SCALE))

    def ready(self, match: betting.Match, min_matches: int) -> bool:
        """Whether both teams have enough rated matches in their pool for a bet.

        Args:
            match: The match.
            min_matches: The fewest rated matches of each team.

        Returns:
            True when each team has at least ``min_matches``.
        """
        name = pool(match.division)
        return all(self.played.get((name, t), 0) >= min_matches for t in (match.home, match.away))

    def update(self, match: betting.Match, k0: float) -> None:
        """Rate one completed match.

        Args:
            match: The match. A match with no result is not rated.
            k0: The base k.
        """
        if match.home_goals is None or match.away_goals is None:
            return
        name = pool(match.division)
        expected = self.expected(match)
        entry = self.entry(name, match.season)
        for team in (match.home, match.away):
            self.rating.setdefault((name, team), entry)
        self.seasons.setdefault(name, {}).setdefault(match.season, set()).update(
            (match.home, match.away)
        )
        margin = match.home_goals - match.away_goals
        score = 1.0 if margin > 0 else 0.5 if margin == 0 else 0.0
        move = k0 * (1 + abs(margin)) * (score - expected)
        self.rating[(name, match.home)] += move
        self.rating[(name, match.away)] -= move
        for team in (match.home, match.away):
            self.played[(name, team)] = self.played.get((name, team), 0) + 1
        self.home_score[name] = self.home_score.get(name, 0.0) + score
        self.matches[name] = self.matches.get(name, 0) + 1


def side(elo: float, market: float, threshold: float) -> int | None:
    """The side to back from the two expected home scores.

    Args:
        elo: The Elo expected home score.
        market: The odds' expected home score.
        threshold: The least gap for a bet.

    Returns:
        ``HOME`` when Elo is ``threshold`` or more above the odds, ``AWAY`` when it is
        ``threshold`` or more below, else None.
    """
    if elo - market >= threshold:
        return HOME
    if market - elo >= threshold:
        return AWAY
    return None


def forecast(match: betting.Match, elo: float | None, threshold: float) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        elo: The Elo expected home score, or None when the fixture is not to be bet.
        threshold: The least gap for a bet.

    Returns:
        The forecast with its bet, or None when no bookmaker has all three prices.
    """
    quotes = [(book, q) for book in BOOKS if (q := match.three_way(book, football.PRE))]
    if not quotes:
        return None
    # pragma: no mutate, equivalent: a common factor on the means cancels in the scaling
    mean = [statistics.fmean(1.0 / q[o] for _, q in quotes) for o in range(3)]  # pragma: no mutate
    total = sum(mean)
    probs = (mean[0] / total, mean[1] / total, mean[2] / total)
    backed = None if elo is None else side(elo, probs[HOME] + 0.5 * probs[1], threshold)
    if backed is None:
        return betting.Forecast(match.key, probs)
    book, prices = max(quotes, key=lambda bq: bq[1][backed])
    return betting.Forecast(match.key, probs, (betting.Bet(backed, 1.0, book, prices[backed]),))


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[betting.Forecast], Any]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in date order. Each call extends the last one.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``k0``, ``threshold`` and ``min_matches``.
        state: ``(matches read, Ratings)`` from the last call, or None on the first.

    Returns:
        ``(forecasts, (matches read, Ratings))``.
    """
    seen, ratings = state if state is not None else (0, Ratings())
    k0 = float(params.get("k0", K0))
    threshold = float(params.get("threshold", THRESHOLD))
    min_matches = int(params.get("min_matches", MIN_MATCHES))
    for m in history[seen:]:
        ratings.update(m, k0)
    forecasts = []
    for m in upcoming:
        elo = ratings.expected(m) if ratings.ready(m, min_matches) else None
        if (fc := forecast(m, elo, threshold)) is not None:
            forecasts.append(fc)
    return forecasts, (len(history), ratings)
