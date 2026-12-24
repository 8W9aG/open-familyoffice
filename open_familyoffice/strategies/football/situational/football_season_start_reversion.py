"""Back last season's weaker team in the first month of the new season.

The claim is that at the start of a season the odds rest too much on last season's table.
But a team's strength regresses to the mean over the summer. A team's record is its points
per match over its matches in the same division the season before. A match is in the first
month when its date is fewer than ``window_days`` days after the division's first match of the
season. Both teams must have a record. When one team's record is at least ``min_gap``
below its opponent's, the rule bets one unit on that team to win. The bet is at the
best price among the individual bookmakers. The forecast for the scoring checks is the mean
odds across the same bookmakers, as probabilities scaled to sum to 1.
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
from open_familyoffice.strategies.football.situational.football_promoted_away_start import previous

HOME, DRAW, AWAY = 0, 1, 2  # the outcomes' indices
POINTS = {HOME: (3, 0), DRAW: (1, 1), AWAY: (0, 3)}  # (home, away) points by outcome


class Records:
    """Each team's points and matches in each division's seasons, and each season's start."""

    def __init__(self) -> None:
        """Start with no matches read."""
        # pragma: no mutate, equivalent: history[None:] reads the same matches as history[0:]
        self.seen = 0  # pragma: no mutate
        self.points: defaultdict[tuple[str, str, str], list[int]] = defaultdict(list)
        self.starts: dict[tuple[str, str], date] = {}

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the matches of ``history`` that were not read before.

        Args:
            history: The matches before the date, in order; each call extends the last one.
        """
        for match in history[self.seen :]:
            self.starts.setdefault((match.division, match.season), match.played)
            outcome = match.outcome
            if outcome is None:
                continue
            home, away = POINTS[outcome]
            self.points[(match.division, match.season, match.home)].append(home)
            self.points[(match.division, match.season, match.away)].append(away)
        self.seen = len(history)

    def last_season(self, division: str, season: str, team: str) -> float | None:
        """The team's points per match in ``division`` the season before ``season``.

        Args:
            division: The division's code.
            season: The season code.
            team: The team's name.

        Returns:
            The mean points per match, or None when the team played no match there.
        """
        points = self.points.get((division, previous(season), team))
        return statistics.fmean(points) if points else None

    def start(self, match: betting.Match) -> date:
        """The date of the first match of ``match``'s division and season.

        Args:
            match: A fixture.

        Returns:
            The first date read for the season, or the fixture's date when none was read.
        """
        return self.starts.get((match.division, match.season), match.played)


def forecast(
    match: betting.Match, records: Records, window_days: int, min_gap: float
) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        records: The records read from the matches before the date.
        window_days: A match is bet only when its date is fewer days after the season start.
        min_gap: The least gap in last season's points per match for a bet.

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
    early = (match.played - records.start(match)).days < window_days
    home = records.last_season(match.division, match.season, match.home)
    away = records.last_season(match.division, match.season, match.away)
    if early and home is not None and away is not None and abs(home - away) >= min_gap:
        # pragma: no mutate, equivalent: with a positive min_gap a bet's records never tie
        side = HOME if home < away else AWAY  # pragma: no mutate
        book, prices = max(quotes, key=lambda bq: bq[1][side])
        bets = (betting.Bet(side, 1.0, book, prices[side]),)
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
        params: The strategy's parameters: ``window_days`` and ``min_gap``.
        state: The :class:`Records` read on the last call, or None on the first.

    Returns:
        ``(forecasts, records)``: a forecast for each fixture with prices.
    """
    records = state if state is not None else Records()
    records.read(history)
    window, gap = int(params["window_days"]), float(params["min_gap"])
    found = [forecast(m, records, window, gap) for m in upcoming]
    return [fc for fc in found if fc is not None], records
