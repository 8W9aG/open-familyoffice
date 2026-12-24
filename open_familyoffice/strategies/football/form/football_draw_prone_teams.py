"""Back the draw between two teams that drew at least half of their recent league matches.

The claim is that the market prices the draw from the gap between the two teams. It does not
price a team's own tendency to draw. So the draw between two teams that drew often of late is
too long. A team's recent matches are its last ``window`` league matches in the same division
before the match date, from any season. A team is draw-prone when it has ``window`` such
matches and at least ``min_draws`` of them ended level. When both teams are draw-prone, the rule
bets one unit on the draw. The bet is at the best draw price among the individual bookmakers.
The forecast for the scoring checks is the mean odds across the same bookmakers, as
probabilities scaled to sum to 1.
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
    """Whether each of each team's last league matches in each division ended level."""

    def __init__(self, window: int) -> None:
        """Start with no matches read.

        Args:
            window: The number of recent matches kept for each team.
        """
        self.window = window
        # pragma: no mutate, equivalent: history[None:] reads the same matches as history[0:]
        self.seen = 0  # pragma: no mutate
        self.draws: dict[tuple[str, str], deque[bool]] = {}

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the matches of ``history`` that were not read before.

        Args:
            history: The matches before the date, in order; each call extends the last one.
        """
        for match in history[self.seen :]:
            if match.home_goals is None or match.away_goals is None:
                continue
            level = match.home_goals == match.away_goals
            for team in (match.home, match.away):
                key = (match.division, team)
                self.draws.setdefault(key, deque(maxlen=self.window)).append(level)
        self.seen = len(history)

    def draw_prone(self, match: betting.Match, team: str, min_draws: int) -> bool:
        """Whether at least ``min_draws`` of the team's recent matches ended level.

        Args:
            match: A fixture of the team's division.
            team: The team's name.
            min_draws: The least number of draws in the window of a draw-prone team.

        Returns:
            True when the team has ``window`` recent matches in the division and at least
            ``min_draws`` of them were draws. False otherwise.
        """
        recent = self.draws.get((match.division, team))
        if recent is None or len(recent) < self.window:
            return False
        return sum(recent) >= min_draws


def forecast(match: betting.Match, records: Records, min_draws: int) -> betting.Forecast | None:
    """The mean-odds forecast and the draw bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        records: The records read from the matches before the date.
        min_draws: The least number of draws in the window of a draw-prone team.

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
    if records.draw_prone(match, match.home, min_draws) and records.draw_prone(
        match, match.away, min_draws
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
        params: The strategy's parameters: ``window`` and ``min_draws``.
        state: The :class:`Records` read on the last call, or None on the first.

    Returns:
        ``(forecasts, records)``: a forecast for each fixture with prices.
    """
    records = state if state is not None else Records(int(params["window"]))
    records.read(history)
    min_draws = int(params["min_draws"])
    found = [forecast(m, records, min_draws) for m in upcoming]
    return [fc for fc in found if fc is not None], records
