"""Bet against the draw, split over the home and the away team.

E3's research report looked at Pinnacle's close. There, draws priced from 0.2 to 0.4 lost more a
bet than the home and away teams in the same band. So the draw may carry more than its share
of the bookmakers' margin. This rule tests that idea out of sample: the spec lists E0, E1 and
E2, not E3. The market probabilities of a fixture come from the individual bookmakers in
:data:`BOOKS`. Each is the mean of 1 over the odds, and the three means are scaled to sum to 1.
The rule bets one unit against the draw when the draw's probability is from ``low`` to
``high``. Both ends are included. The unit is split over the home and the away team. Each
bet is at its team's best price among the same bookmakers, in proportion to 1 over that
price. So the bet pays the same whichever team wins. The forecast for the scoring checks is
the market probabilities.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.calibration.football_mid_priced_fade import (
    EVERY_MATCH,
    dutch,
)
from open_familyoffice.strategies.football.pricing.football_close_match_draws import (
    forecast as market_forecast,
)
from open_familyoffice.strategies.football.situational.football_season_start_reversion import DRAW

LOW = 0.2  # the lowest market probability of a draw that the rule bets against
HIGH = 0.4  # the highest market probability of a draw that the rule bets against


def forecast(match: betting.Match, low: float, high: float) -> betting.Forecast | None:
    """The market forecast and the bets against the draw of one fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        low: The lowest market probability of a draw that the rule bets against.
        high: The highest market probability of a draw that the rule bets against.

    Returns:
        The forecast with its bets, or None when no bookmaker has all three prices. The
        forecast has no bets when the draw's probability is outside the band.
    """
    fc = market_forecast(match, EVERY_MATCH)
    if fc is None:
        return None
    if not low <= fc.probs[DRAW] <= high:
        return betting.Forecast(fc.match_key, fc.probs)
    return betting.Forecast(fc.match_key, fc.probs, dutch(match, DRAW))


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
        params: The strategy's parameters: ``low`` and ``high``.
        state: Unused; the rule keeps no state.

    Returns:
        ``(forecasts, None)``: a forecast for each fixture with prices.
    """
    del history, state  # the rule reads only each fixture's own prices
    low = float(params.get("low", LOW))
    high = float(params.get("high", HIGH))
    found = [forecast(m, low, high) for m in upcoming]
    return [fc for fc in found if fc is not None], None
