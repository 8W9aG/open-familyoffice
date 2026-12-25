"""Back the best price when it beats the bookmakers' consensus (Kaunitz, Zhong and Kreiner 2017).

For each outcome of an upcoming match, the consensus probability is 1 over the mean of the
bookmakers' pre-match odds (``Avg``). A unit bet is placed at the best pre-match odds (``Max``)
when they are above ``1 / (pcons - alpha)``. The forecast for the scoring checks is the
consensus, scaled to sum to 1. No state is kept between match dates.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football

ALPHA = 0.05  # the paper's margin below the consensus probability
CONSENSUS = "Avg"  # the column of the mean odds across bookmakers
BEST = "Max"  # the column of the best odds across bookmakers


def forecast(match: betting.Match, alpha: float) -> betting.Forecast | None:
    """The consensus forecast and the bets on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        alpha: The margin taken off each consensus probability.

    Returns:
        The forecast with its bets, or None when the mean or the best odds are missing.
    """
    mean = match.three_way(CONSENSUS, football.PRE)
    best = match.three_way(BEST, football.PRE)
    if mean is None or best is None:
        return None
    implied = [1.0 / o for o in mean]
    total = sum(implied)
    probs = (implied[0] / total, implied[1] / total, implied[2] / total)
    # pragma: no mutate, equivalent: both lists have 3 items, so strict never raises
    paired = zip(implied, best, strict=True)  # pragma: no mutate
    # A bet needs pcons - alpha > 0, so that its bound 1 / (pcons - alpha) is a price.
    bets = tuple(
        betting.Bet(outcome, 1.0, BEST, price)
        for outcome, (p, price) in enumerate(paired)
        if p > alpha and price > 1.0 / (p - alpha)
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
