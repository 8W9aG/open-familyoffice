"""Back the draw between two teams whose recent league matches had few goals.

The claim is that the market prices the draw from the gap between the two teams. It does not
price the draw from the goals that the match will have. With fewer goals, more matches end
level, so the draw between two low-scoring teams is too long. A team's recent matches are its
last ``window`` league matches in the same division before the match date, from any season.
Its goals a match are the mean of the goals scored plus the goals conceded in them. When both
teams have ``window`` such matches and both means are at most ``max_goals``, the rule bets one
unit on the draw. The bet is at the best price among the individual bookmakers. The forecast for
the scoring checks is the mean odds across the same bookmakers, as probabilities scaled to sum
to 1.
"""

from __future__ import annotations

import statistics
from collections import deque
from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS
from open_familyoffice.strategies.football.situational.football_season_start_reversion import DRAW


class Records:
    """The total goals of each team's last league matches in each division."""

    def __init__(self, window: int) -> None:
        """Start with no matches read.

        Args:
            window: The number of recent matches kept for each team.
        """
        self.window = window
        # pragma: no mutate, equivalent: history[None:] reads the same matches as history[0:]
        self.seen = 0  # pragma: no mutate
        self.goals: dict[tuple[str, str], deque[int]] = {}

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the matches of ``history`` that were not read before.

        Args:
            history: The matches before the date, in order; each call extends the last one.
        """
        for match in history[self.seen :]:
            if match.home_goals is None or match.away_goals is None:
                continue
            total = match.home_goals + match.away_goals
            for team in (match.home, match.away):
                key = (match.division, team)
                self.goals.setdefault(key, deque(maxlen=self.window)).append(total)
        self.seen = len(history)

    def low_scoring(self, match: betting.Match, team: str, max_goals: float) -> bool:
        """Whether the team's recent matches had at most ``max_goals`` goals a match.

        Args:
            match: A fixture of the team's division.
            team: The team's name.
            max_goals: The most goals a match, scored plus conceded, of a low-scoring team.

        Returns:
            True when the team has ``window`` recent matches in the division and their mean
            total goals is at most ``max_goals``. False otherwise.
        """
        recent = self.goals.get((match.division, team))
        if recent is None or len(recent) < self.window:
            return False
        return statistics.fmean(recent) <= max_goals


def forecast(match: betting.Match, records: Records, max_goals: float) -> betting.Forecast | None:
    """The mean-odds forecast and the draw bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        records: The records read from the matches before the date.
        max_goals: The most goals a match, scored plus conceded, of a low-scoring team.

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
    if records.low_scoring(match, match.home, max_goals) and records.low_scoring(
        match, match.away, max_goals
    ):
        book, prices = max(quotes, key=lambda bq: bq[1][DRAW])
        bets = (betting.Bet(DRAW, 1.0, book, prices[DRAW]),)
    return betting.Forecast(match.key, probs, bets)


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Records | None = None,
) -> tuple[list[betting.Forecast], Records]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``window`` and ``max_goals``.
        state: The :class:`Records` read on the last call, or None on the first.

    Returns:
        ``(forecasts, records)``: a forecast for each fixture with prices.
    """
    records = state if state is not None else Records(int(params["window"]))
    records.read(history)
    max_goals = float(params["max_goals"])
    found = [forecast(m, records, max_goals) for m in upcoming]
    return [fc for fc in found if fc is not None], records
