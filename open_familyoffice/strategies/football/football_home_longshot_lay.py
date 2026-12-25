"""Lay the home longshot at Pinnacle's price with bets on the draw and the away team.

The I1 research report studied home teams priced under 0.2 at Pinnacle's close in Serie A.
They won much less often than their price said. The harness can't lay an outcome. So this rule
splits one unit between the draw and the away team, in proportion to their inverse odds. The
split pays the same amount when the draw or the away team wins, so it lays the home team.
Pinnacle's pre-closing home, draw and away odds, as probabilities scaled to sum to 1, give the
fair probabilities. The rule bets when the home team's fair probability is below ``max_home``.

When Pinnacle's prices are missing, or the match is played on or after
:data:`football_favourites_pinnacle_value.PINNACLE_STALE_FROM`, there is no bet. The forecast and
its fallback come from :mod:`football_strong_favourites_other_divisions`.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football import (
    football_strong_favourites_other_divisions as strong,
)
from open_familyoffice.strategies.football.pricing import (
    football_favourites_pinnacle_value as pinnacle_value,
)

MAX_HOME = 0.2  # the report's bucket: home teams under 0.2 at Pinnacle's close
HOME, DRAW, AWAY = 0, 1, 2


def lay(quote: tuple[float, float, float]) -> tuple[betting.Bet, ...]:
    """The bets on the draw and the away team that together lay the home team.

    Args:
        quote: Pinnacle's decimal home, draw and away odds.

    Returns:
        A bet on the draw and a bet on the away team. Their stakes sum to 1 and are in
        proportion to the inverse odds, so each of the two outcomes returns the same amount.
    """
    # pragma: no mutate, equivalent: a common scale of the inverse odds cancels in the stakes
    inverse = {o: 1.0 / quote[o] for o in (DRAW, AWAY)}  # pragma: no mutate
    total = sum(inverse.values())
    return tuple(
        betting.Bet(o, inverse[o] / total, pinnacle_value.REFERENCE, quote[o]) for o in (DRAW, AWAY)
    )


def forecast(match: betting.Match, max_home: float) -> betting.Forecast | None:
    """The forecast and the bets on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        max_home: The fair home probability that a home team must be below to be laid.

    Returns:
        The forecast with its bets, or None when no bookmaker has all three prices.
    """
    # A floor above every probability gives Pinnacle's forecast, or the fallback, with no bet.
    # pragma: no mutate, equivalent: no probability is above 1, so 1 and 2 act the same
    base = strong.forecast(match, 1.0)  # pragma: no mutate
    if base is None:
        return None
    fair = pinnacle_value.fair_probs(match)
    quote = match.three_way(pinnacle_value.REFERENCE, football.PRE)
    stale = match.played >= pinnacle_value.PINNACLE_STALE_FROM
    # pragma: no mutate, equivalent: both come from Pinnacle's prices, so both are None or neither
    if fair is None or quote is None or stale:  # pragma: no mutate
        return base
    if fair[HOME] >= max_home:
        return base
    return betting.Forecast(match.key, fair, lay(quote))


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
        params: The strategy's parameters: ``max_home``, 0.2 when it is not set.
        state: Unused; the rule keeps no state.

    Returns:
        ``(forecasts, None)``.
    """
    del history, state  # the rule reads only the day's prices
    max_home = float(params.get("max_home", MAX_HOME))
    forecasts = [fc for m in upcoming if (fc := forecast(m, max_home)) is not None]
    return forecasts, None
