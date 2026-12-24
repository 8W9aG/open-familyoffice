"""Back the away team in ghost games (Winkelmann, Deutscher and Ötting 2021).

The crowd makes much of the home advantage. When the COVID-19 pandemic shut the stadiums, the
home advantage fell, and the bookmakers were slow to price the fall. So in a match played without
spectators the away team's odds are too long. A unit bet is placed on the away team of each
match whose date is from ``start`` to ``end``, both included. The bet is at the best price among
the individual bookmakers. Home teams and draws aren't bet. The forecast for the scoring checks is
the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

import datetime as dt
from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational import football_midweek_away

START = dt.date(2020, 5, 1)  # before the first restart without spectators (D1, 16 May 2020)
END = dt.date(2021, 6, 30)  # after the last 2020/21 league match


def _day(value: Any, default: dt.date) -> dt.date:
    """A parameter as a date.

    Args:
        value: The parameter: None, a date, or an ISO date string.
        default: The date to use when the value is None.

    Returns:
        The date.
    """
    if value is None:
        return default
    if isinstance(value, dt.date):
        return value
    return dt.date.fromisoformat(str(value))


def forecast(match: betting.Match, start: dt.date, end: dt.date) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        start: The first day of the ghost games.
        end: The last day of the ghost games.

    Returns:
        The forecast with its bet, or None when no bookmaker has all three prices.
    """
    # All seven weekdays make the midweek rule bet on every match; the window then filters.
    # pragma: no mutate, equivalent: no weekday is above 6, so a last day of 7 bets the same
    fc = football_midweek_away.forecast(match, 0, 6)  # pragma: no mutate
    if fc is None or start <= match.played <= end:
        return fc
    return betting.Forecast(fc.match_key, fc.probs)  # no bets outside the window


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
        params: The strategy's parameters: ``start`` and ``end``.
        state: Unused; the rule keeps no state.

    Returns:
        ``(forecasts, None)``.
    """
    del history, state  # the rule reads only the day's date and prices
    start = _day(params.get("start"), START)
    end = _day(params.get("end"), END)
    return [fc for m in upcoming if (fc := forecast(m, start, end)) is not None], None
