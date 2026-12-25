"""Back the team that dominated its last league meetings with the opponent.

The claim is that a bookmaker's rating gives each team one number, so its price misses how two
teams play against each other. A run of results between the same two teams can show such a
matchup. The meetings of two teams are their league matches at either ground, in any division
and season read before the fixture's date. A meeting more than ``max_days`` days before the
fixture does not count. When the two teams have at least ``meetings`` meetings in that window,
the rule reads the last ``meetings`` of them. A team dominates when it won at least ``min_wins``
of them and the other team won none. The rule bets one unit on that team to win, at the best
price among the individual bookmakers. The forecast for the scoring checks is the mean odds
across the same bookmakers, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import date
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.calibration.football_mid_priced_fade import EVERY_MATCH
from open_familyoffice.strategies.football.pricing.football_close_match_draws import (
    forecast as market_forecast,
)
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS
from open_familyoffice.strategies.football.situational.football_season_start_reversion import (
    AWAY,
    HOME,
)

MEETINGS = 5  # the number of last meetings that the rule reads.
MIN_WINS = 4  # the least wins in those meetings of the team that dominates.
MAX_DAYS = 2190  # the most days before the fixture that a meeting counts (about six years).


class Meetings:
    """The date and the winner of each league meeting of each pair of teams."""

    def __init__(self) -> None:
        """Start with no matches read."""
        # pragma: no mutate, equivalent: history[None:] reads the same matches as history[0:]
        self.seen = 0  # pragma: no mutate
        self.results: dict[frozenset[str], list[tuple[date, str | None]]] = {}

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the matches of ``history`` that were not read before.

        Args:
            history: The matches before the date, in order; each call extends the last one.
        """
        for match in history[self.seen :]:
            outcome = match.outcome
            if outcome is None:
                continue
            winner = {HOME: match.home, AWAY: match.away}.get(outcome)
            pair = frozenset((match.home, match.away))
            self.results.setdefault(pair, []).append((match.played, winner))
        self.seen = len(history)

    def dominant(
        self, match: betting.Match, count: int, min_wins: int, max_days: int
    ) -> int | None:
        """The side of ``match`` whose team dominated the last meetings, or None.

        Args:
            match: The fixture.
            count: The number of last meetings to read.
            min_wins: The least wins in those meetings of the team that dominates.
            max_days: The most days before the fixture that a meeting counts.

        Returns:
            HOME or AWAY for the team that won at least ``min_wins`` of the last ``count``
            meetings while the other team won none, or None.
        """
        past = self.results.get(frozenset((match.home, match.away)), [])
        recent = [w for day, w in past if (match.played - day).days <= max_days]
        if len(recent) < count:
            return None
        last = recent[-count:]
        home, away = last.count(match.home), last.count(match.away)
        if home >= min_wins and away == 0:
            return HOME
        if away >= min_wins and home == 0:
            return AWAY
        return None


def forecast(
    match: betting.Match, meetings: Meetings, params: Mapping[str, Any]
) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        meetings: The meetings read from the matches before the date.
        params: The strategy's parameters: ``meetings``, ``min_wins`` and ``max_days``.

    Returns:
        The forecast with its bet, or None when no bookmaker has all three prices.
    """
    fc = market_forecast(match, EVERY_MATCH)
    if fc is None:
        return None
    side = meetings.dominant(
        match,
        int(params.get("meetings", MEETINGS)),
        int(params.get("min_wins", MIN_WINS)),
        int(params.get("max_days", MAX_DAYS)),
    )
    if side is None:
        return betting.Forecast(fc.match_key, fc.probs)
    quotes = [(book, q) for book in BOOKS if (q := match.three_way(book, football.PRE))]
    book, prices = max(quotes, key=lambda bq: bq[1][side])
    return betting.Forecast(fc.match_key, fc.probs, (betting.Bet(side, 1.0, book, prices[side]),))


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
        params: The strategy's parameters: ``meetings``, ``min_wins`` and ``max_days``.
        state: The :class:`Meetings` read on the last call, or None on the first.

    Returns:
        ``(forecasts, meetings)``: a forecast for each fixture with prices.
    """
    meetings = state if state is not None else Meetings()
    meetings.read(history)
    found = [forecast(m, meetings, params) for m in upcoming]
    return [fc for fc in found if fc is not None], meetings
