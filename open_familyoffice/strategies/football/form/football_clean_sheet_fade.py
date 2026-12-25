"""Back the opponent of the team that conceded no goal in each of its last league matches.

The claim is that the odds overreact to a run of clean sheets. Then the team with the run is
too short in its next match, and its opponent is too long. A team's run is the number of league
matches in a row in which it conceded no goal. It counts only matches before the match date, in
the same division and season. The rule bets only when exactly one team of a fixture has a run
of at least ``min_clean`` matches. It then bets one unit on the other team to win. The bet is at
the best price among the individual bookmakers. The forecast for the scoring checks is the mean
odds across the same bookmakers, as probabilities scaled to sum to 1. The forecast and the bet
come from :mod:`football_heavy_defeat_rebound`.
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
    """The number of league matches in a row in which each team conceded no goal."""

    def __init__(self) -> None:
        """Start with no matches read."""
        super().__init__()
        self.runs: dict[tuple[str, str, str], int] = {}

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the matches of ``history`` that were not read before.

        Args:
            history: The matches before the date, in order; each call extends the last one.
        """
        for match in history[self.seen :]:
            if match.home_goals is None or match.away_goals is None:
                continue
            for team, conceded in ((match.home, match.away_goals), (match.away, match.home_goals)):
                key = (match.division, match.season, team)
                self.runs[key] = self.runs.get(key, 0) + 1 if conceded == 0 else 0
        self.seen = len(history)

    def clean(self, match: betting.Match, team: str, min_clean: int) -> bool:
        """Whether the team conceded no goal in at least ``min_clean`` league matches in a row.

        Args:
            match: A fixture of the team's division and season.
            team: The team's name.
            min_clean: The least number of clean sheets in a row that is a run.

        Returns:
            True for a run. False for a shorter run, or when the team has no previous match in
            the division and season.
        """
        return self.runs.get((match.division, match.season, team), 0) >= min_clean


def side(match: betting.Match, records: Records, min_clean: int) -> int | None:
    """The outcome to back in ``match``, or None when the rule does not bet it.

    Args:
        match: The fixture.
        records: The records read from the matches before the date.
        min_clean: The least number of clean sheets in a row that is a run.

    Returns:
        AWAY when only the home team has a run, HOME when only the away team has one, or None.
    """
    home = records.clean(match, match.home, min_clean)
    away = records.clean(match, match.away, min_clean)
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
        params: The strategy's parameters: ``min_clean``.
        state: The :class:`Records` read on the last call, or None on the first.

    Returns:
        ``(forecasts, records)``: a forecast for each fixture with prices.
    """
    records = state if state is not None else Records()
    records.read(history)
    min_clean = int(params["min_clean"])
    found = [rebound.priced(m, side(m, records, min_clean)) for m in upcoming]
    return [fc for fc in found if fc is not None], records
