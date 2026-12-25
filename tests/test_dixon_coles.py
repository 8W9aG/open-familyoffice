"""Tests for the Dixon–Coles (1997) football goal model (#742)."""

from __future__ import annotations

from datetime import date, timedelta

import numpy as np
import pytest

from open_familyoffice.betting import dixon_coles as dc


def _synthetic(n_seasons: int = 2, seed: int = 742) -> list[dc.Result]:
    """Generate synthetic matches from known attack/defence/home/rho strengths."""
    rng = np.random.default_rng(seed)
    teams = ["Strong", "MidA", "MidB", "Weak"]
    attack = {"Strong": 1.4, "MidA": 1.0, "MidB": 0.95, "Weak": 0.65}
    defence = {"Strong": 0.75, "MidA": 1.0, "MidB": 1.05, "Weak": 1.35}
    home_adv = 1.25
    start = date(2020, 8, 1)
    out: list[dc.Result] = []
    day = 0
    for _ in range(n_seasons * 10):
        for i, h in enumerate(teams):
            for j, a in enumerate(teams):
                if i == j:
                    continue
                lam = attack[h] * defence[a] * home_adv
                mu = attack[a] * defence[h]
                out.append(
                    dc.Result(
                        start + timedelta(days=day),
                        h,
                        a,
                        int(rng.poisson(lam)),
                        int(rng.poisson(mu)),
                    )
                )
                day += 1
    return out


def test_tau_matches_dixon_coles_eq_4_2():
    assert dc.tau(0, 0, 1.5, 1.0, -0.1) == pytest.approx(1.15)
    assert dc.tau(1, 0, 1.5, 1.0, -0.1) == pytest.approx(0.85)
    assert dc.tau(0, 1, 1.5, 1.0, -0.1) == pytest.approx(0.90)
    assert dc.tau(1, 1, 1.5, 1.0, -0.1) == pytest.approx(1.10)
    assert dc.tau(2, 0, 1.5, 1.0, -0.1) == 1.0
    assert dc.tau(0, 2, 1.5, 1.0, -0.1) == 1.0
    assert dc.tau(2, 2, 1.5, 1.0, -0.1) == 1.0


def test_outcome_probs_sum_to_one_and_reject_invalid_inputs():
    ph, pd, pa = dc.outcome_probs(1.5, 1.0, -0.1)
    assert ph > pd > 0 and pa > 0
    assert ph + pd + pa == pytest.approx(1.0)
    # Negative rho raises 0-0 and 1-1 draw probabilities relative to independent Poisson (rho=0).
    _, pd_zero, _ = dc.outcome_probs(1.5, 1.0, 0.0)
    assert pd > pd_zero
    # Symmetric teams with equal rates have identical home and away probabilities.
    s_h, s_d, s_a = dc.outcome_probs(1.2, 1.2, 0.0)
    assert s_h == pytest.approx(s_a) and s_h + s_d + s_a == pytest.approx(1.0)
    for bad in (
        (0.0, 1.0, 0.0),
        (1.0, -0.1, 0.0),
    ):
        with pytest.raises(ValueError, match="^goal rates lam and mu must be positive$"):
            dc.outcome_probs(*bad)
    for bad in (
        (float("nan"), 1.0, 0.0),
        (1.0, 1.0, float("inf")),
    ):
        with pytest.raises(ValueError, match="^lam, mu and rho must be finite$"):
            dc.outcome_probs(*bad)


def test_analytical_gradient_matches_finite_differences():
    h_idx = np.array([0, 1, 2, 0, 1, 2], dtype=np.intp)
    a_idx = np.array([1, 2, 0, 2, 0, 1], dtype=np.intp)
    x = np.array([0.0, 1.0, 0.0, 1.0, 2.0, 3.0])
    y = np.array([0.0, 0.0, 1.0, 1.0, 1.0, 0.0])
    w = np.array([0.9, 0.8, 0.7, 1.0, 0.6, 0.5])
    masks = ((x == 0) & (y == 0), (x == 1) & (y == 0), (x == 0) & (y == 1), (x == 1) & (y == 1))
    theta = np.array([0.2, -0.1, -0.05, -0.15, 0.1, 0.05, 0.25, -0.08])
    loss, grad = dc._objective_and_grad(theta, h_idx, a_idx, x, y, w, 3, masks)
    eps = 1e-6
    num = np.zeros_like(theta)
    for k in range(len(theta)):
        plus, minus = theta.copy(), theta.copy()
        plus[k] += eps
        minus[k] -= eps
        l_plus, _ = dc._objective_and_grad(plus, h_idx, a_idx, x, y, w, 3, masks)
        l_minus, _ = dc._objective_and_grad(minus, h_idx, a_idx, x, y, w, 3, masks)
        num[k] = (l_plus - l_minus) / (2.0 * eps)
    assert np.isfinite(loss)
    assert np.allclose(grad, num, atol=1e-6, rtol=1e-5)
    # Direct tau_terms check on a 1-1 match verifies log(1 - rho) exactly.
    t11 = dc._tau_terms(
        np.array([1.2]),
        np.array([0.9]),
        -0.1,
        np.array([1.0]),
        (np.array([False]), np.array([False]), np.array([False]), np.array([True])),
    )
    assert t11 is not None and t11[0][0] == pytest.approx(1.1)
    # Last team appearing only away (with n_teams=3 so shape (2,) cannot broadcast) needs minlength.
    h_only01 = np.array([0, 1], dtype=np.intp)
    a_with2 = np.array([2, 2], dtype=np.intp)
    x2, y2, w2 = np.array([2.0, 1.0]), np.array([0.0, 1.0]), np.array([1.0, 1.0])
    m2 = (
        (x2 == 0) & (y2 == 0),
        (x2 == 1) & (y2 == 0),
        (x2 == 0) & (y2 == 1),
        (x2 == 1) & (y2 == 1),
    )
    loss2, grad2 = dc._objective_and_grad(np.zeros(8), h_only01, a_with2, x2, y2, w2, 3, m2)
    assert np.isfinite(loss2) and grad2.shape == (8,)
    # A rho pushing tau <= MIN_TAU returns the large penalty and zero gradient.
    bad_theta = theta.copy()
    bad_theta[-1] = 2.0
    pen, zgrad = dc._objective_and_grad(bad_theta, h_idx, a_idx, x, y, w, 3, masks)
    assert pen == 1e12 and np.all(zgrad == 0.0)


def test_fit_recovers_strengths_respects_causality_and_warm_starts():
    matches = _synthetic(n_seasons=4)
    cutoff = matches[-1].played + timedelta(days=1)
    model = dc.fit(matches, cutoff, xi=0.001)
    assert model.as_of == cutoff and model.matches == len(matches)
    assert np.mean(list(model.attack.values())) == pytest.approx(1.0)
    assert model.attack["Strong"] > model.attack["MidA"] > model.attack["Weak"]
    assert model.defence["Strong"] < model.defence["Weak"]
    assert model.home > 1.05
    # Warm-starting from an earlier model with a subset of teams produces the same optimum.
    partial = dc.Model(
        {"Strong": model.attack["Strong"], "MidA": model.attack["MidA"]},
        {"Strong": model.defence["Strong"], "MidA": model.defence["MidA"]},
        model.home,
        model.rho,
        cutoff,
        10,
    )
    warm = dc.fit(matches, cutoff, xi=0.001, initial=partial)
    assert warm.attack["Strong"] == pytest.approx(model.attack["Strong"], rel=1e-3)
    assert warm.home == pytest.approx(model.home, rel=1e-3)
    # Warm-start centres log-attack around 0 while preserving team differences.
    theta0 = dc._warm_start(["Strong", "MidA"], partial)
    assert np.mean(theta0[:2]) == pytest.approx(0.0)
    assert theta0[0] - theta0[1] == pytest.approx(
        np.log(partial.attack["Strong"]) - np.log(partial.attack["MidA"])
    )
    # Causality: matches on or after as_of are ignored.
    future = dc.Result(cutoff, "Strong", "Weak", 0, 99)
    causal = dc.fit([*matches, future], cutoff, xi=0.001)
    assert causal.matches == len(matches)
    assert causal.attack["Weak"] == pytest.approx(model.attack["Weak"], rel=1e-4)
    # Predict returns None for an unseen team and valid probabilities for seen teams.
    assert dc.predict(model, "Strong", "Unknown") is None
    assert dc.predict(model, "Unknown", "Strong") is None
    ph, pd, pa = dc.predict(model, "Strong", "Weak")  # type: ignore[misc]
    assert ph > pa and ph + pd + pa == pytest.approx(1.0)


def test_fit_handles_zero_xi_old_history_fallback_and_validation():
    old = [
        dc.Result(date(2000, 1, 1), "A", "B", 2, 1),
        dc.Result(date(2000, 1, 8), "B", "A", 1, 1),
    ]
    # All matches are older than the 1e-4 decay cutoff, so fallback keeps them.
    far = dc.fit(old, date(2025, 1, 1), xi=0.05)
    assert far.matches == 2
    # When recent matches exist beside very old (< 1e-4 weight) matches, old ones are dropped.
    recent = [
        dc.Result(date(2024, 12, 1), "A", "B", 2, 0),
        dc.Result(date(2024, 12, 8), "B", "A", 0, 1),
    ]
    trimmed = dc.fit([*old, *recent], date(2025, 1, 1), xi=0.05)
    assert trimmed.matches == 2
    # xi=0 weights all past matches equally without dropping any.
    flat = dc.fit(old, date(2025, 1, 1), xi=0.0)
    assert flat.matches == 2
    with pytest.raises(ValueError, match="xi"):
        dc.fit(old, date(2025, 1, 1), xi=-0.01)
    with pytest.raises(ValueError, match="xi"):
        dc.fit(old, date(2025, 1, 1), xi=float("nan"))
    with pytest.raises(ValueError, match="no matches strictly before"):
        dc.fit(old, date(2000, 1, 1))
