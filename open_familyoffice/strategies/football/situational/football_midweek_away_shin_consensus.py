"""Back the away team in midweek when the best price beats the market's Shin fair odds.

This revises :mod:`football_midweek_away_top_flights`, which backed the away team of every midweek
match at any price, and lost to the margin. The days and the side are that unit's. The price check
is that of :mod:`football_favourites_shin_consensus`, with no range of odds. The best price among
the individual bookmakers must beat the market average's fair odds by more than ``min_edge``.
Home teams, draws and matches on other days aren't bet. The forecast for the scoring checks is the
market average's Shin probabilities.
"""

from __future__ import annotations

import dataclasses
import math
from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.pricing import (
    football_favourites_shin_consensus as shin_consensus,
)
from open_familyoffice.strategies.football.situational.football_midweek_away import AWAY


def forecast(
    match: betting.Match, first_day: int, last_day: int, min_edge: float
) -> betting.Forecast | None:
    """The Shin consensus forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        first_day: The first weekday of midweek, with Monday as 0.
        last_day: The last weekday of midweek.
        min_edge: The part by which the price must be above the fair odds, such as 0.02 for 2%.

    Returns:
        The forecast with its bet, or None when the market average is unavailable.
    """
    # pragma: no mutate, equivalent: decimal odds exceed 1, so 0 and 1 act the same
    found = shin_consensus.forecast(match, 0.0, math.inf, min_edge)  # pragma: no mutate
    if found is None:
        return None
    midweek = first_day <= match.played.weekday() <= last_day
    bets = tuple(b for b in found.bets if midweek and b.outcome == AWAY)
    return dataclasses.replace(found, bets=bets)


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[betting.Forecast], Any]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, which the rule doesn't read.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``first_day``, ``last_day`` and ``min_edge``.
        state: Unused; the rule keeps no state.

    Returns:
        ``(forecasts, None)``.
    """
    del history, state  # the rule reads only the day's date and prices
    first_day, last_day = int(params["first_day"]), int(params["last_day"])
    min_edge = float(params["min_edge"])
    found = [forecast(m, first_day, last_day, min_edge) for m in upcoming]
    return [fc for fc in found if fc is not None], None
