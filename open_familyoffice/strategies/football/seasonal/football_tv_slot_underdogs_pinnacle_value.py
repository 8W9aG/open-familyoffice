"""Back the television-slot underdog when a soft price beats Pinnacle's Shin fair odds.

This revises :mod:`football_tv_slot_underdogs`, which backed the underdog of every match in a
television slot at any price, and lost to the margin. The slot is that unit's. Pinnacle's
pre-closing home, draw and away odds, with the margin taken out by Shin's method, give the fair
probabilities, and the underdog is the team with the lower one. The rule takes the best price on
the underdog among the bookmakers other than Pinnacle. When that price is above the fair odds by
more than ``min_edge``, the rule bets one unit on the underdog to win. The bet is at that price,
with that bookmaker.

When Pinnacle's prices are missing, or the match is played on or after
:data:`football_favourites_pinnacle_value.PINNACLE_STALE_FROM`, there is no bet. The forecast for
the scoring checks is the fair probabilities when Pinnacle has prices, else the mean-odds
forecast of :mod:`football_favourites_best_price`.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting, odds
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing import (
    football_favourites_best_price as best_price,
)
from open_familyoffice.strategies.football.pricing import (
    football_favourites_pinnacle_value as pinnacle_value,
)
from open_familyoffice.strategies.football.seasonal import football_tv_slot_underdogs as tv_slot


def fair_probs(match: betting.Match) -> tuple[float, float, float] | None:
    """Pinnacle's pre-closing probabilities by Shin's method, or None.

    Args:
        match: The fixture, with only its pre-match odds.

    Returns:
        The home, draw and away probabilities, or None when Pinnacle has no full set of prices
        or its implied odds sum to less than 1, which Shin's method can't read.
    """
    quote = match.three_way(pinnacle_value.REFERENCE, football.PRE)
    if quote is None or sum(1.0 / o for o in quote) < 1.0:
        return None
    (home, draw, away), _ = odds.probabilities(quote)
    return home, draw, away


def forecast(match: betting.Match, in_slot: bool, min_edge: float) -> betting.Forecast | None:
    """The forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        in_slot: Whether the fixture is in a television slot.
        min_edge: The part by which the price must be above the fair odds, such as 0.02 for 2%.

    Returns:
        The forecast with its bet, or None when no bookmaker has all three prices.
    """
    fair = fair_probs(match)
    if fair is None:
        # The bound of 0 is under every price, so the mean-odds forecast comes with no bet.
        # pragma: no mutate, equivalent: decimal odds are above 1, so 0 and 1 act the same
        return best_price.forecast(match, 0.0)  # pragma: no mutate
    side = tv_slot.underdog(fair)
    quotes = [(b, q) for b in pinnacle_value.SOFT_BOOKS if (q := match.three_way(b, football.PRE))]
    bets: tuple[betting.Bet, ...] = ()
    fresh = match.played < pinnacle_value.PINNACLE_STALE_FROM
    if in_slot and fresh and side is not None and quotes:
        book, prices = max(quotes, key=lambda bq: bq[1][side])
        if prices[side] * fair[side] > 1.0 + min_edge:
            bets = (betting.Bet(side, 1.0, book, prices[side]),)
    return betting.Forecast(match.key, fair, bets)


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
        params: The strategy's parameters: ``max_matches`` and ``min_edge``.
        state: Unused; the rule keeps no state.

    Returns:
        ``(forecasts, None)``: a forecast for each fixture with prices.
    """
    del history, state  # the rule reads only the day's fixtures and prices
    max_matches, min_edge = int(params["max_matches"]), float(params["min_edge"])
    counts = Counter(m.division for m in upcoming)
    found = [
        forecast(
            m,
            m.played.weekday() in tv_slot.SLOT_DAYS and counts[m.division] <= max_matches,
            min_edge,
        )
        for m in upcoming
    ]
    return [fc for fc in found if fc is not None], None
