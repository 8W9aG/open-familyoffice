"""Back a division's underrated outcome only when its ratio is clear of the window's noise.

This is a revision of :mod:`football_outcome_bias_persistence`. The ratios, the window, the refit
and the forecast are the same. The bet filter is different. An outcome is bet only when the lower
edge of its ratio, ``ratio - z_score * se``, is above the match's booksum ``S``. ``se`` treats each
match's outcome as a Bernoulli trial with the probability ``ratio * q``. So the count has the
variance ``sum(ratio * q * (1 - ratio * q))``. ``se`` is its square root divided by ``sum(q)``.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football import football_outcome_bias_persistence as parent
from open_familyoffice.strategies.football.calibration.football_flb_calibration_margin_free import (
    best_three,
)

Triple = parent.Triple


def lower_edges(
    matches: Sequence[tuple[date, Triple, int]], ratios: Triple, z_score: float
) -> Triple:
    """The lower edge of each outcome's ratio.

    Args:
        matches: ``(date, q, outcome)`` of each match in the window.
        ratios: The ratio of each outcome over the same matches.
        z_score: The number of standard errors below the ratio.

    Returns:
        ``ratio - z_score * se`` for the home team, the draw and the away team.
    """
    edges = []
    for o in range(3):
        r = ratios[o]
        total_q = sum(q[o] for _, q, _ in matches)
        # max(0, ...) keeps the variance of a probability r * q above 1 at zero, not below it.
        variance = sum(max(0.0, r * q[o] * (1.0 - r * q[o])) for _, q, _ in matches)
        edges.append(r - z_score * math.sqrt(variance) / total_q)
    return edges[0], edges[1], edges[2]


@dataclass
class State(parent.State):
    """The parent's state, with the lower edges of each division's last fit.

    Attributes:
        edges: The ``last_fit`` date and the lower edges of each division code, from the fit
            that gave its current ratios.
    """

    edges: dict[str, tuple[date | None, Triple]] = field(default_factory=dict)

    def edges_for(self, code: str, ratios: Triple, params: Mapping[str, Any]) -> Triple:
        """The lower edges of a division's current ratios, measured once for each fit.

        Args:
            code: The division code.
            ratios: The division's current ratios.
            params: ``z_score``.

        Returns:
            The lower edge of each outcome's ratio.
        """
        division = self.divisions[code]
        cached = self.edges.get(code)
        if cached is None or cached[0] != division.last_fit:
            edges = lower_edges(list(division.matches), ratios, float(params["z_score"]))
            cached = self.edges[code] = (division.last_fit, edges)
        return cached[1]


def forecast(match: betting.Match, ratios: Triple, edges: Triple) -> betting.Forecast | None:
    """The forecast and the bets on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        ratios: The ratio of each outcome in the fixture's division.
        edges: The lower edge of each ratio.

    Returns:
        The forecast with its bets, or None when no bookmaker has all three prices.
    """
    best = best_three(match)
    if best is None:
        return None
    q, booksum = parent.margin_free(best)
    home, draw, away = (ratios[o] * q[o] for o in range(3))
    total = home + draw + away
    # The lower edge is never above the ratio, so this bets a subset of the parent's bets.
    bets = tuple(
        betting.Bet(o, 1.0, book, odds) for o, (book, odds) in enumerate(best) if edges[o] > booksum
    )
    return betting.Forecast(match.key, (home / total, draw / total, away / total), bets)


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
        params: ``window_days``, ``refit_days``, ``min_matches`` and ``z_score``.
        state: The :class:`State` of the last call, or None on the first.

    Returns:
        ``(forecasts, state)``.
    """
    state = state if state is not None else State()
    state.read(history)
    forecasts = []
    for m in upcoming:
        division = state.divisions.get(m.division)
        ratios = division.refit(m.played, params) if division else None
        if ratios is None:
            continue
        if (fc := forecast(m, ratios, state.edges_for(m.division, ratios, params))) is not None:
            forecasts.append(fc)
    return forecasts, state
