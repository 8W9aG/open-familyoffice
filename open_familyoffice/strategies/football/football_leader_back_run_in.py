"""Back the league leader in the last quarter of the season.

This revises :mod:`football_leader_fade_run_in`, which backed the leader's opponent and was
rejected. The table, the leader and the run-in are that module's :class:`Tables`. In each match
of the leader in its run-in, this rule bets one unit on the leader to win. The bet is at the best
price among the individual bookmakers. The forecast for the scoring checks is the mean odds across
the same bookmakers, as probabilities scaled to sum to 1. The forecast and the bet come from
:mod:`football_heavy_defeat_rebound`.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.football_leader_fade_run_in import Tables
from open_familyoffice.strategies.football.situational.football_heavy_defeat_rebound import priced
from open_familyoffice.strategies.football.situational.football_season_start_reversion import (
    AWAY,
    HOME,
)


def side(match: betting.Match, tables: Tables, run_in: float) -> int | None:
    """The outcome to back in ``match``, or None when the rule doesn't bet it.

    Args:
        match: The fixture.
        tables: The tables read from the matches before the date.
        run_in: The share of the rounds at which the run-in starts.

    Returns:
        HOME when the home team is the leader in its run-in, AWAY when the away team is, or None.
    """
    top = tables.leader(match.division, match.season)
    if top not in (match.home, match.away):
        return None
    if not tables.in_run_in(match.division, match.season, top, run_in):
        return None
    return HOME if top == match.home else AWAY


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
