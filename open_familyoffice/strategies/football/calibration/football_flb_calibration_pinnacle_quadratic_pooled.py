"""Quadratic football favourite–longshot calibration pooled over divisions, at Pinnacle alone.

A revision of :mod:`football_flb_calibration_pinnacle_england`, whose straight curve for each
division was smaller than Pinnacle's margin, so it placed no bet. This unit gives the rule of
:mod:`football_flb_calibration_quadratic_pooled` matches that hold only Pinnacle's pre-match odds.
So the margin-free probabilities, the pooled curve and the price of each bet all come from
Pinnacle. It places no bet from :data:`PINNACLE_STALE_FROM`, when Pinnacle's odds in the files are
out of date.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.calibration import (
    football_flb_calibration_quadratic_pooled as pooled,
)
from open_familyoffice.strategies.football.pricing.football_favourites_pinnacle_value import (
    PINNACLE_STALE_FROM,
    REFERENCE,
)

PREFIX = f"{REFERENCE}.{football.PRE}."  # the keys of Pinnacle's pre-match odds in a match


def pinnacle_only(match: betting.Match) -> betting.Match:
    """The match with every price removed except Pinnacle's pre-match odds.

    Args:
        match: The match, with the odds of every bookmaker.

    Returns:
        A copy whose ``odds`` hold only Pinnacle's pre-match prices.
    """
    return replace(match, odds={k: v for k, v in match.odds.items() if k.startswith(PREFIX)})


class State(pooled.State):
    """The pooled unit's state, read from Pinnacle's prices only."""

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the completed matches of ``history`` that were not read before.

        A match without all three of Pinnacle's prices isn't added.

        Args:
            history: The matches before the date, in order. Each call extends the last one.
        """
        new = [pinnacle_only(m) for m in history[self.seen :]]
        self.seen = 0  # the parent reads ``new`` from its start
        super().read(new)
        self.seen = len(history)


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: State | None = None,
) -> tuple[list[betting.Forecast], pooled.State]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures, which are all played on one date.
        params: ``min_matches``, ``refit_days`` and ``z_score``.
        state: The :class:`State` of the last call, or None on the first.

    Returns:
        ``(forecasts, state)``. A fixture played on or after :data:`PINNACLE_STALE_FROM` gets a
        forecast with no bet.
    """
    forecasts, after = pooled.step(
        history,
        [pinnacle_only(m) for m in upcoming],
        params,
        state if state is not None else State(),
    )
    if upcoming and upcoming[0].played >= PINNACLE_STALE_FROM:
        forecasts = [replace(fc, bets=()) for fc in forecasts]
    return forecasts, after
