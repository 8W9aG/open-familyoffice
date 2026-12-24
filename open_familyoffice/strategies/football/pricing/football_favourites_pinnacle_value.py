"""Back southern European favourites when the best price beats Pinnacle's fair odds.

This is :mod:`football_favourites_southern_europe` with one more check on the price. Pinnacle's
pre-closing home, draw and away odds, as probabilities scaled to sum to 1, give each team's fair
odds. The rule takes a team's best price among the other bookmakers in
:data:`football_favourites_best_price.BOOKS`. It backs the team only when that price falls in its
division's range and is above its fair odds by more than ``min_edge``. The bet is at that price,
with that bookmaker. Draws aren't bet.

When Pinnacle's prices are missing, or the match is played after :data:`PINNACLE_STALE_FROM`,
there is no bet. The forecast for the scoring checks is Pinnacle's scaled probabilities when it
has prices, else the parent's mean-odds forecast.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import date
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing import (
    football_favourites_best_price as best_price,
)

REFERENCE = "PS"  # Pinnacle, the sharp bookmaker whose margin-free odds are the fair price
# football-data.co.uk says Pinnacle's odds are "systematically out of date" from 23 July 2025
# (docs/literature/football-data.md). So the rule places no bet on a match from that day on.
PINNACLE_STALE_FROM = date(2025, 7, 23)
SOFT_BOOKS = tuple(b for b in best_price.BOOKS if b != REFERENCE)


def fair_probs(match: betting.Match) -> tuple[float, float, float] | None:
    """Pinnacle's pre-closing probabilities with its margin taken out, or None.

    Args:
        match: The fixture, with only its pre-match odds.

    Returns:
        Pinnacle's implied home, draw and away probabilities scaled to sum to 1, or None when
        Pinnacle has no full set of prices.
    """
    quote = match.three_way(REFERENCE, football.PRE)
    if quote is None:
        return None
    # pragma: no mutate, equivalent: a common factor on the implied odds cancels in the scaling
    implied = [1.0 / o for o in quote]  # pragma: no mutate
    total = sum(implied)
    return (implied[0] / total, implied[1] / total, implied[2] / total)


def forecast(
    match: betting.Match, low: float, high: float, min_edge: float
) -> betting.Forecast | None:
    """The forecast and the bets on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        low: The lowest price that a team may have to be backed.
        high: The highest price that a team may have to be backed.
        min_edge: The part by which the price must be above the fair odds, such as 0.02 for 2%.

    Returns:
        The forecast with its bets, or None when no bookmaker has all three prices.
    """
    # The bound of 0 is under every price, so the parent's forecast comes with no bet.
    # pragma: no mutate, equivalent: decimal odds are above 1, so 0 and 1 act the same
    base = best_price.forecast(match, 0.0)  # pragma: no mutate
    if base is None:
        return None
    fair = fair_probs(match)
    if fair is None:
        return base
    bets = []
    quotes = [(b, q) for b in SOFT_BOOKS if (q := match.three_way(b, football.PRE))]
    if quotes and match.played < PINNACLE_STALE_FROM:
        for outcome in best_price.TEAMS:
            book, prices = max(quotes, key=lambda bq: bq[1][outcome])
            price = prices[outcome]
            if low <= price <= high and price * fair[outcome] > 1.0 + min_edge:
                bets.append(betting.Bet(outcome, 1.0, book, price))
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
        params: The strategy's parameters: ``<division>_min_odds``, ``<division>_max_odds`` and
            ``min_edge``.
        state: Unused; the rule keeps no state.

    Returns:
        ``(forecasts, None)``.
    """
    del history, state  # the rule reads only the day's prices
    min_edge = float(params.get("min_edge", 0.0))
    forecasts = []
    for m in upcoming:
        # pragma: no mutate, equivalent: decimal odds are above 1, so 0 and 1 act the same
        low = float(params.get(f"{m.division}_min_odds", 0.0))  # pragma: no mutate
        # With no range, the bound is under every price, so there is no bet.
        high = float(params.get(f"{m.division}_max_odds", 0.0))  # pragma: no mutate
        if (fc := forecast(m, low, high, min_edge)) is not None:
            forecasts.append(fc)
    return forecasts, None
