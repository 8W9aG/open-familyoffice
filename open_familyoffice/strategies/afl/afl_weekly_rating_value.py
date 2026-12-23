"""Back the AFL side that a weekly rating and the opening price make worth more than its odds.

Once a week, a ridge regression of earlier margins rates each team in points (:func:`fit`). The
fit reads only matches before the week's Monday, and its ratings hold until the next Monday. The
expected margin of a fixture gives the home team's probability of winning, by the normal
distribution. The rule averages it with the opening price's probability, after Shin's method
removes the margin. It bets one unit on a side whose average probability times its opening price
is at least ``1 + min_edge``. The average is also the forecast for the scoring checks.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, timedelta
from statistics import NormalDist
from typing import Any

import numpy as np

from open_familyoffice import betting, odds
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.afl.afl_conversion_luck import AWAY, BOOKS, HOME

DAYS = 3 * 365  # the days of matches before a week's Monday that its fit reads
VICTORIA = "VIC"  # the state of every team that STATES doesn't name
# The state of each team from outside Victoria, by AFL Tables' name.
STATES = {
    "Adelaide": "SA", "Port Adelaide": "SA", "Fremantle": "WA", "West Coast": "WA",
    "Brisbane Bears": "QLD", "Brisbane Lions": "QLD", "Gold Coast": "QLD",
    "Greater Western Sydney": "NSW", "Sydney": "NSW",
}  # fmt: skip


@dataclass
class Ratings:
    """The ratings of one week.

    Attributes:
        monday: The week's Monday, or None before the first fit.
        teams: Each team's rating in points, by name. A team with no rating counts as 0.
        home: The home advantage in points, for teams from different states.
    """

    monday: date | None = None
    teams: dict[str, float] = field(default_factory=dict)
    home: float = 0.0

    def margin(self, match: betting.Match) -> float:
        """The expected margin of the home team, in points.

        Args:
            match: The fixture.

        Returns:
            The home team's rating less the away team's, plus the home advantage when it applies.
        """
        gap = self.teams.get(match.home, 0.0) - self.teams.get(match.away, 0.0)
        return gap + self.home * travels(match)


def travels(match: betting.Match) -> bool:
    """Whether the two teams of a match come from different states.

    Args:
        match: The match.

    Returns:
        True when :data:`STATES` gives them different states.
    """
    return STATES.get(match.home, VICTORIA) != STATES.get(match.away, VICTORIA)


def fit(history: Sequence[betting.Match], monday: date, half_life: float, shrink: float) -> Ratings:
    """The ratings of the week that starts on ``monday``.

    Args:
        history: The played matches, in date order. Those from ``monday`` on are not read.
        monday: The week's Monday.
        half_life: The days in which a match's weight halves.
        shrink: The penalty on each team's squared rating.

    Returns:
        The ridge regression's ratings and home advantage. The home advantage is 0 when no match
        has teams from different states.
    """
    games: list[tuple[betting.Match, int]] = []
    for m in reversed(history):
        if m.played < monday - timedelta(days=DAYS):
            break
        if m.played < monday and m.home_goals is not None and m.away_goals is not None:
            games.append((m, m.home_goals - m.away_goals))
    names = sorted({name for m, _ in games for name in (m.home, m.away)})
    column = {name: i for i, name in enumerate(names)}
    design = np.zeros((len(games), len(names) + 1))  # the last column is the home advantage
    for row, (m, _) in zip(design, games, strict=True):  # pragma: no mutate, equal lengths
        row[column[m.home]], row[column[m.away]], row[-1] = 1.0, -1.0, travels(m)
    ages = np.array([(monday - m.played).days for m, _ in games], dtype=float)
    weighted = design.T * 0.5 ** (ages / half_life)
    penalty = np.diag([*[shrink] * len(names), 0.0])
    margins = np.array([margin for _, margin in games], dtype=float)
    # lstsq, not solve: with no match between two states, the last row and column are all 0.
    found = np.linalg.lstsq(weighted @ design + penalty, weighted @ margins, rcond=None)[0]
    teams = {name: float(found[i]) for name, i in column.items()}
    return Ratings(monday, teams, float(found[-1]))


def opening(match: betting.Match) -> tuple[str, tuple[float, ...]] | None:
    """The opening prices of a fixture.

    Args:
        match: The fixture, with only its pre-match odds.

    Returns:
        ``(bookmaker, (home price, away price))`` of the first of :data:`BOOKS` with both prices
        and a margin of at least 0, or None.
    """
    for book in BOOKS:
        prices = match.quote(book, football.PRE)
        if prices is not None and sum(1.0 / p for p in prices) >= 1.0:
            return book, prices
    return None


def forecast(
    match: betting.Match, ratings: Ratings, params: Mapping[str, Any]
) -> betting.Forecast | None:
    """The averaged forecast and the bet of one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        ratings: The week's ratings.
        params: The strategy's parameters: ``spread``, ``weight`` and ``min_edge``.

    Returns:
        The forecast, with a bet on the side that is worth enough at its price. None when no
        bookmaker has usable prices.
    """
    found = opening(match)
    if found is None:
        return None
    book, prices = found
    rated = NormalDist(0.0, float(params["spread"])).cdf(ratings.margin(match))
    weight = float(params["weight"])
    home = weight * rated + (1.0 - weight) * odds.probabilities(prices)[0][0]
    sides = ((HOME, home, prices[0]), (AWAY, 1.0 - home, prices[1]))
    least = 1.0 + float(params["min_edge"])
    bets = tuple(betting.Bet(o, 1.0, book, price) for o, p, price in sides if p * price >= least)
    return betting.Forecast(match.key, (home, 0.0, 1.0 - home), bets)


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Ratings | None = None,
) -> tuple[list[betting.Forecast], Ratings]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures. They share one date.
        params: The strategy's parameters: ``half_life``, ``shrink``, ``spread``, ``weight`` and
            ``min_edge``.
        state: The ratings from the last call, or None on the first.

    Returns:
        ``(forecasts, ratings)``: a forecast for each fixture with prices. A date with no prices
        makes no fit.
    """
    kept = state if state is not None else Ratings()
    priced = [m for m in upcoming if opening(m) is not None]
    if not priced:
        return [], kept
    day = priced[0].played
    if (monday := day - timedelta(days=day.weekday())) != kept.monday:
        kept = fit(history, monday, float(params["half_life"]), float(params["shrink"]))
    found = [forecast(m, kept, params) for m in priced]
    return [fc for fc in found if fc is not None], kept
