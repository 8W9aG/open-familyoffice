"""Causal Angelini–De Angelis (2019) football favourite–longshot calibration strategy.

Fits a quarterly weighted least-squares regression of ``y - p`` on ``p`` with weights
``p * (1 - p)`` and match-clustered errors. Uses Home and Away pre-match odds
(``docs/literature/football-betting-efficiency.md``). Bets one unit when the lower edge of the
pointwise confidence band clears zero.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football

DEFAULT_BOOK = "Max"
DEFAULT_Z_SCORE = 1.96
DEFAULT_MIN_MATCHES = 1000
DEFAULT_REFIT_DAYS = 90
PROB_FLOOR = 1e-4

PairObs = tuple[float, float, float, float]


@dataclass(frozen=True)
class Curve:
    """Fitted WLS efficiency curve and its match-clustered covariance terms.

    Attributes:
        alpha: Intercept of the forecast-error regression ``y - p = alpha + beta * p``.
        beta: Slope on implied probability ``p = 1 / odds``.
        v00: Clustered variance of ``alpha``.
        v01: Clustered covariance of ``alpha`` and ``beta``.
        v11: Clustered variance of ``beta``.
    """

    alpha: float
    beta: float
    v00: float
    v01: float
    v11: float


@dataclass(frozen=True)
class _State:
    """Incremental walk-forward cache across match dates."""

    curve: Curve | None
    pairs: tuple[PairObs, ...]
    seen: int
    last_fit: date | None


def fit_curve(pairs: Sequence[PairObs]) -> Curve | None:
    """Fit Angelini–De Angelis WLS calibration with match-clustered covariance.

    Args:
        pairs: Sequence of ``(p_home, y_home, p_away, y_away)`` from completed matches.

    Returns:
        The fitted :class:`Curve`, or None when the design matrix is singular.
    """
    sw = sp = spp = se = spe = 0.0
    for ph, yh, pa, ya in pairs:
        for p, y in ((ph, yh), (pa, ya)):
            w = p * (1.0 - p)
            err = y - p
            sw += w
            sp += w * p
            spp += w * p * p
            se += w * err
            spe += w * p * err
    det = sw * spp - sp * sp
    if det <= 0.0:
        return None
    alpha = (spp * se - sp * spe) / det
    beta = (sw * spe - sp * se) / det
    # Cluster score vectors by match because Home and Away outcomes share one fixture.
    m00 = m01 = m11 = 0.0
    for ph, yh, pa, ya in pairs:
        gh = ph * (1.0 - ph) * ((yh - ph) - (alpha + beta * ph))
        ga = pa * (1.0 - pa) * ((ya - pa) - (alpha + beta * pa))
        g0 = gh + ga
        g1 = gh * ph + ga * pa
        m00 += g0 * g0
        m01 += g0 * g1
        m11 += g1 * g1
    a00, a01, a11 = spp / det, -sp / det, sw / det
    v00 = a00 * a00 * m00 + 2.0 * a00 * a01 * m01 + a01 * a01 * m11
    v01 = a00 * a01 * m00 + (a00 * a11 + a01 * a01) * m01 + a01 * a11 * m11
    v11 = a01 * a01 * m00 + 2.0 * a01 * a11 * m01 + a11 * a11 * m11
    return Curve(alpha, beta, v00, v01, v11)


def _match_forecast(
    curve: Curve, match: betting.Match, book: str, z_score: float
) -> betting.Forecast | None:
    """Build calibrated probabilities and pre-match bets for one fixture.

    Args:
        curve: Fitted WLS calibration curve.
        match: Blind pre-match fixture.
        book: Bookmaker code whose pre-match prices are evaluated and bet.
        z_score: Lower-band multiplier on the clustered standard error.

    Returns:
        The :class:`betting.Forecast`, or None if ``book`` pre-match odds are missing.
    """
    prices = match.three_way(book, football.PRE)
    if prices is None:
        return None
    ph, pa = 1.0 / prices[0], 1.0 / prices[2]
    ch = min(max(ph + curve.alpha + curve.beta * ph, PROB_FLOOR), 1.0 - PROB_FLOOR)
    ca = min(max(pa + curve.alpha + curve.beta * pa, PROB_FLOOR), 1.0 - PROB_FLOOR)
    cd = max(1.0 - ch - ca, PROB_FLOOR)
    total = ch + cd + ca
    probs = (ch / total, cd / total, ca / total)
    bets: list[betting.Bet] = []
    for idx, p in ((0, ph), (2, pa)):
        edge = curve.alpha + curve.beta * p
        var = max(curve.v00 + 2.0 * p * curve.v01 + p * p * curve.v11, 0.0)
        if edge - z_score * math.sqrt(var) > 0.0:
            bets.append(betting.Bet(idx, 1.0, book, prices[idx]))
    return betting.Forecast(match.key, probs, tuple(bets))


def _extract_pairs(matches: Sequence[betting.Match], book: str) -> tuple[PairObs, ...]:
    """Extract Home and Away implied probabilities and indicators from completed matches.

    Args:
        matches: Completed matches strictly before the current date.
        book: Bookmaker code whose pre-match odds are read.

    Returns:
        Tuple of ``(p_home, y_home, p_away, y_away)`` observations.
    """
    out: list[PairObs] = []
    for m in matches:
        if m.outcome is None:
            continue
        prices = m.three_way(book, football.PRE)
        if prices is None:
            continue
        out.append((1.0 / prices[0], float(m.outcome == 0), 1.0 / prices[2], float(m.outcome == 2)))
    return tuple(out)


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[betting.Forecast], _State]:
    """Produce causal FLB-calibrated forecasts and pre-match bets for ``upcoming`` matches.

    Args:
        history: Completed matches strictly before ``upcoming[0].played``.
        upcoming: Blind pre-match fixtures for the current date.
        params: Strategy parameters (``bookmaker``, ``z_score``, ``min_matches``, ``refit_days``).
        state: Previous :class:`_State` from the prior match date, or None.

    Returns:
        ``(forecasts, next_state)``.
    """
    prev = state if isinstance(state, _State) else _State(None, (), 0, None)
    book = str(params.get("bookmaker", DEFAULT_BOOK))
    # Cache extracted pairs incrementally so quarterly refits avoid rescanning history.
    new_pairs = _extract_pairs(history[prev.seen :], book)
    pairs, seen = prev.pairs + new_pairs, len(history)
    min_matches = int(params.get("min_matches", DEFAULT_MIN_MATCHES))
    if not upcoming or len(pairs) < min_matches:
        return [], _State(prev.curve, pairs, seen, prev.last_fit)
    today = upcoming[0].played
    refit_days = int(params.get("refit_days", DEFAULT_REFIT_DAYS))
    if prev.curve is None or prev.last_fit is None or (today - prev.last_fit).days >= refit_days:
        curve, last_fit = fit_curve(pairs), today
    else:
        curve, last_fit = prev.curve, prev.last_fit
    if curve is None:
        return [], _State(None, pairs, seen, last_fit)
    z_score = float(params.get("z_score", DEFAULT_Z_SCORE))
    forecasts = [
        fc for m in upcoming if (fc := _match_forecast(curve, m, book, z_score)) is not None
    ]
    return forecasts, _State(curve, pairs, seen, last_fit)
