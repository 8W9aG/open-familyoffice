"""Back last season's unlucky team in the first month of the new season.

This revises :mod:`football_season_start_reversion`, and reuses its season starts and its
forecast. That unit backed every team with fewer points last season, and lost. This unit
backs a team only when last season's goal difference and points disagree. A team's record is
its points per match and its goal difference per match over its matches in the same
division the season before. A match is in the first month when its date is fewer than
``window_days`` days after the division's first match of the season. Both teams must have a
record. One team's goal difference per match must be at least ``min_gd_gap`` above its
opponent's, and its points per match below its opponent's. Then the rule bets one unit on
that team to win. The bet is at the best price among the individual bookmakers. The forecast
for the scoring checks is the mean odds across the same bookmakers, as probabilities scaled
to sum to 1.
"""

from __future__ import annotations

import statistics
from collections import defaultdict
from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS
from open_familyoffice.strategies.football.situational import (
    football_season_start_reversion as parent,
)
from open_familyoffice.strategies.football.situational.football_promoted_away_start import previous


class Records(parent.Records):
    """The parent's points and season starts, and each team's goal difference in each match."""

    def __init__(self) -> None:
        """Start with no matches read."""
        super().__init__()
        self.goals: defaultdict[tuple[str, str, str], list[int]] = defaultdict(list)

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the matches of ``history`` that were not read before.

        Args:
            history: The matches before the date, in order; each call extends the last one.
        """
        for match in history[self.seen :]:
            if match.home_goals is None or match.away_goals is None:
                continue
            margin = match.home_goals - match.away_goals
            self.goals[(match.division, match.season, match.home)].append(margin)
            self.goals[(match.division, match.season, match.away)].append(-margin)
        super().read(history)

    def last_goal_difference(self, division: str, season: str, team: str) -> float | None:
        """The team's goal difference per match in ``division`` the season before ``season``.

        Args:
            division: The division's code.
            season: The season code.
            team: The team's name.

        Returns:
            The mean goal difference per match, or None when the team played no match there.
        """
        margins = self.goals.get((division, previous(season), team))
        return statistics.fmean(margins) if margins else None


def unlucky(match: betting.Match, records: Records, min_gd_gap: float) -> int | None:
    """The side whose last season's goal difference was better and whose points were fewer.

    Args:
        match: The fixture.
        records: The records read from the matches before the date.
        min_gd_gap: The least gap in last season's goal difference per match for a bet.

    Returns:
        The outcome index of the team to back, or None when the records agree or are missing.
    """
    key = (match.division, match.season)
    home_points = records.last_season(*key, match.home)
    away_points = records.last_season(*key, match.away)
    home_goals = records.last_goal_difference(*key, match.home)
    away_goals = records.last_goal_difference(*key, match.away)
    # pragma: no mutate, equivalent: a team has points exactly when it has a goal difference
    if (
        home_points is None  # pragma: no mutate
        or away_points is None  # pragma: no mutate
        or home_goals is None
        or away_goals is None
    ):
        return None
    if home_goals - away_goals >= min_gd_gap and home_points < away_points:
        return parent.HOME
    if away_goals - home_goals >= min_gd_gap and away_points < home_points:
        return parent.AWAY
    return None


def forecast(
    match: betting.Match, records: Records, window_days: int, min_gd_gap: float
) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        records: The records read from the matches before the date.
        window_days: A match is bet only when its date is fewer days after the season start.
        min_gd_gap: The least gap in last season's goal difference per match for a bet.

    Returns:
        The forecast with its bet, or None when no bookmaker has all three prices.
    """
    # An infinite points gap makes the parent's forecast place no bet.
    plain = parent.forecast(match, records, window_days, float("inf"))
    if plain is None:
        return None
    early = (match.played - records.start(match)).days < window_days
    side = unlucky(match, records, min_gd_gap) if early else None
    if side is None:
        return plain
    quotes = [(book, q) for book in BOOKS if (q := match.three_way(book, football.PRE))]
    book, prices = max(quotes, key=lambda bq: bq[1][side])
    bet = betting.Bet(side, 1.0, book, prices[side])
    return betting.Forecast(plain.match_key, plain.probs, (bet,))


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Records | None = None,
) -> tuple[list[betting.Forecast], Records]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``window_days`` and ``min_gd_gap``.
        state: The :class:`Records` read on the last call, or None on the first.

    Returns:
        ``(forecasts, records)``: a forecast for each fixture with prices.
    """
    records = state if state is not None else Records()
    records.read(history)
    window, gap = int(params["window_days"]), float(params["min_gd_gap"])
    found = [forecast(m, records, window, gap) for m in upcoming]
    return [fc for fc in found if fc is not None], records
