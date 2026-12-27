"""Back the opponent of an ATP player in his first match after three weeks away.

A player's last match is his latest one on an earlier date. A walkover counts as no match. A
player is back from a layoff when his last match was at least ``absent_min`` days ago. He must also
be a regular, with at least ``regular_min`` matches in the :data:`YEAR` that ended on that match.
His opponent is active when his own last match was at most ``active_max`` days ago. The rule bets
one unit on the active opponent, at the closing price (``sports.matches.AT_START``). The forecast
for the scoring checks is the closing prices, as probabilities scaled to sum to 1.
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

YEAR = timedelta(days=365)  # the span whose matches make a player a regular


@dataclass
class Calendar:
    """The dates that each player played on, as read so far.

    Attributes:
        seen: The number of matches of the history that were read.
        dates: The date of each match of each player, in order. Two matches on one date give it
            twice.
    """

    seen: int = 0
    dates: dict[str, list[date]] = field(default_factory=dict)

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the matches of the history that were not read yet.

        Args:
            history: The matches before a date, in order. Each call extends the last one.
        """
        for m in history[self.seen :]:
            if m.ended == atp.WALKOVER:
                continue
            for player in (m.home, m.away):
                self.dates.setdefault(player, []).append(m.played)
        self.seen = len(history)


def back(dates: Sequence[date], today: date, absent_min: int, regular_min: int) -> bool:
    """Whether a player's match today is a regular's first one after a layoff.

    Args:
        dates: The dates of his matches before today, in order.
        today: The date of the match.
        absent_min: The least days since his last match.
        regular_min: The least matches in the year that ended on his last match, with that match.

    Returns:
        True when he is back from a layoff. False for a player with no earlier match.
    """
    if not dates or (today - dates[-1]).days < absent_min:
        return False
    return sum(dates[-1] - day < YEAR for day in dates) >= regular_min


def active(dates: Sequence[date], today: date, active_max: int) -> bool:
    """Whether a player played recently.

    Args:
        dates: The dates of his matches before today, in order.
        today: The date of the match.
        active_max: The most days since his last match. It is below ``absent_min``, so no player
            can be both active and back from a layoff.

    Returns:
        True when he is active. False for a player with no earlier match.
    """
    return bool(dates) and (today - dates[-1]).days <= active_max


def active_side(
    match: betting.Match,
    dates: Mapping[str, Sequence[date]],
    absent_min: int,
    regular_min: int,
    active_max: int,
) -> int | None:
    """The side of the active opponent of a player who is back from a layoff.

    Args:
        match: The fixture.
        dates: The dates of each player's matches, as :class:`Calendar` keeps them.
        absent_min: The least days since the last match of a player who is back.
        regular_min: The least matches in his year before the layoff.
        active_max: The most days since the last match of an active opponent.

    Returns:
        ``HOME`` or ``AWAY``, or None when no player is back or his opponent isn't active. None too
        when a player has no earlier match.
    """
    if match.home not in dates or match.away not in dates:
        return None
    home, away = dates[match.home], dates[match.away]
    for player, opponent, side in ((home, away, AWAY), (away, home, HOME)):
        if back(player, match.played, absent_min, regular_min) and active(
            opponent, match.played, active_max
        ):
            return side
    return None


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Calendar | None = None,
) -> tuple[list[betting.Forecast], Calendar]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order. Each call extends the last one.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``absent_min``, ``regular_min`` and ``active_max``.
        state: The calendar from the last call, or None on the first.

    Returns:
        ``(forecasts, calendar)``: a forecast for each fixture with prices.
    """
    calendar = state if state is not None else Calendar()
    calendar.read(history)
    limits = (int(params["absent_min"]), int(params["regular_min"]), int(params["active_max"]))
    found = [forecast(m, active_side(m, calendar.dates, *limits)) for m in upcoming]
    return [fc for fc in found if fc is not None], calendar
