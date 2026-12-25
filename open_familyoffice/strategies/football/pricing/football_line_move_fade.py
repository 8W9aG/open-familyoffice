"""Bet against the team that the closing line moved away from, when the price is above fair.

This revises :mod:`football_line_move_reversal`, and reuses its signal. A team's momentum is
its mean move over its matches in the same division, in the ``window_days`` days before the
match date. It needs at least ``min_matches`` matches with a move. Sometimes one team's
momentum is at most ``-min_move`` and the other team's is not. The claim is that this team's
price lengthens again before kick-off. So the rule backs its opponent to win, at the best
price among the bookmakers other than Pinnacle.
It bets only when that price is above Pinnacle's pre-closing odds with the margin taken out.
From the date ``PINNACLE_STALE_FROM`` on, there is no bet. The forecast for the scoring checks
is the family's: the mean odds across the individual bookmakers, scaled to sum to 1.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing import (
    football_favourites_pinnacle_value as pinnacle_value,
)
from open_familyoffice.strategies.football.pricing import football_line_move_momentum as parent
from open_familyoffice.strategies.football.pricing import football_line_move_reversal as reversal
from open_familyoffice.strategies.football.situational.football_season_start_reversion import (
    AWAY,
    HOME,
)


def opponent(drifting: int | None) -> int | None:
    """The side that plays the drifting team.

    Args:
        drifting: HOME or AWAY, or None when no lone team drifts.

    Returns:
        The other side, or None.
    """
    if drifting is None:
        return None
    return AWAY if drifting == HOME else HOME


def value_bet(match: betting.Match, backed: int) -> betting.Bet | None:
    """The bet on one side at the best soft price, when that price is above fair.

    Args:
        match: The fixture, with only its pre-match odds.
        backed: The side to back.

    Returns:
        One unit at the best price among the bookmakers other than Pinnacle. None when
        Pinnacle or every other bookmaker lacks a full set, or when the price is not above
        Pinnacle's odds with the margin taken out.
    """
    fair = pinnacle_value.fair_probs(match)
    quotes = [(b, q) for b in pinnacle_value.SOFT_BOOKS if (q := match.three_way(b, football.PRE))]
    if fair is None or not quotes:
        return None
    book, prices = max(quotes, key=lambda bq: bq[1][backed])
    if prices[backed] * fair[backed] <= 1.0:
        return None
    return betting.Bet(backed, 1.0, book, prices[backed])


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
        base = parent.forecast(m, None)
        if base is None:
            continue
        bet = None
        if m.played < pinnacle_value.PINNACLE_STALE_FROM:
            home = found.momentum(m.division, m.home, m.played, window, least)
            away = found.momentum(m.division, m.away, m.played, window, least)
            backed = opponent(reversal.side(home, away, min_move))
            bet = value_bet(m, backed) if backed is not None else None
        out.append(betting.Forecast(m.key, base.probs, (bet,) if bet is not None else ()))
    return out, found
