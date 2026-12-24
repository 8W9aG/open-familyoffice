"""Quadratic football favourite–longshot calibration, margin-free and pooled over divisions.

A revision of :mod:`football_flb_calibration_quadratic`. That unit fitted its curve on
``p = 1 / best odds``, so the curve's level held the average margin of the earlier seasons.
This unit removes each match's margin first, as :mod:`football_flb_calibration_margin_free`
does. It then fits ``y - q`` on ``(1, q, q**2)`` over the matches of every division together.
A side is bet when the lower edge of its calibrated probability is above ``1 / odds``.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.calibration.football_flb_calibration import (
    DEFAULT_MIN_MATCHES,
    DEFAULT_REFIT_DAYS,
    DEFAULT_Z_SCORE,
    PROB_FLOOR,
    PairObs,
)
from open_familyoffice.strategies.football.calibration.football_flb_calibration_margin_free import (
    TEAMS,
    best_three,
    margin_free,
)
from open_familyoffice.strategies.football.calibration.football_flb_calibration_quadratic import (
    QuadraticCurve,
    eval_curve,
    fit_curve,
)


@dataclass
class State:
    """The matches read so far, and the last fit.

    Attributes:
        pairs: The margin-free observations of every division, one for each completed match.
        seen: The number of matches of the history already read.
        curve: The last fitted curve, or None before the first fit.
        last_fit: The date of the last fit, or None before it.
    """

    pairs: list[PairObs] = field(default_factory=list)
    seen: int = 0
    curve: QuadraticCurve | None = None
    last_fit: date | None = None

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
            self.pairs.append((qh, float(m.outcome == 0), qa, float(m.outcome == 2)))
        self.seen = len(history)

    def refit(self, today: date, min_matches: int, refit_days: int) -> QuadraticCurve | None:
        """The curve to use on ``today``, fitted again when the last fit is too old.

        Args:
            today: The match date.
            min_matches: The least number of matches that a fit needs.
            refit_days: The number of days after which a fit is too old.

        Returns:
            The curve, or None with too few matches or a singular fit.
        """
        if len(self.pairs) < min_matches:
            return None
        old = self.last_fit is None or (today - self.last_fit).days >= refit_days
        if self.curve is None or old:
            self.curve, self.last_fit = fit_curve(self.pairs), today
        return self.curve


def forecast(
    match: betting.Match, curve: QuadraticCurve, z_score: float
) -> betting.Forecast | None:
    """The calibrated forecast and the bets on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        curve: The pooled margin-free curve.
        z_score: The multiplier on the standard error for the lower edge of the band.

    Returns:
        The forecast with its bets, or None when no bookmaker has all three prices.
    """
    best = best_three(match)
    if best is None:
        return None
    teams = []
    bets = []
    for outcome, q in zip(TEAMS, margin_free(best), strict=True):  # pragma: no mutate
        book, odds = best[outcome]
        edge, se = eval_curve(curve, q)
        teams.append(min(max(q + edge, PROB_FLOOR), 1.0 - PROB_FLOOR))
        if q + edge - z_score * se > 1.0 / odds:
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
    if not upcoming:
        return [], state
    curve = state.refit(
        upcoming[0].played,
        int(params.get("min_matches", DEFAULT_MIN_MATCHES)),
        int(params.get("refit_days", DEFAULT_REFIT_DAYS)),
    )
    if curve is None:
        return [], state
    z_score = float(params.get("z_score", DEFAULT_Z_SCORE))
    forecasts = [fc for m in upcoming if (fc := forecast(m, curve, z_score)) is not None]
    return forecasts, state
