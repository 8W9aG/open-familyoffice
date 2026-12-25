"""Back strong favourites at the best bookmaker's price (Angelini and De Angelis 2019).

For each upcoming match, take the highest pre-match odds on the home team and on the away team.
Take them only from the individual bookmakers in :data:`BOOKS`. A unit bet is placed on a team
whose best odds are at most ``max_odds``, at those odds. Draws aren't bet. The forecast for the
scoring checks is the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

import statistics
from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football

MAX_ODDS = 1.67  # the paper's odds bound for Italy, an implied probability of about 60%
# The individual bookmakers in football-data's files. The Avg and Max summaries are left out.
# The Betfair exchange (BF, BFE) is left out too, because it charges commission on winnings.
BOOKS = ("B365", "1XB", "BS", "BW", "GB", "IW", "LB", "PS", "SB", "SJ", "SO", "SY", "VC", "WH")
TEAMS = (0, 2)  # the home and the away outcome; draws aren't bet


def forecast(match: betting.Match, max_odds: float) -> betting.Forecast | None:
    """The mean-odds forecast and the bets on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        max_odds: The highest best odds that a team may have to be backed.

    Returns:
        The forecast with its bets, or None when no bookmaker has all three prices.
    """
    quotes = [(book, q) for book in BOOKS if (q := match.three_way(book, football.PRE))]
    if not quotes:
        return None
    # pragma: no mutate, equivalent: a common factor on the means cancels in the scaling
    mean = [statistics.fmean(1.0 / q[o] for _, q in quotes) for o in range(3)]  # pragma: no mutate
    total = sum(mean)
    probs = (mean[0] / total, mean[1] / total, mean[2] / total)
    bets = []
    for outcome in TEAMS:
        book, prices = max(quotes, key=lambda bq: bq[1][outcome])
        if prices[outcome] <= max_odds:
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
        params: The strategy's parameters; ``max_odds`` is the odds bound.
        state: Unused; the rule keeps no state.

    Returns:
        ``(forecasts, None)``.
    """
    del history, state  # the rule reads only the day's prices
    max_odds = float(params.get("max_odds", MAX_ODDS))
    return [fc for m in upcoming if (fc := forecast(m, max_odds)) is not None], None
