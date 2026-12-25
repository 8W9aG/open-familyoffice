"""Back last season's stronger team in the first month of the new season.

This revises :mod:`football_season_start_reversion`, and reuses its records and its
forecast. That unit backed last season's weaker team, and its bets lost to the closing
line. This unit bets on the other team of the same matches. A team's record is its points
per match over its matches in the same division the season before. A match is in the first
month when its date is fewer than ``window_days`` days after the division's first match of
the season. Both teams must have a record. When one team's record is at least ``min_gap``
above its opponent's, the rule bets one unit on that team to win. The bet is at the best
price among the individual bookmakers. The forecast for the scoring checks is the mean odds
across the same bookmakers, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS
from open_familyoffice.strategies.football.situational import (
    football_season_start_reversion as parent,
)

OTHER = {parent.HOME: parent.AWAY, parent.AWAY: parent.HOME}  # the opponent's outcome


def forecast(
    match: betting.Match, records: parent.Records, window_days: int, min_gap: float
) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        records: The records read from the matches before the date.
        window_days: A match is bet only when its date is fewer days after the season start.
        min_gap: The least gap in last season's points per match for a bet.

    Returns:
        The forecast with its bet, or None when no bookmaker has all three prices.
    """
    plain = parent.forecast(match, records, window_days, min_gap)
    if plain is None or not plain.bets:
        return plain
    side = OTHER[plain.bets[0].outcome]
    quotes = [(book, q) for book in BOOKS if (q := match.three_way(book, football.PRE))]
    book, prices = max(quotes, key=lambda bq: bq[1][side])
    bet = betting.Bet(side, 1.0, book, prices[side])
    return betting.Forecast(plain.match_key, plain.probs, (bet,))


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: parent.Records | None = None,
) -> tuple[list[betting.Forecast], parent.Records]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``window_days`` and ``min_gap``.
        state: The records read on the last call, or None on the first.

    Returns:
        ``(forecasts, records)``: a forecast for each fixture with prices.
    """
    records = state if state is not None else parent.Records()
    records.read(history)
    window, gap = int(params["window_days"]), float(params["min_gap"])
    found = [forecast(m, records, window, gap) for m in upcoming]
    return [fc for fc in found if fc is not None], records
