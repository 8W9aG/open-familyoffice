"""Back the team with the lighter league match load over the last two weeks.

A team that played many league matches in a short time has had less time to recover than one that
played the normal number. If the odds don't price the difference in load, the light team's odds
are too long. A team's load is the number of its league matches in the same division and season
from 1 to ``window_days`` days before the match. The light team has a load of at most
``light_max``. Its opponent, the heavy team, has a load of at least ``heavy_min``. Both teams must
have an earlier match in the season. A unit bet is placed on the light team at the best price among
the individual bookmakers. The forecast for the scoring checks is the mean odds across the same
bookmakers, as probabilities scaled to sum to 1, as in ``football_rest_advantage``.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import date
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational.football_rest_advantage import (
    AWAY,
    HOME,
    forecast,
)

WINDOW_DAYS = 14  # the days before a match in which a team's league matches count
LIGHT_MAX = 2  # the most matches in the window of the light team
HEAVY_MIN = 4  # the fewest matches in the window of the heavy team

Played = dict[tuple[str, str, str], list[date]]  # (division, season, team) -> its match dates


def load(played: Played, match: betting.Match, team: str, window_days: int) -> int | None:
    """The number of a team's league matches from 1 to ``window_days`` days before this match.

    Args:
        played: The dates of each team's league matches, by division and season.
        match: The match.
        team: The home or the away team of the match.
        window_days: The days before the match in which a match counts.

    Returns:
        The number of matches, or None when the team has no earlier match in the season.
    """
    dates = played.get((match.division, match.season, team))
    if not dates:
        return None
    return sum(1 for d in dates if 1 <= (match.played - d).days <= window_days)


def light_side(
    home_load: int | None, away_load: int | None, light_max: int, heavy_min: int
) -> int | None:
    """The outcome of the light team, or None when neither team is the light one.

    Args:
        home_load: The home team's match load, or None.
        away_load: The away team's match load, or None.
        light_max: The most matches of the light team.
        heavy_min: The fewest matches of the heavy team.

    Returns:
        ``HOME`` or ``AWAY``, or None.
    """
    if home_load is None or away_load is None:
        return None
    if home_load <= light_max and away_load >= heavy_min:
        return HOME
    if away_load <= light_max and home_load >= heavy_min:
        return AWAY
    return None


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[betting.Forecast], Any]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in date order. Each call extends the last one.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``window_days``, ``light_max`` and ``heavy_min``.
        state: ``(matches read, played)`` from the last call, or None on the first.

    Returns:
        ``(forecasts, (matches read, played))``.
    """
    seen, played = state if state is not None else (0, {})
    for m in history[seen:]:
        played.setdefault((m.division, m.season, m.home), []).append(m.played)
        played.setdefault((m.division, m.season, m.away), []).append(m.played)
    window_days = int(params.get("window_days", WINDOW_DAYS))
    light_max = int(params.get("light_max", LIGHT_MAX))
    heavy_min = int(params.get("heavy_min", HEAVY_MIN))
    forecasts = []
    for m in upcoming:
        side = light_side(
            load(played, m, m.home, window_days),
            load(played, m, m.away, window_days),
            light_max,
            heavy_min,
        )
        if (fc := forecast(m, side)) is not None:
            forecasts.append(fc)
    return forecasts, (len(history), played)
