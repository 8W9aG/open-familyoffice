"""Back outcomes where Constantinou and Fenton (2013) pi-ratings beat pre-match odds.

Each division keeps separate home and away pi-ratings per team, initialized at zero.
After each completed match, ratings update from the goal-difference error through
logarithmic dampening and cross-venue spillover. Each division refits a causal
ordered logistic regression every ``refit_days`` calendar days to map the rating
difference to 1X2 probabilities. A unit bet is placed on the single outcome whose
model probability beats the best individual bookmaker's implied probability by at
least ``threshold``. Pinnacle (``PS``) is excluded from execution from 23 July 2025.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date
from typing import Any

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS
from open_familyoffice.strategies.football.pricing.football_favourites_pinnacle_value import (
    PINNACLE_STALE_FROM,
    SOFT_BOOKS,
)

LAMBDA_RATE = 0.035  # primary learning rate on recent match discrepancy
GAMMA_RATE = 0.7  # cross-venue spillover between home and away ratings
BASE = 10.0  # logarithmic and exponential base b
SCALE = 3.0  # diminishing-returns scale c
MIN_MATCHES = 20  # fewest prior rated matches per team in its division
MIN_FIT = 300  # fewest rated division matches before fitting ordered logit
REFIT_DAYS = 7  # calendar days between weekly ordered-logit refits
THRESHOLD = 0.05  # minimum probability discrepancy above best bookmaker
OUTCOMES = (0, 1, 2)  # home, draw, away indices matching betting.Match.outcome
_BOUNDS = ((-10.0, 10.0), (-6.0, 6.0), (-10.0, 10.0))  # finite parameter box
_EPS = 1e-12  # probability floor in negative log-likelihood


@dataclass(frozen=True)
class Params:
    """Typed parameters for the pi-rating strategy."""

    lambda_rate: float = LAMBDA_RATE
    gamma_rate: float = GAMMA_RATE
    base: float = BASE
    scale: float = SCALE
    min_matches: int = MIN_MATCHES
    min_fit: int = MIN_FIT
    refit_days: int = REFIT_DAYS
    threshold: float = THRESHOLD


def _params(raw: Mapping[str, Any]) -> Params:
    """Read strategy parameters with defaults from Constantinou and Fenton (2013).

    Args:
        raw: Strategy parameter mapping from the YAML spec.

    Returns:
        The typed :class:`Params`.
    """
    return Params(
        lambda_rate=float(raw.get("lambda_rate", LAMBDA_RATE)),
        gamma_rate=float(raw.get("gamma_rate", GAMMA_RATE)),
        base=float(raw.get("base", BASE)),
        scale=float(raw.get("scale", SCALE)),
        min_matches=int(raw.get("min_matches", MIN_MATCHES)),
        min_fit=int(raw.get("min_fit", MIN_FIT)),
        refit_days=int(raw.get("refit_days", REFIT_DAYS)),
        threshold=float(raw.get("threshold", THRESHOLD)),
    )


def expected_goal_diff(rating: float, base: float = BASE, scale: float = SCALE) -> float:
    """Expected goal difference against an average opponent from one pi-rating.

    Args:
        rating: A team's home or away pi-rating.
        base: Exponential base ``b``.
        scale: Scaling constant ``c``.

    Returns:
        Signed expected goal difference.
    """
    mag = math.pow(base, abs(rating) / scale) - 1.0
    return -mag if rating < 0.0 else mag


@dataclass
class DivisionState:
    """Causal pi-ratings, training samples, and weekly ordered-logit fit for one division."""

    ratings: dict[str, tuple[float, float]] = field(default_factory=dict)
    played: dict[str, int] = field(default_factory=dict)
    train_x: list[float] = field(default_factory=list)
    train_y: list[int] = field(default_factory=list)
    theta: tuple[float, float, float] | None = None
    last_fit: date | None = None

    def diff(self, home: str, away: str) -> float:
        """Home team's home rating minus away team's away rating.

        Args:
            home: Home team name.
            away: Away team name.

        Returns:
            Rating difference ``R[home, H] - R[away, A]``.
        """
        r_h = self.ratings[home][0] if home in self.ratings else 0.0
        r_a = self.ratings[away][1] if away in self.ratings else 0.0
        return r_h - r_a

    def ready(self, home: str, away: str, min_matches: int) -> bool:
        """Whether both teams have at least ``min_matches`` prior rated matches.

        Args:
            home: Home team name.
            away: Away team name.
            min_matches: Minimum prior matches per team.

        Returns:
            True when both teams meet the warmup threshold.
        """
        return self.played.get(home, 0) >= min_matches and self.played.get(away, 0) >= min_matches

    def update(self, match: betting.Match, cfg: Params) -> None:
        """Record a pre-match training pair if warmed up, then update pi-ratings.

        Args:
            match: Completed match in this division.
            cfg: Strategy parameters.
        """
        if match.home_goals is None or match.away_goals is None:
            return
        actual = match.home_goals - match.away_goals
        if self.ready(match.home, match.away, cfg.min_matches):
            self.train_x.append(self.diff(match.home, match.away))
            self.train_y.append(0 if actual > 0 else 1 if actual == 0 else 2)
        r_hh, r_ha = self.ratings.get(match.home, (0.0, 0.0))
        r_ah, r_aa = self.ratings.get(match.away, (0.0, 0.0))
        pred = expected_goal_diff(r_hh, cfg.base, cfg.scale) - expected_goal_diff(
            r_aa, cfg.base, cfg.scale
        )
        psi = cfg.scale * math.log(1.0 + abs(float(actual) - pred), cfg.base)
        home_err = psi if actual > pred else -psi  # pragma: no mutate (psi is 0 at tie)
        delta = cfg.lambda_rate * home_err
        self.ratings[match.home] = (r_hh + delta, r_ha + cfg.gamma_rate * delta)
        self.ratings[match.away] = (r_ah - cfg.gamma_rate * delta, r_aa - delta)
        self.played[match.home] = self.played.get(match.home, 0) + 1
        self.played[match.away] = self.played.get(match.away, 0) + 1


def _nll_and_grad(theta: np.ndarray, x: np.ndarray, y: np.ndarray) -> tuple[float, np.ndarray]:
    """Mean negative log-likelihood and gradient for ordered logistic regression.

    Args:
        theta: Parameters ``(alpha_1, log_gap, beta)``.
        x: Rating differences ``R[home, H] - R[away, A]``.
        y: Match outcomes ``0=home, 1=draw, 2=away``.

    Returns:
        ``(mean_nll, gradient_vector)``.
    """
    # Ordered cumulative probabilities: away (2) < draw (1) < home (0).
    a1, log_gap, beta = float(theta[0]), float(theta[1]), float(theta[2])
    gap = math.exp(log_gap)
    s1 = expit(a1 - beta * x)
    s2 = expit(a1 + gap - beta * x)
    away, draw, home = y == 2, y == 1, y == 0
    probs = np.empty_like(x, dtype=float)
    probs[away] = s1[away]
    probs[draw] = s2[draw] - s1[draw]
    probs[home] = 1.0 - s2[home]
    nll = -float(np.mean(np.log(np.maximum(probs, _EPS))))
    # Analytic derivatives of mean NLL with respect to the two linear predictors.
    g1 = np.zeros_like(x, dtype=float)
    g2 = np.zeros_like(x, dtype=float)
    g1[away] = -(1.0 - s1[away])
    denom = np.maximum(s2[draw] - s1[draw], _EPS)
    g1[draw] = s1[draw] * (1.0 - s1[draw]) / denom
    g2[draw] = -s2[draw] * (1.0 - s2[draw]) / denom
    g2[home] = s2[home]
    n = float(len(x))
    grad = np.array(
        [
            float(np.sum(g1 + g2)) / n,
            gap * float(np.sum(g2)) / n,
            -float(np.sum((g1 + g2) * x)) / n,
        ],
        dtype=float,
    )
    return nll, grad


def fit_ordered_logit(
    xs: Sequence[float],
    ys: Sequence[int],
    start: tuple[float, float, float] | None = None,
) -> tuple[float, float, float]:
    """Fit 3-parameter proportional-odds ordered logit by maximum likelihood.

    Args:
        xs: Pre-match rating differences.
        ys: Match outcomes ``0=home, 1=draw, 2=away``.
        start: Optional warm-start parameters.

    Returns:
        Fitted ``(alpha_1, log_gap, beta)``.
    """
    x_arr = np.asarray(xs, dtype=float)
    y_arr = np.asarray(ys, dtype=int)
    # Strictly convex NLL converges to the same optimum from any interior start.
    init = np.asarray(  # pragma: no mutate
        start if start is not None else (-0.8, 0.2, 1.0), dtype=float
    )
    res = minimize(
        _nll_and_grad,
        init,
        args=(x_arr, y_arr),
        jac=True,
        bounds=_BOUNDS,
    )
    return float(res.x[0]), float(res.x[1]), float(res.x[2])


def predict_probs(theta: tuple[float, float, float], diff: float) -> tuple[float, float, float]:
    """Predict ``(p_home, p_draw, p_away)`` from fitted ordered-logit parameters.

    Args:
        theta: Parameters ``(alpha_1, log_gap, beta)``.
        diff: Rating difference ``R[home, H] - R[away, A]``.

    Returns:
        Normalized ``(p_home, p_draw, p_away)`` probabilities.
    """
    a1, log_gap, beta = theta
    s1 = float(expit(a1 - beta * diff))
    s2 = float(expit(a1 + math.exp(log_gap) - beta * diff))
    p_home = max(1.0 - s2, _EPS)
    p_draw = max(s2 - s1, _EPS)
    p_away = max(s1, _EPS)
    total = p_home + p_draw + p_away
    return p_home / total, p_draw / total, p_away / total


def _maybe_refit(div: DivisionState, day: date, cfg: Params) -> None:
    """Refit a division's ordered logit when warmed up and ``refit_days`` elapsed.

    Args:
        div: Division state to update in place.
        day: Current match date.
        cfg: Strategy parameters.
    """
    if len(div.train_x) < cfg.min_fit:
        return
    if div.last_fit is not None and (day - div.last_fit).days < cfg.refit_days:
        return
    div.theta = fit_ordered_logit(div.train_x, div.train_y, div.theta)
    div.last_fit = day


def forecast(
    match: betting.Match, probs: tuple[float, float, float], threshold: float
) -> betting.Forecast | None:
    """Build the forecast and single best-value bet for one blind fixture.

    Args:
        match: Blind upcoming fixture with pre-match odds.
        probs: Model ``(p_home, p_draw, p_away)`` probabilities.
        threshold: Minimum probability discrepancy above best bookmaker price.

    Returns:
        Forecast with zero or one bet, or None when no eligible bookmaker quotes.
    """
    books = SOFT_BOOKS if match.played >= PINNACLE_STALE_FROM else BOOKS
    quotes = [(book, q) for book in books if (q := match.three_way(book, football.PRE))]
    if not quotes:
        return None
    best_edge, chosen = -math.inf, None
    for outcome in OUTCOMES:
        book, prices = max(quotes, key=lambda bq: bq[1][outcome])
        price = prices[outcome]
        edge = probs[outcome] - 1.0 / price
        if edge >= threshold and edge > best_edge:
            best_edge = edge
            chosen = betting.Bet(outcome, 1.0, book, price)
    bets = (chosen,) if chosen is not None else ()
    return betting.Forecast(match.key, probs, bets)


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[betting.Forecast], Any]:
    """Update pi-ratings from ``history``, refit weekly, and forecast ``upcoming``.

    Args:
        history: Completed matches strictly before the match date.
        upcoming: Blind fixtures scheduled on the match date.
        params: Strategy parameters from the YAML spec.
        state: ``(seen_count, by_division)`` from the prior call, or None.

    Returns:
        ``(forecasts, updated_state)``.
    """
    seen, divisions = state if state is not None else (0, {})
    cfg = _params(params)
    for match in history[seen:]:
        div = divisions.setdefault(match.division, DivisionState())
        div.update(match, cfg)
    forecasts: list[betting.Forecast] = []
    for match in upcoming:
        div = divisions.get(match.division)
        if div is None or not div.ready(match.home, match.away, cfg.min_matches):
            continue
        _maybe_refit(div, match.played, cfg)
        if div.theta is None:
            continue
        probs = predict_probs(div.theta, div.diff(match.home, match.away))
        if (fc := forecast(match, probs, cfg.threshold)) is not None:
            forecasts.append(fc)
    return forecasts, (len(history), divisions)
