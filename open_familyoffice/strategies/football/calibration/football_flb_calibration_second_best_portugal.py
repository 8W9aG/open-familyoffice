"""Football favourite–longshot calibration in Portugal, fitted and bet at the second-best price.

A revision of :mod:`football_flb_calibration_portugal`, which fitted and bet at the best price
among the individual bookmakers. One bookmaker gave much of that unit's return. This unit makes
one change: each of the three prices of a match is the second-highest one. So two bookmakers
must offer a price before the rule can bet at it.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.calibration.football_flb_calibration import (
    DEFAULT_MIN_MATCHES,
    DEFAULT_REFIT_DAYS,
    DEFAULT_Z_SCORE,
    PROB_FLOOR,
    Curve,
)
from open_familyoffice.strategies.football.calibration.football_flb_calibration_by_division import (
    Division,
)
from open_familyoffice.strategies.football.calibration.football_flb_calibration_margin_free import (
    TEAMS,
    margin_free,
)
from open_familyoffice.strategies.football.calibration.football_flb_calibration_pinnacle_second_best import (  # noqa: E501
    second_best,
)


def second_three(match: betting.Match) -> tuple[tuple[str, float], ...] | None:
    """The second-best pre-match odds of each outcome among the individual bookmakers.

    Args:
        match: The match, with its pre-match odds.

    Returns:
        ``(book, odds)`` for the home team, the draw and the away team, or None when fewer than
        two bookmakers quote all three outcomes.
    """
    offers = [offer for i in range(3) if (offer := second_best(match, i)) is not None]
    return tuple(offers) or None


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
            prices = second_three(m)
            if m.outcome is None or prices is None:
                continue
            qh, qa = margin_free(prices)
            obs = (qh, float(m.outcome == 0), qa, float(m.outcome == 2))
            self.divisions.setdefault(m.division, Division()).pairs.append(obs)
        self.seen = len(history)


def forecast(match: betting.Match, curve: Curve, z_score: float) -> betting.Forecast | None:
    """The calibrated forecast and the bets on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        curve: The margin-free curve of the fixture's division, fitted at the second-best price.
        z_score: The multiplier on the standard error for the lower edge of the band.

    Returns:
        The forecast with its bets, or None when fewer than two bookmakers quote the fixture.
    """
    prices = second_three(match)
    if prices is None:
        return None
    teams = []
    bets = []
    for outcome, q in zip(TEAMS, margin_free(prices), strict=True):  # pragma: no mutate
        book, odds = prices[outcome]
        chance = q + curve.alpha + curve.beta * q
        teams.append(min(max(chance, PROB_FLOOR), 1.0 - PROB_FLOOR))
        var = max(curve.v00 + 2.0 * q * curve.v01 + q * q * curve.v11, 0.0)
        if chance - z_score * math.sqrt(var) > 1.0 / odds:
            bets.append(betting.Bet(outcome, 1.0, book, odds))
    home, away = teams
    draw = max(1.0 - home - away, PROB_FLOOR)
    total = home + draw + away
    return betting.Forecast(match.key, (home / total, draw / total, away / total), tuple(bets))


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
