"""Back the favourite that lost its last league match as the favourite, in its next match.

The claim is that the odds overreact to one upset defeat of a favourite. So the team is too
long in its next match when it is the favourite again. A team's previous match is its last
match in the same division and season before the match date. An upset is a defeat in a match
in which the team's fair probability to win was at least ``min_prob``. The rule looks for a
team with an upset whose fair probability to win in the fixture is at least ``min_prob``. It
bets one unit on that team to win. The fair probability is the mean odds across the individual
bookmakers, as probabilities scaled to sum to 1. The forecast and the bet come from
:mod:`football_heavy_defeat_rebound`.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational import (
    football_heavy_defeat_rebound as rebound,
)
from open_familyoffice.strategies.football.situational.football_season_start_reversion import (
    AWAY,
    HOME,
)


class Records:
    """For each team, its fair probability to win and its goal margin in its last match."""

    def __init__(self) -> None:
        """Start with no matches read."""
        # pragma: no mutate, equivalent: history[None:] reads the same matches as history[0:]
        self.seen = 0  # pragma: no mutate
        self.last: dict[tuple[str, str, str], tuple[float, int] | None] = {}

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the matches of ``history`` that were not read before.

        Args:
            history: The matches before the date, in order; each call extends the last one.
        """
        for match in history[self.seen :]:
            if match.home_goals is None or match.away_goals is None:
                continue
            margin = match.home_goals - match.away_goals
            priced = rebound.priced(match, None)
            for team, side, sign in ((match.home, HOME, 1), (match.away, AWAY, -1)):
                key = (match.division, match.season, team)
                self.last[key] = None if priced is None else (priced.probs[side], sign * margin)
        self.seen = len(history)

    def upset(self, match: betting.Match, team: str, min_prob: float) -> bool:
        """Whether the team lost its previous match at a fair probability of at least ``min_prob``.

        Args:
            match: A fixture of the team's division and season.
            team: The team's name.
            min_prob: The least fair probability to win that makes the team the favourite.

        Returns:
            True for an upset. False for any other result, or when the team has no previous
            match in the division and season, or that match had no prices.
        """
        last = self.last.get((match.division, match.season, team))
        return last is not None and last[0] >= min_prob and last[1] < 0


def forecast(match: betting.Match, records: Records, min_prob: float) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        records: The records read from the matches before the date.
        min_prob: The least fair probability to win that makes a team the favourite.

    Returns:
        The forecast with its bet, or None when no bookmaker has all three prices.
    """
    found = rebound.priced(match, None)
    if found is None:
        return None
    for team, side in ((match.home, HOME), (match.away, AWAY)):
        if found.probs[side] >= min_prob and records.upset(match, team, min_prob):
            return rebound.priced(match, side)
    return found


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
        params: The strategy's parameters: ``min_prob``.
        state: The :class:`Records` read on the last call, or None on the first.

    Returns:
        ``(forecasts, records)``: a forecast for each fixture with prices.
    """
    records = state if state is not None else Records()
    records.read(history)
    min_prob = float(params["min_prob"])
    found = [forecast(m, records, min_prob) for m in upcoming]
    return [fc for fc in found if fc is not None], records
