"""Back the rested AFL team against one on a short break that has also flown between states.

The rested and the tired team are those of ``afl_short_break_fade``. The tired team has at most
``tired_max`` days since its last match of the season. Its opponent has from ``rested_min`` to
``rested_max`` days. A team flies for a match when it is the away team and its opponent comes
from another state. The rule bets one unit on the rested team, at the opening price. It bets
only when the tired team flies for this match or flew for its last one.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.afl.afl_conversion_luck import HOME
from open_familyoffice.strategies.afl.afl_short_break_fade import forecast
from open_familyoffice.strategies.afl.afl_weekly_rating_value import travels
from open_familyoffice.strategies.football.situational.football_rest_advantage import (
    Last,
    rest,
    rested_side,
)

Flew = dict[tuple[str, str, str], bool]  # (division, season, team) -> it flew for its last match
State = tuple[int, Last, Flew]  # the matches read, and the date and the flight of each last match


def side(match: betting.Match, last: Last, flew: Flew, params: Mapping[str, Any]) -> int | None:
    """The outcome to back in one fixture.

    Args:
        match: The fixture.
        last: The date of each team's last match, by division and season.
        flew: Whether each team flew for its last match, by division and season.
        params: The strategy's parameters: ``tired_max``, ``rested_min`` and ``rested_max``.

    Returns:
        The rested team's outcome when the tired team flies for this match or flew for its last
        one, or None.
    """
    limits = (int(params["tired_max"]), int(params["rested_min"]), int(params["rested_max"]))
    rested = rested_side(rest(last, match, match.home), rest(last, match, match.away), *limits)
    if rested is None:
        return None
    tired = match.away if rested == HOME else match.home
    flies = rested == HOME and travels(match)
    return rested if flies or flew[(match.division, match.season, tired)] else None


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: State | None = None,
) -> tuple[list[betting.Forecast], State]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in date order. Each call extends the last one.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``tired_max``, ``rested_min`` and ``rested_max``.
        state: ``(matches read, last, flew)`` from the last call, or None on the first.

    Returns:
        ``(forecasts, (matches read, last, flew))``: a forecast for each fixture with prices.
    """
    seen, last, flew = state if state is not None else (0, {}, {})
    for m in history[seen:]:
        home, away = (m.division, m.season, m.home), (m.division, m.season, m.away)
        last[home] = last[away] = m.played
        flew[home], flew[away] = False, travels(m)
    found = [forecast(m, side(m, last, flew, params)) for m in upcoming]
    return [fc for fc in found if fc is not None], (len(history), last, flew)
