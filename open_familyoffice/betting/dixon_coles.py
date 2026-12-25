"""Dixon–Coles (1997) time-weighted Poisson goal model for football (#742).

Implements equations (4.1), (4.2), and (4.5) of Dixon and Coles (1997),
``docs/literature/dixon-coles-football.md``:

- Home goals follow Poisson(αᵢβⱼγ) and away goals follow Poisson(αⱼβᵢ), with mean α = 1.
- Low scores (0–0, 1–0, 0–1, 1–1) scale by τ(λ, μ, ρ) while marginals stay Poisson.
- Fits maximise the weighted pseudolikelihood with weight exp(−ξ · Δt) in half-weeks.
  Only matches strictly before the prediction date enter the fit.

The negative log-likelihood and analytical gradient are vectorised in NumPy. L-BFGS-B solves
the fit and supports warm starts for fast walk-forward evaluation.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date

import numpy as np
from scipy.optimize import minimize

HALF_WEEK = 3.5  # days per half-week, the time unit of Dixon & Coles eq. (4.5)
DEFAULT_XI = 0.0065  # decay per half-week from Dixon & Coles eq. (4.7) (~1-year half-life)
MAX_GOALS = 10  # score grid truncation (P(goals > 10) < 1e-8 for football scoring rates)
RIDGE = 1e-4  # tiny L2 stabiliser so a team with 0 goals in 1–2 games stays finite
MIN_TAU = 1e-9  # lower guard on τ during line search so log(τ) stays finite
RHO_BOUND = 0.5  # search bound on |ρ|; Dixon & Coles find ρ ≈ -0.1
STRENGTH_BOUND = 4.0  # log-strength bound for L-BFGS-B (exp(±4) ≈ 55x range)
FACTORIAL = np.array([math.factorial(k) for k in range(MAX_GOALS + 1)], dtype=float)
GOALS = np.arange(MAX_GOALS + 1, dtype=float)


@dataclass(frozen=True)
class Result:
    """One completed match used to fit the Dixon–Coles model.

    Attributes:
        played: Calendar date of the match.
        home: Home team name.
        away: Away team name.
        home_goals: Home team's full-time goals.
        away_goals: Away team's full-time goals.
    """

    played: date
    home: str
    away: str
    home_goals: int
    away_goals: int


@dataclass(frozen=True)
class Model:
    """Fitted Dixon–Coles parameters at a point in time.

    Attributes:
        attack: Each team's attack strength αᵢ, scaled so mean(α) = 1.
        defence: Each team's defence weakness βᵢ (higher means conceding more).
        home: Home advantage factor γ.
        rho: Low-score dependence parameter ρ.
        as_of: Date of the fit; only matches strictly before this date were used.
        matches: Number of matches used to fit the model.
    """

    attack: dict[str, float]
    defence: dict[str, float]
    home: float
    rho: float
    as_of: date
    matches: int


def tau(home_goals: int, away_goals: int, lam: float, mu: float, rho: float) -> float:
    """Low-score dependence factor τ(x, y; λ, μ, ρ) from Dixon & Coles eq. (4.2).

    Args:
        home_goals: Home team goals x.
        away_goals: Away team goals y.
        lam: Home Poisson rate λ.
        mu: Away Poisson rate μ.
        rho: Dependence parameter ρ.

    Returns:
        The multiplicative adjustment τ.

    Examples:
        >>> tau(0, 0, 1.5, 1.0, -0.1), tau(2, 1, 1.5, 1.0, -0.1)
        (1.15, 1.0)
    """
    if home_goals == 0 and away_goals == 0:
        return 1.0 - lam * mu * rho
    if home_goals == 1 and away_goals == 0:
        return 1.0 + lam * rho
    if home_goals == 0 and away_goals == 1:
        return 1.0 + mu * rho
    if home_goals == 1 and away_goals == 1:
        return 1.0 - rho
    return 1.0


def outcome_probs(lam: float, mu: float, rho: float) -> tuple[float, float, float]:
    """Match outcome probabilities (home win, draw, away win) from (λ, μ, ρ).

    Args:
        lam: Home expected goals λ > 0.
        mu: Away expected goals μ > 0.
        rho: Low-score dependence parameter ρ.

    Returns:
        ``(p_home, p_draw, p_away)``, strictly positive and summing to 1.

    Raises:
        ValueError: Non-positive goal rate or non-finite input.

    Examples:
        >>> tuple(round(p, 3) for p in outcome_probs(1.5, 1.0, -0.1))
        (0.47, 0.285, 0.245)
    """
    if not (math.isfinite(lam) and math.isfinite(mu) and math.isfinite(rho)):
        raise ValueError("lam, mu and rho must be finite")
    if lam <= 0 or mu <= 0:
        raise ValueError("goal rates lam and mu must be positive")
    # Independent Poisson marginals over 0..MAX_GOALS, then apply eq. (4.2) to low scores.
    p_h = np.exp(-lam) * (lam**GOALS) / FACTORIAL
    p_a = np.exp(-mu) * (mu**GOALS) / FACTORIAL
    grid = np.outer(p_h, p_a)
    for x in (0, 1):
        for y in (0, 1):
            grid[x, y] = max(grid[x, y] * tau(x, y, lam, mu, rho), 0.0)
    total = float(grid.sum())
    grid /= total
    p_draw = float(np.trace(grid))
    p_home = float(np.tril(grid, k=-1).sum())
    p_away = float(np.triu(grid, k=1).sum())
    return p_home, p_draw, p_away


def predict(model: Model, home: str, away: str) -> tuple[float, float, float] | None:
    """Predict (home win, draw, away win) probabilities for a fixture.

    Args:
        model: A fitted :class:`Model`.
        home: Home team name.
        away: Away team name.

    Returns:
        ``(p_home, p_draw, p_away)``, or None if either team has no fitted strength yet.
    """
    if home not in model.attack or away not in model.attack:
        return None
    lam = model.attack[home] * model.defence[away] * model.home
    mu = model.attack[away] * model.defence[home]
    return outcome_probs(lam, mu, model.rho)


def _tau_terms(
    lam: np.ndarray,
    mu: np.ndarray,
    rho: float,
    weights: np.ndarray,
    masks: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray],
) -> tuple[np.ndarray, np.ndarray, np.ndarray, float] | None:
    """Compute low-score τ factors and their negative-log-likelihood gradient contributions.

    Args:
        lam: Home Poisson rates per match.
        mu: Away Poisson rates per match.
        rho: Low-score dependence parameter ρ.
        weights: Time-decay weights per match.
        masks: Boolean masks for scores (0, 0), (1, 0), (0, 1), (1, 1).

    Returns:
        ``(t_val, d_log_lam, d_log_mu, d_rho)``, or None if any τ falls at or below :data:`MIN_TAU`.
    """
    m00, m10, m01, m11 = masks
    # Apply eq. (4.2) to the four low-score cells; every other score leaves tau at 1.
    t_val = np.ones_like(lam)
    t_val[m00] = 1.0 - lam[m00] * mu[m00] * rho
    t_val[m10] = 1.0 + lam[m10] * rho
    t_val[m01] = 1.0 + mu[m01] * rho
    t_val[m11] = 1.0 - rho
    if np.any(t_val <= MIN_TAU):
        return None
    d_lam = np.zeros_like(lam)
    d_mu = np.zeros_like(mu)
    d_rho = 0.0
    if np.any(m00):
        lm = lam[m00] * mu[m00]
        inv_t = weights[m00] / t_val[m00]
        d_lam[m00] = d_mu[m00] = inv_t * lm * rho
        d_rho += float(np.sum(inv_t * lm))
    if np.any(m10):
        inv_t = weights[m10] / t_val[m10]
        d_lam[m10] = -inv_t * lam[m10] * rho
        d_rho -= float(np.sum(inv_t * lam[m10]))
    if np.any(m01):
        inv_t = weights[m01] / t_val[m01]
        d_mu[m01] = -inv_t * mu[m01] * rho
        d_rho -= float(np.sum(inv_t * mu[m01]))
    if np.any(m11):
        d_rho += float(np.sum(weights[m11] / t_val[m11]))
    return t_val, d_lam, d_mu, d_rho


def _objective_and_grad(
    theta: np.ndarray,
    h_idx: np.ndarray,
    a_idx: np.ndarray,
    x: np.ndarray,
    y: np.ndarray,
    weights: np.ndarray,
    n_teams: int,
    masks: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray],
) -> tuple[float, np.ndarray]:
    """Weighted negative log-likelihood and analytical gradient for L-BFGS-B.

    Args:
        theta: Parameter vector ``[log_attack, log_defence, log_home, rho]``.
        h_idx: Home team index per match.
        a_idx: Away team index per match.
        x: Home goals per match.
        y: Away goals per match.
        weights: Time decay weight per match.
        n_teams: Number of teams.
        masks: Boolean masks for scores (0, 0), (1, 0), (0, 1), (1, 1).

    Returns:
        ``(loss, grad)``. Returns a large penalty if any low-score τ falls below :data:`MIN_TAU`.
    """
    a, b, g, rho = theta[:n_teams], theta[n_teams : 2 * n_teams], theta[2 * n_teams], theta[-1]
    log_lam, log_mu = a[h_idx] + b[a_idx] + g, a[a_idx] + b[h_idx]
    lam, mu = np.exp(log_lam), np.exp(log_mu)
    terms = _tau_terms(lam, mu, float(rho), weights, masks)
    if terms is None:
        return 1e12, np.zeros_like(theta)
    t_val, tau_lam, tau_mu, d_rho = terms
    # Negative weighted Poisson + tau log-likelihood, plus identifiability gauge and tiny ridge.
    nll = -np.sum(weights * (x * log_lam - lam + y * log_mu - mu + np.log(t_val)))
    sum_a = float(np.sum(a))
    loss = float(nll + 0.5 * sum_a * sum_a + 0.5 * RIDGE * (np.dot(a, a) + np.dot(b, b)))
    d_log_lam = weights * (lam - x) + tau_lam
    d_log_mu = weights * (mu - y) + tau_mu
    grad = np.empty_like(theta)
    grad[:n_teams] = (
        np.bincount(h_idx, weights=d_log_lam, minlength=n_teams)
        + np.bincount(a_idx, weights=d_log_mu, minlength=n_teams)
        + sum_a
        + RIDGE * a
    )
    grad[n_teams : 2 * n_teams] = (
        np.bincount(a_idx, weights=d_log_lam, minlength=n_teams)
        + np.bincount(h_idx, weights=d_log_mu, minlength=n_teams)
        + RIDGE * b
    )
    grad[2 * n_teams] = float(np.sum(d_log_lam))
    grad[-1] = d_rho
    return loss, grad


def _warm_start(teams: list[str], initial: Model | None) -> np.ndarray:
    """Build the initial parameter vector, warm-starting from ``initial`` when given.

    Args:
        teams: Sorted list of active team names.
        initial: Optional earlier :class:`Model`.

    Returns:
        Initial parameter vector ``[log_attack, log_defence, log_home, rho]``.
    """
    n = len(teams)
    theta0 = np.zeros(2 * n + 2)
    if initial is not None:
        for i, name in enumerate(teams):
            if name in initial.attack:
                theta0[i] = math.log(initial.attack[name])
                theta0[n + i] = math.log(initial.defence[name])
        # Re-centre sum(a) = 0 to match the gauge term without changing lam or mu.
        shift = float(np.mean(theta0[:n]))
        theta0[:n] -= shift
        theta0[n : 2 * n] += shift
        theta0[2 * n] = math.log(initial.home)
        theta0[-1] = initial.rho
    return theta0


def _past_matches(matches: Sequence[Result], as_of: date, xi: float) -> list[Result]:
    """Filter matches strictly before ``as_of``, dropping negligible decay weights (< 1e-4).

    Args:
        matches: Completed match results.
        as_of: Causality cutoff date.
        xi: Exponential decay rate per half-week.

    Returns:
        Filtered matches strictly before ``as_of``.

    Raises:
        ValueError: No completed matches strictly before ``as_of``.
    """
    max_days = int(math.log(1e4) * HALF_WEEK / xi) if xi > 0 else None
    past = [
        m
        for m in matches
        if m.played < as_of and (max_days is None or (as_of - m.played).days <= max_days)
    ]
    if not past:
        past = [m for m in matches if m.played < as_of]
    if not past:
        raise ValueError(f"no matches strictly before {as_of.isoformat()}")
    return past


def fit(
    matches: Sequence[Result],
    as_of: date,
    xi: float = DEFAULT_XI,
    initial: Model | None = None,
) -> Model:
    """Fit Dixon–Coles parameters on matches played strictly before ``as_of``.

    Args:
        matches: Completed match results. Matches on or after ``as_of`` are ignored.
        as_of: Reference date for time decay and causality cutoff.
        xi: Exponential time-decay rate per half-week (non-negative).
        initial: Optional earlier :class:`Model` used to warm-start L-BFGS-B.

    Returns:
        The fitted :class:`Model`, with attack strengths scaled to mean 1.

    Raises:
        ValueError: Negative ``xi`` or no completed matches strictly before ``as_of``.
    """
    if xi < 0 or not math.isfinite(xi):
        raise ValueError(f"xi must be finite and non-negative, got {xi!r}")
    past = _past_matches(matches, as_of, xi)
    teams = sorted({m.home for m in past} | {m.away for m in past})
    index, n = {name: i for i, name in enumerate(teams)}, len(teams)
    h_idx = np.fromiter((index[m.home] for m in past), dtype=np.intp, count=len(past))
    a_idx = np.fromiter((index[m.away] for m in past), dtype=np.intp, count=len(past))
    x = np.fromiter((m.home_goals for m in past), dtype=float, count=len(past))
    y = np.fromiter((m.away_goals for m in past), dtype=float, count=len(past))
    # Exponential decay in half-weeks (Dixon & Coles eq. 4.5).
    hw = np.fromiter(
        ((as_of - m.played).days / HALF_WEEK for m in past), dtype=float, count=len(past)
    )
    weights = np.exp(-xi * hw)
    masks = ((x == 0) & (y == 0), (x == 1) & (y == 0), (x == 0) & (y == 1), (x == 1) & (y == 1))
    bounds = [(-STRENGTH_BOUND, STRENGTH_BOUND)] * (2 * n) + [(-2.0, 2.0), (-RHO_BOUND, RHO_BOUND)]
    sol = minimize(
        _objective_and_grad, _warm_start(teams, initial),
        args=(h_idx, a_idx, x, y, weights, n, masks),
        method="L-BFGS-B", jac=True, bounds=bounds,
    )  # fmt: skip
    a_hat, b_hat = np.exp(sol.x[:n]), np.exp(sol.x[n : 2 * n])
    # Scale mean(alpha) = 1 (eq. 4.1) while keeping every lam = a_i * b_j * g invariant.
    scale = float(np.mean(a_hat))
    a_hat /= scale
    b_hat *= scale
    return Model(
        {name: float(a_hat[i]) for i, name in enumerate(teams)},
        {name: float(b_hat[i]) for i, name in enumerate(teams)},
        float(math.exp(sol.x[2 * n])), float(sol.x[-1]), as_of, len(past),
    )  # fmt: skip
