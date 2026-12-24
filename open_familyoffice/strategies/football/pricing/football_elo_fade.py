"""Back the side that the odds favour where a goal-based Elo rating disagrees with them.

This revises :mod:`football_elo_disagreement`. It reuses that unit's ratings, its pools, its gap
between the two expected home scores and its burn-in. It bets the other side of the same gap.
When the Elo expected home score is ``threshold`` or more above the odds' expected home score,
it bets the away team. When it is ``threshold`` or more below, it bets the home team. The two
earlier trials of the family backed the rating's side and lost. This trial tests the odds' side.
The bet is at the best price among the individual bookmakers.
The draw is not bet.

The forecast for the scoring checks is the mean odds across the individual bookmakers, as in the
revised unit.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing import football_elo_disagreement as parent
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS

OTHER = {parent.HOME: parent.AWAY, parent.AWAY: parent.HOME}  # the side against each side


def fade(forecast: betting.Forecast, match: betting.Match) -> betting.Forecast:
    """Move a forecast's bet to the other side, at that side's best price.

    Args:
        forecast: The revised unit's forecast for the match, with at most one bet.
        match: The fixture, with only its pre-match odds.

    Returns:
        The same forecast with its bet on the other side, or the forecast unchanged when it
        has no bet.
    """
    if not forecast.bets:
        return forecast
    backed = OTHER[forecast.bets[0].outcome]
    quotes = [(book, q) for book in BOOKS if (q := match.three_way(book, football.PRE))]
    book, prices = max(quotes, key=lambda bq: bq[1][backed])
    return betting.Forecast(
        forecast.match_key, forecast.probs, (betting.Bet(backed, 1.0, book, prices[backed]),)
    )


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
        params: The strategy's parameters: ``k0``, ``threshold`` and ``min_matches``.
        state: ``(matches read, Ratings)`` from the last call, or None on the first.

    Returns:
        ``(forecasts, (matches read, Ratings))``.
    """
    forecasts, state = parent.step(history, upcoming, params, state)
    by_key = {m.key: m for m in upcoming}
    return [fade(fc, by_key[fc.match_key]) for fc in forecasts], state
