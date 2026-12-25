"""Back the rested AFL team against one on its second short break in a few matches.

The rested and the tired team are those of ``afl_short_break_fade``. The tired team has at most
``tired_max`` days since its last match of the season. Its opponent has from ``rested_min`` to
``rested_max`` days. The rule bets one unit on the rested team, at the opening price. It bets
only when the tired team had another break of at most ``tired_max`` days. That break must be one
of its ``lookback`` breaks before this one.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.afl.afl_conversion_luck import HOME
from open_familyoffice.strategies.afl.afl_short_break_fade import forecast
from open_familyoffice.strategies.football.situational.football_rest_advantage import (
    Last,
    rest,
    rested_side,
)

Breaks = dict[tuple[str, str, str], list[int]]  # (division, season, team) -> its breaks in days
State = tuple[int, Last, Breaks]  # the matches read, and each team's last match and its breaks


def side(match: betting.Match, last: Last, breaks: Breaks, params: Mapping[str, Any]) -> int | None:
    """The outcome to back in one fixture.

    Args:
        match: The fixture.
        last: The date of each team's last match, by division and season.
        breaks: The days between each team's earlier matches, by division and season.
        params: The strategy's parameters: ``tired_max``, ``rested_min``, ``rested_max`` and
            ``lookback``.

    Returns:
        The rested team's outcome when the tired team's short break is a repeat, or None.
    """
    tired_max = int(params["tired_max"])
    limits = (tired_max, int(params["rested_min"]), int(params["rested_max"]))
    rested = rested_side(rest(last, match, match.home), rest(last, match, match.away), *limits)
    if rested is None:
        return None
    tired = match.away if rested == HOME else match.home
    before = breaks.get((match.division, match.season, tired), [])[-int(params["lookback"]) :]
    return rested if any(days <= tired_max for days in before) else None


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
        params: The strategy's parameters: ``tired_max``, ``rested_min``, ``rested_max`` and
            ``lookback``.
        state: ``(matches read, last, breaks)`` from the last call, or None on the first.

    Returns:
        ``(forecasts, (matches read, last, breaks))``: a forecast for each fixture with prices.
    """
    seen, last, breaks = state if state is not None else (0, {}, {})
    for m in history[seen:]:
        for team in (m.home, m.away):
            days = rest(last, m, team)
            key = (m.division, m.season, team)
            if days is not None:
                breaks.setdefault(key, []).append(days)
            last[key] = m.played
    found = [forecast(m, side(m, last, breaks, params)) for m in upcoming]
    return [fc for fc in found if fc is not None], (len(history), last, breaks)
