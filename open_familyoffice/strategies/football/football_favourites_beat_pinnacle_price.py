"""Back the favourite in every division when a soft price beats Pinnacle's own price.

This is :mod:`football_favourites_pinnacle_value_all_divisions` with another bar. Pinnacle's
pre-closing home, draw and away odds, as probabilities scaled to sum to 1, give the fair
probabilities. The favourite is the outcome with the highest fair probability. When the favourite
is the home or the away team, the rule takes that team's best price among the bookmakers other than
Pinnacle. It backs the team only when that price is strictly above Pinnacle's own quoted price for
the team, with its margin. That price is below the fair odds, because the margin makes it shorter,
so this bar is lower than the fair odds. The bet is at that price, with that bookmaker. A draw is
never bet, and a match whose favourite is the draw has no bet.

When Pinnacle's prices are missing, or the match is played on or after
:data:`football_favourites_pinnacle_value.PINNACLE_STALE_FROM`, there is no bet. The forecast for
the scoring checks is Pinnacle's scaled probabilities when it has prices, else the mean-odds
forecast of :mod:`football_favourites_best_price`.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing import (
    football_favourites_best_price as best_price,
)
from open_familyoffice.strategies.football.pricing import (
    football_favourites_pinnacle_value as pinnacle_value,
)


def forecast(match: betting.Match) -> betting.Forecast | None:
    """The forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.

    Returns:
        The forecast with its bet, or None when no bookmaker has all three prices.
    """
    # The bound of 0 is under every price, so the mean-odds forecast comes with no bet.
    # pragma: no mutate, equivalent: decimal odds are above 1, so 0 and 1 act the same
    base = best_price.forecast(match, 0.0)  # pragma: no mutate
    if base is None:
        return None
    pinnacle = match.three_way(pinnacle_value.REFERENCE, football.PRE)
    fair = pinnacle_value.fair_probs(match)
    # fair_probs is None exactly when Pinnacle's quote is None; the second test is for the types.
    # pragma: no mutate, equivalent: the two tests are true together, so "or" and "and" act the same
    if pinnacle is None or fair is None:  # pragma: no mutate
        return base
    bets = []
    favourite = max(range(3), key=lambda o: fair[o])
    quotes = [(b, q) for b in pinnacle_value.SOFT_BOOKS if (q := match.three_way(b, football.PRE))]
    fresh = match.played < pinnacle_value.PINNACLE_STALE_FROM
    if favourite in best_price.TEAMS and quotes and fresh:
        book, prices = max(quotes, key=lambda bq: bq[1][favourite])
        price = prices[favourite]
        if price > pinnacle[favourite]:
            bets.append(betting.Bet(favourite, 1.0, book, price))
    return betting.Forecast(match.key, fair, tuple(bets))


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
    forecasts = [fc for m in upcoming if (fc := forecast(m)) is not None]
    return forecasts, None
