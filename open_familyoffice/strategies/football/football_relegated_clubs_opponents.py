"""Back the opponents of clubs just relegated from the top division.

This revises :mod:`football_relegated_clubs`, and reuses its test of a relegated club and
its forecast. That unit backed the relegated club, and its bets lost to the closing line.
This unit bets on the other club of the same matches: the club that was not relegated. The
bet is at the best price among the individual bookmakers. A match between two relegated
clubs isn't bet. The forecast for the scoring checks is the mean odds across the same
bookmakers, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS
from open_familyoffice.strategies.football.situational import football_relegated_clubs as parent

OTHER = {parent.HOME: parent.AWAY, parent.AWAY: parent.HOME}  # the opponent's outcome


def forecast(match: betting.Match, seasons: parent.Seasons) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on one blind second-division fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        seasons: The clubs of each season, read from the matches before the date.

    Returns:
        The forecast with its bet, or None when no bookmaker has all three prices.
    """
    plain = parent.forecast(match, seasons)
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
    _params: Mapping[str, Any],
    state: parent.Seasons | None = None,
) -> tuple[list[betting.Forecast], parent.Seasons]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures.
        _params: The strategy's parameters; the rule reads none of them.
        state: The seasons read on the last call, or None on the first.

    Returns:
        ``(forecasts, seasons)``: a forecast for each second-division fixture with prices.
    """
    seasons = state if state is not None else parent.Seasons()
    seasons.read(history)
    second = [m for m in upcoming if m.division in parent.TOP]
    return [fc for m in second if (fc := forecast(m, seasons)) is not None], seasons
