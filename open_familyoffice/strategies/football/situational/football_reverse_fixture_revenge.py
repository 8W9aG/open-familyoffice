"""Back the team that lost the reverse fixture heavily, in the return match.

The claim is that bettors anchor on the season's first meeting of two teams. So the team that
lost it heavily is too long in the return match. The reverse fixture is the last earlier league
match of the same two teams, at either ground. It is in the same division and season, before the
match date. A heavy loss is a loss by at least ``min_margin`` goals. When one team of a fixture lost
the reverse fixture heavily, the rule bets one unit on that team to win. The bet is at the best
price among the individual bookmakers. The forecast for the scoring checks is the mean odds
across the same bookmakers, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

import statistics
from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS
from open_familyoffice.strategies.football.situational.football_season_start_reversion import (
    AWAY,
    HOME,
)


class Meetings:
    """The goal margin of the last meeting of each pair of teams in each division and season."""

    def __init__(self) -> None:
        """Start with no matches read."""
        # pragma: no mutate, equivalent: history[None:] reads the same matches as history[0:]
        self.seen = 0  # pragma: no mutate
        self.margins: dict[tuple[str, str, str, str], int] = {}

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the matches of ``history`` that were not read before.

        Args:
            history: The matches before the date, in order; each call extends the last one.
        """
        for match in history[self.seen :]:
            if match.home_goals is None or match.away_goals is None:
                continue
            margin = match.home_goals - match.away_goals
            self.margins[(match.division, match.season, match.home, match.away)] = margin
            self.margins[(match.division, match.season, match.away, match.home)] = -margin
        self.seen = len(history)

    def margin(self, match: betting.Match, team: str, opponent: str) -> int | None:
        """The goal margin for ``team`` in its last meeting with ``opponent``.

        Args:
            match: A fixture of the two teams' division and season.
            team: The team's name.
            opponent: The opponent's name.

        Returns:
            The team's goals less the opponent's in their last meeting of the division and
            season, or None when they have not met in it.
        """
        return self.margins.get((match.division, match.season, team, opponent))


def _side(match: betting.Match, meetings: Meetings, min_margin: int) -> int | None:
    """The outcome to back in ``match``, or None when the rule does not bet it.

    Args:
        match: The fixture.
        meetings: The meetings read from the matches before the date.
        min_margin: The least losing margin in goals that is a heavy loss.

    Returns:
        HOME or AWAY for the team that lost the reverse fixture heavily, or None.
    """
    margin = meetings.margin(match, match.home, match.away)
    if margin is None:
        return None
    if margin <= -min_margin:
        return HOME
    if margin >= min_margin:
        return AWAY
    return None


def forecast(match: betting.Match, meetings: Meetings, min_margin: int) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        meetings: The meetings read from the matches before the date.
        min_margin: The least losing margin in goals that is a heavy loss.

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
    bets: tuple[betting.Bet, ...] = ()
    side = _side(match, meetings, min_margin)
    if side is not None:
        book, prices = max(quotes, key=lambda bq: bq[1][side])
        bets = (betting.Bet(side, 1.0, book, prices[side]),)
    return betting.Forecast(match.key, probs, bets)


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Meetings | None = None,
) -> tuple[list[betting.Forecast], Meetings]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``min_margin``.
        state: The :class:`Meetings` read on the last call, or None on the first.

    Returns:
        ``(forecasts, meetings)``: a forecast for each fixture with prices.
    """
    meetings = state if state is not None else Meetings()
    meetings.read(history)
    min_margin = int(params["min_margin"])
    found = [forecast(m, meetings, min_margin) for m in upcoming]
    return [fc for fc in found if fc is not None], meetings
