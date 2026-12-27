"""Back the fresher opponent of an ATP player who played three sets the day before.

A player's load is the number of full sets that he played on the calendar day before a match. A
full set is one played to its end (``betting.Match.full_sets``), so a walkover adds none. A
player is tired when his load is at least ``tired_min``. His opponent is fresh when his own load
is at most ``fresh_max``. The rule bets one unit on the fresh opponent, at the closing price
(``sports.matches.AT_START``). The forecast for the scoring checks is the closing prices, as
probabilities scaled to sum to 1.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.afl.afl_conversion_luck import AWAY, HOME
from open_familyoffice.strategies.afl.afl_short_break_fade import forecast

DAY = timedelta(days=1)


@dataclass
class Loads:
    """The sets of each player on each day, as read so far.

    Attributes:
        seen: The number of matches of the history that were read.
        sets: The full sets that a player played on a date, by ``(date, player)``. A player with
            no match on the date has no entry.
    """

    seen: int = 0
    sets: dict[tuple[date, str], int] = field(default_factory=dict)

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the matches of the history that were not read yet.

        Args:
            history: The matches before a date, in order. Each call extends the last one.
        """
        for m in history[self.seen :]:
            for player in (m.home, m.away):
                key = (m.played, player)
                self.sets[key] = self.sets.get(key, 0) + m.full_sets
        self.seen = len(history)


def fresh_side(
    match: betting.Match, sets: Mapping[tuple[date, str], int], tired_min: int, fresh_max: int
) -> int | None:
    """The side of the fresh opponent of a tired player.

    Args:
        match: The fixture.
        sets: The full sets of each player on each date, as :class:`Loads` keeps them.
        tired_min: The least full sets on the day before that make a player tired. It is above
            ``fresh_max``, so no player can be both.
        fresh_max: The most full sets on the day before of a fresh opponent.

    Returns:
        ``HOME`` or ``AWAY``, or None when no player is tired or his opponent isn't fresh.
    """
    before = match.played - DAY
    home, away = (sets.get((before, player), 0) for player in (match.home, match.away))
    if home >= tired_min and away <= fresh_max:
        return AWAY
    if away >= tired_min and home <= fresh_max:
        return HOME
    return None


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Loads | None = None,
) -> tuple[list[betting.Forecast], Loads]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order. Each call extends the last one.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``tired_min`` and ``fresh_max``.
        state: The loads from the last call, or None on the first.

    Returns:
        ``(forecasts, loads)``: a forecast for each fixture with prices.
    """
    loads = state if state is not None else Loads()
    loads.read(history)
    limits = (int(params["tired_min"]), int(params["fresh_max"]))
    found = [forecast(m, fresh_side(m, loads.sets, *limits)) for m in upcoming]
    return [fc for fc in found if fc is not None], loads
