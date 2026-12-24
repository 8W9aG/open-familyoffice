"""Tests for open_familyoffice.strategies.football.calibration.football_flb_calibration."""

from __future__ import annotations

import math
from datetime import date

import numpy as np
import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.calibration import football_flb_calibration as flb


def _match(
    day: date,
    home: str,
    away: str,
    hg: int | None,
    ag: int | None,
    odds_h: float | None = 2.0,
    odds_d: float | None = 3.5,
    odds_a: float | None = 4.0,
    book: str = "Max",
) -> betting.Match:
    """Build a synthetic match fixture with optional pre-match odds."""
    odds: dict[str, float] = {}
    if odds_h is not None and odds_d is not None and odds_a is not None:
        odds[f"{book}.pre.H"] = odds_h
        odds[f"{book}.pre.D"] = odds_d
        odds[f"{book}.pre.A"] = odds_a
    return betting.Match("E0", "2024", day, home, away, hg, ag, odds)


def test_fit_curve_matches_numpy_wls_and_match_clustered_sandwich() -> None:
    """fit_curve matches exact WLS estimates and match-clustered sandwich covariance."""
    pairs = [
        (0.60, 1.0, 0.20, 0.0),
        (0.55, 1.0, 0.25, 0.0),
        (0.30, 0.0, 0.45, 1.0),
        (0.40, 0.0, 0.35, 0.0),
        (0.70, 1.0, 0.15, 0.0),
        (0.25, 0.0, 0.50, 1.0),
    ]
    curve = flb.fit_curve(pairs)
    assert curve is not None

    # Compute exact WLS and match-clustered covariance using NumPy matrix algebra.
    xs, ys, ws = [], [], []
    for ph, yh, pa, ya in pairs:
        for p, y in ((ph, yh), (pa, ya)):
            xs.append([1.0, p])
            ys.append(y - p)
            ws.append(p * (1.0 - p))
    X = np.array(xs)
    e = np.array(ys)
    W = np.diag(ws)
    xwx_inv = np.linalg.inv(X.T @ W @ X)
    theta = xwx_inv @ (X.T @ W @ e)
    resid = e - X @ theta

    meat = np.zeros((2, 2))
    for i in range(len(pairs)):
        g = np.zeros(2)
        for j in (2 * i, 2 * i + 1):
            g += ws[j] * resid[j] * X[j]
        meat += np.outer(g, g)
    vcov = xwx_inv @ meat @ xwx_inv

    assert curve.alpha == pytest.approx(float(theta[0]), rel=1e-12)
    assert curve.beta == pytest.approx(float(theta[1]), rel=1e-12)
    assert curve.v00 == pytest.approx(float(vcov[0, 0]), rel=1e-12)
    assert curve.v01 == pytest.approx(float(vcov[0, 1]), rel=1e-12)
    assert curve.v11 == pytest.approx(float(vcov[1, 1]), rel=1e-12)


def test_fit_curve_returns_none_on_singular_or_empty_input() -> None:
    """fit_curve returns None when no pairs exist or all implied probabilities are equal."""
    assert flb.fit_curve([]) is None
    assert flb.fit_curve([(0.5, 1.0, 0.5, 0.0), (0.5, 0.0, 0.5, 1.0)]) is None


def test_match_forecast_probabilities_bets_and_clipping() -> None:
    """_match_forecast normalizes probabilities, clips extremes, and bets only above band."""
    # Positive slope so high-p home favourite clears the lower band while away does not.
    curve = flb.Curve(alpha=-0.05, beta=0.20, v00=0.0001, v01=-0.0001, v11=0.0004)
    m = _match(date(2024, 1, 10), "A", "B", None, None, odds_h=1.25, odds_d=6.0, odds_a=10.0)
    fc = flb._match_forecast(curve, m, "Max", 1.96)
    assert fc is not None
    assert fc.match_key == m.key
    exp_ch, exp_ca = 0.80 - 0.05 + 0.20 * 0.80, 0.10 - 0.05 + 0.20 * 0.10
    exp_cd = 1.0 - exp_ch - exp_ca
    assert fc.probs == pytest.approx((exp_ch, exp_cd, exp_ca))
    # Home p = 0.80 -> edge = -0.05 + 0.16 = 0.11; var = 0.0001 - 0.00016 + 0.000256 = 0.000196.
    # se = 0.014 -> lower = 0.11 - 1.96 * 0.014 = 0.08256 > 0 -> bet Home only.
    assert fc.bets == (betting.Bet(0, 1.0, "Max", 1.25),)

    # Away bet triggers when away probability is high and home is low.
    m_away = _match(date(2024, 1, 10), "C", "D", None, None, odds_h=10.0, odds_d=6.0, odds_a=1.25)
    fc_away = flb._match_forecast(curve, m_away, "Max", 1.96)
    assert fc_away is not None
    assert fc_away.bets == (betting.Bet(2, 1.0, "Max", 1.25),)

    # Exact boundary: edge == z_score * se must NOT bet, while slightly smaller z_score MUST bet.
    p_h = 0.5
    var_h = curve.v00 + 2.0 * p_h * curve.v01 + p_h * p_h * curve.v11
    z_exact = (curve.alpha + curve.beta * p_h) / math.sqrt(var_h)
    m_edge = _match(date(2024, 1, 10), "E", "F", None, None, odds_h=2.0, odds_d=3.5, odds_a=4.0)
    fc_edge = flb._match_forecast(curve, m_edge, "Max", z_exact)
    assert fc_edge is not None
    assert fc_edge.bets == ()
    fc_just_in = flb._match_forecast(curve, m_edge, "Max", z_exact - 1e-4)
    assert fc_just_in is not None
    assert fc_just_in.bets == (betting.Bet(0, 1.0, "Max", 2.0),)

    # Extreme curve values hit PROB_FLOOR / 1 - PROB_FLOOR and clamp negative variance to 0.
    extreme = flb.Curve(alpha=0.90, beta=0.50, v00=-1.0, v01=0.0, v11=0.0)
    fc_ext = flb._match_forecast(extreme, m, "Max", 1.96)
    assert fc_ext is not None
    ch = 1.0 - flb.PROB_FLOOR
    ca = 1.0 - flb.PROB_FLOOR
    cd = flb.PROB_FLOOR
    tot = ch + cd + ca
    assert fc_ext.probs == pytest.approx((ch / tot, cd / tot, ca / tot))
    assert len(fc_ext.bets) == 2

    # Very negative curve hits PROB_FLOOR on both home and away.
    low = flb.Curve(alpha=-2.0, beta=0.0, v00=0.0, v01=0.0, v11=0.0)
    fc_low = flb._match_forecast(low, m, "Max", 1.96)
    assert fc_low is not None
    ch_l = flb.PROB_FLOOR
    ca_l = flb.PROB_FLOOR
    cd_l = 1.0 - ch_l - ca_l
    assert fc_low.probs == pytest.approx((ch_l, cd_l, ca_l))
    assert fc_low.bets == ()

    # Missing odds returns None.
    m_missing = _match(date(2024, 1, 10), "G", "H", None, None, None, None, None)
    assert flb._match_forecast(curve, m_missing, "Max", 1.96) is None


def test_step_warmup_refit_cadence_caching_and_singular_guard() -> None:
    """Verify step respects min_matches, refit_days, incremental caching, and singular design."""
    history = [
        _match(date(2024, 1, 1), "A", "B", 2, 0, 1.5, 4.0, 6.0),
        _match(date(2024, 1, 2), "C", "D", None, None, 1.5, 4.0, 6.0),  # unplayed skipped
        _match(date(2024, 1, 3), "E", "F", 0, 1, None, None, None),  # missing odds skipped
        _match(date(2024, 1, 4), "G", "H", 1, 1, 2.2, 3.3, 3.4),
        _match(date(2024, 1, 5), "I", "J", 0, 2, 4.5, 3.6, 1.8),
        _match(date(2024, 1, 6), "K", "L", 3, 1, 1.3, 5.0, 9.0),
    ]
    upcoming = [
        _match(date(2024, 2, 1), "M", "N", None, None, 1.4, 4.5, 7.5),
        _match(date(2024, 2, 1), "O", "P", None, None, None, None, None),
    ]

    # Empty upcoming or below min_matches returns no forecasts and preserves state.
    fcs0, st0 = flb.step(history, [], {"min_matches": 4})
    assert fcs0 == []
    assert st0.seen == len(history)
    assert st0.pairs == (
        (1.0 / 1.5, 1.0, 1.0 / 6.0, 0.0),
        (1.0 / 2.2, 0.0, 1.0 / 3.4, 0.0),
        (1.0 / 4.5, 0.0, 1.0 / 1.8, 1.0),
        (1.0 / 1.3, 1.0, 1.0 / 9.0, 0.0),
    )
    assert st0.curve is None
    assert st0.last_fit is None

    fcs_short, st_short = flb.step(history, upcoming, {"min_matches": 5})
    assert fcs_short == []
    assert st_short.curve is None

    # Meeting min_matches triggers initial fit and emits only matches with Max odds.
    fcs1, st1 = flb.step(history, upcoming, {"min_matches": 4, "refit_days": 90}, st0)
    assert len(fcs1) == 1
    assert fcs1[0].match_key == upcoming[0].key
    assert st1.curve is not None
    assert st1.last_fit == date(2024, 2, 1)

    # Empty upcoming after a fit preserves last_fit and curve.
    fcs_empty, st_empty = flb.step(history, [], {"min_matches": 4, "refit_days": 90}, st1)
    assert fcs_empty == []
    assert st_empty.last_fit == date(2024, 2, 1)
    assert st_empty.curve == st1.curve

    # 89 days later (< refit_days) reuses cached curve without refitting even with new history.
    extra = _match(date(2024, 4, 1), "Q", "R", 2, 1, 1.6, 3.8, 5.5)
    upcoming_89 = [_match(date(2024, 4, 30), "S", "T", None, None, 1.4, 4.5, 7.5)]
    fcs2, st2 = flb.step([*history, extra], upcoming_89, {"min_matches": 4, "refit_days": 90}, st1)
    assert len(fcs2) == 1
    assert st2.curve == st1.curve
    assert st2.last_fit == date(2024, 2, 1)
    assert len(st2.pairs) == 5

    # 90 days later (== refit_days) triggers refit on all 5 pairs.
    upcoming_90 = [_match(date(2024, 5, 1), "U", "V", None, None, 1.4, 4.5, 7.5)]
    fcs3, st3 = flb.step([*history, extra], upcoming_90, {"min_matches": 4, "refit_days": 90}, st2)
    assert len(fcs3) == 1
    assert st3.last_fit == date(2024, 5, 1)
    assert st3.curve != st1.curve

    # Singular history returns no forecasts cleanly, then refits immediately once non-singular.
    singular = [
        _match(date(2024, 1, 1), "A", "B", 1, 0, 2.0, 3.5, 2.0),
        _match(date(2024, 1, 2), "C", "D", 0, 1, 2.0, 3.5, 2.0),
    ]
    fcs_sing, st_sing = flb.step(singular, upcoming, {"min_matches": 2, "refit_days": 90})
    assert fcs_sing == []
    assert st_sing.curve is None
    assert st_sing.last_fit == date(2024, 2, 1)

    next_day = [_match(date(2024, 2, 2), "W", "X", None, None, 1.4, 4.5, 7.5)]
    fcs_rec, st_rec = flb.step(
        [*singular, _match(date(2024, 1, 3), "Y", "Z", 2, 0, 1.3, 5.0, 9.0)],
        next_day,
        {"min_matches": 2, "refit_days": 90},
        st_sing,
    )
    assert len(fcs_rec) == 1
    assert st_rec.curve is not None
    assert st_rec.last_fit == date(2024, 2, 2)

    # Custom bookmaker and z_score parameters are respected.
    ps_hist = [
        _match(date(2024, 1, 1), "A", "B", 2, 0, 1.3, 5.0, 9.0, book="PS"),
        _match(date(2024, 1, 2), "C", "D", 2, 0, 1.4, 4.5, 8.0, book="PS"),
        _match(date(2024, 1, 3), "E", "F", 0, 2, 5.0, 3.6, 1.6, book="PS"),
        _match(date(2024, 1, 4), "G", "H", 0, 2, 6.0, 4.0, 1.5, book="PS"),
    ]
    ps_up = [_match(date(2024, 2, 1), "M", "N", None, None, 1.3, 5.0, 9.0, book="PS")]
    fcs_ps_lo, _ = flb.step(ps_hist, ps_up, {"bookmaker": "PS", "min_matches": 4, "z_score": 0.0})
    fcs_ps_hi, _ = flb.step(ps_hist, ps_up, {"bookmaker": "PS", "min_matches": 4, "z_score": 1e6})
    assert len(fcs_ps_lo) == 1 and len(fcs_ps_lo[0].bets) >= 1
    assert fcs_ps_lo[0].bets[0].bookmaker == "PS"
    assert len(fcs_ps_hi) == 1 and fcs_ps_hi[0].bets == ()

    # Default parameter check: default min_matches=1000 skips small history cleanly.
    fcs_def, st_def = flb.step(history, upcoming, {})
    assert fcs_def == []
    assert st_def.curve is None
