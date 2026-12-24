"""Tests for the margin-free quadratic calibration pooled over football divisions."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.calibration import (
    football_flb_calibration_quadratic as quadratic,
)
from open_familyoffice.strategies.football.calibration import (
    football_flb_calibration_quadratic_pooled as mod,
)
from open_familyoffice.units import Strategy

DAY = date(2020, 1, 1)
NO_COV = ((0.0, 0.0, 0.0),) * 3
ODDS = (2.0, 4.0, 5.0)  # the booksum is 0.95


def _match(
    day: date,
    idx: int,
    odds: tuple[float, float, float] | None = ODDS,
    outcome: int | None = None,
    division: str = "E0",
) -> betting.Match:
    quotes = (
        {}
        if odds is None
        else {"B365.pre.H": odds[0], "B365.pre.D": odds[1], "B365.pre.A": odds[2]}
    )
    goals = {0: (1, 0), 1: (1, 1), 2: (0, 1)}.get(outcome, (None, None))
    return betting.Match(division, "2020-21", day, f"H{idx}", f"A{idx}", *goals, quotes)


def _history() -> list[betting.Match]:
    """Matches of two divisions, whose home favourites win more than their prices say."""
    prices = [(1.5, 4.5, 7.0), (2.0, 4.0, 5.0), (3.0, 3.4, 2.5)]
    return [
        _match(
            DAY + timedelta(days=k), k, prices[k % 3], (0, 0, 2, 0, 1)[k % 5], ("E0", "D1")[k % 2]
        )
        for k in range(30)
    ]


def test_the_harness_finds_the_rule_by_the_units_id() -> None:
    unit = Strategy(
        id="football-flb-calibration-quadratic-pooled",
        name="Pooled",
        description="Pooled test",
        horizon="quarterly",
        status="prelive",
        tickers=("E0",),
        datasets=("football-data",),
        benchmark="cash",
    )
    assert betting.step_for(unit) is mod.step


def test_read_pools_divisions_and_skips_matches_with_no_result_or_price() -> None:
    state = mod.State()
    history = [
        _match(DAY, 0, ODDS, 0, "E0"),
        _match(DAY, 1, None, 0, "E0"),
        _match(DAY, 2, ODDS, None, "E0"),
        _match(DAY, 3, ODDS, 2, "D1"),
    ]
    state.read(history)
    qh, qa = 0.5 / 0.95, 0.2 / 0.95
    assert state.pairs == [
        pytest.approx((qh, 1.0, qa, 0.0)),
        pytest.approx((qh, 0.0, qa, 1.0)),
    ]
    assert state.seen == 4
    # A longer history adds only its new match.
    state.read([*history, _match(DAY, 4, ODDS, 1, "I1")])
    assert len(state.pairs) == 3
    assert state.pairs[2] == pytest.approx((qh, 0.0, qa, 0.0))
    assert state.seen == 5


def test_refit_waits_for_the_least_matches_and_for_the_refit_days() -> None:
    state = mod.State()
    state.read(_history())
    assert state.refit(DAY, 31, 90) is None
    assert state.last_fit is None
    first = state.refit(DAY, 30, 90)
    assert first == quadratic.fit_curve(state.pairs)
    assert state.last_fit == DAY
    state.pairs.append((0.6, 0.0, 0.2, 1.0))
    assert state.refit(DAY + timedelta(days=89), 30, 90) is first
    assert state.last_fit == DAY
    later = DAY + timedelta(days=90)
    assert state.refit(later, 30, 90) == quadratic.fit_curve(state.pairs) != first
    assert state.last_fit == later


def test_a_singular_fit_gives_no_curve_and_is_tried_again_on_the_next_date() -> None:
    state = mod.State()
    state.read([_match(DAY, k, ODDS, k % 3) for k in range(3)])
    assert state.refit(DAY, 3, 90) is None
    assert state.last_fit == DAY
    state.read([*[_match(DAY, k, ODDS, k % 3) for k in range(3)], *_history()])
    assert state.refit(DAY + timedelta(days=1), 3, 90) is not None
    assert state.last_fit == DAY + timedelta(days=1)


def test_forecast_adds_the_edge_to_the_margin_free_probability() -> None:
    curve = mod.QuadraticCurve(beta=(0.01, 0.02, 0.04), cov=NO_COV)
    fc = mod.forecast(_match(DAY, 0), curve, 1.96)
    assert fc is not None
    qh, qa = 0.5 / 0.95, 0.2 / 0.95
    home = qh + 0.01 + 0.02 * qh + 0.04 * qh**2
    away = qa + 0.01 + 0.02 * qa + 0.04 * qa**2
    assert fc.probs == pytest.approx((home, 1.0 - home - away, away))
    assert fc.bets == (
        betting.Bet(0, 1.0, "B365", 2.0),
        betting.Bet(2, 1.0, "B365", 5.0),
    )


def test_forecast_bets_only_when_the_lower_edge_is_above_the_price() -> None:
    # The home side has q - p = 0.0263, and the away side 0.0105. The standard error is 0.01.
    curve = mod.QuadraticCurve(beta=(0.0, 0.0, 0.0), cov=((1e-4, 0.0, 0.0), *NO_COV[1:]))
    fc = mod.forecast(_match(DAY, 0), curve, 1.96)
    assert fc is not None
    assert [b.outcome for b in fc.bets] == [0]
    wide = mod.forecast(_match(DAY, 0), curve, 3.0)
    assert wide is not None
    assert wide.bets == ()
    # At a fair booksum of 1 and with no edge, the lower edge equals the price: no bet.
    fair = mod.forecast(
        _match(DAY, 0, (2.0, 4.0, 4.0)), mod.QuadraticCurve((0.0, 0.0, 0.0), NO_COV), 1.96
    )
    assert fair is not None
    assert fair.bets == ()


def test_forecast_keeps_each_probability_inside_the_floor() -> None:
    floor = mod.PROB_FLOOR
    high = mod.forecast(_match(DAY, 0), mod.QuadraticCurve((2.0, 0.0, 0.0), NO_COV), 1.96)
    assert high is not None
    total = 2.0 * (1.0 - floor) + floor
    assert high.probs == pytest.approx(
        ((1.0 - floor) / total, floor / total, (1.0 - floor) / total)
    )
    low = mod.forecast(_match(DAY, 0), mod.QuadraticCurve((-2.0, 0.0, 0.0), NO_COV), 1.96)
    assert low is not None
    assert low.probs == pytest.approx((floor, 1.0 - 2.0 * floor, floor))
    assert low.bets == ()


def test_forecast_needs_a_price() -> None:
    assert mod.forecast(_match(DAY, 0, None), mod.QuadraticCurve((0.0,) * 3, NO_COV), 1.96) is None


def test_step_reads_its_parameters_and_keeps_its_state() -> None:
    history = _history()
    today = DAY + timedelta(days=40)
    upcoming = [_match(today, 90, (1.5, 4.5, 7.0), None, "SP2"), _match(today, 91, None)]
    params = {"min_matches": 30, "refit_days": 10, "z_score": 0.0}
    none, state = mod.step(history, [], params)
    assert none == []
    assert (state.seen, state.last_fit) == (30, None)
    forecasts, same = mod.step(history, upcoming, params, state)
    assert same is state
    assert state.curve is not None
    # A division with no history of its own still gets the pooled curve.
    assert forecasts == [mod.forecast(upcoming[0], state.curve, 0.0)]
    assert forecasts[0].bets != ()
    held, _ = mod.step(history, upcoming, {**params, "z_score": 100.0}, state)
    assert held[0].bets == ()
    after = [_match(today + timedelta(days=10), 92)]
    mod.step(history, after, params, state)
    assert state.last_fit == today + timedelta(days=10)


def test_step_uses_the_familys_defaults() -> None:
    history = [
        _match(DAY, k, [(1.5, 4.5, 7.0), (2.0, 4.0, 5.0), (3.0, 3.4, 2.5)][k % 3], k % 2)
        for k in range(1000)
    ]
    short, _ = mod.step(history[1:], [_match(DAY, 2000)], {})
    assert short == []
    forecasts, state = mod.step(history, [_match(DAY, 2000)], {})
    assert state.curve is not None
    assert forecasts == [mod.forecast(_match(DAY, 2000), state.curve, 1.96)]
    mod.step(history, [_match(DAY + timedelta(days=89), 2001)], {}, state)
    assert state.last_fit == DAY
    mod.step(history, [_match(DAY + timedelta(days=90), 2002)], {}, state)
    assert state.last_fit == DAY + timedelta(days=90)
