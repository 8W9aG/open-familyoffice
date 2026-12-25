"""Back a named bookmaker's price when it beats the bookmakers' consensus.

This revises :mod:`football_odds_dispersion` (Kaunitz, Zhong and Kreiner 2017). The consensus
is unchanged: for each outcome, it is 1 over the mean of the bookmakers' pre-match odds
(``Avg``). The bet price is different. It is the highest pre-match price among the individual
bookmakers in ``BOOKS``, not the anonymous best price ``Max``, which names no bookmaker. From the
date ``PINNACLE_STALE_FROM`` on, Pinnacle's prices are not read. A unit bet is placed at that
price, with that bookmaker, when the price is above ``1 / (pcons - alpha)``. The forecast for
the scoring checks is the consensus, scaled to sum to 1. No state is kept between match dates.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS
from open_familyoffice.strategies.football.pricing.football_favourites_pinnacle_value import (
    PINNACLE_STALE_FROM,
    REFERENCE,
)
from open_familyoffice.strategies.football.pricing.football_odds_dispersion import ALPHA, CONSENSUS


def named_books(match: betting.Match) -> tuple[str, ...]:
    """The bookmakers whose prices the rule may read on the match's date.

    Args:
        match: The fixture.

    Returns:
        ``BOOKS``, without Pinnacle from ``PINNACLE_STALE_FROM`` on.
    """
    if match.played < PINNACLE_STALE_FROM:
        return BOOKS
    return tuple(b for b in BOOKS if b != REFERENCE)


def forecast(match: betting.Match, alpha: float) -> betting.Forecast | None:
    """The consensus forecast and the bets on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        alpha: The margin taken off each consensus probability.

    Returns:
        The forecast with its bets, or None when the mean odds are missing or no named
        bookmaker has all three prices.
    """
    mean = match.three_way(CONSENSUS, football.PRE)
    quotes = [(b, q) for b in named_books(match) if (q := match.three_way(b, football.PRE))]
    if mean is None or not quotes:
        return None
    implied = [1.0 / o for o in mean]
    total = sum(implied)
    probs = (implied[0] / total, implied[1] / total, implied[2] / total)
    bets = []
    for outcome, p in enumerate(implied):
        book, prices = max(quotes, key=lambda bq: bq[1][outcome])
        # A bet needs pcons - alpha > 0, so that its bound 1 / (pcons - alpha) is a price.
        if p > alpha and prices[outcome] > 1.0 / (p - alpha):
            bets.append(betting.Bet(outcome, 1.0, book, prices[outcome]))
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
        params: The strategy's parameters; ``alpha`` is the margin.
        state: Unused; the rule keeps no state.

    Returns:
        ``(forecasts, None)``.
    """
    del history, state  # the rule reads only the day's prices
    alpha = float(params.get("alpha", ALPHA))
    return [fc for m in upcoming if (fc := forecast(m, alpha)) is not None], None
