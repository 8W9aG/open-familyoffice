"""Back the home team in its last home league match of the season.

The claim is that the home team plays harder in its last home match, its farewell to its fans.
The bookmakers give that match no special price. A division's size is the
number of different teams in its matches before the date in the same season. In a double
round robin of ``n`` teams, each team plays ``n - 1`` home matches. So a fixture is the home
team's last home match when that team played exactly ``n - 2`` home matches before the date.
The rule bets one unit on the home team to win in that match only. The bet is at the best
price among the individual bookmakers. The forecast for the scoring checks is the mean odds
across the same bookmakers, as probabilities scaled to sum to 1. The forecast and the bet come
from :mod:`football_heavy_defeat_rebound`.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational import (
    football_heavy_defeat_rebound as rebound,
)
from open_familyoffice.strategies.football.situational.football_season_start_reversion import HOME

# The least division size at which the count can find a last home match. Before each team
# played once, the size is too small, and a count of size - 2 could come in the first round.
# Each of the divisions that the unit bets has had 16 teams or more in each season.
MIN_TEAMS = 12


class Records:
    """The teams and each team's number of home matches in each division and season."""

    def __init__(self) -> None:
        """Start with no matches read."""
        # pragma: no mutate, equivalent: history[None:] reads the same matches as history[0:]
        self.seen = 0  # pragma: no mutate
        self.teams: dict[tuple[str, str], set[str]] = {}
        self.homes: dict[tuple[str, str, str], int] = {}

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the matches of ``history`` that were not read before.

        A fixture counts whether or not its result is known, since it is in the schedule.

        Args:
            history: The matches before the date, in order; each call extends the last one.
        """
        for match in history[self.seen :]:
            teams = self.teams.setdefault((match.division, match.season), set())
            teams.update((match.home, match.away))
            key = (match.division, match.season, match.home)
            self.homes[key] = self.homes.get(key, 0) + 1
        self.seen = len(history)

    def last_home(self, match: betting.Match) -> bool:
        """Whether ``match`` is its home team's last home match of the season.

        Args:
            match: A fixture on the date after the matches read.

        Returns:
            True when the division has at least :data:`MIN_TEAMS` teams and the home team
            played exactly two fewer home matches than that number before the date.
        """
        size = len(self.teams.get((match.division, match.season), ()))
        # None for a team with no home match: the size bound keeps size - 2 above 0.
        played = self.homes.get((match.division, match.season, match.home))
        return size >= MIN_TEAMS and played == size - 2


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
        params: The strategy's parameters, which the rule doesn't read.
        state: The :class:`Records` read on the last call, or None on the first.

    Returns:
        ``(forecasts, records)``: a forecast for each fixture with prices.
    """
    del params  # the rule has no free parameter
    records = state if state is not None else Records()
    records.read(history)
    found = [rebound.priced(m, HOME if records.last_home(m) else None) for m in upcoming]
    return [fc for fc in found if fc is not None], records
