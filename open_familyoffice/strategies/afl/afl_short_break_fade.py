"""Back the AFL team with a full week of rest against one on a short break.

A team's rest is the days since its last match of the season. The tired team has at most
``tired_max`` days. Its opponent, the rested team, has from ``rested_min`` to ``rested_max``
days. The rule bets one unit on the rested team, at the opening price. The forecast for the
scoring checks is the opening prices, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.afl.afl_conversion_luck import AWAY, BOOKS, HOME
from open_familyoffice.strategies.football.situational.football_rest_advantage import (
    Last,
    rest,
    rested_side,
)


def forecast(match: betting.Match, side: int | None) -> betting.Forecast | None:
    """The opening-price forecast and the bet of one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        side: The outcome to back, ``HOME`` or ``AWAY``, or None for no bet.

    Returns:
        The forecast with its bet, or None when no bookmaker has both prices.
    """
    for book in BOOKS:
        prices = match.quote(book, football.PRE)
        if prices is None:
            continue
        home, away = 1.0 / prices[0], 1.0 / prices[1]
        probs = (home / (home + away), 0.0, away / (home + away))
        if side is None:
            return betting.Forecast(match.key, probs)
        price = {HOME: prices[0], AWAY: prices[1]}[side]
        return betting.Forecast(match.key, probs, (betting.Bet(side, 1.0, book, price),))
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
        params: The strategy's parameters: ``tired_max``, ``rested_min`` and ``rested_max``.
        state: ``(matches read, last)`` from the last call, or None on the first.

    Returns:
        ``(forecasts, (matches read, last))``: a forecast for each fixture with prices.
    """
    seen, last = state if state is not None else (0, {})
    for m in history[seen:]:
        last[(m.division, m.season, m.home)] = m.played
        last[(m.division, m.season, m.away)] = m.played
    limits = (int(params["tired_max"]), int(params["rested_min"]), int(params["rested_max"]))
    found = [
        forecast(m, rested_side(rest(last, m, m.home), rest(last, m, m.away), *limits))
        for m in upcoming
    ]
    return [fc for fc in found if fc is not None], (len(history), last)
