"""Football favourite–longshot calibration per league, fitted on a rolling window of matches.

A revision of :mod:`football_flb_calibration_southern_europe`. That unit fitted each league's
Angelini–De Angelis (2019) curve on every earlier match of the league. Its write-up found that the
bias moves: Greece's slope fell after 2017 and Spain's appeared. This unit fits each league's
curve on its last ``window_matches`` matches only. The prices, the band, the bets and the
forecast are those of :mod:`football_flb_calibration_by_division`.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import date
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.calibration.football_flb_calibration import (
    DEFAULT_MIN_MATCHES,
    DEFAULT_REFIT_DAYS,
    DEFAULT_Z_SCORE,
    Curve,
    fit_curve,
)
from open_familyoffice.strategies.football.calibration.football_flb_calibration_by_division import (
    Division,
    State,
    forecast,
)

DEFAULT_WINDOW_MATCHES = 2000


def refit(
    division: Division, today: date, min_matches: int, refit_days: int, window: int
) -> Curve | None:
    """Fit the division's last ``window`` matches again when its last fit is old enough.

    Args:
        division: The division's matches and its last fit. Its fit fields change.
        today: The date of the fixtures to forecast.
        min_matches: The fewest matches with prices that the fit needs.
        refit_days: The calendar days between two fits.
        window: The number of most recent matches that the fit uses.

    Returns:
        The curve to use today, or None when the division has too few matches.
    """
    if len(division.pairs) < min_matches:
        return None
    if division.last_fit is None or (today - division.last_fit).days >= refit_days:
        division.curve = fit_curve(division.pairs[-window:])
        division.last_fit = today
    return division.curve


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
        params: ``min_matches``, ``refit_days``, ``z_score`` and ``window_matches``.
        state: The :class:`State` of the last call, or None on the first.

    Returns:
        ``(forecasts, state)``.
    """
    state = state if state is not None else State()
    state.read(history)
    min_matches = int(params.get("min_matches", DEFAULT_MIN_MATCHES))
    refit_days = int(params.get("refit_days", DEFAULT_REFIT_DAYS))
    z_score = float(params.get("z_score", DEFAULT_Z_SCORE))
    window = int(params.get("window_matches", DEFAULT_WINDOW_MATCHES))
    forecasts = []
    for m in upcoming:
        division = state.divisions.get(m.division)
        curve = refit(division, m.played, min_matches, refit_days, window) if division else None
        if curve is not None and (fc := forecast(m, curve, z_score)) is not None:
            forecasts.append(fc)
    return forecasts, state
