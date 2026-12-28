"""Back a named bookmaker's price on an ATP player when it beats the bookmakers' consensus.

This takes the rule of Kaunitz, Zhong and Kreiner (2017) from football to tennis. For each player,
the consensus probability is 1 over the mean of the bookmakers' closing odds (``Avg``). The bet
price is the highest price on the player among the bookmakers in ``BOOKS``. A unit bet is placed
at that price, with that bookmaker, when it is above ``1 / (pcons - alpha)``. No bet is placed at
a price above the market's highest recorded odds (``Max``), which is a sign of a wrong or old
quote (Clegg and Cartlidge 2025). The forecast for the scoring checks is the consensus, scaled to
sum to 1. No state is kept between match dates.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.sports.matches import two_way_scores
from open_familyoffice.strategies.football.pricing.football_odds_dispersion import BEST, CONSENSUS

# tennis-data's single bookmakers. The Betfair Exchange (BFE) charges commission, so it is left out.
BOOKS = ("PS", "B365", "LB", "EX", "SJ", "UB", "CB")


def forecast(match: betting.Match, alpha: float) -> betting.Forecast | None:
    """The consensus forecast and the bets on one blind fixture.

    Args:
        match: The fixture, with its closing odds as the price now.
        alpha: The margin taken off each consensus probability.

    Returns:
        The forecast with its bets, or None when the mean odds are missing. It has no bet when
        the highest odds are missing or no bookmaker in ``BOOKS`` prices both players.
    """
    mean = match.quote(CONSENSUS, football.PRE)
    if mean is None:
        return None
    probs = two_way_scores((1.0 / mean[0], 0.0, 1.0 / mean[1]))
    highest = match.quote(BEST, football.PRE)
    quotes = [(b, q) for b in BOOKS if (q := match.quote(b, football.PRE))]
    if highest is None or not quotes:
        return betting.Forecast(match.key, probs)
    bets = []
    for i, outcome in enumerate(match.priced):
        book, prices = max(quotes, key=lambda bq: bq[1][i])
        edge = 1.0 / mean[i] - alpha
        # A bet needs edge > 0, so that its bound 1 / edge is a price.
        if edge > 0 and 1.0 / edge < prices[i] <= highest[i]:
            bets.append(betting.Bet(outcome, 1.0, book, prices[i]))
    return betting.Forecast(match.key, probs, tuple(bets))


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
        params: The strategy's parameters: ``alpha`` is the margin.
        state: Unused, because the rule keeps no state.

    Returns:
        ``(forecasts, None)``: a forecast for each fixture with mean odds.
    """
    del history, state  # the rule reads only the day's prices
    alpha = float(params["alpha"])
    return [fc for m in upcoming if (fc := forecast(m, alpha)) is not None], None
