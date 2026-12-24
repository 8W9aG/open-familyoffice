"""Back promoted teams away from home in the first quarter of the season.

Deutscher, Frick and Ötting (2018) find that the odds underrate newly promoted teams at the
start of a Bundesliga season. The effect is largest in their away matches. A promoted team is a
team in this season's division that played no match in the same division the season before.
The rule bets one unit on the promoted team to win in each of its away matches. It bets only
among the team's first ``matches`` league matches of the season. The bet is at the best price
among the individual bookmakers. A match between two promoted teams isn't bet. The forecast
for the scoring checks is the mean odds across the same bookmakers, as probabilities scaled to
sum to 1.
"""

from __future__ import annotations

import statistics
from collections import defaultdict
from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS

MATCHES = 9  # the first quarter of a 34- or 38-round season
AWAY = 2  # the away outcome


def previous(season: str) -> str:
    """The code of the season before ``season``.

    Args:
        season: A four-digit season code, such as "2324".

    Returns:
        The code of the season before, such as "2223". The season before "0001" is "9900".
    """
    first = int(season[:2])
    return f"{(first - 1) % 100:02d}{first:02d}"


class Seasons:
    """The teams of each division's seasons, and the matches each team played in a season."""

    def __init__(self) -> None:
        """Start with no matches read."""
        # pragma: no mutate, equivalent: history[None:] reads the same matches as history[0:]
        self.seen = 0  # pragma: no mutate
        self.teams: defaultdict[tuple[str, str], set[str]] = defaultdict(set)
        self.played: defaultdict[tuple[str, str, str], int] = defaultdict(int)

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the matches of ``history`` that were not read before.

        Args:
            history: The matches before the date, in order; each call extends the last one.
        """
        for match in history[self.seen :]:
            for team in (match.home, match.away):
                self.teams[(match.division, match.season)].add(team)
                self.played[(match.division, match.season, team)] += 1
        self.seen = len(history)

    def promoted(self, division: str, season: str, team: str) -> bool:
        """Whether ``team`` is new to ``division`` in ``season``.

        Args:
            division: The division code.
            season: The season code.
            team: The team's name.

        Returns:
            True when the season before has matches in the division and none of ``team``.
        """
        before = self.teams.get((division, previous(season)))
        return bool(before) and team not in before  # type: ignore[operator]


def forecast(match: betting.Match, seasons: Seasons, matches: int) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        seasons: The teams and the matches played, read from the matches before the date.
        matches: How many of a promoted team's first league matches of the season are bet.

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
    away_new = seasons.promoted(match.division, match.season, match.away)
    home_new = seasons.promoted(match.division, match.season, match.home)
    early = seasons.played[(match.division, match.season, match.away)] < matches
    bets: tuple[betting.Bet, ...] = ()
    if away_new and not home_new and early:
        book, prices = max(quotes, key=lambda bq: bq[1][AWAY])
        bets = (betting.Bet(AWAY, 1.0, book, prices[AWAY]),)
    return betting.Forecast(match.key, probs, bets)


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Seasons | None = None,
) -> tuple[list[betting.Forecast], Seasons]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``matches``.
        state: The :class:`Seasons` read on the last call, or None on the first.

    Returns:
        ``(forecasts, seasons)``.
    """
    seasons = state if state is not None else Seasons()
    seasons.read(history)
    matches = int(params.get("matches", MATCHES))
    return [fc for m in upcoming if (fc := forecast(m, seasons, matches)) is not None], seasons
