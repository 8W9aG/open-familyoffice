"""Back for a quarter the AFL team whose opening price has been too long.

A team's move in a match is its win probability at the closing price, less that at the opening
price of the same bookmaker. Each probability is the inverse price, scaled so that the two teams'
sum to 1. A match without all four prices has no move. A team's record is its mean move over its
last ``window`` matches with a move, in any season. A team with fewer has no record.

The records are made on the first match date of each calendar quarter, before that date's matches.
They hold for the whole quarter. The rule bets when the two teams of a match have records at least
``min_gap`` apart. It bets one unit on the team with the higher record, at the opening price. The
forecast for the scoring checks is the opening prices, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

import statistics
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.afl.afl_conversion_luck import AWAY, BOOKS, HOME
from open_familyoffice.strategies.afl.afl_short_break_fade import forecast
from open_familyoffice.strategies.tennis.atp_retirement_quarter_fade import quarter


@dataclass
class Moves:
    """The past price moves of each team, and the quarter's records.

    Attributes:
        seen: The number of matches of the history that were read.
        moves: Each team's moves in order, in win probability, by team name.
        quarter: The quarter of the records, or None before the first.
        records: Each team's mean move for the quarter, by team name.
    """

    seen: int = 0
    moves: dict[str, list[float]] = field(default_factory=dict)
    quarter: int | None = None
    records: dict[str, float] = field(default_factory=dict)

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the moves of the matches of the history that were not read yet.

        Args:
            history: The matches before a date, in order. Each call extends the last one.
        """
        for m in history[self.seen :]:
            move = home_move(m)
            if move is not None:
                self.moves.setdefault(m.home, []).append(move)
                self.moves.setdefault(m.away, []).append(-move)
        self.seen = len(history)


def home_move(match: betting.Match) -> float | None:
    """The change in the home team's win probability from the opening to the closing price.

    Args:
        match: The played match, with its closing odds.

    Returns:
        The change at the first bookmaker of ``BOOKS`` with all four prices, or None.
    """
    for book in BOOKS:
        opening = match.quote(book, football.PRE)
        closing = match.quote(book, football.CLOSING)
        if opening is not None and closing is not None:
            return chance(closing) - chance(opening)
    return None


def chance(prices: Sequence[float]) -> float:
    """The home team's win probability in a two-way market.

    Args:
        prices: The home price and the away price.

    Returns:
        The inverse home price over the sum of the two inverse prices.
    """
    return prices[1] / (prices[0] + prices[1])


def records(moves: Mapping[str, Sequence[float]], window: int) -> dict[str, float]:
    """Each team's mean move over its last ``window`` matches with a move.

    Args:
        moves: Each team's moves in order, by team name.
        window: The number of last matches in a record.

    Returns:
        The mean move by team name. A team with fewer than ``window`` moves is not in it.
    """
    return {t: statistics.fmean(v[-window:]) for t, v in moves.items() if len(v) >= window}


def shortening_side(match: betting.Match, kept: Mapping[str, float], min_gap: float) -> int | None:
    """The side whose record is clearly higher.

    Args:
        match: The fixture.
        kept: Each team's record for the quarter.
        min_gap: The least gap between the two records, in win probability.

    Returns:
        ``HOME`` or ``AWAY``, or None when a team has no record or the gap is too small.
    """
    if match.home not in kept or match.away not in kept:
        return None
    gap = kept[match.home] - kept[match.away]
    if gap >= min_gap:
        return HOME
    return AWAY if gap <= -min_gap else None


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Moves | None = None,
) -> tuple[list[betting.Forecast], Moves]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order. Each call extends the last one.
        upcoming: The date's blind fixtures. They share one date.
        params: The strategy's parameters: ``window`` and ``min_gap``.
        state: The moves from the last call, or None on the first.

    Returns:
        ``(forecasts, moves)``: a forecast for each fixture with prices.
    """
    kept = state if state is not None else Moves()
    kept.read(history)
    if not upcoming:
        return [], kept
    if (now := quarter(upcoming[0].played)) != kept.quarter:
        kept.quarter, kept.records = now, records(kept.moves, int(params["window"]))
    least = float(params["min_gap"])
    found = [forecast(m, shortening_side(m, kept.records, least)) for m in upcoming]
    return [fc for fc in found if fc is not None], kept
