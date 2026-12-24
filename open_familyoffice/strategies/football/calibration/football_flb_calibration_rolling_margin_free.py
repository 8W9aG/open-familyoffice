"""Margin-free football favourite–longshot calibration per league on a rolling window.

This module revises :mod:`football_flb_calibration_rolling`. That unit fitted each league's
rolling 2,000-match curve on raw ``1 / best odds``, which kept margin shifts in the intercept.
This module removes each match's best-price margin first through
:mod:`football_flb_calibration_margin_free` and fits each league on its last ``window_matches``
matches through :mod:`football_flb_calibration_rolling`.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.calibration.football_flb_calibration import (
    DEFAULT_MIN_MATCHES,
    DEFAULT_REFIT_DAYS,
    DEFAULT_Z_SCORE,
)
from open_familyoffice.strategies.football.calibration.football_flb_calibration_margin_free import (
    State,
    forecast,  # on several lines before #2162
)
from open_familyoffice.strategies.football.calibration.football_flb_calibration_rolling import (
    DEFAULT_WINDOW_MATCHES,
    refit,
)


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: State | None = None,
) -> tuple[list[betting.Forecast], State]:
    """Produce calibrated forecasts and bets for one match date.

    Args:
        history: Completed matches before the match date, in chronological order.
        upcoming: Blind fixtures for the current match date.
        params: Strategy parameters (``min_matches``, ``refit_days``, ``z_score``,
            ``window_matches``).
        state: Previous :class:`State` from the prior call, or None on the first call.

    Returns:
        ``(forecasts, state)`` for the current match date.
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
