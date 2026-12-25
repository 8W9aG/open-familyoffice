"""Back the opponent of a team that is already relegated.

The claim is that a team that can't escape the automatic relegation places has no reason to
win its remaining league matches. Its price still comes from its season, so its opponent is
too long. The rule keeps each division's table for the season from the matches before the
date, with the :class:`football_leader_fade_run_in.Tables` of that unit. A win gets 3 points
and a draw 1. A season has ``2 * (teams - 1)`` rounds, where ``teams`` is the number of teams
seen in the division's season. A team's matches left are the rounds less its matches played.
They are never fewer than 0. A team's highest total is its points plus 3 for each match it has
left. The parameter ``<division>_relegated`` gives the number of automatic relegation places.
A team is doomed when at least ``teams - relegated`` other teams have more points now than the
team's highest total. A tie on points doesn't count, because the rule doesn't apply the
tie-breaks. No team is doomed before every team has played ``teams - 1`` matches. This guards
against a table that doesn't yet hold every team. In each match of a doomed team, the rule
bets one unit on the opponent to win, unless the opponent is doomed too. The bet is at the
best price among the individual bookmakers.
The forecast for the scoring checks is the mean odds across the same bookmakers, as
probabilities scaled to sum to 1. The forecast and the bet come from
:mod:`football_heavy_defeat_rebound`.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.football_leader_fade_run_in import WIN, Tables
from open_familyoffice.strategies.football.situational.football_heavy_defeat_rebound import priced
from open_familyoffice.strategies.football.situational.football_season_start_reversion import (
    AWAY,
    HOME,
)


def doomed(tables: Tables, division: str, season: str, relegated: int) -> frozenset[str]:
    """The teams of the division's season that can't finish above the relegated places.

    Args:
        tables: The tables read from the matches before the date.
        division: The division code.
        season: The season code.
        relegated: The number of automatic relegation places.

    Returns:
        Each team whose highest final total is below the points of at least
        ``teams - relegated`` other teams. It is empty when a team has played fewer than
        ``teams - 1`` matches.
    """
    rows = tables.rows.get((division, season))
    if not rows:
        return frozenset()
    teams = len(rows)
    if min(row[3] for row in rows.values()) < teams - 1:
        return frozenset()
    rounds = 2 * (teams - 1)
    found = set()
    for team, row in rows.items():
        reach = row[0] + WIN * max(rounds - row[3], 0)
        above = sum(1 for other, o in rows.items() if other != team and o[0] > reach)
        if above >= teams - relegated:
            found.add(team)
    return frozenset(found)


def side(match: betting.Match, tables: Tables, params: Mapping[str, Any]) -> int | None:
    """The outcome to back in ``match``, or None when the rule doesn't bet it.

    Args:
        match: The fixture.
        tables: The tables read from the matches before the date.
        params: The strategy's parameters: ``<division>_relegated`` for each division.

    Returns:
        AWAY when only the home team is doomed, HOME when only the away team is, or None.
        It is None for a division with no ``_relegated`` parameter.
    """
    relegated = params.get(f"{match.division}_relegated")
    if relegated is None:
        return None
    down = doomed(tables, match.division, match.season, int(relegated))
    home, away = match.home in down, match.away in down
    if home and not away:
        return AWAY
    return HOME if away and not home else None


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
        params: The strategy's parameters: ``<division>_relegated`` for each division.
        state: The :class:`Tables` read on the last call, or None on the first.

    Returns:
        ``(forecasts, tables)``: a forecast for each fixture with prices.
    """
    tables = state if state is not None else Tables()
    tables.read(history)
    found = [priced(m, side(m, tables, params)) for m in upcoming]
    return [fc for fc in found if fc is not None], tables
