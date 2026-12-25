"""Tests for the line-move fade football strategy."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.pricing import football_line_move_fade as fade
from open_familyoffice.strategies.football.pricing import football_line_move_momentum as flm
from open_familyoffice.strategies.football.pricing.football_favourites_pinnacle_value import (
    PINNACLE_STALE_FROM,
)

Prices = tuple[float, float, float]
PARAMS = {"window_days": 31, "min_matches": 2, "min_move": 0.02}
DRIFT = ((2.0, 4.0, 4.0), (2.3, 4.0, 3.4))  # the home side's price lengthens
# Pinnacle's odds of 3 on each outcome have no margin, so 3 is the fair price of each side.
BOOKS = {"PS": (3.0, 3.0, 3.0), "B365": (3.1, 2.9, 3.05), "WH": (3.05, 2.9, 3.2)}
DAYS = (date(2024, 1, 1), date(2024, 1, 4))
PLAYED = date(2024, 1, 8)


def _odds(books: dict[str, Prices], stage: str = "pre") -> dict[str, float]:
    return {f"{b}.{stage}.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}


def _fixture(books: dict[str, Prices], played: date = PLAYED) -> betting.Match:
    return betting.Match("E0", "2324", played, "Home", "Away", None, None, _odds(books))


def _drifting(team: str, days: tuple[date, ...] = DAYS) -> list[betting.Match]:
    odds = _odds({"PS": DRIFT[0]}) | _odds({"PS": DRIFT[1]}, "closing")
    return [
        betting.Match("E0", "2324", d, team, f"{team}{i}", 1, 0, odds) for i, d in enumerate(days)
    ]


@pytest.mark.parametrize(
    ("drifting", "backed"), [(fade.HOME, fade.AWAY), (fade.AWAY, fade.HOME), (None, None)]
)
def test_opponent_is_the_other_side(drifting: int | None, backed: int | None) -> None:
    assert fade.opponent(drifting) == backed


def test_value_bet_takes_the_best_soft_price_above_fair() -> None:
    match = _fixture(BOOKS)
    assert fade.value_bet(match, fade.HOME) == betting.Bet(fade.HOME, 1.0, "B365", 3.1)
    assert fade.value_bet(match, fade.AWAY) == betting.Bet(fade.AWAY, 1.0, "WH", 3.2)


@pytest.mark.parametrize(
    "books",
    [
        {"PS": (4.0, 2.0, 4.0), "B365": (4.0, 2.0, 4.0)},  # at the fair price, not above it
        {"PS": (4.0, 2.0, 4.0), "B365": (3.9, 2.0, 3.9)},  # below it
        {"PS": (3.0, 3.0, 3.0)},  # Pinnacle's own price is not a soft one
        {"B365": (3.1, 2.9, 3.2)},  # no fair price
    ],
)
def test_value_bet_is_none_without_a_soft_price_above_fair(books: dict[str, Prices]) -> None:
    assert fade.value_bet(_fixture(books), fade.HOME) is None
    assert fade.value_bet(_fixture(books), fade.AWAY) is None


def test_step_backs_the_opponent_and_keeps_state() -> None:
    fixture = _fixture(BOOKS)
    history = _drifting("Home")
    forecasts, state = fade.step(history, [fixture], PARAMS)
    base = flm.forecast(fixture, None)
    assert base is not None
    assert forecasts == [
        betting.Forecast(fixture.key, base.probs, (betting.Bet(fade.AWAY, 1.0, "WH", 3.2),))
    ]
    assert state.seen == 2
    again, same = fade.step(history, [fixture], PARAMS, state)
    assert same is state
    assert again == forecasts
    forecasts, _ = fade.step(_drifting("Away"), [fixture], PARAMS)
    assert [b.outcome for b in forecasts[0].bets] == [fade.HOME]


def test_step_places_no_bet_without_a_lone_drifting_team_or_value() -> None:
    fixture = _fixture(BOOKS)
    both = [*_drifting("Home"), *_drifting("Away")]
    for history in (both, _drifting("Home", DAYS[:1]), []):
        forecasts, _ = fade.step(history, [fixture], PARAMS)
        assert [fc.bets for fc in forecasts] == [()]
    dear = _fixture({"PS": (3.0, 3.0, 3.0), "B365": (2.9, 2.9, 2.9)})
    forecasts, _ = fade.step(_drifting("Home"), [dear], PARAMS)
    assert [fc.bets for fc in forecasts] == [()]


def test_step_places_no_bet_once_pinnacle_is_stale() -> None:
    history = _drifting("Home", (date(2025, 7, 15), date(2025, 7, 18)))
    fixtures = [_fixture(BOOKS, date(2025, 7, 22)), _fixture(BOOKS, PINNACLE_STALE_FROM)]
    forecasts, _ = fade.step(history, fixtures, PARAMS)
    assert [len(fc.bets) for fc in forecasts] == [1, 0]


def test_step_skips_a_fixture_with_no_prices() -> None:
    forecasts, _ = fade.step([], [_fixture({}), _fixture(BOOKS)], PARAMS)
    assert [fc.bets for fc in forecasts] == [()]
