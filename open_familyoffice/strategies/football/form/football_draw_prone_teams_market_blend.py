"""Back the draw when the two teams' draw record says that the best draw price is long.

This revises :mod:`football_draw_prone_teams`. That rule bet the draw at any price when both
teams drew often. This rule compares the teams' record to the price of each match. The record is
``r``, the draws in the two teams' last ``window`` league matches in the division, divided by
``2 * window``. The market is ``q``, the draw probability of the mean odds across the individual
bookmakers. The three mean-odds probabilities are scaled to sum to 1. The estimate is the blend
``(2 * window * r + prior_matches * q) / (2 * window + prior_matches)``, so the market is a prior
worth ``prior_matches`` team-matches. The rule bets one unit on the draw at the best price when
the estimate times that price is at least ``1 + min_edge``. A fixture where either team has fewer
than ``window`` recent matches is not bet. The forecast for the scoring checks is the mean-odds
forecast of the parent.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.form import football_draw_prone_teams as parent
from open_familyoffice.strategies.football.form.football_draw_prone_teams import Records
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS
from open_familyoffice.strategies.football.situational.football_season_start_reversion import DRAW


def record_draws(match: betting.Match, records: Records) -> int | None:
    """The draws in the two teams' recent matches together.

    Args:
        match: A fixture.
        records: The records read from the matches before the date.

    Returns:
        The number of draws in the two windows, or None when either team has fewer than
        ``records.window`` recent matches in the division.
    """
    total = 0
    for team in (match.home, match.away):
        recent = records.draws.get((match.division, team))
        if recent is None or len(recent) < records.window:
            return None
        total += sum(recent)
    return total


def blend(draws: int, window: int, market: float, prior_matches: float) -> float:
    """The draw probability from the teams' record, with the market's as its prior.

    Args:
        draws: The draws in the two teams' recent matches together.
        window: The recent matches of each team.
        market: The market's draw probability.
        prior_matches: The weight of the market's probability, in team-matches.

    Returns:
        ``(draws + prior_matches * market) / (2 * window + prior_matches)``.
    """
    return (draws + prior_matches * market) / (2 * window + prior_matches)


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
        params: The strategy's parameters: ``window``, ``prior_matches`` and ``min_edge``.
        state: The :class:`Records` read on the last call, or None on the first.

    Returns:
        ``(forecasts, records)``: a forecast for each fixture with prices.
    """
    window = int(params["window"])
    prior_matches = float(params["prior_matches"])
    least = 1.0 + float(params["min_edge"])
    records = state if state is not None else Records(window)
    records.read(history)
    forecasts = []
    for match in upcoming:
        # A threshold above the window's length makes the parent give its forecast with no bet.
        # pragma: no mutate, equivalent: each threshold above the window's length gives no bet
        found = parent.forecast(match, records, window + 1)  # pragma: no mutate
        if found is None:
            continue
        draws = record_draws(match, records)
        if draws is not None:
            quotes = [(b, q) for b in BOOKS if (q := match.three_way(b, football.PRE))]
            book, prices = max(quotes, key=lambda bq: bq[1][DRAW])
            p = blend(draws, window, found.probs[DRAW], prior_matches)
            if p * prices[DRAW] >= least:
                bets = (betting.Bet(DRAW, 1.0, book, prices[DRAW]),)
                found = betting.Forecast(found.match_key, found.probs, bets)
        forecasts.append(found)
    return forecasts, records
