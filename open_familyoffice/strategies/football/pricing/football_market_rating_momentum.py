"""Back the team whose strength in the odds rose more than its opponent's over its last matches.

The claim is that the odds move a team's strength toward new information in steps that are
too small. Look at the rise of each team's market rating over its last ``lookback`` matches.
When one team's rise is ``gap`` or more above its opponent's, that team is too long.

A market rating comes from the odds alone. The market's view of a match is
d = ln(p_home / p_away). The fair probabilities come from the mean odds of the individual
bookmakers. Each team of a division has a rating, at 0 when the team is first seen there.
Each division has a home term, at 0. After each priced match, in date order, the error is
e = d - (home term + r_home - r_away). The home rating grows by ``k`` * e, the away rating
falls by ``k`` * e, and the home term grows by ``k_home`` * e. Ratings carry across seasons.

A team's momentum is its rating after its last match minus its rating ``lookback`` matches
before. A team has a momentum only after ``warmup`` + ``lookback`` matches in the division.
The forecast and the bet at the best price come from :mod:`football_heavy_defeat_rebound`.
"""

from __future__ import annotations

import math
from collections import defaultdict
from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational import (
    football_heavy_defeat_rebound as rebound,
)
from open_familyoffice.strategies.football.situational.football_season_start_reversion import (
    AWAY,
    HOME,
)


class Ratings:
    """The market rating of each team after each of its matches, and each division's home term."""

    def __init__(self, k: float, k_home: float) -> None:
        """Start with no matches read.

        Args:
            k: The share of a match's error that moves each team's rating.
            k_home: The share of a match's error that moves the division's home term.
        """
        self.k = k
        self.k_home = k_home
        # pragma: no mutate, equivalent: history[None:] reads the same matches as history[0:]
        self.seen = 0  # pragma: no mutate
        self.home: dict[str, float] = defaultdict(float)
        self.path: dict[tuple[str, str], list[float]] = defaultdict(list)

    def rating(self, division: str, team: str) -> float:
        """The team's rating now, or 0 before its first match in the division.

        Args:
            division: The division code.
            team: The team's name.

        Returns:
            The rating after the team's last priced match in the division.
        """
        path = self.path.get((division, team))
        return path[-1] if path else 0.0

    def read(self, history: Sequence[betting.Match]) -> None:
        """Update the ratings with the matches of ``history`` that were not read before.

        Args:
            history: The matches before the date, in order; each call extends the last one.
        """
        for match in history[self.seen :]:
            priced = rebound.priced(match, None)
            if priced is None:
                continue
            view = math.log(priced.probs[HOME] / priced.probs[AWAY])
            div = match.division
            r_home = self.rating(div, match.home)
            r_away = self.rating(div, match.away)
            error = view - (self.home[div] + r_home - r_away)
            self.path[(div, match.home)].append(r_home + self.k * error)
            self.path[(div, match.away)].append(r_away - self.k * error)
            self.home[div] += self.k_home * error
        self.seen = len(history)

    def momentum(self, division: str, team: str, lookback: int, warmup: int) -> float | None:
        """The rise of the team's rating over its last ``lookback`` matches.

        Args:
            division: The division code.
            team: The team's name.
            lookback: The number of matches that the rise spans.
            warmup: The number of matches before the rise's start that the rating needs.

        Returns:
            The rating now minus the rating ``lookback`` matches before, or None when the
            team has fewer than ``warmup`` + ``lookback`` priced matches in the division, or
            no rating ``lookback`` matches before its last one.
        """
        path = self.path.get((division, team), [])
        if len(path) <= lookback or len(path) < warmup + lookback:
            return None
        return path[-1] - path[-1 - lookback]


def forecast(
    match: betting.Match, ratings: Ratings, params: Mapping[str, Any]
) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        ratings: The ratings read from the matches before the date.
        params: The strategy's parameters: ``lookback``, ``warmup`` and ``gap``.

    Returns:
        The forecast, with one unit on the team whose momentum is at least ``gap`` above the
        other's, or None when no bookmaker has all three prices.
    """
    lookback, warmup = int(params["lookback"]), int(params["warmup"])
    home = ratings.momentum(match.division, match.home, lookback, warmup)
    away = ratings.momentum(match.division, match.away, lookback, warmup)
    side = None
    if home is not None and away is not None:
        gap = float(params["gap"])
        if home - away >= gap:
            side = HOME
        elif away - home >= gap:
            side = AWAY
    return rebound.priced(match, side)


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Ratings | None = None,
) -> tuple[list[betting.Forecast], Ratings]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``k``, ``k_home``, ``lookback``, ``warmup`` and
            ``gap``.
        state: The :class:`Ratings` read on the last call, or None on the first.

    Returns:
        ``(forecasts, ratings)``: a forecast for each fixture with prices.
    """
    ratings = state if state is not None else Ratings(float(params["k"]), float(params["k_home"]))
    ratings.read(history)
    found = [forecast(m, ratings, params) for m in upcoming]
    return [fc for fc in found if fc is not None], ratings
