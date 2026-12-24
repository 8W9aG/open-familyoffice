"""Back Italy and Greece favourites when the best price beats Shin consensus odds.

This revises :mod:`football_favourites_southern_europe` in family
``football-favourites-best-price``. It keeps Serie A and Greece with their league
bounds from Angelini and De Angelis (2019). For each fixture, it computes Shin
probabilities from the market average pre-closing odds (``Avg``). It backs a
home or away team at the best eligible individual bookmaker price. The price
must fall inside the league range and beat the Shin fair odds by more than
``min_edge``.
Pinnacle (``PS``) is excluded from execution from :data:`PINNACLE_STALE_FROM`.
Draws aren't bet.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting, odds
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing import (
    football_favourites_best_price as best_price,
)
from open_familyoffice.strategies.football.pricing import (
    football_favourites_pinnacle_value as pinnacle_value,
)

CONSENSUS = "Avg"  # market-average pre-closing odds (BbAv before 2019/20, Avg after)


def fair_probs(match: betting.Match) -> tuple[float, float, float] | None:
    """Shin-de-margined consensus probabilities from ``Avg``, or None.

    Args:
        match: The fixture, with only its pre-match odds.

    Returns:
        Shin home, draw, and away probabilities, or None if ``Avg`` is missing
        or has booksum below 1.
    """
    quote = match.three_way(CONSENSUS, football.PRE)
    if quote is None or sum(1.0 / o for o in quote) < 1.0:
        return None
    probs, _ = odds.probabilities(quote)
    return (probs[0], probs[1], probs[2])


def forecast(
    match: betting.Match, low: float, high: float, min_edge: float
) -> betting.Forecast | None:
    """The Shin consensus forecast and bets on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        low: The lowest price that a team may have to be backed.
        high: The highest price that a team may have to be backed.
        min_edge: Minimum fractional excess over Shin fair odds.

    Returns:
        The forecast with its bets, or None when ``Avg`` is unavailable.
    """
    fair = fair_probs(match)
    if fair is None:
        return None
    books = (
        pinnacle_value.SOFT_BOOKS
        if match.played >= pinnacle_value.PINNACLE_STALE_FROM
        else best_price.BOOKS
    )
    quotes = [(b, q) for b in books if (q := match.three_way(b, football.PRE))]
    bets = []
    if quotes:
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
        history: Past matches, unused by this rule.
        upcoming: The date's blind fixtures.
        params: Strategy parameters ``<division>_min_odds``, ``<division>_max_odds``,
            and ``min_edge``.
        state: Unused; the rule keeps no state.

    Returns:
        ``(forecasts, None)``.
    """
    del history, state  # the rule reads only the day's prices
    min_edge = float(params.get("min_edge", 0.0))
    forecasts = []
    for m in upcoming:
        # pragma: no mutate, equivalent: decimal odds exceed 1, so 0 and 1 act the same
        low = float(params.get(f"{m.division}_min_odds", 0.0))  # pragma: no mutate
        # With no range, the bound sits below every price, so no bet is placed.
        high = float(params.get(f"{m.division}_max_odds", 0.0))  # pragma: no mutate
        if (fc := forecast(m, low, high, min_edge)) is not None:
            forecasts.append(fc)
    return forecasts, None
