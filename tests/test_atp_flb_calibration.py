"""Tests for the ATP strategy that bets on a quarterly favourite–longshot curve."""

from __future__ import annotations

import math
from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.data import atp
from open_familyoffice.strategies.tennis import atp_flb_calibration as flb

HOME, AWAY = 0, 2
MARCH, APRIL, MAY = date(2024, 3, 31), date(2024, 4, 1), date(2024, 5, 13)
FAIR = (1.25, 5.0)  # chances of 0.8 and 0.2, with no margin


def _match(day: date = MAY, won: bool | None = None, ended=atp.COMPLETED, sets=0, **books):
    odds = {f"{b}.pre.{s}": p for b, q in books.items() for s, p in zip("HA", q, strict=True)}
    goals = (None, None) if won is None else (int(won), int(not won))
    return betting.Match(
        "ATP", "2024", day, "Home", "Away", *goals, odds, ended=ended, full_sets=sets
    )


def _history(wins: int, losses: int, day: date = MARCH) -> list[betting.Match]:
    return [_match(day, True, PS=FAIR)] * wins + [_match(day, False, PS=FAIR)] * losses


def test_the_best_price_of_each_player_can_be_at_two_bookmakers():
    match = _match(PS=(1.9, 1.95), B365=(2.0, 1.8), LB=(1.8, 1.9))
    assert flb.best_prices(match) == (("B365", 2.0), ("PS", 1.95))


def test_prices_that_always_win_together_are_left_out():
    assert flb.best_prices(_match(PS=(2.0, 2.0))) == (("PS", 2.0), ("PS", 2.0))
    assert flb.best_prices(_match(PS=(2.0, 2.01))) is None


def test_a_match_with_no_named_bookmaker_has_no_best_price():
    assert flb.best_prices(_match(BFE=(1.9, 1.9), Max=(1.9, 1.9))) is None


def test_the_margin_is_taken_out_in_proportion():
    # 1 / 1.25 = 0.8 and 1 / 2.5 = 0.4, which sum to 1.2.
    assert flb.margin_free((("PS", 1.25), ("PS", 2.5))) == pytest.approx((2 / 3, 1 / 3))


def test_the_slope_is_the_gap_over_the_distance_from_even():
    """At q = 0.8, nine wins in ten are 0.1 above the price, at a distance of 0.3 from 0.5."""
    curve = flb.fit([(0.8, 1.0)] * 9 + [(0.8, 0.0)])
    assert curve.slope == pytest.approx(0.1 / 0.3)
    # The residuals are 0.1 nine times and -0.9 once, so their squares sum to 0.9.
    assert curve.error == pytest.approx(math.sqrt(0.9) / (10 * 0.3))
    assert curve.chance(0.8) == pytest.approx(0.9)
    assert curve.chance(0.2) == pytest.approx(0.1)


def test_the_fit_weights_a_match_by_the_variance_of_its_result():
    curve = flb.fit([(0.8, 1.0), (0.6, 0.0)])
    top = 0.16 * 0.3 * 0.2 + 0.24 * 0.1 * -0.6
    assert curve.slope == pytest.approx(top / (0.16 * 0.09 + 0.24 * 0.01))


def test_the_fit_is_the_same_from_either_player():
    pairs = [(0.8, 1.0), (0.7, 0.0), (0.4, 1.0), (0.1, 0.0)]
    mirrored = flb.fit([(1.0 - q, 1.0 - won) for q, won in pairs])
    curve = flb.fit(pairs)
    assert (mirrored.slope, mirrored.error) == pytest.approx((curve.slope, curve.error))


def test_the_lower_edge_is_lower_for_both_players():
    curve = flb.Curve(0.1, 0.05)
    assert curve.lower(0.8, 2.0) == pytest.approx(0.8 + 0.03 - 0.03)
    assert curve.lower(0.2, 2.0) == pytest.approx(0.2 - 0.03 - 0.03)


def test_a_bet_needs_the_lower_edge_above_the_price():
    match = _match(PS=(1.25, 4.8), B365=(1.24, 4.9))
    q = flb.margin_free((("PS", 1.25), ("B365", 4.9)))[0]
    slope = (0.8 - q) / (q - 0.5)  # the curve that puts the favourite exactly at his price
    assert flb.forecast(match, flb.Curve(slope - 0.001, 0.0), 1.96).bets == ()
    bets = flb.forecast(match, flb.Curve(slope + 0.001, 0.0), 1.96).bets
    assert bets == (betting.Bet(HOME, 1.0, "PS", 1.25),)
    assert flb.forecast(match, flb.Curve(slope + 0.001, 0.01), 1.96).bets == ()


def test_a_lower_edge_equal_to_the_price_gets_no_bet():
    assert flb.forecast(_match(PS=(2.0, 2.0)), flb.Curve(0.1, 0.0), 1.96).bets == ()


def test_a_negative_slope_backs_the_longshot():
    match = _match(PS=FAIR)
    assert flb.forecast(match, flb.Curve(-0.1, 0.0), 1.96).bets == (
        betting.Bet(AWAY, 1.0, "PS", 5.0),
    )


def test_the_forecast_is_the_chance_on_the_curve():
    fc = flb.forecast(_match(PS=FAIR), flb.Curve(0.1, 0.0), 1.96)
    assert fc.match_key == ("2024-05-13", "Home", "Away")
    assert fc.probs == pytest.approx((0.83, 0.0, 0.17))


def test_the_forecast_stays_between_0_and_1():
    curve = flb.Curve(1.0, 0.0)
    assert flb.forecast(_match(PS=FAIR), curve, 0).probs == pytest.approx((0.9999, 0, 0.0001))
    longshot = _match(PS=FAIR[::-1])
    assert flb.forecast(longshot, curve, 0).probs == pytest.approx((0.0001, 0, 0.9999))


def test_the_fit_leaves_out_matches_that_are_void_at_pinnacle():
    history = [
        _match(MARCH, True, PS=FAIR),
        _match(MARCH, True, atp.RETIRED, 0, PS=FAIR),
        _match(MARCH, True, atp.WALKOVER, PS=FAIR),
        _match(MARCH, True, PS=(2.0, 2.01)),
        _match(MARCH, True),
        _match(MARCH, False, atp.RETIRED, 1, PS=FAIR),
    ]
    state = flb.State()
    flb.read(state, history)
    assert state.pairs == [(pytest.approx(0.8), 1.0), (pytest.approx(0.8), 0.0)]
    flb.read(state, [*history, _match(MARCH, True, PS=FAIR)])
    assert (len(state.pairs), state.seen) == (3, 7)


def test_there_is_no_forecast_before_enough_matches():
    params = {"min_matches": 10, "z_score": 0.0}
    assert flb.step(_history(8, 1), [_match(PS=FAIR)], params)[0] == []
    [fc] = flb.step(_history(9, 1), [_match(PS=FAIR)], params)[0]
    assert fc.probs[0] == pytest.approx(0.9)
    assert fc.bets == (betting.Bet(HOME, 1.0, "PS", 1.25),)


def test_the_z_score_reaches_the_lower_edge():
    params = {"min_matches": 10, "z_score": 1.96}
    [fc] = flb.step(_history(9, 1), [_match(PS=FAIR)], params)[0]
    assert fc.bets == ()


def test_the_curve_holds_until_the_next_quarter():
    params = {"min_matches": 1, "z_score": 0.0}
    history = _history(9, 1)
    _, state = flb.step(history, [_match(APRIL, PS=FAIR)], params)
    history = history + _history(0, 10, APRIL)
    [fc], state = flb.step(history, [_match(MAY, PS=FAIR)], params, state)
    assert fc.probs[0] == pytest.approx(0.9)
    [fc], state = flb.step(history, [_match(date(2024, 7, 1), PS=FAIR)], params, state)
    assert fc.probs[0] == pytest.approx(0.45)


def test_a_date_with_no_fixture_reads_the_history_only():
    forecasts, state = flb.step(_history(9, 1), [], {"min_matches": 1, "z_score": 0.0})
    assert forecasts == []
    assert (state.seen, state.quarter, state.curve) == (10, None, None)


def test_a_fixture_without_prices_is_left_out():
    params = {"min_matches": 1, "z_score": 0.0}
    forecasts, _ = flb.step(_history(9, 1), [_match(), _match(PS=FAIR)], params)
    assert len(forecasts) == 1
