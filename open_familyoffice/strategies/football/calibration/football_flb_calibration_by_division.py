"""Football favourite–longshot calibration with one curve for each division.

A revision of :mod:`football_flb_calibration`. That unit fitted one Angelini–De Angelis (2019)
curve for all divisions together. It used football-data's ``Max`` odds, which start in 2019/20.
This unit fits one curve for each division, as the paper fits one for each league. Its price is
the best pre-match odds among the bookmakers in :data:`football_favourites_best_price.BOOKS`.
These odds go back to the first seasons in the files. A side is bet when the lower edge of its
division's pointwise band is above zero.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.calibration.football_flb_calibration import (
    DEFAULT_MIN_MATCHES,
    DEFAULT_REFIT_DAYS,
    DEFAULT_Z_SCORE,
    PROB_FLOOR,
    Curve,
    PairObs,
    fit_curve,
)
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS

TEAMS = (0, 2)  # the home and the away outcome; draws aren't bet


def best_prices(match: betting.Match) -> tuple[tuple[str, float], tuple[str, float]] | None:
    """The best pre-match home and away odds among the individual bookmakers.

    Args:
        match: The match, with its pre-match odds.

    Returns:
        ``((home_book, home_odds), (away_book, away_odds))``, or None when no bookmaker in
        :data:`BOOKS` has all three prices.
    """
    quotes = [(book, q) for book in BOOKS if (q := match.three_way(book, football.PRE))]
    if not quotes:
        return None
    home = max(quotes, key=lambda bq: bq[1][0])
    away = max(quotes, key=lambda bq: bq[1][2])
    return (home[0], home[1][0]), (away[0], away[1][2])


@dataclass
class Division:
    """The observations and the current curve of one division.

    Attributes:
        pairs: ``(p_home, y_home, p_away, y_away)`` of each completed match with prices.
        curve: The curve of the last fit, or None before the first fit or after a singular one.
        last_fit: The date of the last fit, or None before the first fit.
    """

    pairs: list[PairObs] = field(default_factory=list)
    curve: Curve | None = None
    last_fit: date | None = None

    def refit(self, today: date, min_matches: int, refit_days: int) -> Curve | None:
        """Fit again when the last fit is ``refit_days`` old or more, and return the curve.

        Args:
            today: The date of the fixtures to forecast.
            min_matches: The fewest matches with prices that the fit needs.
            refit_days: The calendar days between two fits.

        Returns:
            The curve to use today, or None when the division has too few matches.
        """
        if len(self.pairs) < min_matches:
            return None
        if self.last_fit is None or (today - self.last_fit).days >= refit_days:
            self.curve, self.last_fit = fit_curve(self.pairs), today
        return self.curve


@dataclass
class State:
    """The divisions read so far, and how many matches of the history were read.

    Attributes:
        divisions: The :class:`Division` of each division code.
        seen: The number of matches of the history already read.
    """

    divisions: dict[str, Division] = field(default_factory=dict)
    seen: int = 0

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the completed matches of ``history`` that were not read before.

        Args:
            history: The matches before the date, in order. Each call extends the last one.
        """
        for m in history[self.seen :]:
            best = best_prices(m)
            if m.outcome is None or best is None:
                continue
            ph, pa = 1.0 / best[0][1], 1.0 / best[1][1]
            obs = (ph, float(m.outcome == 0), pa, float(m.outcome == 2))
            self.divisions.setdefault(m.division, Division()).pairs.append(obs)
        self.seen = len(history)


def forecast(match: betting.Match, curve: Curve, z_score: float) -> betting.Forecast | None:
    """The calibrated forecast and the bets on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        curve: The curve of the fixture's division.
        z_score: The multiplier on the standard error for the lower edge of the band.

    Returns:
        The forecast with its bets, or None when no bookmaker has all three prices.
    """
    best = best_prices(match)
    if best is None:
        return None
    ph, pa = 1.0 / best[0][1], 1.0 / best[1][1]
    ch = min(max(ph + curve.alpha + curve.beta * ph, PROB_FLOOR), 1.0 - PROB_FLOOR)
    ca = min(max(pa + curve.alpha + curve.beta * pa, PROB_FLOOR), 1.0 - PROB_FLOOR)
    cd = max(1.0 - ch - ca, PROB_FLOOR)
    total = ch + cd + ca
    probs = (ch / total, cd / total, ca / total)
    bets = []
    # pragma: no mutate, equivalent: TEAMS and best both have two items
    for outcome, (book, odds) in zip(TEAMS, best, strict=True):  # pragma: no mutate
        p = 1.0 / odds
        edge = curve.alpha + curve.beta * p
        var = max(curve.v00 + 2.0 * p * curve.v01 + p * p * curve.v11, 0.0)
        if edge - z_score * math.sqrt(var) > 0.0:
            bets.append(betting.Bet(outcome, 1.0, book, odds))
    return betting.Forecast(match.key, probs, tuple(bets))


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: State | None = None,
) -> tuple[list[betting.Forecast], State]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures.
        params: ``min_matches``, ``refit_days`` and ``z_score``.
        state: The :class:`State` of the last call, or None on the first.

    Returns:
        ``(forecasts, state)``.
    """
    state = state if state is not None else State()
    state.read(history)
    min_matches = int(params.get("min_matches", DEFAULT_MIN_MATCHES))
    refit_days = int(params.get("refit_days", DEFAULT_REFIT_DAYS))
    z_score = float(params.get("z_score", DEFAULT_Z_SCORE))
    forecasts = []
    for m in upcoming:
        division = state.divisions.get(m.division)
        curve = division.refit(m.played, min_matches, refit_days) if division else None
        if curve is not None and (fc := forecast(m, curve, z_score)) is not None:
            forecasts.append(fc)
    return forecasts, state
