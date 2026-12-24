"""Tests for the football strategy that backs an underrated outcome clear of its noise."""

from __future__ import annotations

import math
from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football import football_outcome_bias_lower_edge as fle

PARAMS = {"window_days": 100, "refit_days": 10, "min_matches": 4, "z_score": 0.5}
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


def test_lower_edges_subtract_z_standard_errors() -> None:
    # HDDA at q = (0.5, 0.25, 0.25) gives the ratios 0.5, 2 and 1.
    # So r * q is 0.25, 0.5 and 0.25.
    matches = [(START, (0.5, 0.25, 0.25), o) for o in (0, 1, 1, 2)]
    edges = fle.lower_edges(matches, (0.5, 2.0, 1.0), 2.0)
    assert edges == pytest.approx(
        (0.5 - 2 * math.sqrt(0.75) / 2, 2.0 - 2 * 1.0 / 1, 1.0 - 2 * math.sqrt(0.75) / 1)
    )


def test_a_probability_above_one_has_no_variance() -> None:
    # r * q of the draw is 1.5, so its variance term is held at zero.
    edges = fle.lower_edges([(START, (0.25, 0.5, 0.25), 1)], (0.0, 3.0, 0.0), 1.96)
    assert edges[1] == pytest.approx(3.0)


def test_the_bet_needs_the_lower_edge_above_the_booksum() -> None:
    # The draw's ratio is 2 with a standard error of 1, and the away ratio equals the booksum.
    (fc,), _ = fle.step(_history("HDDA"), [_match(5)], PARAMS)
    assert fc.bets == (betting.Bet(1, 1.0, "B365", 4.0),)  # 2 - 0.5 = 1.5 > 1
    (fc,), _ = fle.step(_history("HDDA"), [_match(5)], {**PARAMS, "z_score": 1.96})
    assert fc.bets == ()  # 2 - 1.96 = 0.04 < 1
    assert fc.probs == pytest.approx((0.25, 0.5, 0.25))  # the forecast is the parent's
    assert fc.match_key == _match(5).key


def test_an_edge_equal_to_the_booksum_is_not_bet() -> None:
    # With no standard errors, the away edge is its ratio of 1, equal to the booksum of 1.
    (fc,), _ = fle.step(_history("HDDA"), [_match(5)], {**PARAMS, "z_score": 0.0})
    assert fc.bets == (betting.Bet(1, 1.0, "B365", 4.0),)


def test_no_forecast_without_ratios_or_prices() -> None:
    assert fle.step(_history("HDD"), [_match(5)], PARAMS)[0] == []
    upcoming = [_match(5, division="F2"), _match(5)]
    assert len(fle.step(_history("HDDA"), upcoming, PARAMS)[0]) == 1
    forecasts, _ = fle.step(_history("HDDA"), [_match(5, prices=None), _match(5)], PARAMS)
    assert len(forecasts) == 1


def test_the_edges_are_measured_once_for_each_fit() -> None:
    history = _history("HDDA")
    _, state = fle.step(history, [_match(4)], PARAMS)
    first = state.edges["D1"]
    assert first[0] == START + timedelta(days=4)
    history += _history("HHHH", first=5)
    _, state = fle.step(history, [_match(13)], PARAMS, state)
    assert state.edges["D1"] is first  # the ratios are held, so the edges are too
    forecasts, state = fle.step(history, [_match(14)], PARAMS, state)
    assert state.edges["D1"][0] == START + timedelta(days=14)
    assert state.edges["D1"][1] != first[1]
    # The home ratio is 1.25 with a standard error of 0.342, an edge of 1.079 above 1.
    assert forecasts[0].bets == (betting.Bet(0, 1.0, "B365", 2.0),)


def test_the_forecast_is_scaled_to_one() -> None:
    (fc,), _ = fle.step(_history("HDDA"), [_match(5, prices=(4.0, 2.0, 4.0))], PARAMS)
    # ratio * q is 0.125, 1 and 0.25, a total of 1.375.
    assert fc.probs == pytest.approx((1 / 11, 8 / 11, 2 / 11))
