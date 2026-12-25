"""Back the opponent of the league leader in the last quarter of the season.

The claim is that the leader of a division is too short in the run-in, so its opponent is too
long. The rule keeps each division's table for the season from the matches before the date. A
win gets 3 points and a draw 1. The order is points, then goal difference, then goals scored.
The leader is the first team in that order. When two teams are level on all three, there is no
leader. A season has ``2 * (teams - 1)`` rounds, where ``teams`` is the number of teams seen in
the division's season. The leader is in its run-in when it has played at least ``run_in`` of
those rounds. In each match of the leader in its run-in, the rule bets one unit on the opponent
to win. The bet is at the best price among the individual bookmakers. The forecast for the
scoring checks is the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
The forecast and the bet come from :mod:`football_heavy_defeat_rebound`.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational.football_heavy_defeat_rebound import priced
from open_familyoffice.strategies.football.situational.football_season_start_reversion import (
    AWAY,
    HOME,
)

WIN = 3  # the points for a win

Season = tuple[str, str]  # (division, season)


class Tables:
    """Each division's table for each season, from the played matches read so far."""

    def __init__(self) -> None:
        """Start with no matches read."""
        # pragma: no mutate, equivalent: history[None:] reads the same matches as history[0:]
        self.seen = 0  # pragma: no mutate
        # (points, goal difference, goals scored, matches played) by team, for each season
        self.rows: dict[Season, dict[str, list[int]]] = {}

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the matches of ``history`` that were not read before.

        Args:
            history: The matches before the date, in order; each call extends the last one.
        """
        for match in history[self.seen :]:
            if match.home_goals is None or match.away_goals is None:
                continue
            rows = self.rows.setdefault((match.division, match.season), {})
            sides = ((match.home, match.home_goals, match.away_goals),
                     (match.away, match.away_goals, match.home_goals))  # fmt: skip
            for team, scored, conceded in sides:
                row = rows.setdefault(team, [0, 0, 0, 0])
                if scored > conceded:
                    row[0] += WIN
                elif scored == conceded:
                    row[0] += 1
                row[1] += scored - conceded
                row[2] += scored
                row[3] += 1
        self.seen = len(history)

    def leader(self, division: str, season: str) -> str | None:
        """The team first in the table on points, then goal difference, then goals scored.

        Args:
            division: The division code.
            season: The season code.

        Returns:
            The leader, or None when the season has no played match, or when the first two
            teams are level on points, goal difference and goals scored.
        """
        rows = self.rows.get((division, season))
        if not rows:  # a played match adds both of its teams, so a season has none or two or more
            return None
        # pragma: no mutate, equivalent: matches played breaks no tie, as level teams give None
        ranked = sorted(rows, key=lambda t: rows[t][:3], reverse=True)  # pragma: no mutate
        if rows[ranked[0]][:3] == rows[ranked[1]][:3]:
            return None
        return ranked[0]

    def in_run_in(self, division: str, season: str, team: str, run_in: float) -> bool:
        """Whether the team has played at least ``run_in`` of its season's rounds.

        Args:
            division: The division code.
            season: The season code.
            team: A team in the season's table.
            run_in: The share of the rounds at which the run-in starts, such as 0.75.

        Returns:
            True when the team's matches played are at least ``run_in * 2 * (teams - 1)``.
        """
        rows = self.rows[(division, season)]
        rounds = 2 * (len(rows) - 1)
        return rows[team][3] >= run_in * rounds


def side(match: betting.Match, tables: Tables, run_in: float) -> int | None:
    """The outcome to back in ``match``, or None when the rule doesn't bet it.

    Args:
        match: The fixture.
        tables: The tables read from the matches before the date.
        run_in: The share of the rounds at which the run-in starts.

    Returns:
        AWAY when the home team is the leader in its run-in, HOME when the away team is, or
        None.
    """
    top = tables.leader(match.division, match.season)
    if top not in (match.home, match.away):
        return None
    if not tables.in_run_in(match.division, match.season, top, run_in):
        return None
    return AWAY if top == match.home else HOME


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Tables | None = None,
) -> tuple[list[betting.Forecast], Tables]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``run_in``.
        state: The :class:`Tables` read on the last call, or None on the first.

    Returns:
        ``(forecasts, tables)``: a forecast for each fixture with prices.
    """
    tables = state if state is not None else Tables()
    tables.read(history)
    run_in = float(params["run_in"])
    found = [priced(m, side(m, tables, run_in)) for m in upcoming]
    return [fc for fc in found if fc is not None], tables
