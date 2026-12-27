"""Back for a month the ATP players who beat their odds the most over the last twelve months.

A player's surprise in a match is his result, 1 for a win or 0 for a loss, minus his chance. The
chance is what the closing prices gave him, after Shin's method takes the bookmaker's margin out
of them (:mod:`open_familyoffice.betting.odds`). Only a completed match with prices counts.

The rule makes a list on the first match date of each calendar month, before that date's matches.
It ranks the players with at least ``min_matches`` counted matches in the ``window`` calendar
months before, by their mean surprise. It lists the best ``share`` of them, rounded down. The list
stays for the whole month. In each match with exactly one listed player, the rule bets one unit on
him, at the closing price (``sports.matches.AT_START``). The forecast for the scoring checks is
the closing prices, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

import statistics
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date
from typing import Any

from open_familyoffice.betting import betting, odds
from open_familyoffice.data import atp
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.afl.afl_conversion_luck import AWAY, BOOKS, HOME
from open_familyoffice.strategies.afl.afl_short_break_fade import forecast


@dataclass
class Form:
    """The surprises of each player, and the month's list.

    Attributes:
        seen: The number of matches of the history that were read.
        surprises: Each player's ``(month, surprise)`` pairs, in order. :func:`month` numbers the
            months.
        month: The month of the list, or None before the first list.
        players: The players listed for the month.
    """

    seen: int = 0
    surprises: dict[str, list[tuple[int, float]]] = field(default_factory=dict)
    month: int | None = None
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
                self.surprises.setdefault(player, []).append((month(m.played), value))
        self.seen = len(history)

    def best(self, now: int, window: int, least: int, share: float) -> frozenset[str]:
        """The players who beat their odds the most in the months before one month.

        Args:
            now: The month, as :func:`month` numbers it.
            window: The number of calendar months before ``now`` that count.
            least: The least number of counted matches of a ranked player.
            share: The share of the ranked players to return, rounded down.

        Returns:
            The names of the players. Players with the same mean rank by name.
        """
        ranked = []
        for player, values in self.surprises.items():
            recent = [value for at, value in values if now - window <= at < now]
            if len(recent) >= least:
                ranked.append((-statistics.fmean(recent), player))
        ranked.sort()
        return frozenset(player for _, player in ranked[: int(share * len(ranked))])


def month(day: date) -> int:
    """The number of a date's calendar month, which rises by 1 from each month to the next.

    Args:
        day: The date.

    Returns:
        Twelve times the year, plus 0 for January, up to 11 for December.
    """
    return 12 * day.year + day.month - 1


def home_chance(match: betting.Match) -> float | None:
    """The chance of a win that the prices gave to the player in the home column.

    Args:
        match: The match.

    Returns:
        Shin's probability from the first bookmaker of ``BOOKS`` with both prices. None when no
        bookmaker has both, or when the bookmaker's inverse prices sum to less than 1, which is
        an error in the data.
    """
    for book in BOOKS:
        prices = match.quote(book, football.PRE)
        if prices is None:
            continue
        if sum(1.0 / price for price in prices) < 1.0:
            return None
        return odds.probabilities(prices)[0][0]
    return None


def listed_side(match: betting.Match, players: frozenset[str]) -> int | None:
    """The side of the match's only listed player.

    Args:
        match: The fixture.
        players: The listed players.

    Returns:
        ``HOME`` or ``AWAY``, or None when no player of the match is listed, or both are.
    """
    if (match.home in players) == (match.away in players):
        return None
    return HOME if match.home in players else AWAY


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Form | None = None,
) -> tuple[list[betting.Forecast], Form]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order. Each call extends the last one.
        upcoming: The date's blind fixtures. They share one date.
        params: The strategy's parameters: ``window``, ``min_matches`` and ``share``.
        state: The form from the last call, or None on the first.

    Returns:
        ``(forecasts, form)``: a forecast for each fixture with prices.
    """
    form = state if state is not None else Form()
    form.read(history)
    if not upcoming:
        return [], form
    if (now := month(upcoming[0].played)) != form.month:
        limits = (int(params["window"]), int(params["min_matches"]), float(params["share"]))
        form.month, form.players = now, form.best(now, *limits)
    found = [forecast(m, listed_side(m, form.players)) for m in upcoming]
    return [fc for fc in found if fc is not None], form
