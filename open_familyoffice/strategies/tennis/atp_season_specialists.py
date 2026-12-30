"""Back for a quarter the ATP players who beat their odds the most in that quarter of past years.

The ATP calendar gives each calendar quarter its own courts. The first has hard courts and then
the clay of South America. The second has clay and grass. The third has mostly hard courts. The
fourth has hard courts, and many of them are indoors.

A player's surprise in a match is his result minus his chance. The result is 1 for a win or 0 for
a loss. The chance comes from the closing prices without the margin
(:func:`atp_odds_momentum.home_chance`). Only a completed match with prices counts.

The window is the last ``years`` years. A player's tilt to a quarter is the difference between two
means. The first is his mean surprise in the same quarter of those years. The second is his mean
surprise in their other quarters. So a player who beat his odds all year round has no tilt.

The rule makes a list on the first match date of each calendar quarter, before that date's
matches. It ranks the players by their tilt. Only a player with at least ``min_matches`` counted
matches in both parts of the window has a rank. It lists the best ``share`` of them, rounded down.
The list stays for the whole quarter.

In each match with exactly one listed player, the rule bets one unit on him. The bet is at the
closing price (``sports.matches.AT_START``). The forecast for the scoring checks is the closing
prices, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

import statistics
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data import atp
from open_familyoffice.strategies.afl.afl_conversion_luck import HOME
from open_familyoffice.strategies.afl.afl_short_break_fade import forecast
from open_familyoffice.strategies.tennis.atp_odds_momentum import home_chance, listed_side
from open_familyoffice.strategies.tennis.atp_retirement_quarter_fade import quarter

QUARTERS = 4  # calendar quarters in a year


@dataclass
class Seasons:
    """The surprises of each player by quarter, and the quarter's list.

    Attributes:
        seen: The number of matches of the history that were read.
        surprises: Each player's ``(quarter, surprise)`` pairs, in order. :func:`quarter` numbers
            the quarters.
        quarter: The quarter of the list, or None before the first list.
        players: The players listed for the quarter.
    """

    seen: int = 0
    surprises: dict[str, list[tuple[int, float]]] = field(default_factory=dict)
    quarter: int | None = None
    players: frozenset[str] = frozenset()

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the matches of the history that were not read yet.

        Args:
            history: The matches before a date, in order. Each call extends the last one.
        """
        for m in history[self.seen :]:
            chance = home_chance(m)
            if chance is None or m.ended != atp.COMPLETED:
                continue
            surprise = (m.outcome == HOME) - chance
            for player, value in ((m.home, surprise), (m.away, -surprise)):
                self.surprises.setdefault(player, []).append((quarter(m.played), value))
        self.seen = len(history)

    def best(self, now: int, years: int, least: int, share: float) -> frozenset[str]:
        """The players with the largest tilt to one quarter.

        Args:
            now: The quarter, as :func:`quarter` numbers it.
            years: The number of years before ``now`` that count.
            least: The least number of counted matches in the same quarter, and in the others.
            share: The share of the ranked players to return, rounded down.

        Returns:
            The names of the players. Players with the same tilt rank by name.
        """
        ranked = []
        for player, values in self.surprises.items():
            same: list[float] = []
            other: list[float] = []
            for at, value in values:
                if now - QUARTERS * years <= at < now:
                    (other if (now - at) % QUARTERS else same).append(value)
            if min(len(same), len(other)) >= least:
                ranked.append((statistics.fmean(other) - statistics.fmean(same), player))
        ranked.sort()
        return frozenset(player for _, player in ranked[: int(share * len(ranked))])


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Seasons | None = None,
) -> tuple[list[betting.Forecast], Seasons]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order. Each call extends the last one.
        upcoming: The date's blind fixtures. They share one date.
        params: The strategy's parameters: ``years``, ``min_matches`` and ``share``.
        state: The seasons from the last call, or None on the first.

    Returns:
        ``(forecasts, seasons)``: a forecast for each fixture with prices.
    """
    seasons = state if state is not None else Seasons()
    seasons.read(history)
    if not upcoming:
        return [], seasons
    if (now := quarter(upcoming[0].played)) != seasons.quarter:
        limits = (int(params["years"]), int(params["min_matches"]), float(params["share"]))
        seasons.quarter, seasons.players = now, seasons.best(now, *limits)
    found = [forecast(m, listed_side(m, seasons.players)) for m in upcoming]
    return [fc for fc in found if fc is not None], seasons
