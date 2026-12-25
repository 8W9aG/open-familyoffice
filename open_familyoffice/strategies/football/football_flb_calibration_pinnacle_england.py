"""Football favourite–longshot calibration in England, fitted and bet at Pinnacle's price only.

A revision of :mod:`football_flb_calibration_margin_free_england`. That unit took the best price
among up to 14 bookmakers. Most of its return came from best prices with a booksum below 1, and
these are likely stale quotes. This unit uses only Pinnacle's pre-match odds. Here ``p`` is
``1 / Pinnacle's odds``, and ``S`` is the sum of ``p`` over the home team, the draw and the away
team. The unit removes the margin: ``q = p / S``. It fits the curve of ``y - q`` on ``q`` for
each division. It bets a side at Pinnacle's price when the lower edge of ``q + alpha + beta * q``
is above ``p``. It places no bet from :data:`PINNACLE_STALE_FROM`, when Pinnacle's odds in the
files are out of date.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.calibration.football_flb_calibration import (
    DEFAULT_MIN_MATCHES,
    DEFAULT_REFIT_DAYS,
    DEFAULT_Z_SCORE,
    PROB_FLOOR,
    Curve,
    PairObs,
)
from open_familyoffice.strategies.football.calibration.football_flb_calibration_by_division import (
    Division,
)
from open_familyoffice.strategies.football.calibration.football_flb_calibration_margin_free import (
    TEAMS,
    margin_free,
)
from open_familyoffice.strategies.football.pricing.football_favourites_pinnacle_value import (
    PINNACLE_STALE_FROM,
    REFERENCE,
)


def pinnacle_three(match: betting.Match) -> tuple[tuple[str, float], ...] | None:
    """Pinnacle's pre-match odds of each outcome.

    Args:
        match: The match, with its pre-match odds.

    Returns:
        ``(book, odds)`` for the home team, the draw and the away team, with Pinnacle as the
        book each time, or None when Pinnacle doesn't have all three prices.
    """
    quote = match.three_way(REFERENCE, football.PRE)
    if quote is None:
        return None
    return tuple((REFERENCE, odds) for odds in quote)


@dataclass
class State:
    """The divisions read so far, and how many matches of the history were read.

    Attributes:
        divisions: The :class:`Division` of each division code, with Pinnacle's margin-free
            observations.
        seen: The number of matches of the history already read.
    """

    divisions: dict[str, Division] = field(default_factory=dict)
    seen: int = 0

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the completed matches of ``history`` that were not read before.

        A match without all three of Pinnacle's prices isn't added.

        Args:
            history: The matches before the date, in order. Each call extends the last one.
        """
        for m in history[self.seen :]:
            prices = pinnacle_three(m)
            if m.outcome is None or prices is None:
                continue
            qh, qa = margin_free(prices)
            obs: PairObs = (qh, float(m.outcome == 0), qa, float(m.outcome == 2))
            self.divisions.setdefault(m.division, Division()).pairs.append(obs)
        self.seen = len(history)


def forecast(match: betting.Match, curve: Curve, z_score: float) -> betting.Forecast | None:
    """The calibrated forecast and the bets on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        curve: The margin-free curve of the fixture's division.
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
            book, odds = prices[outcome]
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
