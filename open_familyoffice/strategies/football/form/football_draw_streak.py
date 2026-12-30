"""Back the draw when either team drew its last league matches in a row.

The claim is that odds underprice the draw after a team plays three straight draws.
A team's draw streak counts its consecutive drawn league matches before the match date,
in the same division and season. When either team's streak is at least ``min_draws``,
the rule bets one unit on the draw. The bet uses the best pre-match price among
individual bookmakers. The forecast for scoring checks is the mean odds across the
same bookmakers, scaled to sum to 1.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational import (
    football_heavy_defeat_rebound as rebound,
)
from open_familyoffice.strategies.football.situational.football_season_start_reversion import DRAW


class Records:
    """Consecutive drawn league matches for each team in a division and season."""

    def __init__(self) -> None:
        """Start with no matches read."""
        # pragma: no mutate, equivalent: history[None:] reads the same matches as history[0:]
        self.seen = 0  # pragma: no mutate
        self.streaks: dict[tuple[str, str, str], int] = {}

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the matches of ``history`` that were not read before.

        Args:
            history: The matches before the date, in order; each call extends the last one.
        """
        for match in history[self.seen :]:
            if match.home_goals is None or match.away_goals is None:
                continue
            drew = match.home_goals == match.away_goals
            for team in (match.home, match.away):
                key = (match.division, match.season, team)
                self.streaks[key] = self.streaks.get(key, 0) + 1 if drew else 0
        self.seen = len(history)

    def on_draw_streak(self, match: betting.Match, min_draws: int) -> bool:
        """Whether either team drew at least ``min_draws`` straight league matches.

        Args:
            match: A fixture of the division and season.
            min_draws: The least number of prior consecutive draws.

        Returns:
            True when the home or away team's prior draw streak is at least ``min_draws``.
        """
        home = self.streaks.get((match.division, match.season, match.home), 0)
        away = self.streaks.get((match.division, match.season, match.away), 0)
        return home >= min_draws or away >= min_draws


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
        params: The strategy's parameters: ``min_draws``.
        state: The :class:`Records` read on the last call, or None on the first.

    Returns:
        ``(forecasts, records)``: a forecast for each fixture with prices.
    """
    records = state if state is not None else Records()
    records.read(history)
    min_draws = int(params["min_draws"])
    found = [
        rebound.priced(m, DRAW if records.on_draw_streak(m, min_draws) else None) for m in upcoming
    ]
    return [fc for fc in found if fc is not None], records
