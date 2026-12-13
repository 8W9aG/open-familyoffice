"""Back the home favourite that lost the reverse fixture heavily away, in the return match.

This revises :mod:`football_reverse_fixture_revenge_favourites`, and reuses its bets. That rule
backs the team that lost the reverse fixture by at least ``min_margin`` goals, when its best
price is at most ``max_odds``. This rule keeps only its bets on the home team. In a double
round-robin league, the home team played the reverse fixture at the opponent's ground. A heavy
loss away tells less about the two teams than a heavy loss at home. The forecast for the scoring
checks is the parent's: the mean odds across the same bookmakers, as probabilities scaled to sum
to 1.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice import betting
from open_familyoffice.strategies import football_reverse_fixture_revenge as root
from open_familyoffice.strategies.football.fixtures import (
    football_reverse_fixture_revenge_favourites as parent,
)


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: root.Meetings | None = None,
) -> tuple[list[betting.Forecast], root.Meetings]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``min_margin`` and ``max_odds``.
        state: The :class:`root.Meetings` read on the last call, or None on the first.

    Returns:
        ``(forecasts, meetings)``: a forecast for each fixture with prices. A forecast keeps
        only the parent's bets on the home team.
    """
    plain, meetings = parent.step(history, upcoming, params, state)
    forecasts = [
        betting.Forecast(fc.match_key, fc.probs, tuple(b for b in fc.bets if b.outcome == root.HOME))
        for fc in plain
    ]
    return forecasts, meetings
