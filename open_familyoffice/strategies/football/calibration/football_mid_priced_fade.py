"""Bet against the mid-priced side of a match, split over the other two outcomes.

D1's research report looked at outcomes priced from 0.4 to 0.6 at Pinnacle's close. They won
about 2 points less often than their price said. This rule tests that idea out of sample: the
spec lists the divisions other than D1. The market probabilities of a fixture come from the
individual bookmakers in :data:`BOOKS`. Each is the mean of 1 over the odds, and the three means
are scaled to sum to 1. A mid-priced outcome has a probability from ``low`` to ``high``, both
ends included. When exactly one outcome is mid-priced, the rule bets one unit against it. The
unit is split over the other two outcomes, each at its best price among the same bookmakers, in
proportion to 1 over that price. So the bet pays the same whichever of the two comes. The
forecast for the scoring checks is the market probabilities.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing import football_close_match_draws
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS

LOW = 0.4  # the lowest market probability of a mid-priced outcome
HIGH = 0.6  # the highest market probability of a mid-priced outcome
# The home and away probabilities differ by at most 1, so a gap limit of 2 gives every
# priced fixture its market probabilities.
# pragma: no mutate, equivalent: any limit above 1 gives the same probabilities
EVERY_MATCH = 2.0  # pragma: no mutate


def dutch(match: betting.Match, faded: int) -> tuple[betting.Bet, ...]:
    """One unit over the two outcomes other than ``faded``, at their best prices.

    Args:
        match: The fixture, with only its pre-match odds.
        faded: The outcome bet against (0 home, 1 draw, 2 away).

    Returns:
        Two bets whose stakes sum to 1 and pay the same whichever of the two outcomes comes.
    """
    quotes = [(book, q) for book in BOOKS if (q := match.three_way(book, football.PRE))]
    best = []
    for outcome in (o for o in range(3) if o != faded):
        price, book = max((q[outcome], book) for book, q in quotes)
        best.append((outcome, book, price))
    total = sum(1.0 / price for _, _, price in best)
    return tuple(betting.Bet(o, (1.0 / price) / total, book, price) for o, book, price in best)


def forecast(match: betting.Match, low: float, high: float) -> betting.Forecast | None:
    """The market forecast and the bets against the mid-priced side of one fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        low: The lowest market probability of a mid-priced outcome.
        high: The highest market probability of a mid-priced outcome.

    Returns:
        The forecast with its bets, or None when no bookmaker has all three prices. The
        forecast has no bets unless exactly one outcome is mid-priced.
    """
    fc = football_close_match_draws.forecast(match, EVERY_MATCH)
    if fc is None:
        return None
    mid = [o for o, p in enumerate(fc.probs) if low <= p <= high]
    if len(mid) != 1:
        return betting.Forecast(fc.match_key, fc.probs)
    return betting.Forecast(fc.match_key, fc.probs, dutch(match, mid[0]))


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
