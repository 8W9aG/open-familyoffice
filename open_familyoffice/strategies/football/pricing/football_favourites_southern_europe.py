"""Back favourites at the best price in Italy, Spain and Greece (Angelini and De Angelis 2019).

This is :mod:`football_favourites_best_price` with an odds range for each division in place of
one bound. The paper found a profitable favourite-longshot bias with best odds only in Italy,
Spain and Greece, each with its own range of odds. The rule takes the best odds on the home and
the away team among the individual bookmakers. A unit bet is placed on a team whose best odds
fall in its division's range, at those odds. Draws aren't bet. The forecast for the scoring
checks is the mean odds across the same bookmakers, as probabilities scaled to sum to 1.

The parameters give each range as ``<division>_min_odds`` and ``<division>_max_odds``. A
division with no ``_max_odds`` gets a forecast but no bet. A division with no ``_min_odds``
has no lower bound.
"""

from __future__ import annotations

import dataclasses
from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.pricing import (
    football_favourites_best_price as best_price,
)


def forecast(match: betting.Match, low: float, high: float) -> betting.Forecast | None:
    """The mean-odds forecast and the bets on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        low: The lowest best odds that a team may have to be backed.
        high: The highest best odds that a team may have to be backed.

    Returns:
        The forecast with its bets, or None when no bookmaker has all three prices.
    """
    fc = best_price.forecast(match, high)
    if fc is None:
        return None
    return dataclasses.replace(fc, bets=tuple(b for b in fc.bets if b.odds >= low))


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
        params: The strategy's parameters: ``<division>_min_odds`` and ``<division>_max_odds``.
        state: Unused; the rule keeps no state.

    Returns:
        ``(forecasts, None)``.
    """
    del history, state  # the rule reads only the day's prices
    forecasts = []
    for m in upcoming:
        # pragma: no mutate, equivalent: decimal odds are above 1, so 0 and 1 act the same
        low = float(params.get(f"{m.division}_min_odds", 0.0))  # pragma: no mutate
        # With no range, the bound is under every price, so there is no bet.
        high = float(params.get(f"{m.division}_max_odds", 0.0))  # pragma: no mutate
        if (fc := forecast(m, low, high)) is not None:
            forecasts.append(fc)
    return forecasts, None
