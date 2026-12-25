"""Back last season's stronger team by goal difference in the first month of the new season.

This revises :mod:`football_season_start_continuity`, which backed the team with more points
last season, and lost. This unit measures last season's strength by goal difference, not by
points. It reuses the goal-difference records of
:mod:`football_season_start_goal_difference`, and the season starts and the forecast of
:mod:`football_season_start_reversion`. A team's record is its goal difference per match
over its matches in the same division the season before. A match is in the first month when
its date is fewer than ``window_days`` days after the division's first match of the season.
Both teams must have a record. When one team's record is at least ``min_gd_gap`` above its
opponent's, the rule bets one unit on that team to win. The bet is at the best price among
the individual bookmakers. The forecast for the scoring checks is the mean odds across the
same bookmakers, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football import football_season_start_goal_difference as gd
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS
from open_familyoffice.strategies.football.situational import (
    football_season_start_reversion as parent,
)


def stronger(match: betting.Match, records: gd.Records, min_gd_gap: float) -> int | None:
    """The side whose goal difference per match last season was better by ``min_gd_gap``.

    Args:
        match: The fixture.
        records: The records read from the matches before the date.
        min_gd_gap: The least gap in last season's goal difference per match for a bet.

    Returns:
        The outcome index of the team to back, or None when the gap is small or a record is
        missing.
    """
    home = records.last_goal_difference(match.division, match.season, match.home)
    away = records.last_goal_difference(match.division, match.season, match.away)
    if home is None or away is None:
        return None
    if home - away >= min_gd_gap:
        return parent.HOME
    if away - home >= min_gd_gap:
        return parent.AWAY
    return None


def forecast(
    match: betting.Match, records: gd.Records, window_days: int, min_gd_gap: float
) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        records: The records read from the matches before the date.
        window_days: A match is bet only when its date is fewer days after the season start.
        min_gd_gap: The least gap in last season's goal difference per match for a bet.

    Returns:
        The forecast with its bet, or None when no bookmaker has all three prices.
    """
    # An infinite points gap makes the parent's forecast place no bet.
    plain = parent.forecast(match, records, window_days, math.inf)
    if plain is None:
        return None
    early = (match.played - records.start(match)).days < window_days
    side = stronger(match, records, min_gd_gap) if early else None
    if side is None:
        return plain
    quotes = [(book, q) for book in BOOKS if (q := match.three_way(book, football.PRE))]
    book, prices = max(quotes, key=lambda bq: bq[1][side])
    bet = betting.Bet(side, 1.0, book, prices[side])
    return betting.Forecast(plain.match_key, plain.probs, (bet,))


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: gd.Records | None = None,
) -> tuple[list[betting.Forecast], gd.Records]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``window_days`` and ``min_gd_gap``.
        state: The records read on the last call, or None on the first.

    Returns:
        ``(forecasts, records)``: a forecast for each fixture with prices.
    """
    records = state if state is not None else gd.Records()
    records.read(history)
    window, gap = int(params["window_days"]), float(params["min_gd_gap"])
    found = [forecast(m, records, window, gap) for m in upcoming]
    return [fc for fc in found if fc is not None], records
