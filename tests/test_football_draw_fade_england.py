"""Tests for the football strategy that bets against the draw in E0, E1 and E2."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.calibration import football_draw_fade_england as fde


def _odds(books: dict[str, tuple[float, float, float]]) -> dict[str, float]:
    return {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}


def _fixture(home: str, books: dict[str, tuple[float, float, float]]) -> betting.Match:
    return betting.Match("E1", "2425", date(2024, 9, 1), home, "Away", None, None, _odds(books))


def test_step_dutches_home_and_away_at_their_best_prices() -> None:
    # The draw is about 0.28; the home team's best price is at WH, the away team's at B365.
    match = _fixture("Close", {"B365": (2.4, 3.3, 3.1), "WH": (2.5, 3.4, 2.9)})
    forecasts, state = fde.step([], [match], {"low": 0.2, "high": 0.4})
    assert state is None
    (fc,) = forecasts
    assert fc.match_key == match.key
    assert 0.2 <= fc.probs[1] <= 0.4
    home, away = fc.bets
    assert (home.outcome, home.bookmaker, home.odds) == (0, "WH", 2.5)
    assert (away.outcome, away.bookmaker, away.odds) == (2, "B365", 3.1)
    assert home.stake + away.stake == pytest.approx(1.0)
    assert home.stake * home.odds == pytest.approx(away.stake * away.odds)
    assert home.stake == pytest.approx((1 / 2.5) / (1 / 2.5 + 1 / 3.1))


@pytest.mark.parametrize(
    ("label", "prices"),
    [
        ("a draw under the band", (1.1, 12.0, 26.0)),
        ("a draw over the band", (4.0, 2.2, 4.0)),
    ],
)
def test_step_places_no_bet_with_the_draw_outside_the_band(label, prices) -> None:
    fixture = _fixture("X", {"B365": prices})
    (fc,), _ = fde.step([], [fixture], {})
    assert fc.bets == (), label
    assert fc.match_key == fixture.key
    assert sum(fc.probs) == pytest.approx(1.0)


def test_the_band_includes_both_ends() -> None:
    fixture = _fixture("Edge", {"B365": (2.5, 3.2, 3.0)})
    (fc,), _ = fde.step([], [fixture], {})
    draw = fc.probs[1]
    # A band of one point, the draw's own probability: both ends are that probability.
    (fc,), _ = fde.step([], [fixture], {"low": draw, "high": draw})
    assert [b.outcome for b in fc.bets] == [0, 2]


@pytest.mark.parametrize(
    ("label", "params"),
    [
        ("a floor above the draw", {"low": 0.35}),
        ("a ceiling under the draw", {"high": 0.25}),
    ],
)
def test_each_end_of_the_band_comes_from_its_parameter(label, params) -> None:
    fixture = _fixture("Edge", {"B365": (2.5, 3.2, 3.0)})  # a draw of about 0.30
    (fc,), _ = fde.step([], [fixture], {})
    assert len(fc.bets) == 2  # the default band holds the draw
    (fc,), _ = fde.step([], [fixture], params)
    assert fc.bets == (), label


def test_step_skips_a_fixture_without_three_prices() -> None:
    priced = _fixture("Priced", {"B365": (2.4, 3.3, 3.1)})
    bare = _fixture("Bare", {"Avg": (2.4, 3.3, 3.1)})  # a summary, not an individual book
    forecasts, _ = fde.step([], [priced, bare], {})
    assert [fc.match_key for fc in forecasts] == [priced.key]


def test_step_finds_the_module_by_the_strategy_id() -> None:
    class _Unit:
        id = "football-draw-fade-england"

    assert betting.step_for(_Unit()) is fde.step  # type: ignore[arg-type]
