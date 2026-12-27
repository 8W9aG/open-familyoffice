"""Back the opponents of lucky promoted clubs in the first month of the season.

This revises :mod:`football_promoted_club_fade`, which backed the opponent of every newly
promoted club for the whole season, and lost. A promoted club played in the tier below
(:data:`BELOW`) the season before. The rule fits a least-squares line of points per match on
goal difference per match, over all clubs of that tier in that season. A promoted club whose
points are above the line was lucky. A match is in the first month when its date is fewer than
``window_days`` days after the division's first match of the season. In that month, the rule
bets one unit on the opponent of a lucky promoted club to win. The bet is at the best price
among the individual bookmakers. A match between two promoted clubs isn't bet. The records and
the forecast come from :mod:`football_season_start_goal_difference` and
:mod:`football_season_start_reversion`.
"""

from __future__ import annotations

import math
import statistics
from collections import defaultdict
from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football import football_season_start_goal_difference as gd
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS
from open_familyoffice.strategies.football.situational import (
    football_season_start_reversion as season_start,
)
from open_familyoffice.strategies.football.situational.football_promoted_away_start import previous

# Each division that the rule bets, and the tier below it that its clubs come up from.
BELOW: dict[str, str] = {
    "E0": "E1", "E1": "E2", "E2": "E3", "D1": "D2", "I1": "I2", "SP1": "SP2",
}  # fmt: skip


class Records(gd.Records):
    """The points, goal differences and season starts, and the clubs of each season."""

    def __init__(self) -> None:
        """Start with no matches read."""
        super().__init__()
        self.clubs: defaultdict[tuple[str, str], set[str]] = defaultdict(set)

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the matches of ``history`` that were not read before.

        Args:
            history: The matches before the date, in order; each call extends the last one.
        """
        for match in history[self.seen :]:
            if match.outcome is not None:
                self.clubs[(match.division, match.season)].update((match.home, match.away))
        super().read(history)

    def luck(self, division: str, season: str, club: str) -> float | None:
        """The promoted club's points per match above the line of the tier below.

        Args:
            division: A division code, a key of :data:`BELOW`.
            season: The season code of the club's first season up.
            club: The club's name.

        Returns:
            The club's residual from the least-squares line, in points per match. None when the
            club did not play in the tier below the season before, or when all clubs of that tier
            had the same goal difference.
        """
        below = BELOW[division]
        clubs = sorted(self.clubs.get((below, previous(season)), ()))
        if club not in clubs:
            return None
        points = {c: statistics.fmean(self.points[(below, previous(season), c)]) for c in clubs}
        goals = {c: statistics.fmean(self.goals[(below, previous(season), c)]) for c in clubs}
        if len(set(goals.values())) == 1:
            return None
        line = statistics.linear_regression(list(goals.values()), list(points.values()))
        return points[club] - (line.intercept + line.slope * goals[club])


def lucky_opponent(match: betting.Match, records: Records) -> int | None:
    """The side that plays against a lucky promoted club.

    Args:
        match: The fixture, in a division of :data:`BELOW`.
        records: The records read from the matches before the date.

    Returns:
        The outcome index of the opponent, or None when neither club or both clubs are
        promoted, or when the promoted club was not lucky.
    """
    home = records.luck(match.division, match.season, match.home)
    away = records.luck(match.division, match.season, match.away)
    if home is not None and away is None and home > 0:
        return season_start.AWAY
    if away is not None and home is None and away > 0:
        return season_start.HOME
    return None


def forecast(match: betting.Match, records: Records, window_days: int) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on one blind fixture.

    Args:
        match: The fixture, in a division of :data:`BELOW`, with only its pre-match odds.
        records: The records read from the matches before the date.
        window_days: A match is bet only when its date is fewer days after the season start.

    Returns:
        The forecast with its bet, or None when no bookmaker has all three prices.
    """
    # An infinite points gap makes this forecast place no bet.
    plain = season_start.forecast(match, records, window_days, math.inf)
    if plain is None:
        return None
    early = (match.played - records.start(match)).days < window_days
    side = lucky_opponent(match, records) if early else None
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
        params: The strategy's parameters: ``window_days``.
        state: The :class:`Records` read on the last call, or None on the first.

    Returns:
        ``(forecasts, records)``: a forecast for each fixture of a bet division with prices.
    """
    records = state if state is not None else Records()
    records.read(history)
    window = int(params["window_days"])
    found = [forecast(m, records, window) for m in upcoming if m.division in BELOW]
    return [fc for fc in found if fc is not None], records
