"""Back the team that lost each of its last league matches, in its next match.

The claim is that the odds overreact to a losing streak, so the team on the streak is too long
in its next match. A team's streak is the number of league matches that it lost in a row. It
counts only matches before the match date, in the same division and season. When exactly one
team of a fixture has a streak of at least ``min_losses`` matches, the rule bets one unit on
that team to win. The bet is at the best price among the individual bookmakers. The forecast
for the scoring checks is the mean odds across the same bookmakers, as probabilities scaled to
sum to 1. The forecast and the bet come from :mod:`football_heavy_defeat_rebound`.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational import (
    football_heavy_defeat_rebound as rebound,
)


class Records(rebound.Records):
    """The number of league matches in a row that each team lost, in each division and season."""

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
            for team, lost in ((match.home, margin < 0), (match.away, margin > 0)):
                key = (match.division, match.season, team)
                self.streaks[key] = self.streaks.get(key, 0) + 1 if lost else 0
        self.seen = len(history)

    def beaten(self, match: betting.Match, team: str, min_margin: int) -> bool:
        """Whether the team lost at least ``min_margin`` league matches in a row before the match.

        The parent's name is kept so that its forecast reads this rule. Here ``min_margin``
        is the least number of losses in a row, not a goal margin.

        Args:
            match: A fixture of the team's division and season.
            team: The team's name.
            min_margin: The least number of losses in a row that is a losing streak.

        Returns:
            True for a losing streak. False for a shorter streak, or when the team has no
            previous match in the division and season.
        """
        return self.streaks.get((match.division, match.season, team), 0) >= min_margin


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
        params: The strategy's parameters: ``min_losses``.
        state: The :class:`Records` read on the last call, or None on the first.

    Returns:
        ``(forecasts, records)``: a forecast for each fixture with prices.
    """
    records = state if state is not None else Records()
    records.read(history)
    min_losses = int(params["min_losses"])
    found = [rebound.forecast(m, records, min_losses) for m in upcoming]
    return [fc for fc in found if fc is not None], records
