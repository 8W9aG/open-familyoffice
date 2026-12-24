"""Back the opponent of a champion that has already clinched the title.

The claim is that a team that can't lose the title has no reason to win its remaining league
matches. Its price still comes from its season, so its opponent is too long. The rule keeps
each division's table for the season from the matches before the date, with the
:class:`football_leader_fade_run_in.Tables` of that unit. A win gets 3 points and a draw 1. A
season has ``2 * (teams - 1)`` rounds, where ``teams`` is the number of teams seen in the
division's season. A team's matches left are the rounds less its matches played. They are never
fewer than 0. A team's highest total is its points plus 3 for each match it has left. The team
first on points has clinched the title when its points are more than each other team's highest
total. A tie on points is not a clinch, because the rule doesn't apply the tie-breaks. No team
can clinch before every team has played ``teams - 1`` matches. This guards against a table
that doesn't yet hold every team. In each match of a champion that has clinched the title, the
rule bets one unit on the opponent to win. The bet is at the best price among the individual
bookmakers.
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


def champion(tables: Tables, division: str, season: str) -> str | None:
    """The team that has clinched the division's title, or None.

    Args:
        tables: The tables read from the matches before the date.
        division: The division code.
        season: The season code.

    Returns:
        The team whose points are more than each other team's highest final total, or None
        when no team's are, or when a team has played fewer than ``teams - 1`` matches.
    """
    rows = tables.rows.get((division, season))
    if not rows:
        return None
    teams = len(rows)
    if min(row[3] for row in rows.values()) < teams - 1:
        return None
    rounds = 2 * (teams - 1)
    top = max(rows, key=lambda t: rows[t][0])
    reach = max(rows[t][0] + WIN * max(rounds - rows[t][3], 0) for t in rows if t != top)
    return top if rows[top][0] > reach else None


def side(match: betting.Match, tables: Tables) -> int | None:
    """The outcome to back in ``match``, or None when the rule doesn't bet it.

    Args:
        match: The fixture.
        tables: The tables read from the matches before the date.

    Returns:
        AWAY when the home team has clinched the title, HOME when the away team has, or None.
    """
    top = champion(tables, match.division, match.season)
    if top == match.home:
        return AWAY
    return HOME if top == match.away else None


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
        params: The strategy's parameters. The rule reads none of them.
        state: The :class:`Tables` read on the last call, or None on the first.

    Returns:
        ``(forecasts, tables)``: a forecast for each fixture with prices.
    """
    del params  # the clinch is arithmetic: the rule has no parameter
    tables = state if state is not None else Tables()
    tables.read(history)
    found = [priced(m, side(m, tables)) for m in upcoming]
    return [fc for fc in found if fc is not None], tables
