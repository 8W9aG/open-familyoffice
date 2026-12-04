"""Back the opponents of clubs just relegated from the top division.

This is a revision of :mod:`football_relegated_clubs`, which backed the relegated club and lost,
with a closing line value below 0. This rule takes the other side of each of its bets. It finds
the relegated clubs in the same way. It bets on a second-division match only when one club was
relegated and the other was not. It bets one unit on the club that was not relegated to win, at
the best price among the individual bookmakers. The forecast for the scoring checks
is the parent's: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice import betting, football
from open_familyoffice.strategies import football_relegated_clubs as parent
from open_familyoffice.strategies.football_favourites_best_price import BOOKS

# The side that the parent backs, and the side that this rule backs in its place.
OTHER = {parent.HOME: parent.AWAY, parent.AWAY: parent.HOME}


def forecast(match: betting.Match, seasons: parent.Seasons) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on one blind second-division fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        seasons: The clubs of each season, read from the matches before the date.

    Returns:
        The forecast with its bet, or None when no bookmaker has all three prices.
    """
    fc = parent.forecast(match, seasons)
    if fc is None or not fc.bets:
        return fc
    side = OTHER[fc.bets[0].outcome]
    quotes = [(b, q) for b in BOOKS if (q := match.three_way(b, football.PRE))]
    book, prices = max(quotes, key=lambda bq: bq[1][side])
    return betting.Forecast(fc.match_key, fc.probs, (betting.Bet(side, 1.0, book, prices[side]),))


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
        state: The :class:`football_relegated_clubs.Seasons` read on the last call, or None.

    Returns:
        ``(forecasts, seasons)``: a forecast for each second-division fixture with prices.
    """
    seasons = state if state is not None else parent.Seasons()
    seasons.read(history)
    second = [m for m in upcoming if m.division in parent.TOP]
    return [fc for m in second if (fc := forecast(m, seasons)) is not None], seasons
