"""Back the low-scoring close draw only when the best price beats the market's fair price.

This rule revises
:mod:`open_familyoffice.strategies.football.form.football_low_scoring_close_draws`. That rule bet
the draw whenever both teams averaged at most ``max_goals`` goals over their last ``window``
league matches. It also required the home and away probabilities to differ by less than
``max_gap``. Its draw rate beat the market's draw probability, yet the 8.0% mean bookmaker margin
turned the bets negative. This revision adds one price gate with no tuned threshold. It bets one
unit on the draw at the best pre-match price only when ``probs[DRAW] * best_draw_odds > 1.0``.
From :data:`PINNACLE_STALE_FROM`, the rule omits Pinnacle because football-data reports its odds
as out of date from that day.
"""

from __future__ import annotations

import statistics
from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS
from open_familyoffice.strategies.football.pricing.football_favourites_pinnacle_value import (
    PINNACLE_STALE_FROM,
    SOFT_BOOKS,
)
from open_familyoffice.strategies.football.pricing.football_low_scoring_draws import Records
from open_familyoffice.strategies.football.situational.football_season_start_reversion import DRAW


def eligible_books(match: betting.Match) -> tuple[str, ...]:
    """Return the individual bookmakers whose pre-match quotes are valid on ``match``.

    Args:
        match: The fixture to price.

    Returns:
        ``BOOKS`` before :data:`PINNACLE_STALE_FROM`, or ``SOFT_BOOKS`` from that day on.
    """
    return BOOKS if match.played < PINNACLE_STALE_FROM else SOFT_BOOKS


def forecast(
    match: betting.Match, records: Records, max_goals: float, max_gap: float
) -> betting.Forecast | None:
    """Compute the market forecast and fair-price draw bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        records: The records read from the matches before the date.
        max_goals: The most goals a match, scored plus conceded, of a low-scoring team.
        max_gap: The home and away probabilities must differ by less than this to bet.

    Returns:
        The forecast with its bet, or None when no eligible bookmaker has all three prices.
    """
    quotes = [
        (book, q) for book in eligible_books(match) if (q := match.three_way(book, football.PRE))
    ]
    if not quotes:
        return None
    # pragma: no mutate, equivalent: a common factor on the means cancels in the scaling
    mean = [statistics.fmean(1.0 / q[o] for _, q in quotes) for o in range(3)]  # pragma: no mutate
    total = sum(mean)
    probs = (mean[0] / total, mean[1] / total, mean[2] / total)
    bets: tuple[betting.Bet, ...] = ()
    close = abs(probs[0] - probs[2]) < max_gap
    if (
        close
        and records.low_scoring(match, match.home, max_goals)
        and records.low_scoring(match, match.away, max_goals)
    ):
        book, prices = max(quotes, key=lambda bq: bq[1][DRAW])
        if probs[DRAW] * prices[DRAW] > 1.0:
            bets = (betting.Bet(DRAW, 1.0, book, prices[DRAW]),)
    return betting.Forecast(match.key, probs, bets)


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Records | None = None,
) -> tuple[list[betting.Forecast], Records]:
    """Produce forecasts and fair-price draw bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``window``, ``max_goals`` and ``max_gap``.
        state: The :class:`Records` read on the last call, or None on the first.

    Returns:
        ``(forecasts, records)``: a forecast for each fixture with eligible prices.
    """
    records = state if state is not None else Records(int(params["window"]))
    records.read(history)
    max_goals = float(params["max_goals"])
    max_gap = float(params["max_gap"])
    found = [forecast(m, records, max_goals, max_gap) for m in upcoming]
    return [fc for fc in found if fc is not None], records
