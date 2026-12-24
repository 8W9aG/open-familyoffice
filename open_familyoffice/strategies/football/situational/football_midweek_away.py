"""Back the away team in midweek matches (Krumer and Lechner 2018).

The home advantage disappears in matches played in the middle of the week. If the odds price
the same home advantage on every day, the away team's odds are too long in midweek.
A unit bet is placed on the away team of each match whose date is a weekday from ``first_day``
to ``last_day`` (Monday is 0). The bet is at the best price among the individual bookmakers.
Home teams and draws aren't bet. The forecast for the scoring checks is the mean odds across the
same bookmakers, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

import statistics
from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS

FIRST_DAY = 1  # Tuesday, with Monday as 0
LAST_DAY = 3  # Thursday
AWAY = 2  # the away outcome


def forecast(match: betting.Match, first_day: int, last_day: int) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        first_day: The first weekday of midweek, with Monday as 0.
        last_day: The last weekday of midweek.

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
    bets: tuple[betting.Bet, ...] = ()
    if first_day <= match.played.weekday() <= last_day:
        book, prices = max(quotes, key=lambda bq: bq[1][AWAY])
        bets = (betting.Bet(AWAY, 1.0, book, prices[AWAY]),)
    return betting.Forecast(match.key, probs, bets)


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
        params: The strategy's parameters: ``first_day`` and ``last_day``.
        state: Unused; the rule keeps no state.

    Returns:
        ``(forecasts, None)``.
    """
    del history, state  # the rule reads only the day's date and prices
    first_day = int(params.get("first_day", FIRST_DAY))
    last_day = int(params.get("last_day", LAST_DAY))
    return [fc for m in upcoming if (fc := forecast(m, first_day, last_day)) is not None], None
