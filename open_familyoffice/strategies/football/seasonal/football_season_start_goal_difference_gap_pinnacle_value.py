"""Back last season's stronger team in the first month when a soft price beats Pinnacle's fair odds.

This revises :mod:`football_season_start_goal_difference_gap`, which backed the team with the
better goal difference last season at any price, and lost to the margin. The team, the window and
the records are that unit's. Pinnacle's pre-closing home, draw and away odds, as probabilities
scaled to sum to 1, give the team's fair odds. The rule takes the best price on the team among the
bookmakers other than Pinnacle. When that price is above the fair odds by more than ``min_edge``,
the rule bets one unit on the team to win. The bet is at that price, with that bookmaker.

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
from open_familyoffice.strategies.football import football_season_start_goal_difference_gap as gap
from open_familyoffice.strategies.football.football_season_start_goal_difference import Records
from open_familyoffice.strategies.football.pricing import (
    football_favourites_best_price as best_price,
)
from open_familyoffice.strategies.football.pricing import (
    football_favourites_pinnacle_value as pinnacle_value,
)


def forecast(
    match: betting.Match, records: Records, window_days: int, min_gd_gap: float, min_edge: float
) -> betting.Forecast | None:
    """The forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        records: The records read from the matches before the date.
        window_days: A match is bet only when its date is fewer days after the season start.
        min_gd_gap: The least gap in last season's goal difference per match for a bet.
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
    early = (match.played - records.start(match)).days < window_days
    side = gap.stronger(match, records, min_gd_gap) if early else None
    quotes = [(b, q) for b in pinnacle_value.SOFT_BOOKS if (q := match.three_way(b, football.PRE))]
    bets: tuple[betting.Bet, ...] = ()
    if side is not None and quotes and match.played < pinnacle_value.PINNACLE_STALE_FROM:
        book, prices = max(quotes, key=lambda bq: bq[1][side])
        if prices[side] * fair[side] > 1.0 + min_edge:
            bets = (betting.Bet(side, 1.0, book, prices[side]),)
    return betting.Forecast(match.key, fair, bets)


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Records | None = None,
) -> tuple[list[betting.Forecast], Records]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``window_days``, ``min_gd_gap`` and ``min_edge``.
        state: The records read on the last call, or None on the first.

    Returns:
        ``(forecasts, records)``: a forecast for each fixture with prices.
    """
    records = state if state is not None else Records()
    records.read(history)
    window, least = int(params["window_days"]), float(params["min_gd_gap"])
    edge = float(params["min_edge"])
    found = [forecast(m, records, window, least, edge) for m in upcoming]
    return [fc for fc in found if fc is not None], records
