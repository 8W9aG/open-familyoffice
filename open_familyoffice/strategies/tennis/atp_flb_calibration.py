"""Back an ATP player whose best price is above a quarterly favourite–longshot curve.

This takes the regression of Angelini and De Angelis (2019) from football to tennis. ``p`` is 1
over the best price on a player, and ``S`` is the sum of ``p`` over the two players. The margin is
removed first: ``q = p / S``. The curve gives a player the chance ``q + slope * (q - 0.5)``.
The two sides of a match are mirror images, so the curve passes through 0.5 and each match gives
one observation. The rule fits it on the first match date of each calendar quarter, on every
earlier match. It bets one unit on a player when the lower edge of his chance is above ``p``.

A match with ``S`` below 1 is left out of the fit and gets no bet. A bet on both players would
always win there, so one of the prices is probably wrong or old (Clegg and Cartlidge 2025).
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.calibration.football_flb_calibration import PROB_FLOOR
from open_familyoffice.strategies.tennis.atp_odds_dispersion import BOOKS
from open_familyoffice.strategies.tennis.atp_retirement_quarter_fade import quarter

EVEN = 0.5  # the chance at which the curve changes nothing
STANDS = "PS"  # the fit reads each match that is not void at Pinnacle


@dataclass(frozen=True)
class Curve:
    """The fitted curve.

    Attributes:
        slope: How much further from 0.5 a chance is than the prices say, per unit of distance.
        error: The standard error of the slope, which allows for unequal variance.
    """

    slope: float
    error: float

    def chance(self, q: float) -> float:
        """A player's chance on the curve.

        Args:
            q: The player's margin-free chance in the prices.

        Returns:
            The chance. It is not limited to the range from 0 to 1.
        """
        return q + self.slope * (q - EVEN)

    def lower(self, q: float, z_score: float) -> float:
        """The lower edge of a player's chance.

        Args:
            q: The player's margin-free chance in the prices.
            z_score: How many standard errors of the curve to take off.

        Returns:
            The lower edge.
        """
        return self.chance(q) - z_score * self.error * abs(q - EVEN)


@dataclass
class State:
    """What the rule keeps between match dates.

    Attributes:
        pairs: ``(q, won)`` of the home player in each match that the fit reads.
        seen: The number of matches of the history already read.
        quarter: The quarter of the curve, as :func:`quarter` numbers it, or None before the first.
        curve: The quarter's curve, or None when there were too few matches to fit one.
    """

    pairs: list[tuple[float, float]] = field(default_factory=list)
    seen: int = 0
    quarter: int | None = None
    curve: Curve | None = None


def best_prices(match: betting.Match) -> tuple[tuple[str, float], ...] | None:
    """The best price on each player among the bookmakers in ``BOOKS``.

    Args:
        match: The match, with its closing odds as the price now.

    Returns:
        ``(bookmaker, price)`` for the home and the away player. None when no bookmaker prices
        both players, or when a bet on both at these prices would always win.
    """
    quotes = [(b, q) for b in BOOKS if (q := match.quote(b, football.PRE))]
    if not quotes:
        return None
    home = max(((b, q[0]) for b, q in quotes), key=lambda bp: bp[1])
    away = max(((b, q[1]) for b, q in quotes), key=lambda bp: bp[1])
    return None if 1.0 / home[1] + 1.0 / away[1] < 1.0 else (home, away)


def margin_free(best: Sequence[tuple[str, float]]) -> tuple[float, float]:
    """The two players' chances in the best prices, scaled to sum to 1.

    Args:
        best: ``(bookmaker, price)`` for the home and the away player.

    Returns:
        ``(q_home, q_away)``.
    """
    home, away = 1.0 / best[0][1], 1.0 / best[1][1]
    return home / (home + away), away / (home + away)


def fit(pairs: Sequence[tuple[float, float]]) -> Curve:
    """The weighted least-squares slope of ``won - q`` on ``q - 0.5``, through the origin.

    Args:
        pairs: ``(q, won)`` of one player in each match. At least one ``q`` must differ from 0.5.

    Returns:
        The curve. Each weight is ``q * (1 - q)``.
    """
    scores = [(q * (1.0 - q) * (q - EVEN), q, won) for q, won in pairs]
    total = sum(s * (q - EVEN) for s, q, _ in scores)
    slope = sum(s * (won - q) for s, q, won in scores) / total
    spread = sum((s * (won - q - slope * (q - EVEN))) ** 2 for s, q, won in scores)
    return Curve(slope, math.sqrt(spread) / total)


def read(state: State, history: Sequence[betting.Match]) -> None:
    """Add to ``state`` the matches of ``history`` that it has not read.

    Args:
        state: The state, which this changes.
        history: The matches before the date, in order. Each call extends the last one.
    """
    for m in history[state.seen :]:
        if m.void(STANDS):  # pragma: no mutate, equivalent (an unknown bookmaker has its rule)
            continue
        if (best := best_prices(m)) is not None:
            state.pairs.append((margin_free(best)[0], float(m.outcome == 0)))
    state.seen = len(history)


def forecast(match: betting.Match, curve: Curve, z_score: float) -> betting.Forecast | None:
    """The curve's forecast and the bets on one blind fixture.

    Args:
        match: The fixture.
        curve: The quarter's curve.
        z_score: How many standard errors of the curve the lower edge takes off.

    Returns:
        The forecast with its bets, or None when :func:`best_prices` gives none.
    """
    best = best_prices(match)
    if best is None:
        return None
    chances = margin_free(best)
    home = min(max(curve.chance(chances[0]), PROB_FLOOR), 1.0 - PROB_FLOOR)
    # Each of the three has two items, so a mutant of strict is equivalent.
    sides = zip(match.priced, chances, best, strict=True)  # pragma: no mutate
    bets = tuple(
        betting.Bet(outcome, 1.0, book, price)
        for outcome, q, (book, price) in sides
        if curve.lower(q, z_score) > 1.0 / price
    )
    return betting.Forecast(match.key, (home, 0.0, 1.0 - home), bets)


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: State | None = None,
) -> tuple[list[betting.Forecast], State]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures. They share one date.
        params: The strategy's parameters: ``min_matches`` and ``z_score``.
        state: The state from the last call, or None on the first.

    Returns:
        ``(forecasts, state)``: a forecast for each fixture with prices, once there is a curve.
    """
    state = state if state is not None else State()
    read(state, history)
    if not upcoming:
        return [], state
    if (now := quarter(upcoming[0].played)) != state.quarter:
        state.quarter = now
        enough = len(state.pairs) >= int(params["min_matches"])
        state.curve = fit(state.pairs) if enough else None
    if (curve := state.curve) is None:
        return [], state
    found = [forecast(m, curve, float(params["z_score"])) for m in upcoming]
    return [fc for fc in found if fc is not None], state
