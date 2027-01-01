"""Back a named bookmaker's price at or under Max when it beats the bookmakers' consensus.

This revises :mod:`football_odds_dispersion` (draw-0101012656, Kaunitz, Zhong and Kreiner 2017).
The consensus is unchanged: for each outcome, it is 1 over the mean of the bookmakers' pre-match
odds (``Avg``). For each outcome, it keeps only individual bookmakers from :func:`named_books`
whose pre-match price is at or under ``Max``. That leaves out quotes that sit above the market
maximum from a different scrape. A unit bet is placed at the highest qualifying named price when
that price is above ``1 / (pcons - alpha)``. The forecast for the scoring checks is the
consensus, scaled to sum to 1. No state is kept between match dates.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_odds_dispersion import (
    ALPHA,
    BEST,
    CONSENSUS,
)
from open_familyoffice.strategies.football.pricing.football_odds_dispersion_named_books import (
    named_books,
)


def forecast(match: betting.Match, alpha: float) -> betting.Forecast | None:
    """The consensus forecast and the within-Max named bets on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        alpha: The margin taken off each consensus probability.

    Returns:
        The forecast with its bets, or None when ``Avg``, ``Max``, or all named prices are
        missing.
    """
    mean = match.three_way(CONSENSUS, football.PRE)
    best = match.three_way(BEST, football.PRE)
    quotes = [(b, q) for b in named_books(match) if (q := match.three_way(b, football.PRE))]
    if mean is None or best is None or not quotes:
        return None
    implied = [1.0 / o for o in mean]
    total = sum(implied)
    probs = (implied[0] / total, implied[1] / total, implied[2] / total)
    bets = []
    for outcome, p in enumerate(implied):
        eligible = [(b, q[outcome]) for b, q in quotes if q[outcome] <= best[outcome]]
        if not eligible:
            continue
        book, price = max(eligible, key=lambda bp: bp[1])
        # A bet needs pcons - alpha > 0, so that its bound 1 / (pcons - alpha) is a price.
        if p > alpha and price > 1.0 / (p - alpha):
            bets.append(betting.Bet(outcome, 1.0, book, price))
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
