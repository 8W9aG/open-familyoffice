"""Back any outcome at a price above Pinnacle's fair odds, staked by half of Kelly.

This revises :mod:`football_favourites_pinnacle_value_kelly`, which backs only favourites (#4813).
Pinnacle's pre-closing home, draw and away odds, as probabilities scaled to sum to 1, give the fair
odds. For each of the three outcomes, the rule takes the best price among the bookmakers other than
Pinnacle. It bets when that price is above the fair odds by more than ``min_edge``. The stake is
:func:`football_favourites_pinnacle_value_kelly.kelly_stake`.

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
from open_familyoffice.strategies.football.football_favourites_pinnacle_value_kelly import (
    kelly_stake,
)
from open_familyoffice.strategies.football.pricing import (
    football_favourites_best_price as best_price,
)
from open_familyoffice.strategies.football.pricing import (
    football_favourites_pinnacle_value as pinnacle_value,
)


def forecast(
    match: betting.Match, min_edge: float, kelly_fraction: float, unit_stake: float
) -> betting.Forecast | None:
    """The forecast and the bets on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        min_edge: The part by which a price must be above the fair odds, such as 0.02 for 2%.
        kelly_fraction: The part of the full Kelly stake to bet.
        unit_stake: The fraction of the bankroll in one unit of stake.

    Returns:
        The forecast with its bets, or None when no bookmaker has all three prices.
    """
    fair = pinnacle_value.fair_probs(match)
    if fair is None:
        # The bound of 0 is under every price, so the mean-odds forecast comes with no bet.
        # pragma: no mutate, equivalent: decimal odds are above 1, so 0 and 1 act the same
        return best_price.forecast(match, 0.0)  # pragma: no mutate
    bets = []
    quotes = [(b, q) for b in pinnacle_value.SOFT_BOOKS if (q := match.three_way(b, football.PRE))]
    if quotes and match.played < pinnacle_value.PINNACLE_STALE_FROM:
        for outcome, p in enumerate(fair):
            book, prices = max(quotes, key=lambda bq: bq[1][outcome])
            stake = kelly_stake(p, prices[outcome], kelly_fraction)
            if prices[outcome] * p > 1.0 + min_edge and stake > 0.0:
                bets.append(betting.Bet(outcome, stake / unit_stake, book, prices[outcome]))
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
        params: The strategy's parameters: ``min_edge``, ``kelly_fraction`` and ``unit_stake``.
        state: Unused; the rule keeps no state.

    Returns:
        ``(forecasts, None)``.
    """
    del history, state  # the rule reads only the day's prices
    edge, part = float(params["min_edge"]), float(params["kelly_fraction"])
    unit = float(params["unit_stake"])
    return [fc for m in upcoming if (fc := forecast(m, edge, part, unit)) is not None], None
