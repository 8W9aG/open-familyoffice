"""Back the home team when the away team is on a consecutive away match.

The claim is that odds understate the extra drag of a second straight away trip.
A team's away run counts its consecutive away league matches before the fixture
date, in the same division and season. When the away team's run is at least
``min_away_run``, the rule bets one unit on the home team to win. The bet uses
the best pre-match price among the individual bookmakers. The forecast for the
scoring checks is the mean odds across the same bookmakers, scaled to sum to 1.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational import (
    football_heavy_defeat_rebound as rebound,
)
from open_familyoffice.strategies.football.situational.football_season_start_reversion import HOME


class Records:
    """Consecutive away league matches played by each team in a division and season."""

    def __init__(self) -> None:
        """Start with no matches read."""
        # pragma: no mutate, equivalent: history[None:] reads the same matches as history[0:]
        self.seen = 0  # pragma: no mutate
        self.away_runs: dict[tuple[str, str, str], int] = {}

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the matches of ``history`` that were not read before.

        Args:
            history: The matches before the date, in order; each call extends the last one.
        """
        for match in history[self.seen :]:
            if match.home_goals is None or match.away_goals is None:
                continue
            self.away_runs[(match.division, match.season, match.home)] = 0
            away_key = (match.division, match.season, match.away)
            self.away_runs[away_key] = self.away_runs.get(away_key, 0) + 1
        self.seen = len(history)

    def on_away_break(self, match: betting.Match, min_away_run: int) -> bool:
        """Whether the away team played at least ``min_away_run`` straight away matches.

        Args:
            match: A fixture of the division and season.
            min_away_run: The least number of prior consecutive away matches.

        Returns:
            True when the away team's prior away run is at least ``min_away_run``.
        """
        key = (match.division, match.season, match.away)
        return self.away_runs.get(key, 0) >= min_away_run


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
        params: The strategy's parameters: ``min_away_run``.
        state: The :class:`Records` read on the last call, or None on the first.

    Returns:
        ``(forecasts, records)``: a forecast for each fixture with prices.
    """
    records = state if state is not None else Records()
    records.read(history)
    min_away_run = int(params["min_away_run"])
    found = [
        rebound.priced(m, HOME if records.on_away_break(m, min_away_run) else None)
        for m in upcoming
    ]
    return [fc for fc in found if fc is not None], records
