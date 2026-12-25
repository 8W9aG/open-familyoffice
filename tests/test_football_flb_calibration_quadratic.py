"""Tests for quadratic football favourite–longshot calibration."""

from __future__ import annotations

from datetime import date, timedelta

import numpy as np
import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.calibration import (
    football_flb_calibration_quadratic as mod,
)
from open_familyoffice.units import Strategy


def _match(
    day: date,
    idx: int,
    odds: tuple[float, float, float] | None,
    outcome: int | None,
    book: str = "Max",
) -> betting.Match:
    quotes = (
        {}
        if odds is None
        else {f"{book}.pre.H": odds[0], f"{book}.pre.D": odds[1], f"{book}.pre.A": odds[2]}
    )
    goals = {0: (1, 0), 1: (1, 1), 2: (0, 1)}.get(outcome, (None, None))
    return betting.Match("E0", "2020-21", day, f"H{idx}", f"A{idx}", goals[0], goals[1], quotes)


def test_step_for_discovers_quadratic_module() -> None:
    unit = Strategy(
        id="football-flb-calibration-quadratic",
        name="Quadratic",
        description="Quadratic test",
        horizon="quarterly",
        status="prelive",
        tickers=("E0",),
        datasets=("football-data",),
        benchmark="cash",
    )
    assert betting.step_for(unit) is mod.step


def test_fit_curve_empty_and_rank_deficient() -> None:
    assert mod.fit_curve(()) is None
    # Two distinct probabilities cannot identify three quadratic parameters.
    collinear = [(0.4, 1.0, 0.2, 0.0), (0.4, 0.0, 0.2, 1.0)]
    assert mod.fit_curve(collinear) is None


def test_fit_curve_matches_manual_wls_and_clustered_covariance() -> None:
    pairs = [
        (0.20, 0.0, 0.55, 1.0),
        (0.35, 1.0, 0.40, 0.0),
        (0.50, 1.0, 0.25, 0.0),
        (0.65, 1.0, 0.15, 0.0),
        (0.75, 0.0, 0.12, 0.0),
        (0.45, 0.0, 0.30, 1.0),
    ]
    curve = mod.fit_curve(pairs)
    assert curve is not None

    # Independently build stacked X, W, y-p and match-clustered sandwich covariance.
    x_rows: list[list[float]] = []
    w_vals: list[float] = []
    err_vals: list[float] = []
    for ph, yh, pa, ya in pairs:
        for p, y in ((ph, yh), (pa, ya)):
            x_rows.append([1.0, p, p * p])
            w_vals.append(p * (1.0 - p))
            err_vals.append(y - p)
    x_mat = np.array(x_rows)
    w_mat = np.diag(w_vals)
    err_vec = np.array(err_vals)
    inv_h = np.linalg.inv(x_mat.T @ w_mat @ x_mat)
    expected_beta = inv_h @ (x_mat.T @ w_mat @ err_vec)
    resid = err_vec - x_mat @ expected_beta
    meat = np.zeros((3, 3))
    for i in range(len(pairs)):
        g_match = w_vals[2 * i] * resid[2 * i] * x_mat[2 * i] + (
            w_vals[2 * i + 1] * resid[2 * i + 1] * x_mat[2 * i + 1]
        )
        meat += np.outer(g_match, g_match)
    expected_cov = inv_h @ meat @ inv_h

    assert curve.beta == pytest.approx(tuple(expected_beta), rel=1e-12, abs=1e-12)
    for i in range(3):
        assert curve.cov[i] == pytest.approx(tuple(expected_cov[i]), rel=1e-12, abs=1e-12)

    edge, se = mod.eval_curve(curve, 0.5)
    x_eval = np.array([1.0, 0.5, 0.25])
    assert edge == pytest.approx(float(x_eval @ expected_beta), rel=1e-12)
    assert se == pytest.approx(float(np.sqrt(x_eval @ expected_cov @ x_eval)), rel=1e-12)


def test_eval_curve_clamps_negative_variance() -> None:
    bad = mod.QuadraticCurve(beta=(0.1, -0.2, 0.3), cov=((-1e-9, 0.0, 0.0),) * 3)
    edge, se = mod.eval_curve(bad, 0.5)
    assert edge == pytest.approx(0.1 - 0.1 + 0.075)
    assert se == 0.0


def test_step_warmup_refit_bets_clipping_and_missing_odds() -> None:
    start = date(2020, 1, 1)
    # Construct history with a sharp positive hump at p=0.5 and negative errors at 0.2 and 0.8.
    history: list[betting.Match] = []
    for k in range(30):
        day = start + timedelta(days=k)
        # Mid-range favourite wins reliably; longshot loses reliably.
        history.append(_match(day, k * 2, (2.0, 3.5, 5.0), 0))
        # Heavy favourite loses half the time while mid-range underdog wins.
        history.append(_match(day, k * 2 + 1, (1.25, 5.0, 2.0), 2 if k % 2 == 0 else 1))

    # Warmup: below min_matches returns no forecasts and caches pairs; empty params use defaults.
    fc_def, st_def = mod.step(history, [_match(date(2020, 3, 1), 1, (2.0, 3.5, 5.0), None)], {})
    assert fc_def == []
    assert st_def.seen == len(history)
    assert len(st_def.pairs) == len(history)
    assert st_def.curve is None

    # Singular history at refit returns [] and preserves seen and last_fit.
    singular_hist = [
        _match(start, 0, (2.5, 3.2, 5.0), 0),
        _match(start + timedelta(days=1), 1, (2.5, 3.2, 5.0), 2),
    ]
    fc_sing, state_sing = mod.step(
        singular_hist,
        [_match(date(2020, 2, 1), 9, (2.0, 3.5, 5.0), None)],
        {"min_matches": 2},
    )
    assert fc_sing == []
    assert state_sing.curve is None
    assert state_sing.seen == 2
    assert state_sing.last_fit == date(2020, 2, 1)

    # Active fit at exact boundary len(pairs) == min_matches, using default z_score.
    upcoming = [
        _match(date(2020, 3, 10), 100, (2.0, 3.5, 5.0), None),
        _match(date(2020, 3, 10), 101, None, None),
    ]
    params_active = {"bookmaker": "Max", "min_matches": len(history), "refit_days": 30}
    fc1, st1 = mod.step(history, upcoming, params_active)
    assert len(fc1) == 1
    assert st1.curve is not None
    assert st1.last_fit == date(2020, 3, 10)
    assert sum(fc1[0].probs) == pytest.approx(1.0)
    assert all(p > 0.0 for p in fc1[0].probs)
    # Home at odds 2.0 (p=0.5) has strong positive lower bound; Away at 5.0 (p=0.2) does not.
    assert [b.outcome for b in fc1[0].bets] == [0]
    assert fc1[0].bets[0].bookmaker == "Max"
    assert fc1[0].bets[0].odds == 2.0
    assert fc1[0].bets[0].stake == 1.0

    # Custom high z_score suppresses the bet (verifies params["z_score"] is read).
    fc_high_z, _ = mod.step(history, upcoming[:1], {**params_active, "z_score": 100.0})
    assert fc_high_z[0].bets == ()

    # Empty upcoming preserves prior curve, pairs, and last_fit.
    fc_empty, state_empty = mod.step(history, [], params_active, st1)
    assert fc_empty == []
    assert state_empty.seen == len(history)
    assert len(state_empty.pairs) == len(history)
    assert state_empty.last_fit == st1.last_fit

    # A prior singular state (curve=None, last_fit set) must refit even within refit_days.
    sing_day = date(2020, 3, 10)
    prior_none = mod._State(None, st1.pairs, st1.seen, sing_day)
    fc_recover, st_recover = mod.step(
        history,
        [_match(sing_day + timedelta(days=5), 105, (2.0, 3.5, 5.0), None)],
        params_active,
        prior_none,
    )
    assert len(fc_recover) == 1
    assert st_recover.curve is not None
    assert st_recover.last_fit == sing_day + timedelta(days=5)

    # Within custom refit_days (+29 days): reuses cached curve without refitting.
    next_day = date(2020, 3, 10) + timedelta(days=29)
    history_plus = history + [_match(date(2020, 4, 1), 200, (1.25, 5.0, 5.0), 2)]
    fc2, st2 = mod.step(
        history_plus,
        [_match(next_day, 102, (2.0, 3.5, 5.0), None)],
        params_active,
        st1,
    )
    assert len(fc2) == 1
    assert st2.curve == st1.curve
    assert st2.last_fit == date(2020, 3, 10)
    assert st2.seen == len(history_plus)

    # At custom refit_days (+30 days): refits curve and updates last_fit.
    refit_day = date(2020, 3, 10) + timedelta(days=30)
    fc3, st3 = mod.step(
        history_plus,
        [_match(refit_day, 103, (2.0, 3.5, 5.0), None)],
        params_active,
        st2,
    )
    assert len(fc3) == 1
    assert st3.last_fit == refit_day
    assert st3.curve != st2.curve


def test_match_forecast_exact_probs_clipping_and_z_band() -> None:
    # Exact unclipped probabilities and z-band rejection when edge > 0 but edge - z*se <= 0.
    mild = mod.QuadraticCurve(
        beta=(0.05, 0.0, 0.0),
        cov=((0.0025, 0.0, 0.0), (0.0, 0.0, 0.0), (0.0, 0.0, 0.0)),
    )
    fc_mild = mod._match_forecast(
        mild,
        _match(date(2020, 5, 1), 0, (2.5, 3.5, 4.0), None),
        "Max",
        1.96,
    )
    assert fc_mild is not None
    # ph=0.4 + 0.05 = 0.45, pa=0.25 + 0.05 = 0.30, cd = 1 - 0.45 - 0.30 = 0.25
    assert fc_mild.probs == pytest.approx((0.45, 0.25, 0.30), rel=1e-12)
    assert fc_mild.bets == ()

    # Extreme positive edge clips ch and ca to 1 - PROB_FLOOR and cd to PROB_FLOOR.
    extreme = mod.QuadraticCurve(beta=(2.0, 0.0, 0.0), cov=((0.0, 0.0, 0.0),) * 3)
    fc = mod._match_forecast(
        extreme,
        _match(date(2020, 5, 1), 1, (2.0, 3.5, 2.0), None),
        "Max",
        1.96,
    )
    assert fc is not None
    hi = 1.0 - mod.PROB_FLOOR
    total = hi + mod.PROB_FLOOR + hi
    assert fc.probs == pytest.approx((hi / total, mod.PROB_FLOOR / total, hi / total), rel=1e-12)
    assert [b.outcome for b in fc.bets] == [0, 2]
