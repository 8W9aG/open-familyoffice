"""Back the rested opponent of an ATP player who won many matches the week before.

A week runs from Monday to Sunday. A player is tired in his first match of a week when he won at
least ``min_wins`` matches in the week before. His opponent is rested when he won at most
``rested_max`` matches in it. The rule bets one unit on the rested opponent, at the closing price
(``sports.matches.AT_START``). A walkover counts as no match. The forecast for the scoring checks
is the closing prices, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data import atp
from open_familyoffice.strategies.afl.afl_conversion_luck import AWAY, HOME
from open_familyoffice.strategies.afl.afl_short_break_fade import forecast

WEEK = timedelta(days=7)


@dataclass
class Weeks:
    """The matches of each player in each week, as read so far.

    Attributes:
        seen: The number of matches of the history that were read.
        wins: Each player's wins, by ``(the week's Monday, player)``. A player who played and won
            nothing has 0. A player who didn't play has no entry.
    """

    seen: int = 0
    wins: dict[tuple[date, str], int] = field(default_factory=dict)

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the matches of the history that were not read yet.

        Args:
            history: The matches before a date, in order. Each call extends the last one.
        """
        for m in history[self.seen :]:
            if m.ended == atp.WALKOVER:
                continue
            for player, outcome in ((m.home, HOME), (m.away, AWAY)):
                key = (monday(m.played), player)
                self.wins[key] = self.wins.get(key, 0) + (m.outcome == outcome)
        self.seen = len(history)


def monday(day: date) -> date:
    """The Monday of a date's week.

    Args:
        day: The date.

    Returns:
        The date itself when it is a Monday, or else the last Monday before it.
    """
    return day - timedelta(days=day.weekday())


def rested_side(
    match: betting.Match, wins: Mapping[tuple[date, str], int], min_wins: int, rested_max: int
) -> int | None:
    """The side of the rested opponent of a tired player.

    Args:
        match: The fixture.
        wins: Each player's wins by week, as :class:`Weeks` keeps them.
        min_wins: The least wins in the week before that make a player tired. It is above
            ``rested_max``, so the two players can't both be tired.
        rested_max: The most wins in the week before of a rested opponent.

    Returns:
        ``HOME`` or ``AWAY``, or None when no player is tired or his opponent isn't rested.
    """
    week = monday(match.played)
    before = week - WEEK
    sides = ((match.home, match.away, AWAY), (match.away, match.home, HOME))
    for player, opponent, side in sides:
        tired = wins.get((before, player), 0) >= min_wins and (week, player) not in wins
        if tired and wins.get((before, opponent), 0) <= rested_max:
            return side
    return None


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Weeks | None = None,
) -> tuple[list[betting.Forecast], Weeks]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order. Each call extends the last one.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``min_wins`` and ``rested_max``.
        state: The weeks from the last call, or None on the first.

    Returns:
        ``(forecasts, weeks)``: a forecast for each fixture with prices.
    """
    weeks = state if state is not None else Weeks()
    weeks.read(history)
    limits = (int(params["min_wins"]), int(params["rested_max"]))
    found = [forecast(m, rested_side(m, weeks.wins, *limits)) for m in upcoming]
    return [fc for fc in found if fc is not None], weeks
