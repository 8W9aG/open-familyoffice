"""Back the favourite at a price above Pinnacle's fair odds, staked by a fraction of Kelly.

The bets are those of :mod:`football_favourites_pinnacle_value_all_divisions`. The rule backs the
favourite by Pinnacle's scaled pre-closing probabilities, at its best price among the other
bookmakers. It bets only when that price is above the fair odds by more than ``min_edge``. Only the
stake changes. The Kelly stake of a
bet with probability p at decimal odds o is ``(p * o - 1) / (o - 1)`` of the bankroll. The rule
stakes ``kelly_fraction`` of it, and never more than :data:`MAX_STAKE` of the bankroll. A stake in
:class:`betting.Bet` is in units of ``unit_stake`` of the bankroll, so the rule divides the fraction
of the bankroll by ``unit_stake``.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football import (
    football_favourites_pinnacle_value_all_divisions as all_divisions,
)

MAX_STAKE = 0.05  # the largest stake, as a fraction of the bankroll, as in dixon-coles-football


def kelly_stake(prob: float, price: float, kelly_fraction: float) -> float:
    """The stake of one bet, as a fraction of the bankroll.

    Args:
        prob: The fair probability of the outcome.
        price: The decimal odds of the bet, above 1.
        kelly_fraction: The part of the full Kelly stake to bet, such as 0.5 for half.

    Returns:
        ``kelly_fraction`` times the Kelly stake, at least 0 and at most :data:`MAX_STAKE`.

    Examples:
        >>> round(kelly_stake(0.55, 1.9, 0.5), 6)
        0.025
        >>> kelly_stake(0.5, 1.8, 0.5)
        0.0
        >>> kelly_stake(0.9, 1.8, 1.0)
        0.05
    """
    full = (prob * price - 1.0) / (price - 1.0)
    return min(max(full * kelly_fraction, 0.0), MAX_STAKE)


def forecast(
    match: betting.Match, min_edge: float, kelly_fraction: float, unit_stake: float
) -> betting.Forecast | None:
    """The forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        min_edge: The part by which the price must be above the fair odds, such as 0.02 for 2%.
        kelly_fraction: The part of the full Kelly stake to bet.
        unit_stake: The fraction of the bankroll in one unit of stake.

    Returns:
        The forecast with its bet, or None when no bookmaker has all three prices.
    """
    flat = all_divisions.forecast(match, min_edge)
    if flat is None:
        return None
    bets = []
    for bet in flat.bets:
        stake = kelly_stake(flat.probs[bet.outcome], bet.odds, kelly_fraction) / unit_stake
        if stake > 0.0:
            bets.append(betting.Bet(bet.outcome, stake, bet.bookmaker, bet.odds))
    return betting.Forecast(flat.match_key, flat.probs, tuple(bets))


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
    min_edge = float(params.get("min_edge", 0.0))
    kelly_fraction = float(params.get("kelly_fraction", 0.5))
    unit_stake = float(params.get("unit_stake", betting.UNIT_STAKE))
    forecasts = []
    for match in upcoming:
        fc = forecast(match, min_edge, kelly_fraction, unit_stake)
        if fc is not None:
            forecasts.append(fc)
    return forecasts, None
