"""Back the opponents of an ATP player for the quarter after he retired from a match.

The rule makes a list on the first match date of each calendar quarter, before that date's matches.
It holds the players who lost at least ``min_retirements`` matches by retirement in the quarter
before. The list stays for the whole quarter. In each match with exactly one listed player, the
rule bets one unit on his opponent, at the closing price (``sports.matches.AT_START``). A walkover
and a disqualification are no retirement. The forecast for the scoring checks is the closing
prices, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data import atp
from open_familyoffice.strategies.afl.afl_conversion_luck import AWAY, HOME
from open_familyoffice.strategies.afl.afl_short_break_fade import forecast


@dataclass(frozen=True)
class Listed:
    """The quarter's list.

    Attributes:
        quarter: The quarter of the list, as :func:`quarter` numbers it, or None before the first.
        players: The players listed for the quarter.
    """

    quarter: int | None = None
    players: frozenset[str] = frozenset()


def quarter(day: date) -> int:
    """The number of a date's calendar quarter, which rises by 1 from each quarter to the next.

    Args:
        day: The date.

    Returns:
        Four times the year, plus 0 for January to March, up to 3 for October to December.
    """
    return 4 * day.year + (day.month - 1) // 3


def retired(history: Sequence[betting.Match], number: int, least: int) -> frozenset[str]:
    """The players who lost enough matches by retirement in one quarter.

    Args:
        history: The matches before a date, in order.
        number: The quarter, as :func:`quarter` numbers it.
        least: The least number of matches lost by retirement.

    Returns:
        The names of the players.
    """
    lost: Counter[str] = Counter()
    for m in reversed(history):
        if quarter(m.played) < number:
            break
        if quarter(m.played) == number and m.ended == atp.RETIRED:
            lost[m.away if m.outcome == HOME else m.home] += 1
    return frozenset(player for player, times in lost.items() if times >= least)


def opponent_side(match: betting.Match, players: frozenset[str]) -> int | None:
    """The side of the opponent of the match's only listed player.

    Args:
        match: The fixture.
        players: The listed players.

    Returns:
        ``HOME`` or ``AWAY``, or None when no player of the match is listed, or both are.
    """
    if (match.home in players) == (match.away in players):
        return None
    return AWAY if match.home in players else HOME


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Listed | None = None,
) -> tuple[list[betting.Forecast], Listed]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures. They share one date.
        params: The strategy's parameters: ``min_retirements``.
        state: The list from the last call, or None on the first.

    Returns:
        ``(forecasts, list)``: a forecast for each fixture with prices.
    """
    listed = state if state is not None else Listed()
    if not upcoming:
        return [], listed
    if (now := quarter(upcoming[0].played)) != listed.quarter:
        listed = Listed(now, retired(history, now - 1, int(params["min_retirements"])))
    found = [forecast(m, opponent_side(m, listed.players)) for m in upcoming]
    return [fc for fc in found if fc is not None], listed
