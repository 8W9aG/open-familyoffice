"""Back each strong favourite at Pinnacle's own pre-closing price.

SP1's research report found a bias at Pinnacle's close in La Liga. There, outcomes over 0.6,
with the margin scaled out, won more often than their price said. This rule tests that idea in
the other divisions that the spec lists. Pinnacle's pre-closing home, draw and away odds, as
probabilities scaled to sum to 1, give the fair probabilities. The rule backs the home or the
away team when its fair probability is above ``min_prob``. The bet is one unit at Pinnacle's
pre-closing price. A draw is never bet.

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

MIN_PROB = 0.6  # the report's floor: outcomes over 0.6 at Pinnacle's close


def forecast(match: betting.Match, min_prob: float) -> betting.Forecast | None:
    """The forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        min_prob: The fair probability that a team must be above to be backed.

    Returns:
        The forecast with its bet, or None when no bookmaker has all three prices.
    """
    # The bound of 0 is under every price, so the mean-odds forecast comes with no bet.
    # pragma: no mutate, equivalent: decimal odds are above 1, so 0 and 1 act the same
    base = best_price.forecast(match, 0.0)  # pragma: no mutate
    if base is None:
        return None
    fair = pinnacle_value.fair_probs(match)
    quote = match.three_way(pinnacle_value.REFERENCE, football.PRE)
    # pragma: no mutate, equivalent: both come from Pinnacle's prices, so both are None or neither
    if fair is None or quote is None:  # pragma: no mutate
        return base
    bets = []
    if match.played < pinnacle_value.PINNACLE_STALE_FROM:
        for outcome in best_price.TEAMS:
            if fair[outcome] > min_prob:
                bets.append(betting.Bet(outcome, 1.0, pinnacle_value.REFERENCE, quote[outcome]))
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
        params: The strategy's parameters: ``min_prob``, 0.6 when it is not set.
        state: Unused; the rule keeps no state.

    Returns:
        ``(forecasts, None)``.
    """
    del history, state  # the rule reads only the day's prices
    min_prob = float(params.get("min_prob", MIN_PROB))
    forecasts = [fc for m in upcoming if (fc := forecast(m, min_prob)) is not None]
    return forecasts, None
