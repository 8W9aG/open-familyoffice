"""Back the draw when the market sees two evenly matched teams.

The market probabilities of a fixture come from the individual bookmakers in :data:`BOOKS`.
Each is the mean of 1 over the odds, and the three means are scaled to sum to 1.
The rule compares the home and the away probabilities. When they differ by less than
``max_gap``, it bets one unit on the draw, at the best draw price among the same bookmakers.
Home and away wins aren't bet. The forecast for the scoring checks is the market probabilities.
"""

from __future__ import annotations

import statistics
from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS

MAX_GAP = 0.10  # the largest home-minus-away probability gap of a close match
DRAW = 1  # the draw outcome


def forecast(match: betting.Match, max_gap: float) -> betting.Forecast | None:
    """The market forecast and the draw bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        max_gap: The home and away probabilities must differ by less than this to bet.

    Returns:
        The forecast with its bet, or None when no bookmaker has all three prices.
    """
    quotes = [(book, q) for book in BOOKS if (q := match.three_way(book, football.PRE))]
    if not quotes:
        return None
    # pragma: no mutate, equivalent: a common factor on the means cancels in the scaling
    mean = [statistics.fmean(1.0 / q[o] for _, q in quotes) for o in range(3)]  # pragma: no mutate
    total = sum(mean)
    probs = (mean[0] / total, mean[1] / total, mean[2] / total)
    bets: tuple[betting.Bet, ...] = ()
    if abs(probs[0] - probs[2]) < max_gap:
        book, prices = max(quotes, key=lambda bq: bq[1][DRAW])
        bets = (betting.Bet(DRAW, 1.0, book, prices[DRAW]),)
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
        params: The strategy's parameters: ``max_gap``.
        state: Unused; the rule keeps no state.

    Returns:
        ``(forecasts, None)``.
    """
    del history, state  # the rule reads only each fixture's own prices
    max_gap = float(params.get("max_gap", MAX_GAP))
    return [fc for m in upcoming if (fc := forecast(m, max_gap)) is not None], None
