"""Back the team that an opponent-adjusted goal rating favours when the table favours its opponent.

This revises ``football_goal_difference_table``, which compared raw goal difference per match.
A raw goal difference does not see which opponents a team has played. So this rule rates each
team by least squares on the goal differences of this season's earlier league matches in the
division (Massey, 1997). In each match, the home rating less the away rating, plus one home
advantage, fits the home goals less the away goals. The ratings sum to 0. The rule bets when
three conditions are true. Both teams of a fixture have played at least ``min_matches``. One
team's rating is at least ``min_rating_gap`` more than its opponent's. That team's points per
match are fewer than its opponent's. The bet is one unit on that team to win, at the best price
among the individual bookmakers. Draws aren't bet. The forecast for the scoring checks is the
mean odds across the same bookmakers, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

import statistics
from collections import defaultdict
from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS
from open_familyoffice.strategies.football.situational.football_goal_difference_table import (
    Record,
    Tables,
)

MIN_MATCHES = 10  # the fewest league matches each team must have played this season
MIN_RATING_GAP = 0.2  # the smallest gap in rating, in goals per match, that the rule bets on
HOME, AWAY = 0, 2  # the home and the away outcomes

Game = tuple[str, str, int]  # the home team, the away team, and the home goals less the away goals


def fit(games: Sequence[Game]) -> tuple[dict[str, float], float]:
    """The least-squares rating of each team, from the goal differences of its games.

    Args:
        games: The played games of one division's season.

    Returns:
        ``(ratings, home)``: each team's rating in goals per match, with the ratings summing to
        0, and the home advantage in goals per match. ``({}, 0.0)`` when there are no games.
    """
    teams = sorted({team for home, away, _ in games for team in (home, away)})
    if not teams:
        return {}, 0.0
    # Each game's row: +1 for its home team, -1 for its away team, and 1 for the home advantage.
    rows = [
        [*(float(t == home) - float(t == away) for t in teams), *np.ones(1)]
        for home, away, _ in games
    ]
    rows.append([*np.ones(len(teams)), 0.0])  # the ratings sum to 0
    margins = [*(float(margin) for *_, margin in games), 0.0]
    solution = np.linalg.lstsq(np.array(rows), np.array(margins), rcond=None)[0]
    return dict(zip(teams, map(float, solution[: len(teams)]), strict=True)), float(solution[-1])


class Ratings:
    """Each team's league record and rating in each division's season, from the matches read."""

    def __init__(self) -> None:
        """Start with no matches read."""
        self.tables = Tables()
        self.games: defaultdict[tuple[str, str], list[Game]] = defaultdict(list)
        self.fitted: dict[tuple[str, str], tuple[int, dict[str, float]]] = {}

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the played matches of ``history`` that were not read before.

        Args:
            history: The matches before the date, in order; each call extends the last one.
        """
        for match in history[self.tables.seen :]:
            if match.home_goals is None or match.away_goals is None:
                continue
            margin = match.home_goals - match.away_goals
            self.games[(match.division, match.season)].append((match.home, match.away, margin))
        self.tables.read(history)

    def record(self, match: betting.Match, team: str) -> Record:
        """The record of ``team`` this season in the division of ``match``.

        Args:
            match: The fixture.
            team: The home or the away team of the fixture.

        Returns:
            The team's record, which is empty before its first match.
        """
        return self.tables.record(match, team)

    def rating(self, match: betting.Match, team: str) -> float:
        """The rating of ``team`` this season in the division of ``match``.

        The fit is made again only when the season has new games.

        Args:
            match: The fixture.
            team: The home or the away team of the fixture.

        Returns:
            The team's rating in goals per match, or 0.0 before its first match.
        """
        key = (match.division, match.season)
        games = self.games.get(key, [])
        cached = self.fitted.get(key)
        if cached is None or cached[0] != len(games):
            cached = (len(games), fit(games)[0])
            self.fitted[key] = cached
        return cached[1].get(team, 0.0)


def favoured(
    home: Record,
    away: Record,
    rating_gap: float,
    min_matches: int,
    min_rating_gap: float,
) -> int | None:
    """The outcome to back when the rating and the table disagree, or None.

    Args:
        home: The home team's record this season.
        away: The away team's record this season.
        rating_gap: The home team's rating less the away team's rating.
        min_matches: The fewest matches each team must have played.
        min_rating_gap: The smallest gap in rating.

    Returns:
        ``HOME`` or ``AWAY`` for the team with the higher rating and the fewer points per
        match, or None when the two do not disagree by the rule.
    """
    if min(home.played, away.played) < min_matches:
        return None
    points_gap = home.points / home.played - away.points / away.played
    if rating_gap >= min_rating_gap and points_gap < 0:
        return HOME
    if -rating_gap >= min_rating_gap and points_gap > 0:
        return AWAY
    return None


def forecast(
    match: betting.Match, ratings: Ratings, min_matches: int, min_rating_gap: float
) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        ratings: The records and ratings read from the matches before the date.
        min_matches: The fewest matches each team must have played.
        min_rating_gap: The smallest gap in rating.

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
    home, away = ratings.record(match, match.home), ratings.record(match, match.away)
    side = None
    if min(home.played, away.played) >= min_matches:
        gap = ratings.rating(match, match.home) - ratings.rating(match, match.away)
        side = favoured(home, away, gap, min_matches, min_rating_gap)
    bets: tuple[betting.Bet, ...] = ()
    if side is not None:
        book, prices = max(quotes, key=lambda bq: bq[1][side])
        bets = (betting.Bet(side, 1.0, book, prices[side]),)
    return betting.Forecast(match.key, probs, bets)


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Ratings | None = None,
) -> tuple[list[betting.Forecast], Ratings]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``min_matches`` and ``min_rating_gap``.
        state: The :class:`Ratings` read on the last call, or None on the first.

    Returns:
        ``(forecasts, ratings)``.
    """
    ratings = state if state is not None else Ratings()
    ratings.read(history)
    min_matches = int(params.get("min_matches", MIN_MATCHES))
    gap = float(params.get("min_rating_gap", MIN_RATING_GAP))
    forecasts = [fc for m in upcoming if (fc := forecast(m, ratings, min_matches, gap))]
    return forecasts, ratings
