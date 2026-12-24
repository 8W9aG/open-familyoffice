"""Back the home team whose own home advantage is large.

A team's record is its last ``window`` home league matches and its last ``window`` away
league matches before the match date. They can be in any division and season of the strategy.
A team is known by its name. Its home advantage is its points per home match minus its points
per away match over that record. A win gives 3 points and a draw gives 1. A team with fewer than
``window`` home or away matches has no home advantage. When the home team's home advantage
is at least ``min_advantage``, the rule bets one unit on the home team to win. The bet is at
the best price among the individual bookmakers. The forecast for the scoring checks is the
mean odds across the same bookmakers, as probabilities scaled to sum to 1.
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

HOME = 0  # the outcome of the home team
POINTS = (3, 1, 0)  # the points for a win, a draw and a loss


@dataclass
class Records:
    """The points of each team's last home and away league matches.

    Attributes:
        window: The number of home matches and of away matches kept for each team.
        home: The points of each team's last home matches, by team name.
        away: The points of each team's last away matches, by team name.
        seen: The number of history matches read.
    """

    window: int
    home: dict[str, deque[int]] = field(default_factory=dict)
    away: dict[str, deque[int]] = field(default_factory=dict)
    seen: int = 0

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the points of the history matches not read yet.

        Args:
            history: The matches before the date, in order. Each call extends the last one.
        """
        for m in history[self.seen :]:
            if (outcome := m.outcome) is None:
                continue
            self.home.setdefault(m.home, deque(maxlen=self.window)).append(POINTS[outcome])
            self.away.setdefault(m.away, deque(maxlen=self.window)).append(POINTS[2 - outcome])
        self.seen = len(history)

    def advantage(self, team: str) -> float | None:
        """A team's points per home match minus its points per away match.

        Args:
            team: The team name.

        Returns:
            The home advantage, or None when the team has fewer than ``window`` home or away
            matches.
        """
        home, away = self.home.get(team, ()), self.away.get(team, ())
        if len(home) < self.window or len(away) < self.window:
            return None
        return statistics.fmean(home) - statistics.fmean(away)


def forecast(
    match: betting.Match, records: Records, min_advantage: float
) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on the home team of one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        records: The records read from the matches before the date.
        min_advantage: The least home advantage of the home team for a bet.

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
    edge = records.advantage(match.home)
    if edge is None or edge < min_advantage:
        return betting.Forecast(match.key, probs)
    book, prices = max(quotes, key=lambda bq: bq[1][HOME])
    return betting.Forecast(match.key, probs, (betting.Bet(HOME, 1.0, book, prices[HOME]),))


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Records | None = None,
) -> tuple[list[betting.Forecast], Records]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order. Each call extends the last one.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``window`` and ``min_advantage``.
        state: The records read on the last call, or None on the first.

    Returns:
        ``(forecasts, records)``: a forecast for each fixture with prices.
    """
    records = state if state is not None else Records(int(params["window"]))
    records.read(history)
    least = float(params["min_advantage"])
    found = [forecast(m, records, least) for m in upcoming]
    return [fc for fc in found if fc is not None], records
