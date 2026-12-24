"""Back clubs just relegated from the top division, in their second-division matches.

Forrest and Simmons (2008) find that bookmakers offer more favourable odds on the club with
more supporters. In a second division, the clubs with the most supporters are mostly the clubs
just relegated from the top division. A relegated club is in this season's second division,
and it played in the paired top division (:data:`TOP`) the season before. The rule bets
one unit on the relegated club to win in each of its league matches, at home and away. The bet
is at the best price among the individual bookmakers. A match between two relegated clubs isn't bet.
The top divisions are read only to find the relegated clubs: their matches get no forecast.
The forecast for the scoring checks is the mean odds across the same bookmakers, as
probabilities scaled to sum to 1.
"""

from __future__ import annotations

import statistics
from collections import defaultdict
from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS
from open_familyoffice.strategies.football.situational.football_promoted_away_start import previous

# Each second division and the top division that its relegated clubs come from.
TOP = {"E1": "E0", "D2": "D1", "I2": "I1", "SP2": "SP1"}
HOME, AWAY = 0, 2  # the home and the away outcomes


class Seasons:
    """The clubs that played in each division's seasons, from the matches read."""

    def __init__(self) -> None:
        """Start with no matches read."""
        # pragma: no mutate, equivalent: history[None:] reads the same matches as history[0:]
        self.seen = 0  # pragma: no mutate
        self.teams: defaultdict[tuple[str, str], set[str]] = defaultdict(set)

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the matches of ``history`` that were not read before.

        Args:
            history: The matches before the date, in order; each call extends the last one.
        """
        for match in history[self.seen :]:
            self.teams[(match.division, match.season)].update((match.home, match.away))
        self.seen = len(history)

    def relegated(self, division: str, season: str, team: str) -> bool:
        """Whether ``team`` played in the top division above ``division`` the season before.

        Args:
            division: A second division's code, a key of :data:`TOP`.
            season: The season code.
            team: The club's name.

        Returns:
            True when the top division's season before has matches of ``team``.
        """
        return team in self.teams.get((TOP[division], previous(season)), set())


def forecast(match: betting.Match, seasons: Seasons) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on one blind second-division fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        seasons: The clubs of each season, read from the matches before the date.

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
    home = seasons.relegated(match.division, match.season, match.home)
    away = seasons.relegated(match.division, match.season, match.away)
    bets: tuple[betting.Bet, ...] = ()
    if home != away:
        side = HOME if home else AWAY
        book, prices = max(quotes, key=lambda bq: bq[1][side])
        bets = (betting.Bet(side, 1.0, book, prices[side]),)
    return betting.Forecast(match.key, probs, bets)


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    _params: Mapping[str, Any],
    state: Seasons | None = None,
) -> tuple[list[betting.Forecast], Seasons]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures.
        _params: The strategy's parameters; the rule reads none of them.
        state: The :class:`Seasons` read on the last call, or None on the first.

    Returns:
        ``(forecasts, seasons)``: a forecast for each second-division fixture with prices.
    """
    seasons = state if state is not None else Seasons()
    seasons.read(history)
    second = [m for m in upcoming if m.division in TOP]
    return [fc for m in second if (fc := forecast(m, seasons)) is not None], seasons
