"""Back a promoted club's opponent when a soft bookmaker's price beats Pinnacle's fair odds.

This revises :mod:`football_promoted_club_fade`, which backed the opponent of every newly
promoted club at any price, and lost to the margin. Pinnacle's pre-closing home, draw and away
odds, as probabilities scaled to sum to 1, give the opponent's fair odds. The rule takes the best
price on the opponent among the bookmakers other than Pinnacle. When that price is above the fair
odds by more than ``min_edge``, the rule bets one unit on the opponent to win. The bet is at that
price, with that bookmaker. A match between two promoted clubs isn't bet.

When Pinnacle's prices are missing, or the match is played on or after
:data:`football_favourites_pinnacle_value.PINNACLE_STALE_FROM`, there is no bet. The forecast for
the scoring checks is Pinnacle's scaled probabilities when it has prices, else the mean-odds
forecast of :mod:`football_favourites_best_price`.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.clubs.football_promoted_club_fade import (
    ABOVE,
    AWAY,
    HOME,
    Seasons,
)
from open_familyoffice.strategies.football.pricing import (
    football_favourites_best_price as best_price,
)
from open_familyoffice.strategies.football.pricing import (
    football_favourites_pinnacle_value as pinnacle_value,
)


def forecast(match: betting.Match, seasons: Seasons, min_edge: float) -> betting.Forecast | None:
    """The forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        seasons: The clubs of each season, read from the matches before the date.
        min_edge: The part by which the price must be above the fair odds, such as 0.02 for 2%.

    Returns:
        The forecast with its bet, or None when no bookmaker has all three prices.
    """
    # The bound of 0 is under every price, so the mean-odds forecast comes with no bet.
    # pragma: no mutate, equivalent: decimal odds are above 1, so 0 and 1 act the same
    base = best_price.forecast(match, 0.0)  # pragma: no mutate
    fair = pinnacle_value.fair_probs(match)
    if base is None or fair is None:
        return base
    home = seasons.promoted(match.division, match.season, match.home)
    away = seasons.promoted(match.division, match.season, match.away)
    quotes = [(b, q) for b in pinnacle_value.SOFT_BOOKS if (q := match.three_way(b, football.PRE))]
    bets: tuple[betting.Bet, ...] = ()
    if home != away and quotes and match.played < pinnacle_value.PINNACLE_STALE_FROM:
        side = AWAY if home else HOME
        book, prices = max(quotes, key=lambda bq: bq[1][side])
        if prices[side] * fair[side] > 1.0 + min_edge:
            bets = (betting.Bet(side, 1.0, book, prices[side]),)
    return betting.Forecast(match.key, fair, bets)


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Seasons | None = None,
) -> tuple[list[betting.Forecast], Seasons]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``min_edge``.
        state: The :class:`Seasons` read on the last call, or None on the first.

    Returns:
        ``(forecasts, seasons)``: a forecast for each fixture of a bet division with prices.
    """
    seasons = state if state is not None else Seasons()
    seasons.read(history)
    min_edge = float(params.get("min_edge", 0.0))
    bet = [m for m in upcoming if m.division in ABOVE]
    return [fc for m in bet if (fc := forecast(m, seasons, min_edge)) is not None], seasons
