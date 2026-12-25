"""Back this month the teams that beat their odds over the last half-season.

A team is known by its name. Its record is its last ``window`` league matches before the date,
home or away, in any division and season of the strategy. In each match, its expected points
are 3 times its chance of a win plus its chance of a draw. The chances come from the best
pre-match prices of the match, scaled to sum to 1. Its excess is the mean of its actual points
minus its expected points over the record. A team with fewer than ``window`` matches, or with
a match without prices in its record, has no excess.

On the first match date of each calendar month, before that date's matches, the rule lists
the teams whose excess is at least ``min_excess``. The list holds for the whole month. In each
fixture of the month, the rule bets one unit on each listed team to win, at the best price
among the individual bookmakers. The forecast for the scoring checks is the mean odds across
the same bookmakers, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

import statistics
from collections import deque
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS
from open_familyoffice.strategies.football.situational.football_cod_overreaction import best_prices

POINTS = (3, 1, 0)  # the points for a win, a draw and a loss
HOME, AWAY = 0, 2  # the outcomes of the home team and of the away team


def expected_points(match: betting.Match) -> tuple[float, float] | None:
    """The expected points of the home team and of the away team, from the best prices.

    Args:
        match: The match.

    Returns:
        ``(home, away)`` expected points, or None when no bookmaker has all three prices.
    """
    best = best_prices(match)
    if best is None:
        return None
    # pragma: no mutate, equivalent: a common factor on the implied cancels in the scaling
    implied = [1.0 / o for o in best]  # pragma: no mutate
    total = sum(implied)
    h, d, a = (x / total for x in implied)
    return 3.0 * h + d, 3.0 * a + d


@dataclass
class Records:
    """The excess points of each team's last league matches, and the month's list.

    Attributes:
        window: The number of last matches kept for each team.
        excess: Each team's actual minus expected points in its last matches, by team name.
            A match without prices is kept as None.
        seen: The number of history matches read.
        month: The ``(year, month)`` of the list, or None before the first list.
        listed: The teams listed for the month.
    """

    window: int
    excess: dict[str, deque[float | None]] = field(default_factory=dict)
    seen: int = 0
    month: tuple[int, int] | None = None
    listed: frozenset[str] = frozenset()

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the excess points of the history matches not read yet.

        Args:
            history: The matches before the date, in order. Each call extends the last one.
        """
        for m in history[self.seen :]:
            if (outcome := m.outcome) is None:
                continue
            expected = expected_points(m)
            for team, own, side in ((m.home, POINTS[outcome], 0), (m.away, POINTS[2 - outcome], 1)):
                value = None if expected is None else own - expected[side]
                self.excess.setdefault(team, deque(maxlen=self.window)).append(value)
        self.seen = len(history)

    def mean_excess(self, team: str) -> float | None:
        """A team's mean excess points a match over its record.

        Args:
            team: The team name.

        Returns:
            The mean excess, or None when the team has fewer than ``window`` matches or a
            match without prices among them.
        """
        values = self.excess.get(team, ())
        if len(values) < self.window or any(v is None for v in values):
            return None
        return statistics.fmean(v for v in values if v is not None)

    def relist(self, month: tuple[int, int], least: float) -> None:
        """Make the month's list when the month changes, and keep it otherwise.

        Args:
            month: The ``(year, month)`` of the match date.
            least: The least mean excess of a listed team.
        """
        if month == self.month:
            return
        self.month = month
        self.listed = frozenset(
            team
            for team in self.excess
            if (value := self.mean_excess(team)) is not None and value >= least
        )


def forecast(match: betting.Match, listed: frozenset[str]) -> betting.Forecast | None:
    """The mean-odds forecast and the bets on the listed teams of one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        listed: The teams listed for the month.

    Returns:
        The forecast with its bets, or None when no bookmaker has all three prices.
    """
    quotes = [(book, q) for book in BOOKS if (q := match.three_way(book, football.PRE))]
    if not quotes:
        return None
    # pragma: no mutate, equivalent: a common factor on the means cancels in the scaling
    mean = [statistics.fmean(1.0 / q[o] for _, q in quotes) for o in range(3)]  # pragma: no mutate
    total = sum(mean)
    probs = (mean[0] / total, mean[1] / total, mean[2] / total)
    bets = []
    for outcome, team in ((HOME, match.home), (AWAY, match.away)):
        if team in listed:
            book, prices = max(quotes, key=lambda bq: bq[1][outcome])
            bets.append(betting.Bet(outcome, 1.0, book, prices[outcome]))
    return betting.Forecast(match.key, probs, tuple(bets))


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Records | None = None,
) -> tuple[list[betting.Forecast], Records]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order. Each call extends the last one.
        upcoming: The date's blind fixtures. They share one date.
        params: The strategy's parameters: ``window`` and ``min_excess``.
        state: The records of the last call, or None on the first.

    Returns:
        ``(forecasts, records)``: a forecast for each fixture with prices.
    """
    records = state if state is not None else Records(int(params["window"]))
    records.read(history)
    if not upcoming:
        return [], records
    day = upcoming[0].played
    records.relist((day.year, day.month), float(params["min_excess"]))
    found = [forecast(m, records.listed) for m in upcoming]
    return [fc for fc in found if fc is not None], records
