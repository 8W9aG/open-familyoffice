"""Football favourite–longshot calibration per league, fitted on margin-free probabilities.

A revision of :mod:`football_flb_calibration_southern_europe`. That unit fitted each league's
Angelini–De Angelis (2019) curve on ``p = 1 / best odds``. So the intercept held the margin of
the best price, and that margin fell as the files added bookmakers. This unit removes each
match's margin first: ``q = p / S``. ``S`` is the sum of ``1 / best odds`` over the home team,
the draw and the away team. The curve is the regression of ``y - q`` on ``q``. A side is bet
when the lower edge of ``q + alpha + beta * q`` is above ``p``, the price's probability.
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
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS

TEAMS = (0, 2)  # the home and the away outcome; draws aren't bet


def best_three(match: betting.Match) -> tuple[tuple[str, float], ...] | None:
    """The best pre-match odds of each outcome among the individual bookmakers.

    Args:
        match: The match, with its pre-match odds.

    Returns:
        ``(book, odds)`` for the home team, the draw and the away team, or None when no
        bookmaker in :data:`BOOKS` has all three prices.
    """
    quotes = [(book, q) for book in BOOKS if (q := match.three_way(book, football.PRE))]
    if not quotes:
        return None
    best = []
    for i in range(3):  # pragma: no mutate
        book, prices = max(quotes, key=lambda bq: bq[1][i])  # noqa: B023  (used at once)
        best.append((book, prices[i]))
    return tuple(best)


def margin_free(best: Sequence[tuple[str, float]]) -> tuple[float, float]:
    """The home and away probabilities of the best prices with their margin removed.

    Args:
        best: ``(book, odds)`` for the home team, the draw and the away team.

    Returns:
        ``(q_home, q_away)``: each side's ``1 / odds`` divided by the sum over the three outcomes.
    """
    booksum = sum(1.0 / odds for _, odds in best)
    return 1.0 / best[0][1] / booksum, 1.0 / best[2][1] / booksum


@dataclass
class State:
    """The divisions read so far, and how many matches of the history were read.

    Attributes:
        divisions: The :class:`Division` of each division code, with margin-free observations.
        seen: The number of matches of the history already read.
    """

    divisions: dict[str, Division] = field(default_factory=dict)
    seen: int = 0

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the completed matches of ``history`` that were not read before.

        Args:
            history: The matches before the date, in order. Each call extends the last one.
        """
        for m in history[self.seen :]:
            best = best_three(m)
            if m.outcome is None or best is None:
                continue
            qh, qa = margin_free(best)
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
        The forecast with its bets, or None when no bookmaker has all three prices.
    """
    best = best_three(match)
    if best is None:
        return None
    qh, qa = margin_free(best)
    ch = min(max(qh + curve.alpha + curve.beta * qh, PROB_FLOOR), 1.0 - PROB_FLOOR)
    ca = min(max(qa + curve.alpha + curve.beta * qa, PROB_FLOOR), 1.0 - PROB_FLOOR)
    cd = max(1.0 - ch - ca, PROB_FLOOR)
    total = ch + cd + ca
    probs = (ch / total, cd / total, ca / total)
    bets = []
    for outcome, q in zip(TEAMS, (qh, qa), strict=True):  # pragma: no mutate
        book, odds = best[outcome]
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
