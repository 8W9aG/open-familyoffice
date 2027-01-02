"""Back the ATP player whom the closing price rates well below his level in earlier prices.

The rule reads prices only, never a result. The market's view of a match is the log-odds of the
home player's chance, after Shin's method removes the margin (:mod:`odds`). Once a week, a ridge
regression of the views of earlier matches rates each player (:func:`fit`). The fit reads only
matches before the week's Monday, and its ratings hold until the next Monday. The difference of
two ratings is the view that the earlier prices expect of a match.

The rule bets one unit on a player when the price now puts him at least ``gap`` log-odds below
that view. It places no bet at a price above the market's highest recorded odds (``Max``), when
the row has them. Such a price can be a wrong or old quote (Clegg and Cartlidge 2025). The
forecast for the scoring checks is the price now.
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
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.afl.afl_conversion_luck import AWAY, HOME
from open_familyoffice.strategies.afl.afl_short_break_fade import forecast
from open_familyoffice.strategies.football.pricing.football_odds_dispersion import BEST
from open_familyoffice.strategies.tennis.atp_odds_momentum import home_chance

PLAYED = attrgetter("played")  # the date that the views are in order of


@dataclass(frozen=True)
class Priced:
    """The market's view of one past match.

    Attributes:
        played: The date of the match.
        home: The home player.
        away: The away player.
        view: The log-odds of the home player's chance (:func:`view`).
    """

    played: date
    home: str
    away: str
    view: float


@dataclass
class Ratings:
    """The views read so far, and the ratings of the week.

    Attributes:
        seen: The number of matches of the history that were read.
        priced: The view of each match that has one, in date order.
        monday: The Monday of the week that the ratings are for, or None before the first fit.
        levels: Each rated player's rating in log-odds, by name.
    """

    seen: int = 0
    priced: list[Priced] = field(default_factory=list)
    monday: date | None = None
    levels: dict[str, float] = field(default_factory=dict)

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the views of the matches of the history that were not read yet.

        Args:
            history: The matches before a date, in order. Each call extends the last one.
        """
        for m in history[self.seen :]:
            if (found := view(m)) is not None:
                self.priced.append(Priced(m.played, m.home, m.away, found))
        self.seen = len(history)


def view(match: betting.Match) -> float | None:
    """The market's view of a match: the log-odds of the home player's chance.

    Args:
        match: The match, with its closing odds as the price now.

    Returns:
        The log-odds, or None when :func:`home_chance` finds no usable prices.
    """
    chance = home_chance(match)
    return None if chance is None else math.log(chance / (1.0 - chance))


def fit(priced: Sequence[Priced], monday: date, params: Mapping[str, Any]) -> dict[str, float]:
    """The ratings of the week that starts on ``monday``.

    Args:
        priced: The views of earlier matches, in date order. Those from ``monday`` on are not read.
        monday: The week's Monday.
        params: ``window``, the days of matches to read. ``half_life``, the days in which a
            match's weight halves. ``shrink``, the penalty on each squared rating.
            ``min_matches``, the least views of a rated player in the window.

    Returns:
        The ridge regression's rating of each player with enough views, by name.
    """
    first = monday - timedelta(days=int(params["window"]))
    games = priced[bisect_left(priced, first, key=PLAYED) : bisect_left(priced, monday, key=PLAYED)]
    counts = Counter(name for g in games for name in (g.home, g.away))
    column = {name: i for i, name in enumerate(counts)}
    design = np.zeros((len(games), len(column)))
    for i, g in enumerate(games):
        design[i, column[g.home]], design[i, column[g.away]] = 1.0, -1.0
    ages = np.array([(monday - g.played).days for g in games])
    weighted = design.T * 0.5 ** (ages / float(params["half_life"]))
    penalty = float(params["shrink"]) * np.eye(len(column))
    found = np.linalg.solve(
        weighted @ design + penalty, weighted @ np.array([g.view for g in games])
    )
    least = int(params["min_matches"])
    return {name: float(found[i]) for name, i in column.items() if counts[name] >= least}


def marked_down(match: betting.Match, levels: Mapping[str, float], gap: float) -> int | None:
    """The side of the player whom the price now puts well below his rating.

    Args:
        match: The fixture.
        levels: Each rated player's rating, by name.
        gap: The least drop, in log-odds.

    Returns:
        ``HOME`` or ``AWAY``. None when a player has no rating, when the match has no usable
        prices, or when the drop is smaller than ``gap``.
    """
    home, away = levels.get(match.home), levels.get(match.away)
    now = view(match)
    if home is None or away is None or now is None:
        return None
    drop = home - away - now  # above 0 when the price is against the home player
    if abs(drop) < gap:
        return None
    return HOME if drop > 0 else AWAY


def guarded(match: betting.Match, side: int | None) -> betting.Forecast | None:
    """The forecast and the bet of one fixture, with no bet at a price above the market's highest.

    Args:
        match: The fixture.
        side: The side to back, or None for no bet.

    Returns:
        The forecast, or None when no bookmaker has both prices.
    """
    found = forecast(match, side)
    highest = match.quote(BEST, football.PRE)
    if found is None or highest is None:
        return found
    if any(bet.odds > highest[match.priced.index(bet.outcome)] for bet in found.bets):
        return forecast(match, None)
    return found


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
        params: The strategy's parameters: those of :func:`fit`, and ``gap``.
        state: The ratings from the last call, or None on the first.

    Returns:
        ``(forecasts, ratings)``: a forecast for each fixture with prices. A date with no fixture
        makes no fit.
    """
    kept = state if state is not None else Ratings()
    kept.read(history)
    if not upcoming:
        return [], kept
    day = upcoming[0].played
    if (monday := day - timedelta(days=day.weekday())) != kept.monday:
        kept.monday, kept.levels = monday, fit(kept.priced, monday, params)
    gap = float(params["gap"])
    found = [guarded(m, marked_down(m, kept.levels, gap)) for m in upcoming]
    return [fc for fc in found if fc is not None], kept
