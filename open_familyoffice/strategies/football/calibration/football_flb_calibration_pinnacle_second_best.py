"""Football favourite–longshot calibration in England: fit at Pinnacle, bet at the second-best.

A revision of :mod:`football_flb_calibration_pinnacle_england`, which placed no bets, because
Pinnacle's margin is larger than the bias that the curve finds. This unit fits the same curve on
Pinnacle's margin-free probabilities. But it bets a side at the second-highest pre-match odds
among the individual bookmakers in :data:`BOOKS`. So two bookmakers must offer the price, and
one bookmaker's stale quote can't make a bet by itself. It places no bet from
:data:`PINNACLE_STALE_FROM`, when Pinnacle's odds in the files are out of date.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.calibration.football_flb_calibration import (
    DEFAULT_MIN_MATCHES,
    DEFAULT_REFIT_DAYS,
    DEFAULT_Z_SCORE,
    PROB_FLOOR,
    Curve,
)
from open_familyoffice.strategies.football.calibration.football_flb_calibration_margin_free import (
    TEAMS,
    margin_free,
)
from open_familyoffice.strategies.football.football_flb_calibration_pinnacle_england import (
    State,
    pinnacle_three,
)
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS
from open_familyoffice.strategies.football.pricing.football_favourites_pinnacle_value import (
    PINNACLE_STALE_FROM,
)


def second_best(match: betting.Match, outcome: int) -> tuple[str, float] | None:
    """The second-highest pre-match odds of one outcome among the bookmakers in :data:`BOOKS`.

    Only a bookmaker that quotes all three outcomes of the match counts.

    Args:
        match: The match, with its pre-match odds.
        outcome: 0 for the home team, 2 for the away team.

    Returns:
        ``(book, odds)`` of the second-highest odds, or None when fewer than two bookmakers
        quote the match. When two bookmakers tie at the highest odds, that is the price.
    """
    quotes = [(book, q[outcome]) for book in BOOKS if (q := match.three_way(book, football.PRE))]
    if len(quotes) < 2:
        return None
    return sorted(quotes, key=lambda bq: bq[1], reverse=True)[1]


def forecast(match: betting.Match, curve: Curve, z_score: float) -> betting.Forecast | None:
    """The calibrated forecast and the bets on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        curve: The margin-free curve of the fixture's division, fitted at Pinnacle.
        z_score: The multiplier on the standard error for the lower edge of the band.

    Returns:
        The forecast with its bets, or None when Pinnacle doesn't have all three prices. A
        fixture played on or after :data:`PINNACLE_STALE_FROM` gets a forecast with no bet.
    """
    prices = pinnacle_three(match)
    if prices is None:
        return None
    qh, qa = margin_free(prices)
    ch = min(max(qh + curve.alpha + curve.beta * qh, PROB_FLOOR), 1.0 - PROB_FLOOR)
    ca = min(max(qa + curve.alpha + curve.beta * qa, PROB_FLOOR), 1.0 - PROB_FLOOR)
    cd = max(1.0 - ch - ca, PROB_FLOOR)
    total = ch + cd + ca
    probs = (ch / total, cd / total, ca / total)
    bets = []
    if match.played < PINNACLE_STALE_FROM:
        for outcome, q in zip(TEAMS, (qh, qa), strict=True):  # pragma: no mutate
            if (offer := second_best(match, outcome)) is None:
                continue
            book, odds = offer
            var = max(curve.v00 + 2.0 * q * curve.v01 + q * q * curve.v11, 0.0)
            lower = q + curve.alpha + curve.beta * q - z_score * math.sqrt(var)
            if lower > 1.0 / odds:
                bets.append(betting.Bet(outcome, 1.0, book, odds))
    return betting.Forecast(match.key, probs, tuple(bets))


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: State | None = None,
) -> tuple[list[betting.Forecast], State]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures.
        params: ``min_matches``, ``refit_days`` and ``z_score``.
        state: The :class:`State` of the last call, or None on the first.

    Returns:
        ``(forecasts, state)``.
    """
    state = state if state is not None else State()
    state.read(history)
    min_matches = int(params.get("min_matches", DEFAULT_MIN_MATCHES))
    refit_days = int(params.get("refit_days", DEFAULT_REFIT_DAYS))
    z_score = float(params.get("z_score", DEFAULT_Z_SCORE))
    forecasts = []
    for m in upcoming:
        division = state.divisions.get(m.division)
        curve = division.refit(m.played, min_matches, refit_days) if division else None
        if curve is not None and (fc := forecast(m, curve, z_score)) is not None:
            forecasts.append(fc)
    return forecasts, state
