"""Back the draw when the two teams drew more often than the odds of their matches said.

This revises :mod:`football_draw_prone_teams_market_blend`. That rule compared a team's raw draw
rate to the price of the next match. It gave the draw rate a fixed weight of one half. This
rule compares each past draw to the market's draw probability of that same match. It estimates
the weight from the earlier matches.

The market's draw probability is ``q``. It comes from the mean implied probabilities across the
individual bookmakers, with the margin removed by Shin's method. A team's record is its last
``window`` priced league matches in the division. ``D`` is the draws in the two teams' records
together, and ``E`` is the sum of ``q`` over the same matches. The excess of a fixture is
``x = q * (D / E - 1)``. The weight ``w`` is the least-squares slope through the origin of
``drawn - q`` on ``x``, over every earlier match with two full records. The estimate is
``p = q + w * x``. The rule bets one unit on the draw at the best draw price. It bets only when
``w * x`` is above 0 and ``p`` times that price is at least ``1 + min_edge``. It places no bet
before the regression has ``min_fit`` matches. The forecast for the scoring checks is the
market's.
"""

from __future__ import annotations

import statistics
from collections import deque
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from open_familyoffice.betting import betting, odds
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.form.football_low_scoring_close_draws_fair_price import (
    eligible_books,
)
from open_familyoffice.strategies.football.situational.football_season_start_reversion import DRAW


def market_probs(match: betting.Match) -> tuple[float, float, float] | None:
    """The market's probabilities of a match, with the margin removed by Shin's method.

    Args:
        match: The match, with its pre-match odds.

    Returns:
        The home, draw and away probabilities, or None when no bookmaker has all three prices
        or the mean implied probabilities sum to less than 1.
    """
    quotes = [q for b in eligible_books(match) if (q := match.three_way(b, football.PRE))]
    if not quotes:
        return None
    implied = [statistics.fmean(1.0 / q[o] for q in quotes) for o in range(3)]
    if sum(implied) < 1.0:
        return None
    probs, _ = odds.probabilities([1.0 / p for p in implied])
    return probs[0], probs[1], probs[2]


@dataclass
class Records:
    """Each team's recent draws and draw probabilities, and the sums of the regression.

    Attributes:
        window: The number of recent matches kept for each team.
        recent: ``(drawn, q)`` of each recent match, by division and team.
        seen: The number of history matches read.
        fitted: The number of matches in the regression.
        sxy: The sum of ``x * (drawn - q)`` over those matches.
        sxx: The sum of ``x * x`` over those matches.
    """

    window: int
    recent: dict[tuple[str, str], deque[tuple[bool, float]]] = field(default_factory=dict)
    seen: int = 0
    fitted: int = 0
    sxy: float = 0.0
    sxx: float = 0.0

    def excess(self, match: betting.Match, q: float) -> float | None:
        """The change in a fixture's draw probability if the teams' whole record carried over.

        Args:
            match: The fixture.
            q: The market's draw probability of the fixture.

        Returns:
            ``q * (D / E - 1)``, or None when either team has fewer than ``window`` recent
            matches in the division.
        """
        both: list[tuple[bool, float]] = []
        for team in (match.home, match.away):
            own = self.recent.get((match.division, team), ())
            if len(own) < self.window:
                return None
            both.extend(own)
        return q * (sum(drawn for drawn, _ in both) / sum(p for _, p in both) - 1.0)

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the matches of ``history`` that were not read before.

        Each match enters the regression with the records before it, and then joins them.

        Args:
            history: The matches before the date, in order. Each call extends the last one.
        """
        for match in history[self.seen :]:
            probs = market_probs(match)
            if match.outcome is None or probs is None:
                continue
            q = probs[DRAW]
            drawn = match.outcome == DRAW
            if (x := self.excess(match, q)) is not None:
                self.fitted += 1
                self.sxy += x * (drawn - q)
                self.sxx += x * x
            for team in (match.home, match.away):
                key = (match.division, team)
                self.recent.setdefault(key, deque(maxlen=self.window)).append((drawn, q))
        self.seen = len(history)

    def weight(self, min_fit: int) -> float | None:
        """The share of the teams' excess that carried over in the earlier matches.

        Args:
            min_fit: The least number of matches in the regression.

        Returns:
            The slope, or None with fewer than ``min_fit`` matches or no excess in any of them.
        """
        if self.fitted < min_fit or self.sxx == 0.0:
            return None
        return self.sxy / self.sxx


def forecast(
    match: betting.Match, records: Records, weight: float | None, min_edge: float
) -> betting.Forecast | None:
    """The market's forecast and the draw bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        records: The records read from the matches before the date.
        weight: The regression's slope, or None when there is no slope yet.
        min_edge: The least expected return of a bet, per unit staked.

    Returns:
        The forecast with its bet, or None when the fixture has no market probabilities.
    """
    probs = market_probs(match)
    if probs is None:
        return None
    x = records.excess(match, probs[DRAW])
    bets: tuple[betting.Bet, ...] = ()
    if x is not None and weight is not None and weight * x > 0.0:
        quotes = [(b, q) for b in eligible_books(match) if (q := match.three_way(b, football.PRE))]
        book, prices = max(quotes, key=lambda bq: bq[1][DRAW])
        if (probs[DRAW] + weight * x) * prices[DRAW] >= 1.0 + min_edge:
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
        params: The strategy's parameters: ``window``, ``min_fit`` and ``min_edge``.
        state: The :class:`Records` of the last call, or None on the first.

    Returns:
        ``(forecasts, records)``: a forecast for each fixture with market probabilities.
    """
    records = state if state is not None else Records(int(params["window"]))
    records.read(history)
    weight = records.weight(int(params["min_fit"]))
    min_edge = float(params["min_edge"])
    found = [forecast(m, records, weight, min_edge) for m in upcoming]
    return [fc for fc in found if fc is not None], records
