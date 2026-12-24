"""Back the draw of every match in the eleven divisions other than the Bundesliga.

D1's research report found that flat draws at Pinnacle's close returned +0.8% a bet in the
Bundesliga from 2012 to 2025. This rule tests that idea out of sample: the spec lists the
other eleven divisions. On each fixture it bets one unit on the draw, at the best draw price
among the individual bookmakers. Home and away wins aren't bet. The forecast for the scoring
checks is the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.pricing import football_close_match_draws

# The home and away probabilities differ by at most 1, so a gap limit of 2 bets every match.
# pragma: no mutate, equivalent: any limit above 1 bets every match with prices
EVERY_MATCH = 2.0  # pragma: no mutate


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[betting.Forecast], Any]:
    """The forecasts and draw bets for one match date.

    Args:
        history: The matches before the date, which the rule doesn't read.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters; the rule reads none.
        state: Unused; the rule keeps no state.

    Returns:
        ``(forecasts, None)``: a forecast with a draw bet for each fixture with prices.
    """
    del history, params, state  # the rule reads only each fixture's own prices
    found = [football_close_match_draws.forecast(m, EVERY_MATCH) for m in upcoming]
    return [fc for fc in found if fc is not None], None
