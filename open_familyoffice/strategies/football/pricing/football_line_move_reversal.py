"""Back the team that the closing line moved away from over the last month.

This revises :mod:`football_line_move_momentum`, and reuses its moves, its momentum and its
forecast. The claim is that the bookmakers' pre-closing odds overshoot the last line moves. A
team's momentum is its mean move over its matches in the same division, in the
``window_days`` days before the match date. It needs at least ``min_matches`` matches with a
move.
Sometimes one team's momentum is at most ``-min_move`` and the other team's is not. Then the
rule bets one unit on that team to win, at the best price among the individual bookmakers.
From the date ``PINNACLE_STALE_FROM`` on, there is no bet. The forecast for the scoring checks
is the mean odds across the same bookmakers, scaled to sum to 1.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.pricing import football_line_move_momentum as parent
from open_familyoffice.strategies.football.pricing.football_favourites_pinnacle_value import (
    PINNACLE_STALE_FROM,
)
from open_familyoffice.strategies.football.situational.football_season_start_reversion import (
    AWAY,
    HOME,
)


def side(home: float | None, away: float | None, min_move: float) -> int | None:
    """The team to back, from both teams' momentum.

    Args:
        home: The home team's momentum, or None.
        away: The away team's momentum, or None.
        min_move: The least size of a negative momentum for a bet.

    Returns:
        HOME or AWAY when only that team's momentum is at most ``-min_move``, else None.
    """
    home_ok = home is not None and home <= -min_move
    away_ok = away is not None and away <= -min_move
    if home_ok == away_ok:
        return None
    return HOME if home_ok else AWAY


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: parent.Moves | None = None,
) -> tuple[list[betting.Forecast], parent.Moves]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``window_days``, ``min_matches`` and ``min_move``.
        state: The :class:`~football_line_move_momentum.Moves` read on the last call, or None
            on the first.

    Returns:
        ``(forecasts, moves)``: a forecast for each fixture with prices.
    """
    found = state if state is not None else parent.Moves()
    found.read(history)
    window, least = int(params["window_days"]), int(params["min_matches"])
    min_move = float(params["min_move"])
    out = []
    for m in upcoming:
        backed = None
        if m.played < PINNACLE_STALE_FROM:
            home = found.momentum(m.division, m.home, m.played, window, least)
            away = found.momentum(m.division, m.away, m.played, window, least)
            backed = side(home, away, min_move)
        if (fc := parent.forecast(m, backed)) is not None:
            out.append(fc)
    return out, found
