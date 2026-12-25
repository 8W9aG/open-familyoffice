"""Back the favourite in every division when the best price beats Pinnacle's fair odds.

This is :mod:`football_favourites_pinnacle_value` without the odds range of each league. Pinnacle's
pre-closing home, draw and away odds, as probabilities scaled to sum to 1, give the fair odds. The
favourite is the outcome with the highest fair probability. When the favourite is the home or the
away team, the rule takes that team's best price among the bookmakers other than Pinnacle. It backs
the team only when that price is above its fair odds by more than ``min_edge``. The bet is at that
price, with that bookmaker. A draw is never bet, and a match whose favourite is the draw has no bet.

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


def forecast(match: betting.Match, min_edge: float) -> betting.Forecast | None:
    """The forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        min_edge: The part by which the price must be above the fair odds, such as 0.02 for 2%.

    Returns:
        The forecast with its bet, or None when no bookmaker has all three prices.
    """
    # The bound of 0 is under every price, so the mean-odds forecast comes with no bet.
    # pragma: no mutate, equivalent: decimal odds are above 1, so 0 and 1 act the same
    base = best_price.forecast(match, 0.0)  # pragma: no mutate
    if base is None:
        return None
    fair = pinnacle_value.fair_probs(match)
    if fair is None:
        return base
    bets = []
    favourite = max(range(3), key=lambda o: fair[o])
    quotes = [(b, q) for b in pinnacle_value.SOFT_BOOKS if (q := match.three_way(b, football.PRE))]
    fresh = match.played < pinnacle_value.PINNACLE_STALE_FROM
    if favourite in best_price.TEAMS and quotes and fresh:
        book, prices = max(quotes, key=lambda bq: bq[1][favourite])
        price = prices[favourite]
        if price * fair[favourite] > 1.0 + min_edge:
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
        params: The strategy's parameters: ``min_edge``.
        state: Unused; the rule keeps no state.

    Returns:
        ``(forecasts, None)``.
    """
    del history, state  # the rule reads only the day's prices
    min_edge = float(params.get("min_edge", 0.0))
    forecasts = [fc for m in upcoming if (fc := forecast(m, min_edge)) is not None]
    return forecasts, None
