"""Back the opponents of clubs newly promoted from the tier below, for the whole season.

This is a trial in the family of :mod:`football_promoted_away_start`, which backed promoted
clubs away from home early in the season. The D2 report found that clubs new to D2 from the
third tier won less often than their prices said. This unit bets on the other club. A newly
promoted club is in this season's division. The season before, it played no match in that
division, and no match in the division above it (:data:`ABOVE`).
So a club relegated from above is not promoted. In each league match of a promoted club, at
home and away, the rule bets one unit on the other club to win. The bet is at the best price
among the individual bookmakers. A match between two promoted clubs isn't bet. The forecast for the
scoring checks is the mean odds across the same bookmakers, as probabilities scaled to sum
to 1.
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

# Each division that the rule bets, and the division above it, or None for a top division.
ABOVE: dict[str, str | None] = {
    "E0": None, "E1": "E0", "E2": "E1", "E3": "E2",
    "D1": None, "D2": "D1", "I1": None, "I2": "I1",
    "SP1": None, "SP2": "SP1", "G1": None, "P1": None,
}  # fmt: skip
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

    def promoted(self, division: str, season: str, team: str) -> bool:
        """Whether ``team`` came up to ``division`` from the tier below in ``season``.

        Args:
            division: A division code, a key of :data:`ABOVE`.
            season: The season code.
            team: The club's name.

        Returns:
            True when the season before has matches of the division, and of the division
            above when there is one, and ``team`` played in neither.
        """
        before = previous(season)
        above = ABOVE[division]
        same = self.teams.get((division, before))
        upper = self.teams.get((above, before)) if above else set()
        if not same or upper is None:
            return False
        return team not in same and team not in upper


def forecast(match: betting.Match, seasons: Seasons) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on one blind fixture.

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
    home = seasons.promoted(match.division, match.season, match.home)
    away = seasons.promoted(match.division, match.season, match.away)
    bets: tuple[betting.Bet, ...] = ()
    if home != away:
        side = AWAY if home else HOME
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
        ``(forecasts, seasons)``: a forecast for each fixture of a bet division with prices.
    """
    seasons = state if state is not None else Seasons()
    seasons.read(history)
    bet = [m for m in upcoming if m.division in ABOVE]
    return [fc for m in bet if (fc := forecast(m, seasons)) is not None], seasons
