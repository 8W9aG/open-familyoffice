"""Back the opponent of the team that won each of its last league matches.

The claim is that the odds overreact to a winning streak. Then the team on the streak is too
short in its next match, and its opponent is too long. A team's streak is the number of league
matches that it won in a row. It counts only matches before the match date, in the same
division and season. The rule bets only when exactly one team of a fixture has a streak of at
least ``min_wins`` matches. It then bets one unit on the other team to win. The bet is at the
best price among the individual bookmakers. The forecast for the scoring checks is the mean
odds across the same bookmakers, as probabilities scaled to sum to 1. This is a trial in the
family of ``football-losing-streak``, which backed the team on a losing streak.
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


class Records(rebound.Records):
    """The number of league matches in a row that each team won, in each division and season."""

    def __init__(self) -> None:
        """Start with no matches read."""
        super().__init__()
        self.streaks: dict[tuple[str, str, str], int] = {}

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the matches of ``history`` that were not read before.

        Args:
            history: The matches before the date, in order; each call extends the last one.
        """
        for match in history[self.seen :]:
            if match.home_goals is None or match.away_goals is None:
                continue
            margin = match.home_goals - match.away_goals
            for team, won in ((match.home, margin > 0), (match.away, margin < 0)):
                key = (match.division, match.season, team)
                self.streaks[key] = self.streaks.get(key, 0) + 1 if won else 0
        self.seen = len(history)

    def on_streak(self, match: betting.Match, team: str, min_wins: int) -> bool:
        """Whether the team won at least ``min_wins`` league matches in a row before the match.

        Args:
            match: A fixture of the team's division and season.
            team: The team's name.
            min_wins: The least number of wins in a row that is a winning streak.

        Returns:
            True for a winning streak. False for a shorter streak, or when the team has no
            previous match in the division and season.
        """
        return self.streaks.get((match.division, match.season, team), 0) >= min_wins


def side(match: betting.Match, records: Records, min_wins: int) -> int | None:
    """The outcome to back in ``match``, or None when the rule does not bet it.

    Args:
        match: The fixture.
        records: The records read from the matches before the date.
        min_wins: The least number of wins in a row that is a winning streak.

    Returns:
        AWAY when only the home team is on a streak, HOME when only the away team is, or None.
    """
    home = records.on_streak(match, match.home, min_wins)
    away = records.on_streak(match, match.away, min_wins)
    if home == away:
        return None
    return AWAY if home else HOME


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
        params: The strategy's parameters: ``min_wins``.
        state: The :class:`Records` read on the last call, or None on the first.

    Returns:
        ``(forecasts, records)``: a forecast for each fixture with prices.
    """
    records = state if state is not None else Records()
    records.read(history)
    min_wins = int(params["min_wins"])
    found = [rebound.priced(m, side(m, records, min_wins)) for m in upcoming]
    return [fc for fc in found if fc is not None], records
