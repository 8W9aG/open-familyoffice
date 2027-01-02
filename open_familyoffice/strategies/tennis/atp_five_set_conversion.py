"""Back the better ATP player when a best-of-five price would suit a match of three sets.

The better player wins a longer match more often. The rule asks if the price of a best-of-five
match has the extra length in it. It reads a player's level from the prices of best-of-three
matches only, and never from a result.

The market's view of a match is the log-odds of the home player's chance. Shin's method first
removes the margin (:func:`atp_odds_momentum.home_chance`). The rule rates each player on the first
match date of each calendar quarter. It fits a ridge regression to the views of the best-of-three
matches in the last ``window`` days (:func:`fit`). The ratings hold for the whole quarter. The
difference of two ratings gives the better player's chance ``p3`` in a best-of-three match.
:func:`longer` turns it into his chance ``p5`` in a best-of-five match.

In a best-of-five match, the rule can bet one unit on the better player. It bets when his price
needs a chance of at least ``p3`` and below ``p5``. So the bet pays at his chance over five sets,
and does not pay at his chance over three. A price that would also pay over three sets gets no bet.
Such a price disagrees with the rating for another reason, such as an injury.

The bet is at the closing price (``sports.matches.AT_START``). The forecast for the scoring checks
is the closing prices, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

import math
from bisect import bisect_left
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, timedelta
from operator import attrgetter
from typing import Any

import numpy as np

from open_familyoffice.betting import betting
from open_familyoffice.strategies.afl.afl_conversion_luck import AWAY, HOME
from open_familyoffice.strategies.afl.afl_short_break_fade import forecast
from open_familyoffice.strategies.tennis.atp_odds_momentum import home_chance
from open_familyoffice.strategies.tennis.atp_retirement_quarter_fade import quarter

SHORT, LONG = 3, 5  # the most sets of the matches that rate a player, and of those bet on
PLAYED = attrgetter("played")  # the date that the views are in order of


@dataclass(frozen=True)
class Priced:
    """The market's view of one past best-of-three match.

    Attributes:
        played: The date of the match.
        home: The home player.
        away: The away player.
        view: The log-odds of the home player's chance.
    """

    played: date
    home: str
    away: str
    view: float


@dataclass
class Ratings:
    """The views read so far, and the ratings of the quarter.

    Attributes:
        seen: The number of matches of the history that were read.
        priced: The view of each best-of-three match that has one, in date order.
        quarter: The quarter of the ratings, or None before the first fit.
        levels: Each rated player's rating in log-odds, by name.
    """

    seen: int = 0
    priced: list[Priced] = field(default_factory=list)
    quarter: int | None = None
    levels: dict[str, float] = field(default_factory=dict)

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the views of the best-of-three matches of the history that were not read yet.

        Args:
            history: The matches before a date, in order. Each call extends the last one.
        """
        for m in history[self.seen :]:
            if m.best_of == SHORT and (chance := home_chance(m)) is not None:
                view = math.log(chance / (1.0 - chance))
                self.priced.append(Priced(m.played, m.home, m.away, view))
        self.seen = len(history)


def fit(priced: Sequence[Priced], day: date, params: Mapping[str, Any]) -> dict[str, float]:
    """The ratings from the matches of the last ``window`` days before ``day``.

    Args:
        priced: The views of the matches before ``day``, in date order.
        day: The first match date of the quarter.
        params: ``window``, the days of matches to read. ``shrink``, the penalty on each squared
            rating. ``min_matches``, the least views of a rated player in the window.

    Returns:
        The ridge regression's rating of each player with enough views, by name.
    """
    first = day - timedelta(days=int(params["window"]))
    games = priced[bisect_left(priced, first, key=PLAYED) :]
    counts = Counter(name for g in games for name in (g.home, g.away))
    column = {name: i for i, name in enumerate(counts)}
    design = np.zeros((len(games), len(column)))
    for i, g in enumerate(games):
        design[i, column[g.home]], design[i, column[g.away]] = 1.0, -1.0
    penalty = float(params["shrink"]) * np.eye(len(column))
    views = np.array([g.view for g in games])
    found = np.linalg.solve(design.T @ design + penalty, design.T @ views)
    least = int(params["min_matches"])
    return {name: float(found[i]) for name, i in column.items() if counts[name] >= least}


def longer(chance: float) -> float:
    """A player's chance in a best-of-five match, from his chance in a best-of-three match.

    Both formulas take each set as won with one chance ``s``, whatever happened in the others. Two
    sets of three are won with the chance ``s²(3 − 2s)``. The inverse of that is the ``s`` here.
    Three sets of five are won with the chance ``s³(10 − 15s + 6s²)``.

    Args:
        chance: The chance in a best-of-three match, from 0 to 1.

    Returns:
        The chance in a best-of-five match.
    """
    s = 0.5 - math.sin(math.asin(1.0 - 2.0 * chance) / 3.0)
    return s**3 * (10.0 - 15.0 * s + 6.0 * s * s)


def better_side(match: betting.Match, levels: Mapping[str, float]) -> int | None:
    """The side of the better player, when his price pays over five sets and not over three.

    Args:
        match: The blind fixture.
        levels: Each rated player's rating, by name.

    Returns:
        ``HOME`` or ``AWAY``. None when the match is not a best-of-five, when a player has no
        rating, when the match has no usable prices, or when the price is outside the band.
    """
    if match.best_of != LONG:
        return None
    if match.home not in levels or match.away not in levels:
        return None
    gap = levels[match.home] - levels[match.away]
    # Two equal ratings give an empty band, so neither side gets a bet.
    side = HOME if gap > 0 else AWAY  # pragma: no mutate, equivalent: no bet at a gap of 0
    found = forecast(match, side)
    if found is None or home_chance(match) is None:
        return None
    needed = 1.0 / found.bets[0].odds
    short = 1.0 / (1.0 + math.exp(-abs(gap)))
    return side if short <= needed < longer(short) else None


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Ratings | None = None,
) -> tuple[list[betting.Forecast], Ratings]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order. Each call extends the last one.
        upcoming: The date's blind fixtures. They share one date.
        params: The strategy's parameters, which are those of :func:`fit`.
        state: The ratings from the last call, or None on the first.

    Returns:
        ``(forecasts, ratings)``: a forecast for each fixture with prices.
    """
    ratings = state if state is not None else Ratings()
    ratings.read(history)
    if not upcoming:
        return [], ratings
    day = upcoming[0].played
    if (now := quarter(day)) != ratings.quarter:
        ratings.quarter, ratings.levels = now, fit(ratings.priced, day, params)
    found = [forecast(m, better_side(m, ratings.levels)) for m in upcoming]
    return [fc for fc in found if fc is not None], ratings
