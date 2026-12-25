"""Causal quadratic Angelini–De Angelis (2019) football favourite–longshot calibration.

Fits a quarterly weighted least-squares regression of ``y - p`` on ``(1, p, p**2)`` with weights
``p * (1 - p)`` and 3x3 match-clustered errors. Uses Home and Away pre-match odds
(``docs/literature/football-betting-efficiency.md``). Bets one unit when the lower edge of the
pointwise confidence band clears zero.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from typing import Any

import numpy as np

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.calibration.football_flb_calibration import (
    DEFAULT_BOOK,
    DEFAULT_MIN_MATCHES,
    DEFAULT_REFIT_DAYS,
    DEFAULT_Z_SCORE,
    PROB_FLOOR,
    PairObs,
    _extract_pairs,
)


@dataclass(frozen=True)
class QuadraticCurve:
    """Fitted quadratic WLS efficiency curve and its 3x3 match-clustered covariance.

    Attributes:
        beta: Regression coefficients ``(b0, b1, b2)`` for ``b0 + b1 * p + b2 * p**2``.
        cov: Symmetric 3x3 match-clustered covariance matrix of ``beta``.
    """

    beta: tuple[float, float, float]
    cov: tuple[tuple[float, float, float], ...]


@dataclass(frozen=True)
class _State:
    """Incremental walk-forward cache across match dates."""

    curve: QuadraticCurve | None
    pairs: tuple[PairObs, ...]
    seen: int
    last_fit: date | None


def fit_curve(pairs: Sequence[PairObs]) -> QuadraticCurve | None:
    """Fit quadratic WLS calibration with 3x3 match-clustered covariance.

    Args:
        pairs: Sequence of ``(p_home, y_home, p_away, y_away)`` from completed matches.

    Returns:
        The fitted :class:`QuadraticCurve`, or None when the design matrix is rank-deficient.
    """
    if not pairs:
        return None
    arr = np.asarray(pairs, dtype=float)
    ph, yh, pa, ya = arr[:, 0], arr[:, 1], arr[:, 2], arr[:, 3]
    wh = ph * (1.0 - ph)
    wa = pa * (1.0 - pa)
    xh = np.column_stack((np.ones_like(ph), ph, ph * ph))
    xa = np.column_stack((np.ones_like(pa), pa, pa * pa))
    hessian = (xh.T * wh) @ xh + (xa.T * wa) @ xa
    if int(np.linalg.matrix_rank(hessian)) < 3:
        return None
    inv_h = np.linalg.inv(hessian)
    rhs = xh.T @ (wh * (yh - ph)) + xa.T @ (wa * (ya - pa))
    beta = inv_h @ rhs
    # Cluster score vectors by match because Home and Away outcomes share one fixture.
    eh = (yh - ph) - xh @ beta
    ea = (ya - pa) - xa @ beta
    scores = xh * (wh * eh)[:, None] + xa * (wa * ea)[:, None]
    cov = inv_h @ (scores.T @ scores) @ inv_h
    return QuadraticCurve(
        beta=(float(beta[0]), float(beta[1]), float(beta[2])),
        cov=tuple((float(row[0]), float(row[1]), float(row[2])) for row in cov),
    )


def eval_curve(curve: QuadraticCurve, p: float) -> tuple[float, float]:
    """Evaluate the fitted quadratic edge and its clustered standard error at ``p``.

    Args:
        curve: Fitted quadratic WLS calibration curve.
        p: Implied probability ``1 / odds``.

    Returns:
        ``(edge, se)`` at implied probability ``p``.
    """
    b0, b1, b2 = curve.beta
    p2 = p * p
    edge = b0 + b1 * p + b2 * p2
    x = (1.0, p, p2)
    var = sum(x[i] * curve.cov[i][j] * x[j] for i in range(3) for j in range(3))
    return edge, math.sqrt(max(var, 0.0))


def _match_forecast(
    curve: QuadraticCurve, match: betting.Match, book: str, z_score: float
) -> betting.Forecast | None:
    """Build calibrated probabilities and pre-match bets for one fixture.

    Args:
        curve: Fitted quadratic WLS calibration curve.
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
    eh, seh = eval_curve(curve, ph)
    ea, sea = eval_curve(curve, pa)
    ch = min(max(ph + eh, PROB_FLOOR), 1.0 - PROB_FLOOR)
    ca = min(max(pa + ea, PROB_FLOOR), 1.0 - PROB_FLOOR)
    cd = max(1.0 - ch - ca, PROB_FLOOR)
    total = ch + cd + ca
    probs = (ch / total, cd / total, ca / total)
    bets: list[betting.Bet] = []
    for idx, edge, se in ((0, eh, seh), (2, ea, sea)):
        if edge - z_score * se > 0.0:
            bets.append(betting.Bet(idx, 1.0, book, prices[idx]))
    return betting.Forecast(match.key, probs, tuple(bets))


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[betting.Forecast], _State]:
    """Produce causal quadratic FLB-calibrated forecasts and bets for ``upcoming``.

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
