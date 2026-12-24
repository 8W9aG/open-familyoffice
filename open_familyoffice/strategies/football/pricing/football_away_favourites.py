"""Back the away favourite (Vlastakis, Dotsis and Markellos 2009).

The market prices a home advantage into every match. An away favourite is a team strong enough
to be the favourite in spite of it. The claim is that the market gives the home advantage too
much weight in such a mismatch. Then the away favourite's odds are too long. An away favourite
is a match where the mean away odds across the individual bookmakers are below the mean home
odds. A unit bet is placed on its away team, at the best away price among the same bookmakers.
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

HOME = 0  # the home outcome
AWAY = 2  # the away outcome


def forecast(match: betting.Match) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.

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
    if statistics.fmean(q[AWAY] for _, q in quotes) < statistics.fmean(q[HOME] for _, q in quotes):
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
        params: The strategy's parameters, which the rule doesn't read.
        state: Unused; the rule keeps no state.

    Returns:
        ``(forecasts, None)``.
    """
    del history, params, state  # the rule reads only the day's prices
    return [fc for m in upcoming if (fc := forecast(m)) is not None], None
