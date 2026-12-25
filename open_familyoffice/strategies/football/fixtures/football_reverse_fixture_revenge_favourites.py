"""Back the favourite that lost the reverse fixture heavily, in the return match.

This revises :mod:`football_reverse_fixture_revenge`, and reuses its log of meetings and its bets.
The parent backs the team that lost the reverse fixture by at least ``min_margin`` goals, at any
price. This rule keeps a bet only when its best price is at most ``max_odds``, so that the team is
still the favourite. The parent's bets were often on the weaker team, and the favourite-longshot
bias puts more of the bookmakers' margin on long prices. The forecast for the scoring checks is
the parent's: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational import (
    football_reverse_fixture_revenge as parent,
)

MAX_ODDS = 2.0  # at most even money: a chance of 50% or more before the margin


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: parent.Meetings | None = None,
) -> tuple[list[betting.Forecast], parent.Meetings]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``min_margin`` and ``max_odds``.
        state: The :class:`parent.Meetings` read on the last call, or None on the first.

    Returns:
        ``(forecasts, meetings)``: a forecast for each fixture with prices. A forecast keeps
        only the parent's bets whose price is at most ``max_odds``.
    """
    plain, meetings = parent.step(history, upcoming, params, state)
    max_odds = float(params.get("max_odds", MAX_ODDS))
    forecasts = [
        betting.Forecast(fc.match_key, fc.probs, tuple(b for b in fc.bets if b.odds <= max_odds))
        for fc in plain
    ]
    return forecasts, meetings
