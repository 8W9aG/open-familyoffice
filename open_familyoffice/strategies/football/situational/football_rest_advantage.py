"""Back the team with more rest since its last league match.

A team that played a few days ago has had less time to recover than one that played a week ago.
If the odds don't price the difference in rest, the rested team's odds are too long.
A team's rest is the days from its last league match in the same division and season. The rested
team has from ``rested_min`` to ``rested_max`` days of rest. Its opponent, the tired team, has at
most ``tired_max`` days. A unit bet is placed on the rested team. The bet is at the best price
among the individual bookmakers. The forecast for the scoring checks is the mean odds across the
same bookmakers, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

import statistics
from collections.abc import Mapping, Sequence
from datetime import date
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS

TIRED_MAX = 4  # the most days of rest of the tired team
RESTED_MIN = 7  # the fewest days of rest of the rested team
RESTED_MAX = 14  # the most days of rest of the rested team, which leaves out long breaks
HOME, AWAY = 0, 2  # the outcomes of the home team and the away team

Last = dict[tuple[str, str, str], date]  # (division, season, team) -> the last league match


def rest(last: Last, match: betting.Match, team: str) -> int | None:
    """The days from a team's last league match to this match.

    Args:
        last: The date of each team's last league match, by division and season.
        match: The match.
        team: The home or the away team of the match.

    Returns:
        The days of rest, or None when the team has no earlier match in the season.
    """
    before = last.get((match.division, match.season, team))
    return None if before is None else (match.played - before).days


def rested_side(
    home_rest: int | None, away_rest: int | None, tired_max: int, rested_min: int, rested_max: int
) -> int | None:
    """The outcome of the rested team, or None when neither team is the rested one.

    Args:
        home_rest: The home team's days of rest, or None.
        away_rest: The away team's days of rest, or None.
        tired_max: The most days of rest of the tired team.
        rested_min: The fewest days of rest of the rested team.
        rested_max: The most days of rest of the rested team.

    Returns:
        ``HOME`` or ``AWAY``, or None.
    """
    if home_rest is None or away_rest is None:
        return None
    if rested_min <= home_rest <= rested_max and away_rest <= tired_max:
        return HOME
    if rested_min <= away_rest <= rested_max and home_rest <= tired_max:
        return AWAY
    return None


def forecast(match: betting.Match, side: int | None) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on the rested side of one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        side: The outcome to back, or None for no bet.

    Returns:
        The forecast with its bet, or None when no bookmaker has all three prices.
    """
    quotes = [(book, q) for book in BOOKS if (q := match.three_way(book, football.PRE))]
    if not quotes:
        return None
    # pragma: no mutate, equivalent: a common factor on the means cancels in the scaling
    mean = [statistics.fmean(1.0 / q[o] for _, q in quotes) for o in range(3)]  # pragma: no mutate
    total = sum(mean)
    probs = (mean[0] / total, mean[1] / total, mean[2] / total)
    if side is None:
        return betting.Forecast(match.key, probs)
    book, prices = max(quotes, key=lambda bq: bq[1][side])
    return betting.Forecast(match.key, probs, (betting.Bet(side, 1.0, book, prices[side]),))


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
        params: The strategy's parameters: ``tired_max``, ``rested_min`` and ``rested_max``.
        state: ``(matches read, last)`` from the last call, or None on the first.

    Returns:
        ``(forecasts, (matches read, last))``.
    """
    seen, last = state if state is not None else (0, {})
    for m in history[seen:]:
        last[(m.division, m.season, m.home)] = m.played
        last[(m.division, m.season, m.away)] = m.played
    tired_max = int(params.get("tired_max", TIRED_MAX))
    rested_min = int(params.get("rested_min", RESTED_MIN))
    rested_max = int(params.get("rested_max", RESTED_MAX))
    forecasts = []
    for m in upcoming:
        side = rested_side(
            rest(last, m, m.home), rest(last, m, m.away), tired_max, rested_min, rested_max
        )
        if (fc := forecast(m, side)) is not None:
            forecasts.append(fc)
    return forecasts, (len(history), last)
