"""Lay a champion that has already clinched the title.

The rule revises :mod:`football_clinched_champion_fade`. It keeps the same twelve divisions,
season tables, and arithmetic clinch test. Instead of backing only the opponent's win, it splits
one unit across the opponent's win and the draw. Each leg takes the best pre-match price among
individual bookmakers. Stakes are in proportion to inverse odds, so both non-champion outcomes
pay the same amount.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.football_leader_fade_run_in import Tables
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS
from open_familyoffice.strategies.football.situational.football_relegation_desired_result import (
    DRAW,
    best,
    dutch,
)
from open_familyoffice.strategies.football.situational.football_relegation_sensitive_games import (
    mean_probs,
)
from open_familyoffice.strategies.football.table.football_clinched_champion_fade import side


def forecast(match: betting.Match, tables: Tables) -> betting.Forecast | None:
    """Return the mean-odds forecast and lay bets for one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        tables: The tables read from matches before the date.

    Returns:
        The forecast with equal-payout bets on the opponent and draw when a clinched champion
        plays, an empty bet tuple otherwise, or None without bookmaker prices.
    """
    quotes = [(book, q) for book in BOOKS if (q := match.three_way(book, football.PRE))]
    if not quotes:
        return None
    bets: tuple[betting.Bet, ...] = ()
    opponent = side(match, tables)
    if opponent is not None:
        picks = {o: best(quotes, o) for o in (opponent, DRAW)}
        bets = dutch({o: (book, prices[o]) for o, (book, prices) in picks.items()})
    return betting.Forecast(match.key, mean_probs(quotes), bets)


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Tables | None = None,
) -> tuple[list[betting.Forecast], Tables]:
    """Return the forecasts and lay bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters. The rule reads none of them.
        state: The :class:`Tables` read on the last call, or None on the first.

    Returns:
        ``(forecasts, tables)``: a forecast for each fixture with prices.
    """
    del params  # the clinch and lay split are arithmetic, with no fitted parameter
    tables = state if state is not None else Tables()
    tables.read(history)
    found = [forecast(m, tables) for m in upcoming]
    return [fc for fc in found if fc is not None], tables
