"""Tests for Constantinou and Fenton (2013) pi-ratings strategy."""

from __future__ import annotations

import math
from datetime import date, timedelta

import numpy as np
import pytest
from scipy.optimize import check_grad

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.pricing import football_pi_ratings as pi


def _match(
    day: date,
    home: str,
    away: str,
    hg: int | None,
    ag: int | None,
    odds: dict[str, float] | None = None,
    division: str = "E0",
) -> betting.Match:
    return betting.Match(division, "2324", day, home, away, hg, ag, odds or {})


def _odds(book: str, h: float, d: float, a: float) -> dict[str, float]:
    return {f"{book}.pre.H": h, f"{book}.pre.D": d, f"{book}.pre.A": a}


def test_params_reads_all_overrides_and_defaults() -> None:
    assert pi._params({}) == pi.Params()
    custom = pi._params(
        {
            "lambda_rate": 0.05,
            "gamma_rate": 0.6,
            "base": 8.0,
            "scale": 2.5,
            "min_matches": 12,
            "min_fit": 50,
            "refit_days": 14,
            "threshold": 0.08,
        }
    )
    assert custom == pi.Params(
        lambda_rate=0.05,
        gamma_rate=0.6,
        base=8.0,
        scale=2.5,
        min_matches=12,
        min_fit=50,
        refit_days=14,
        threshold=0.08,
    )


def test_expected_goal_diff_symmetry_and_values() -> None:
    assert pi.expected_goal_diff(0.0) == 0.0
    assert pi.expected_goal_diff(3.0, base=10.0, scale=3.0) == pytest.approx(9.0)
    assert pi.expected_goal_diff(-3.0, base=10.0, scale=3.0) == pytest.approx(-9.0)
    assert pi.expected_goal_diff(1.5, base=10.0, scale=3.0) == pytest.approx(math.sqrt(10.0) - 1.0)
    assert pi.expected_goal_diff(-1.5, base=10.0, scale=3.0) == pytest.approx(
        -(math.sqrt(10.0) - 1.0)
    )


def test_pi_rating_update_exact_values_and_zero_sum() -> None:
    cfg = pi.Params(lambda_rate=0.035, gamma_rate=0.7, base=10.0, scale=3.0, min_matches=1)
    div = pi.DivisionState()
    assert div.diff("UnknownH", "UnknownA") == 0.0
    # First match: Home beats Away 2-0 from (0, 0) ratings.
    div.update(_match(date(2024, 1, 1), "A", "B", 2, 0), cfg)
    psi = 3.0 * math.log10(3.0)
    delta = 0.035 * psi
    assert div.ratings["A"] == pytest.approx((delta, 0.7 * delta))
    assert div.ratings["B"] == pytest.approx((-0.7 * delta, -delta))
    assert div.played == {"A": 1, "B": 1}
    assert div.train_x == []  # neither team had min_matches=1 before match 1

    # Second match: Home loses 0-1 -> negative error, training sample recorded first!
    r_hh, r_ha = div.ratings["A"]
    r_ah, r_aa = div.ratings["B"]
    expected_diff = r_hh - r_aa
    pred = pi.expected_goal_diff(r_hh) - pi.expected_goal_diff(r_aa)
    div.update(_match(date(2024, 1, 8), "A", "B", 0, 1), cfg)
    assert div.train_x == [pytest.approx(expected_diff)]
    assert div.train_y == [2]  # away win
    psi2 = 3.0 * math.log10(1.0 + abs(-1.0 - pred))
    delta2 = -0.035 * psi2
    assert div.ratings["A"] == pytest.approx((r_hh + delta2, r_ha + 0.7 * delta2))
    assert div.ratings["B"] == pytest.approx((r_ah - 0.7 * delta2, r_aa - delta2))
    # Total sum of all home + away ratings stays strictly zero.
    total = sum(h + a for h, a in div.ratings.values())
    assert total == pytest.approx(0.0, abs=1e-12)

    # Third & fourth matches: 1-0 home win and 1-1 draw record outcomes 0 and 1.
    div.update(_match(date(2024, 1, 15), "A", "B", 1, 0), cfg)
    div.update(_match(date(2024, 1, 22), "A", "B", 1, 1), cfg)
    assert div.train_y == [2, 0, 1]

    # Non-default scale changes predicted goal difference for nonzero ratings.
    cfg_s2 = pi.Params(lambda_rate=0.035, gamma_rate=0.7, base=10.0, scale=2.0, min_matches=1)
    d_s3, d_s2 = pi.DivisionState(), pi.DivisionState()
    d_s3.ratings["A"] = d_s2.ratings["A"] = (1.5, 0.0)
    d_s3.ratings["B"] = d_s2.ratings["B"] = (0.0, 0.0)
    d_s3.update(_match(date(2024, 1, 1), "A", "B", 2, 0), cfg)
    d_s2.update(_match(date(2024, 1, 1), "A", "B", 2, 0), cfg_s2)
    assert d_s3.ratings["A"][0] != pytest.approx(d_s2.ratings["A"][0])

    # Zero error match leaves ratings unchanged.
    div_zero = pi.DivisionState()
    div_zero.update(_match(date(2024, 1, 1), "X", "Y", 1, 1), cfg)
    assert div_zero.ratings["X"] == (0.0, 0.0)
    assert div_zero.ratings["Y"] == (0.0, 0.0)

    # Unplayed match is ignored (both missing or one side missing).
    div_zero.update(_match(date(2024, 1, 2), "X", "Y", None, None), cfg)
    div_zero.update(_match(date(2024, 1, 3), "X", "Y", 1, None), cfg)
    div_zero.update(_match(date(2024, 1, 4), "X", "Y", None, 1), cfg)
    assert div_zero.played == {"X": 1, "Y": 1}
    assert div_zero.ready("NewHome", "X", 1) is False
    assert div_zero.ready("X", "NewAway", 1) is False
    assert div_zero.ready("X", "Y", 1) is True


def test_ordered_logit_gradient_and_probabilities() -> None:
    xs = np.array([-1.2, -0.5, 0.0, 0.3, 0.8, 1.5, -0.2, 0.6, 1.1])
    ys = np.array([2, 2, 1, 1, 0, 0, 1, 0, 0])
    theta0 = np.array([-0.6, 0.1, 1.2])
    err = check_grad(
        lambda t: pi._nll_and_grad(t, xs, ys)[0],
        lambda t: pi._nll_and_grad(t, xs, ys)[1],
        theta0,
    )
    assert err < 1e-6

    fitted = pi.fit_ordered_logit(xs.tolist(), ys.tolist())
    p_strong_home = pi.predict_probs(fitted, 1.5)
    p_even = pi.predict_probs(fitted, 0.0)
    p_strong_away = pi.predict_probs(fitted, -1.5)
    for probs in (p_strong_home, p_even, p_strong_away):
        assert sum(probs) == pytest.approx(1.0)
        assert all(p > 0.0 for p in probs)
    assert p_strong_home[0] > p_even[0] > p_strong_away[0]
    assert p_strong_away[2] > p_even[2] > p_strong_home[2]
    # Exact analytical check on predict_probs.
    p_exact = pi.predict_probs((-0.5, 0.0, 1.0), 0.0)
    s1 = 1.0 / (1.0 + math.exp(0.5))
    s2 = 1.0 / (1.0 + math.exp(-0.5))
    assert p_exact == pytest.approx((1.0 - s2, s2 - s1, s1))
    # Extreme diff triggers _EPS floor and verifies normalization divides by total (> 1).
    p_extreme = pi.predict_probs((-0.5, 0.0, 1.0), 100.0)
    assert p_extreme[2] < pi._EPS


def test_forecast_selects_best_book_single_outcome_and_excludes_stale_pinnacle() -> None:
    probs = (0.55, 0.25, 0.20)
    # Before 2025-07-23, Pinnacle (PS) is eligible and wins best price on Home (2.20).
    early = _match(
        date(2025, 7, 22),
        "A",
        "B",
        None,
        None,
        {**_odds("B365", 2.00, 3.40, 4.00), **_odds("PS", 2.20, 3.30, 3.80)},
    )
    fc = pi.forecast(early, probs, threshold=0.05)
    assert fc is not None
    assert fc.match_key == early.key
    assert fc.probs == probs
    assert fc.bets == (betting.Bet(0, 1.0, "PS", 2.20),)

    # Best price picks B365 when it beats lexicographically later PS.
    b365_best = _match(
        date(2025, 7, 22),
        "A",
        "B",
        None,
        None,
        {**_odds("B365", 2.40, 3.40, 4.00), **_odds("PS", 2.10, 3.30, 3.80)},
    )
    fc_b365 = pi.forecast(b365_best, probs, threshold=0.05)
    assert fc_b365 is not None
    assert fc_b365.bets == (betting.Bet(0, 1.0, "B365", 2.40),)

    # Exact binary boundary: edge == threshold (0.5 - 1/4 == 0.25) triggers bet.
    exact_edge = _match(date(2024, 5, 1), "A", "B", None, None, _odds("B365", 4.00, 4.00, 4.00))
    fc_exact = pi.forecast(exact_edge, (0.50, 0.25, 0.25), threshold=0.25)
    assert fc_exact is not None
    assert fc_exact.bets == (betting.Bet(0, 1.0, "B365", 4.00),)

    # On/after 2025-07-23, Pinnacle is excluded; B365 home edge is 0.55 - 0.50 = 0.05 (passes >=).
    stale = _match(
        date(2025, 7, 23),
        "A",
        "B",
        None,
        None,
        {**_odds("B365", 2.00, 3.40, 4.00), **_odds("PS", 2.60, 3.30, 3.80)},
    )
    fc_stale = pi.forecast(stale, probs, threshold=0.05)
    assert fc_stale is not None
    assert fc_stale.bets == (betting.Bet(0, 1.0, "B365", 2.00),)

    # When two outcomes beat threshold, only the strictly largest discrepancy is bet.
    two_edges = _match(
        date(2024, 5, 1),
        "A",
        "B",
        None,
        None,
        _odds("B365", 2.10, 4.00, 8.00),  # H edge=0.0738, A edge=0.075
    )
    fc_two = pi.forecast(two_edges, probs, threshold=0.05)
    assert fc_two is not None
    assert fc_two.bets == (betting.Bet(2, 1.0, "B365", 8.00),)

    # Tied edges keep the first qualifying outcome (strictly greater required to replace).
    tied_edges = _match(
        date(2024, 5, 1),
        "A",
        "B",
        None,
        None,
        _odds("B365", 2.00, 5.00, 10.00),  # H edge=0.05, D edge=0.05, A edge=0.10 -> A wins
    )
    fc_tie_a = pi.forecast(tied_edges, (0.55, 0.25, 0.20), threshold=0.05)
    assert fc_tie_a is not None
    assert fc_tie_a.bets == (betting.Bet(2, 1.0, "B365", 10.00),)
    tied_hd = _match(
        date(2024, 5, 1),
        "A",
        "B",
        None,
        None,
        _odds("B365", 2.00, 5.00, 5.00),  # H edge=0.05, D edge=0.05, A edge=0.00 -> H kept
    )
    fc_tie_h = pi.forecast(tied_hd, (0.55, 0.25, 0.20), threshold=0.05)
    assert fc_tie_h is not None
    assert fc_tie_h.bets == (betting.Bet(0, 1.0, "B365", 2.00),)

    # Below threshold -> forecast returned with no bets.
    no_edge = _match(date(2024, 5, 1), "A", "B", None, None, _odds("B365", 1.90, 3.50, 4.50))
    fc_none = pi.forecast(no_edge, probs, threshold=0.05)
    assert fc_none is not None
    assert fc_none.bets == ()

    # Only Avg/Max/BFE present -> None.
    uneligible = _match(
        date(2024, 5, 1),
        "A",
        "B",
        None,
        None,
        {**_odds("Avg", 2.50, 3.20, 3.00), **_odds("BFE", 2.60, 3.20, 3.00)},
    )
    assert pi.forecast(uneligible, probs, threshold=0.05) is None


def test_step_warmup_weekly_refit_and_replay() -> None:
    start = date(2023, 8, 1)
    history: list[betting.Match] = []
    # Build 24 synthetic matches across 4 teams with clear strength order.
    pairs = [("T1", "T4", 3, 0), ("T2", "T3", 1, 1), ("T4", "T1", 0, 2), ("T3", "T2", 1, 2)]
    for i in range(24):
        h, a, hg, ag = pairs[i % len(pairs)]
        day = start + timedelta(days=i * 3)
        history.append(_match(day, h, a, hg, ag, _odds("B365", 2.10, 3.30, 3.60)))

    params = {"min_matches": 2, "min_fit": 10, "refit_days": 7, "threshold": 0.05}
    # Before min_fit reached: no forecasts emitted.
    fcs_early, state = pi.step(history[:6], [history[6].blind()], params, None)
    assert fcs_early == []

    # Exact boundary len(train_x) == min_fit triggers fit.
    boundary = pi.DivisionState(
        ratings={"T1": (0.2, 0.1), "T4": (-0.1, -0.2)},
        played={"T1": 5, "T4": 5},
        train_x=[-0.5, 0.5, 0.0, -0.3, 0.4, 0.1, -0.2, 0.6, -0.4, 0.2],
        train_y=[2, 0, 1, 2, 0, 1, 2, 0, 2, 0],
    )
    pi._maybe_refit(boundary, start, pi.Params(min_fit=10, refit_days=7))
    assert boundary.theta is not None
    assert boundary.last_fit == start

    # After enough matches: fits once and emits forecast.
    d1 = start + timedelta(days=80)
    up1 = [_match(d1, "T1", "T4", None, None, _odds("B365", 2.50, 3.30, 3.50))]
    fcs1, state = pi.step(history, up1, params, state)
    assert len(fcs1) == 1
    assert fcs1[0].bets != ()
    div = state[1]["E0"]
    assert div.theta is not None
    assert fcs1[0].probs == pytest.approx(pi.predict_probs(div.theta, div.diff("T1", "T4")))
    assert div.last_fit == d1
    theta1 = div.theta

    # 3 days later (< refit_days=7): does NOT refit even with new history.
    extra = _match(d1, "T1", "T4", 0, 4, _odds("B365", 2.50, 3.30, 3.50))
    d2 = d1 + timedelta(days=3)
    up2 = [_match(d2, "T1", "T4", None, None, _odds("B365", 2.50, 3.30, 3.50))]
    fcs2, state = pi.step([*history, extra], up2, params, state)
    assert len(fcs2) == 1
    assert state[1]["E0"].last_fit == d1
    assert state[1]["E0"].theta == theta1

    # 7 days after d1 (== refit_days): refits, and skips fixtures lacking eligible odds.
    d3 = d1 + timedelta(days=7)
    up3 = [
        _match(d3, "T1", "T4", None, None, _odds("B365", 2.50, 3.30, 3.50)),
        _match(d3, "T2", "T3", None, None, _odds("Avg", 2.50, 3.30, 3.50)),
    ]
    fcs3, state = pi.step([*history, extra], up3, params, state)
    assert len(fcs3) == 1
    assert state[1]["E0"].last_fit == d3
    assert state[1]["E0"].theta != theta1

    # Full causal replay succeeds and passes the planted oracle probe.
    rep = betting.replay(history, pi.step, params)
    assert rep.oracle_caught is True
    assert len(rep.times) >= 2
