"""Tests for the football strategy that backs a division's underrated outcome."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football import football_outcome_bias_persistence as fob

PARAMS = {"window_days": 100, "refit_days": 10, "min_matches": 4}
START = date(2024, 1, 1)
GOALS = {"H": (1, 0), "D": (0, 0), "A": (0, 1)}
FAIR = (2.0, 4.0, 4.0)  # a booksum of exactly 1


def _match(
    day: int,
    result: str | None = None,
    prices: tuple[float, float, float] | None = FAIR,
    division: str = "D1",
) -> betting.Match:
    goals = GOALS[result] if result else (None, None)
    odds = {f"B365.pre.{o}": p for o, p in zip("HDA", prices, strict=True)} if prices else {}
    played = START + timedelta(days=day)
    return betting.Match(division, "2324", played, "Home", "Away", *goals, odds)


def _history(results: str, first: int = 0) -> list[betting.Match]:
    return [_match(first + i, r) for i, r in enumerate(results)]


def test_margin_free_scales_the_three_prices_to_one() -> None:
    q, booksum = fob.margin_free([("a", 1.6), ("b", 3.2), ("c", 3.2)])
    assert booksum == pytest.approx(1.25)
    assert q == pytest.approx((0.5, 0.25, 0.25))


def test_ratios_bets_and_forecast() -> None:
    # 4 matches: q sums are 2, 1 and 1; the counts are 1, 2 and 1.
    forecasts, state = fob.step(_history("HDDA"), [_match(5)], PARAMS)
    assert state.divisions["D1"].ratios == pytest.approx((0.5, 2.0, 1.0))
    (fc,) = forecasts
    assert fc.match_key == _match(5).key
    assert fc.probs == pytest.approx((0.25, 0.5, 0.25))
    # The away ratio equals the booksum of 1, so only the draw is bet.
    assert fc.bets == (betting.Bet(1, 1.0, "B365", 4.0),)


def test_the_forecast_is_scaled_to_one() -> None:
    (fc,), _ = fob.step(_history("HDDA"), [_match(5, prices=(4.0, 2.0, 4.0))], PARAMS)
    # ratio * q is 0.125, 1 and 0.25, a total of 1.375.
    assert fc.probs == pytest.approx((1 / 11, 8 / 11, 2 / 11))


def test_a_margin_above_the_ratio_stops_the_bet() -> None:
    (fc,), _ = fob.step(_history("HDDA"), [_match(5, prices=(1.0 / 0.9, 2.0, 1.4))], PARAMS)
    assert fc.bets == ()  # the booksum is 2.11, above the draw's ratio of 2


def test_no_forecast_without_enough_matches_prices_or_a_known_division() -> None:
    assert fob.step(_history("HDD"), [_match(5)], PARAMS)[0] == []
    assert fob.step(_history("HDDA"), [_match(5, prices=None)], PARAMS)[0] == []
    assert fob.step(_history("HDDA"), [_match(5, division="F2")], PARAMS)[0] == []


def test_a_fixture_without_prices_or_division_does_not_stop_the_next() -> None:
    upcoming = [_match(5, division="F2"), _match(5, prices=None), _match(5)]
    forecasts, _ = fob.step(_history("HDDA"), upcoming, PARAMS)
    assert len(forecasts) == 1


def test_read_skips_unplayed_and_unpriced_matches_and_reads_each_once() -> None:
    history = [_match(0), _match(1, "H", prices=None), _match(2, "A")]
    state = fob.State()
    state.read(history)
    state.read([*history, _match(3, "D")])
    assert state.seen == 4
    assert [(d, o) for d, _, o in state.divisions["D1"].matches] == [
        (START + timedelta(days=2), 2),
        (START + timedelta(days=3), 1),
    ]


def test_the_ratios_are_held_until_refit_days() -> None:
    history = _history("HDDA")
    _, state = fob.step(history, [_match(4)], PARAMS)
    held = state.divisions["D1"].ratios
    history += _history("HHHH", first=5)
    _, state = fob.step(history, [_match(13)], PARAMS, state)
    assert state.divisions["D1"].ratios == held
    _, state = fob.step(history, [_match(14)], PARAMS, state)
    assert state.divisions["D1"].ratios == pytest.approx((1.25, 1.0, 0.5))
    assert state.divisions["D1"].last_fit == START + timedelta(days=14)


def test_the_window_keeps_its_first_day_and_drops_the_day_before() -> None:
    history = _history("HDDAA")
    _, state = fob.step(history, [_match(101)], PARAMS)  # the window starts on day 1
    assert state.divisions["D1"].ratios == pytest.approx((0.0, 2.0, 2.0))
    assert len(state.divisions["D1"].matches) == 4


def test_a_window_that_empties_drops_the_ratios_until_it_fills() -> None:
    history = _history("HDDA")
    _, state = fob.step(history, [_match(4)], PARAMS)
    forecasts, state = fob.step(history, [_match(300)], PARAMS, state)
    assert forecasts == []
    assert state.divisions["D1"].ratios is None
    assert state.divisions["D1"].last_fit is None
    history += _history("AAAA", first=300)
    forecasts, _ = fob.step(history, [_match(304)], PARAMS, state)
    assert forecasts[0].bets == (betting.Bet(2, 1.0, "B365", 4.0),)
