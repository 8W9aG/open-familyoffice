"""Back the home team in the relegation places in the last quarter of the season.

The claim is that a team in the relegation places in the run-in plays each home match for its
place in the division. Its price comes from its bad season, so the price leaves out that motive.
The rule keeps each division's table for the season from the matches before the date, with the
:class:`football_leader_fade_run_in.Tables` of that unit. The order is points, then goal
difference, then goals scored. The parameter ``<division>_relegated`` gives the number of
relegation places, ``R``. A team is in the places when at least ``teams - R`` other teams are
above it or level with it on all three. So a team level with the team just above the places
counts as in them. The rule bets on the home team when four things are true. The home team is
in the places. It has played at least ``run_in`` of the season's rounds. It is not doomed by
:func:`football_doomed_team_fade.doomed`. The away team is not in the places. The bet is one
unit on the home team to win, at the best price among the individual bookmakers. The forecast
for the scoring checks is the mean odds across the same bookmakers, as probabilities scaled to
sum to 1. The forecast and the bet come from
:mod:`football_heavy_defeat_rebound`.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.football_leader_fade_run_in import Tables
from open_familyoffice.strategies.football.situational.football_heavy_defeat_rebound import priced
from open_familyoffice.strategies.football.situational.football_season_start_reversion import HOME
from open_familyoffice.strategies.football.table.football_doomed_team_fade import doomed


def in_places(tables: Tables, division: str, season: str, relegated: int) -> frozenset[str]:
    """The teams of the division's season in the bottom ``relegated`` places of the table.

    Args:
        tables: The tables read from the matches before the date.
        division: The division code.
        season: The season code.
        relegated: The number of relegation places.

    Returns:
        Each team with at least ``teams - relegated`` other teams above it or level with it on
        points, then goal difference, then goals scored. It is empty when the season has no
        played match.
    """
    rows = tables.rows.get((division, season), {})
    safe = len(rows) - relegated
    found = set()
    for team, row in rows.items():
        key = row[:3]
        others = [o for other, o in rows.items() if other != team]
        # pragma: no mutate, equivalent: o[:4] >= key holds when o[:3] == key
        level = sum(1 for o in others if o[:3] >= key)  # pragma: no mutate
        if level >= safe:
            found.add(team)
    return frozenset(found)


def side(match: betting.Match, tables: Tables, params: Mapping[str, Any]) -> int | None:
    """The outcome to back in ``match``, or None when the rule doesn't bet it.

    Args:
        match: The fixture.
        tables: The tables read from the matches before the date.
        params: The strategy's parameters: ``run_in`` and ``<division>_relegated``.

    Returns:
        HOME when the home team is in the relegation places, in its run-in and not doomed,
        and the away team is not in the places. Otherwise None, and also for a division with
        no ``_relegated`` parameter.
    """
    relegated = params.get(f"{match.division}_relegated")
    if relegated is None:
        return None
    places = in_places(tables, match.division, match.season, int(relegated))
    if match.home not in places or match.away in places:
        return None
    if not tables.in_run_in(match.division, match.season, match.home, float(params["run_in"])):
        return None
    if match.home in doomed(tables, match.division, match.season, int(relegated)):
        return None
    return HOME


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
        params: The strategy's parameters: ``run_in`` and ``<division>_relegated``.
        state: The :class:`Tables` read on the last call, or None on the first.

    Returns:
        ``(forecasts, tables)``: a forecast for each fixture with prices.
    """
    tables = state if state is not None else Tables()
    tables.read(history)
    found = [priced(m, side(m, tables, params)) for m in upcoming]
    return [fc for fc in found if fc is not None], tables
