"""Tests for the football strategy that fades the mid-priced side outside D1."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.calibration import football_mid_priced_fade as fmp


def _odds(books: dict[str, tuple[float, float, float]]) -> dict[str, float]:
    return {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}


def _fixture(home: str, books: dict[str, tuple[float, float, float]]) -> betting.Match:
    return betting.Match("E0", "2425", date(2024, 9, 1), home, "Away", None, None, _odds(books))


def test_step_dutches_the_other_two_outcomes_at_their_best_prices() -> None:
    # The home team is mid-priced (about 0.48); the draw's best price is at WH, the away's at B365.
    mid = _fixture("Mid", {"B365": (2.0, 3.4, 4.2), "WH": (2.05, 3.5, 4.0)})
    forecasts, state = fmp.step([], [mid], {"low": 0.4, "high": 0.6})
    assert state is None
    (fc,) = forecasts
    assert fc.match_key == mid.key
    assert 0.4 <= fc.probs[0] <= 0.6
    draw, away = fc.bets
    assert (draw.outcome, draw.bookmaker, draw.odds) == (1, "WH", 3.5)
    assert (away.outcome, away.bookmaker, away.odds) == (2, "B365", 4.2)
    assert draw.stake + away.stake == pytest.approx(1.0)
    assert draw.stake * draw.odds == pytest.approx(away.stake * away.odds)
    assert draw.stake == pytest.approx((1 / 3.5) / (1 / 3.5 + 1 / 4.2))


def test_step_fades_a_mid_priced_away_team_with_home_and_draw() -> None:
    away_mid = _fixture("Small", {"B365": (4.0, 3.5, 2.0)})
    (fc,), _ = fmp.step([], [away_mid], {})
    assert [b.outcome for b in fc.bets] == [0, 1]


@pytest.mark.parametrize(
    ("label", "prices"),
    [
        ("no outcome in the band", (1.25, 6.5, 12.0)),
        ("two outcomes in the band", (2.3, 7.0, 2.3)),
    ],
)
def test_step_places_no_bet_unless_exactly_one_outcome_is_mid_priced(label, prices) -> None:
    fixture = _fixture("X", {"B365": prices})
    (fc,), _ = fmp.step([], [fixture], {})
    assert fc.bets == (), label
    assert fc.match_key == fixture.key
    assert sum(fc.probs) == pytest.approx(1.0)


def test_the_band_includes_both_ends() -> None:
    fixture = _fixture("Edge", {"B365": (2.5, 2.5, 5.0)})
    (fc,), _ = fmp.step([], [fixture], {"low": 0.0, "high": 0.0})
    away = fc.probs[2]
    # A band of one point, the away team's own probability: both ends are that probability.
    (fc,), _ = fmp.step([], [fixture], {"low": away, "high": away})
    assert [b.outcome for b in fc.bets] == [0, 1]


def test_step_skips_a_fixture_without_three_prices() -> None:
    priced = _fixture("Priced", {"B365": (2.0, 3.4, 4.2)})
    bare = _fixture("Bare", {"Avg": (2.0, 3.4, 4.2)})  # a summary, not an individual book
    forecasts, _ = fmp.step([], [priced, bare], {})
    assert [fc.match_key for fc in forecasts] == [priced.key]


def test_step_finds_the_module_by_the_strategy_id() -> None:
    class _Unit:
        id = "football-mid-priced-fade"

    assert betting.step_for(_Unit()) is fmp.step  # type: ignore[arg-type]
