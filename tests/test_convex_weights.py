"""The cost-aware convex weights (open_familyoffice/sizing/convex.py, #3784)."""

import numpy as np
import pytest
from scipy.optimize import minimize

from open_familyoffice.sizing import convex
from open_familyoffice.sizing.convex import cost_aware_weights, nearest


def problem(seed: int):
    """A random covariance with volatilities far apart, held weights, a cost and means."""
    rng = np.random.default_rng(seed)
    k = int(rng.integers(2, 7))
    sd = 10 ** rng.uniform(-3, -1.5, k)
    mix = rng.normal(size=(k, k + 2))
    cov = mix @ mix.T
    size = np.sqrt(np.diag(cov))
    cov = cov / np.outer(size, size) * np.outer(sd, sd)
    return cov, rng.dirichlet(np.ones(k)), np.full(k, 10 ** rng.uniform(-6, -4)), sd * 0.05


def value(w, cov, held, cost, mean):
    return w @ cov @ w / 2 - mean @ w + cost @ np.abs(w - held)


@pytest.mark.parametrize("seed", range(12))
@pytest.mark.parametrize("cap", [1.0, 0.6])
def test_the_weights_match_scipy_on_the_problem_split_into_buys_and_sells(seed, cap):
    cov, held, cost, mean = problem(seed)
    k = len(held)
    w = cost_aware_weights(cov, held, cost, mean=mean, upper=cap)
    assert w.sum() == pytest.approx(1.0, abs=1e-9)
    assert w.min() >= 0 and w.max() <= cap + 1e-12
    size = abs(value(w, cov, held, cost, mean))

    def book(x):
        return held + x[:k] - x[k:]

    found = minimize(
        lambda x: (book(x) @ cov @ book(x) / 2 - mean @ book(x) + cost @ (x[:k] + x[k:])) / size,
        np.concatenate([np.maximum(w - held, 0), np.maximum(held - w, 0)]) * 0.9 + 0.01,
        method="SLSQP", bounds=[(0, 1)] * (2 * k), options={"maxiter": 1000, "ftol": 1e-14},
        constraints=[{"type": "eq", "fun": lambda x: book(x).sum() - 1},
                     {"type": "ineq", "fun": book},
                     {"type": "ineq", "fun": lambda x: cap - book(x)}],
    )  # fmt: skip
    # The solver is never worse than scipy, up to scipy's own error on its constraints.
    assert value(w, cov, held, cost, mean) <= value(book(found.x), cov, held, cost, mean) + (
        1e-5 * size
    )


def test_with_no_cost_and_no_means_the_weights_are_the_minimum_variance_portfolio():
    cov = np.diag([1.0, 4.0])
    w = cost_aware_weights(cov, np.array([0.5, 0.5]), np.zeros(2))
    assert w == pytest.approx([0.8, 0.2])


def test_sleeves_of_very_different_volatility_still_settle():
    cov = np.diag([1e-10, 1e-4, 1e-4])
    w = cost_aware_weights(cov, np.full(3, 1 / 3), np.zeros(3))
    best = (1 / np.diag(cov)) / (1 / np.diag(cov)).sum()
    assert w == pytest.approx(best, abs=1e-9)


def test_a_cost_shrinks_a_trade_and_a_large_cost_stops_it():
    cov, held = np.eye(2), np.array([0.7, 0.3])
    # Each 1 moved from the first weight to the second costs 0.2, against a slope of 0.4.
    assert cost_aware_weights(cov, held, np.full(2, 0.1)) == pytest.approx([0.6, 0.4])
    assert cost_aware_weights(cov, held, np.full(2, 0.3)) == pytest.approx(held)


def test_a_higher_mean_draws_weight():
    w = cost_aware_weights(np.eye(2), np.full(2, 0.5), np.zeros(2), mean=np.array([0.2, 0.0]))
    assert w == pytest.approx([0.6, 0.4])


def test_the_bounds_hold_when_the_held_weights_are_outside_them():
    held = np.array([1.0, 0.0, 0.0])
    w = cost_aware_weights(np.eye(3), held, np.full(3, 9.0), upper=0.5)
    assert w == pytest.approx([0.5, 0.25, 0.25])
    w = cost_aware_weights(np.eye(3), held, np.full(3, 9.0), lower=0.1)
    assert w == pytest.approx([0.8, 0.1, 0.1])


def test_a_short_is_possible_when_the_lower_bound_permits_it():
    cov = np.array([[1.0, 1.8], [1.8, 4.0]])
    free = cost_aware_weights(cov, np.full(2, 0.5), np.zeros(2), lower=-1.0, upper=2.0)
    assert free == pytest.approx([11 / 7, -4 / 7])
    assert cost_aware_weights(cov, np.full(2, 0.5), np.zeros(2)) == pytest.approx([1.0, 0.0])


@pytest.mark.parametrize(("lower", "upper"), [(0.0, 0.3), (0.5, 1.0), (0.4, 0.2)])
def test_bounds_that_no_weights_can_meet_are_an_error(lower, upper):
    with pytest.raises(ValueError, match=rf"3 weights from {lower:g} to {upper:g} can't sum to 1"):
        cost_aware_weights(np.eye(3), np.full(3, 1 / 3), np.zeros(3), lower=lower, upper=upper)


@pytest.mark.parametrize(("lower", "upper"), [(0.0, 0.5), (0.5, 1.0), (0.5, 0.5)])
def test_bounds_that_only_equal_weights_meet_give_equal_weights(lower, upper):
    w = cost_aware_weights(np.diag([1.0, 9.0]), np.array([0.9, 0.1]), np.ones(2), lower=lower,
                           upper=upper)  # fmt: skip
    assert w == pytest.approx([0.5, 0.5])


def test_nearest_weighs_each_gap_by_its_scale():
    w = nearest(np.array([1.0, 1.0]), np.array([1.0, 3.0]), np.zeros(2), np.zeros(2), 0.0, 1.0)
    assert w == pytest.approx([0.25, 0.75])


def test_a_solve_out_of_steps_gives_its_last_weights(monkeypatch):
    cov, held = np.array([[1.0, 0.9], [0.9, 2.0]]), np.array([0.2, 0.8])
    monkeypatch.setattr(convex, "STEPS", 1)
    early = cost_aware_weights(cov, held, np.zeros(2))
    monkeypatch.setattr(convex, "STEPS", 5000)
    settled = cost_aware_weights(cov, held, np.zeros(2))
    assert early.sum() == pytest.approx(1.0)
    assert settled @ cov @ settled < early @ cov @ early < held @ cov @ held


def test_momentum_keeps_the_steps_few_on_sleeves_that_move_together(monkeypatch):
    calls = []
    monkeypatch.setattr(convex, "nearest", lambda *a: calls.append(1) or nearest(*a))
    for seed in range(3):
        rng = np.random.default_rng(seed)
        sd = 10 ** rng.uniform(-3, -2, 8)
        shared = rng.normal(size=(8, 2))
        cov = shared @ shared.T + 0.01 * np.eye(8)
        size = np.sqrt(np.diag(cov))
        cov = cov / np.outer(size, size) * np.outer(sd, sd)
        w = cost_aware_weights(cov, np.full(8, 0.125), np.zeros(8), lower=-3.0, upper=3.0)
        # Inside the bounds, every weight has the same slope at the least variance.
        slope = (cov @ w)[(w > -3 + 1e-9) & (w < 3 - 1e-9)]
        assert slope == pytest.approx(slope.mean(), rel=1e-3)
    assert len(calls) < 1700  # about 1,610 with momentum and new starts, and 3,000 or more without
