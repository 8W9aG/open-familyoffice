"""Back the team that goal difference favours when the league table favours its opponent.

Heuer and Rubner (2009) find that a team's goal difference measures its strength better than
its points do. If bettors and bookmakers price a match from the league table, a team with the
better goal difference but the fewer points is too long. Before each match date, the rule reads
this season's earlier league matches in the division. For each team it finds the goal difference
per match and the points per match (3 for a win, 1 for a draw). The rule bets when three
conditions are true. Both teams of a fixture have played at least ``min_matches``. One team's
goal difference per match is at least ``min_gd_gap`` more than its opponent's. That team's points
per match are fewer than its opponent's. The bet is one unit on that team to win, at the best
price among the individual bookmakers. Draws aren't bet. The forecast for the scoring checks
is the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

import statistics
from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS

MIN_MATCHES = 10  # the fewest league matches each team must have played this season
MIN_GD_GAP = 0.2  # the smallest gap in goal difference per match that the rule bets on
HOME, AWAY = 0, 2  # the home and the away outcomes
WIN, DRAW_POINTS = 3, 1  # the points for a win and for a draw


@dataclass
class Record:
    """One team's league record so far in one season.

    Attributes:
        played: The matches played.
        goal_difference: The goals scored less the goals conceded.
        points: The points won, 3 for a win and 1 for a draw.
    """

    played: int = 0
    goal_difference: int = 0
    points: int = 0

    def add(self, scored: int, conceded: int) -> None:
        """Add one played match.

        Args:
            scored: The goals the team scored.
            conceded: The goals the team conceded.
        """
        self.played += 1
        self.goal_difference += scored - conceded
        if scored > conceded:
            self.points += WIN
        elif scored == conceded:
            self.points += DRAW_POINTS


class Tables:
    """The league record of each team in each division's season, from the matches read."""

    def __init__(self) -> None:
        """Start with no matches read."""
        # pragma: no mutate, equivalent: history[None:] reads the same matches as history[0:]
        self.seen = 0  # pragma: no mutate
        self.records: defaultdict[tuple[str, str, str], Record] = defaultdict(Record)

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the played matches of ``history`` that were not read before.

        Args:
            history: The matches before the date, in order; each call extends the last one.
        """
        for match in history[self.seen :]:
            if match.home_goals is None or match.away_goals is None:
                continue
            season = (match.division, match.season)
            self.records[(*season, match.home)].add(match.home_goals, match.away_goals)
            self.records[(*season, match.away)].add(match.away_goals, match.home_goals)
        self.seen = len(history)

    def record(self, match: betting.Match, team: str) -> Record:
        """The record of ``team`` this season in the division of ``match``.

        Args:
            match: The fixture.
            team: The home or the away team of the fixture.

        Returns:
            The team's record, which is empty before its first match.
        """
        return self.records.get((match.division, match.season, team), Record())


def favoured(home: Record, away: Record, min_matches: int, min_gd_gap: float) -> int | None:
    """The outcome to back when goal difference and the table disagree, or None.

    Args:
        home: The home team's record this season.
        away: The away team's record this season.
        min_matches: The fewest matches each team must have played.
        min_gd_gap: The smallest gap in goal difference per match.

    Returns:
        ``HOME`` or ``AWAY`` for the team with the better goal difference per match and the
        fewer points per match, or None when the records do not disagree by the rule.
    """
    if min(home.played, away.played) < min_matches:
        return None
    gd_gap = home.goal_difference / home.played - away.goal_difference / away.played
    points_gap = home.points / home.played - away.points / away.played
    if gd_gap >= min_gd_gap and points_gap < 0:
        return HOME
    if -gd_gap >= min_gd_gap and points_gap > 0:
        return AWAY
    return None


def forecast(
    match: betting.Match, tables: Tables, min_matches: int, min_gd_gap: float
) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        tables: The records read from the matches before the date.
        min_matches: The fewest matches each team must have played.
        min_gd_gap: The smallest gap in goal difference per match.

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
    home, away = tables.record(match, match.home), tables.record(match, match.away)
    side = favoured(home, away, min_matches, min_gd_gap)
    bets: tuple[betting.Bet, ...] = ()
    if side is not None:
        book, prices = max(quotes, key=lambda bq: bq[1][side])
        bets = (betting.Bet(side, 1.0, book, prices[side]),)
    return betting.Forecast(match.key, probs, bets)


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Tables | None = None,
) -> tuple[list[betting.Forecast], Tables]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``min_matches`` and ``min_gd_gap``.
        state: The :class:`Tables` read on the last call, or None on the first.

    Returns:
        ``(forecasts, tables)``.
    """
    tables = state if state is not None else Tables()
    tables.read(history)
    min_matches = int(params.get("min_matches", MIN_MATCHES))
    min_gd_gap = float(params.get("min_gd_gap", MIN_GD_GAP))
    forecasts = [fc for m in upcoming if (fc := forecast(m, tables, min_matches, min_gd_gap))]
    return forecasts, tables
