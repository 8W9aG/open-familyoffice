"""Back the opponent of an AFL team that comes back from a bye.

A team's break is the days since its last match of the season. A team off a bye has at least
``bye_min`` days. Its opponent has at most ``played_max`` days. The rule bets one unit on the
opponent, at the opening price. The forecast for the scoring checks is the opening prices, as
probabilities scaled to sum to 1.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.afl.afl_conversion_luck import AWAY, HOME
from open_familyoffice.strategies.afl.afl_short_break_fade import forecast
from open_familyoffice.strategies.football.situational.football_rest_advantage import Last, rest


def side(home_rest: int | None, away_rest: int | None, bye_min: int, played_max: int) -> int | None:
    """The outcome to back in one fixture.

    Args:
        home_rest: The days since the home team's last match of the season, or None.
        away_rest: The days since the away team's last match of the season, or None.
        bye_min: The fewest days of a team off a bye.
        played_max: The most days of its opponent.

    Returns:
        The opponent's outcome, ``HOME`` or ``AWAY``, or None when no team is off a bye, both
        are, or a team has not played this season.
    """
    if home_rest is None or away_rest is None:
        return None
    if away_rest >= bye_min and home_rest <= played_max:
        return HOME
    if home_rest >= bye_min and away_rest <= played_max:
        return AWAY
    return None


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: tuple[int, Last] | None = None,
) -> tuple[list[betting.Forecast], tuple[int, Last]]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in date order. Each call extends the last one.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``bye_min`` and ``played_max``.
        state: ``(matches read, last)`` from the last call, or None on the first.

    Returns:
        ``(forecasts, (matches read, last))``: a forecast for each fixture with prices.
    """
    seen, last = state if state is not None else (0, {})
    for m in history[seen:]:
        last[(m.division, m.season, m.home)] = m.played
        last[(m.division, m.season, m.away)] = m.played
    limits = (int(params["bye_min"]), int(params["played_max"]))
    found = [
        forecast(m, side(rest(last, m, m.home), rest(last, m, m.away), *limits)) for m in upcoming
    ]
    return [fc for fc in found if fc is not None], (len(history), last)
