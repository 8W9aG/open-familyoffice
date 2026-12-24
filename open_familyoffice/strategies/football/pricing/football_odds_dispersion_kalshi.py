"""Buy a Kalshi match contract when its cost is below the bookmakers' consensus (#3719).

This revises :mod:`football_odds_dispersion` (Kaunitz, Zhong and Kreiner 2017). The consensus
is unchanged: for each outcome, it is 1 over the mean of the bookmakers' pre-match odds
(``Avg``). The bet price is Kalshi's: the odds that its ask gives a taker after the fee
(:func:`kalshi_matches.net_odds`). The ask is from the day football-data takes the bookmakers'
odds. A unit bet is placed when those odds are above ``1 / (pcons - alpha)``. So the contract
costs less than the consensus less ``alpha``. The forecast for the scoring checks is the
consensus, scaled to sum to 1. No state is kept between match dates.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.kalshi_matches import BOOK
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_odds_dispersion import ALPHA, CONSENSUS


def forecast(match: betting.Match, alpha: float) -> betting.Forecast | None:
    """The consensus forecast and the bets on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        alpha: The margin taken off each consensus probability.

    Returns:
        The forecast with its bets, or None when the mean odds or one of Kalshi's three offers
        is missing.
    """
    mean = match.three_way(CONSENSUS, football.PRE)
    offers = match.three_way(BOOK, football.PRE)
    if mean is None or offers is None:
        return None
    implied = [1.0 / o for o in mean]
    total = sum(implied)
    probs = (implied[0] / total, implied[1] / total, implied[2] / total)
    # A bet needs pcons - alpha > 0, so that its bound 1 / (pcons - alpha) is a price.
    bets = tuple(
        betting.Bet(outcome, 1.0, BOOK, offers[outcome])
        for outcome, p in enumerate(implied)
        if p > alpha and offers[outcome] > 1.0 / (p - alpha)
    )
    return betting.Forecast(match.key, probs, bets)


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
        params: The strategy's parameters; ``alpha`` is the margin.
        state: Unused; the rule keeps no state.

    Returns:
        ``(forecasts, None)``.
    """
    del history, state  # the rule reads only the day's prices
    alpha = float(params.get("alpha", ALPHA))
    return [fc for m in upcoming if (fc := forecast(m, alpha)) is not None], None
