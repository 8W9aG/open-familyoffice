"""Back the team that the closing line moved toward over the last month.

The claim is that the bookmakers' pre-closing odds adjust slowly. They lag what the informed
bettors add before kick-off. A team's move in a past match is a difference of two win
probabilities: Pinnacle's closing one less its pre-closing one. Each is scaled to remove the
margin. A team's momentum is its mean move over its matches in the same division. Only matches
in the ``window_days`` days before the match date count. It needs at least ``min_matches``
matches with a move. Sometimes one team's momentum is at least ``min_move`` and the other
team's is not. Then the rule bets one unit on that team to win, at the best price among the
individual bookmakers. From the date ``PINNACLE_STALE_FROM`` on, there is no bet. The forecast
for the scoring checks is the mean odds across the same bookmakers, scaled to sum to 1.
"""

from __future__ import annotations

import statistics
from collections import defaultdict
from collections.abc import Mapping, Sequence
from datetime import date
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS
from open_familyoffice.strategies.football.pricing.football_favourites_pinnacle_value import (
    PINNACLE_STALE_FROM,
    REFERENCE,
)
from open_familyoffice.strategies.football.situational.football_season_start_reversion import (
    AWAY,
    HOME,
)


def scaled(quote: tuple[float, float, float]) -> tuple[float, float, float]:
    """Three decimal odds as probabilities scaled to sum to 1.

    Args:
        quote: The home, draw and away odds.

    Returns:
        The home, draw and away probabilities.
    """
    # pragma: no mutate, equivalent: a common factor on the implied odds cancels in the scaling
    implied = [1.0 / o for o in quote]  # pragma: no mutate
    total = sum(implied)
    return (implied[0] / total, implied[1] / total, implied[2] / total)


def moves(match: betting.Match) -> tuple[float, float] | None:
    """The home and the away team's move in a played match.

    Args:
        match: A match with its pre-closing and closing odds.

    Returns:
        ``(home, away)``: each team's closing win probability less its pre-closing one, from
        Pinnacle's odds, or None when Pinnacle lacks a full set at either stage.
    """
    pre = match.three_way(REFERENCE, football.PRE)
    close = match.three_way(REFERENCE, football.CLOSING)
    if pre is None or close is None:
        return None
    before, after = scaled(pre), scaled(close)
    return after[HOME] - before[HOME], after[AWAY] - before[AWAY]


class Moves:
    """Each team's moves in each division, with the date of each match."""

    def __init__(self) -> None:
        """Start with no matches read."""
        # pragma: no mutate, equivalent: history[None:] reads the same matches as history[0:]
        self.seen = 0  # pragma: no mutate
        self.moves: defaultdict[tuple[str, str], list[tuple[date, float]]] = defaultdict(list)

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the moves of the matches of ``history`` that were not read before.

        Args:
            history: The matches before the date, in order; each call extends the last one.
        """
        for match in history[self.seen :]:
            found = moves(match)
            if found is None:
                continue
            self.moves[(match.division, match.home)].append((match.played, found[0]))
            self.moves[(match.division, match.away)].append((match.played, found[1]))
        self.seen = len(history)

    def momentum(
        self, division: str, team: str, played: date, window_days: int, min_matches: int
    ) -> float | None:
        """The team's mean move over its matches in the window before ``played``.

        Args:
            division: The division's code.
            team: The team's name.
            played: The date of the match to bet.
            window_days: A past match counts when it is fewer days before ``played``.
            min_matches: The least number of matches with a move.

        Returns:
            The mean move, or None when fewer than ``min_matches`` matches count.
        """
        recent = [
            move
            for day, move in self.moves.get((division, team), ())
            if 0 < (played - day).days < window_days
        ]
        return statistics.fmean(recent) if len(recent) >= min_matches else None


def side(home: float | None, away: float | None, min_move: float) -> int | None:
    """The team to back, from both teams' momentum.

    Args:
        home: The home team's momentum, or None.
        away: The away team's momentum, or None.
        min_move: The least momentum for a bet.

    Returns:
        HOME or AWAY when only that team's momentum is at least ``min_move``, else None.
    """
    home_ok = home is not None and home >= min_move
    away_ok = away is not None and away >= min_move
    if home_ok == away_ok:
        return None
    return HOME if home_ok else AWAY


def forecast(match: betting.Match, backed: int | None) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        backed: The side to back, or None for no bet.

    Returns:
        The forecast with its bet, or None when no bookmaker has all three prices.
    """
    quotes = [(book, q) for book in BOOKS if (q := match.three_way(book, football.PRE))]
    if not quotes:
        return None
    # pragma: no mutate, equivalent: a common factor on the means cancels in the scaling
    mean = [statistics.fmean(1.0 / q[o] for _, q in quotes) for o in range(3)]  # pragma: no mutate
    total = sum(mean)
    probs = (mean[0] / total, mean[1] / total, mean[2] / total)
    bets: tuple[betting.Bet, ...] = ()
    if backed is not None:
        book, prices = max(quotes, key=lambda bq: bq[1][backed])
        bets = (betting.Bet(backed, 1.0, book, prices[backed]),)
    return betting.Forecast(match.key, probs, bets)


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Moves | None = None,
) -> tuple[list[betting.Forecast], Moves]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``window_days``, ``min_matches`` and ``min_move``.
        state: The :class:`Moves` read on the last call, or None on the first.

    Returns:
        ``(forecasts, moves)``: a forecast for each fixture with prices.
    """
    found = state if state is not None else Moves()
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
        if (fc := forecast(m, backed)) is not None:
            out.append(fc)
    return out, found
