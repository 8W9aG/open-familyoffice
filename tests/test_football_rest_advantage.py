"""Tests for the rest-advantage football strategy."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational import football_rest_advantage as fra

Prices = tuple[float, float, float]
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}


def _match(
    played: date,
    home: str = "Home",
    away: str = "Away",
    books: dict[str, Prices] = BOOKS,
    season: str = "2324",
) -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    return betting.Match("D2", season, played, home, away, None, None, odds)


@pytest.mark.parametrize(
    ("home_rest", "away_rest", "side"),
    [
        (7, 4, fra.HOME),
        (14, 2, fra.HOME),
        (4, 7, fra.AWAY),
        (3, 14, fra.AWAY),
        (6, 3, None),
        (15, 3, None),
        (7, 5, None),
        (7, 7, None),
        (3, 3, None),
        (None, 3, None),
        (7, None, None),
    ],
)
def test_the_rested_side_needs_both_bounds(
    home_rest: int | None, away_rest: int | None, side: int | None
) -> None:
    assert fra.rested_side(home_rest, away_rest, 4, 7, 14) == side


def test_rest_counts_days_from_the_last_match_of_the_same_season() -> None:
    last = {("D2", "2324", "Home"): date(2024, 1, 1)}
    match = _match(date(2024, 1, 8))
    assert fra.rest(last, match, "Home") == 7
    assert fra.rest(last, match, "Away") is None
    assert fra.rest(last, _match(date(2024, 1, 8), season="2425"), "Home") is None


def test_the_rested_side_is_backed_at_the_best_book_for_that_side() -> None:
    # WH has the best home price and B365 the best away price.
    books = {"B365": (2.0, 3.4, 3.9), "WH": (2.1, 3.3, 3.8)}
    fc = fra.forecast(_match(date(2024, 1, 8), books=books), fra.AWAY)
    assert fc is not None
    assert fc.bets == (betting.Bet(fra.AWAY, 1.0, "B365", 3.9),)
    assert fc.match_key == ("2024-01-08", "Home", "Away")
    none = fra.forecast(_match(date(2024, 1, 8), books=books), None)
    assert none is not None
    assert fc.probs == none.probs
    assert none.match_key == fc.match_key
    home = fra.forecast(_match(date(2024, 1, 8), books=books), fra.HOME)
    assert home is not None
    assert home.bets == (betting.Bet(fra.HOME, 1.0, "WH", 2.1),)


def test_no_side_gives_the_forecast_with_no_bet() -> None:
    # B365: 1/2, 1/4, 1/4. WH: 0.4, 0.3125, 0.25. Means 0.45, 0.28125, 0.25.
    books = {"B365": (2.0, 4.0, 4.0), "WH": (2.5, 3.2, 4.0)}
    fc = fra.forecast(_match(date(2024, 1, 8), books=books), None)
    assert fc is not None
    total = 0.45 + 0.28125 + 0.25
    assert fc.probs == pytest.approx((0.45 / total, 0.28125 / total, 0.25 / total))
    assert fc.bets == ()


def test_a_fixture_with_no_bookmaker_is_not_forecast() -> None:
    only = {"Avg": (2.0, 3.4, 4.0), "BFE": (2.3, 3.7, 4.8)}
    assert fra.forecast(_match(date(2024, 1, 8), books=only), fra.HOME) is None
    _, state = fra.step([], [_match(date(2024, 1, 8), books=only)], {}, None)
    forecasts, _ = fra.step([], [_match(date(2024, 1, 8), books=only)], {}, state)
    assert forecasts == []


def test_step_reads_new_history_only_and_bets_the_rested_team() -> None:
    first = [
        _match(date(2024, 1, 1), "Rested", "X"),
        _match(date(2024, 1, 1), "Y", "Z"),
    ]
    forecasts, state = fra.step(first, [], {}, None)
    assert forecasts == []
    assert state[0] == 2
    second = [*first, _match(date(2024, 1, 5), "Tired", "Y")]
    upcoming = [_match(date(2024, 1, 8), "Tired", "Rested")]
    forecasts, state = fra.step(second, upcoming, {}, state)
    assert state[0] == 3
    assert state[1][("D2", "2324", "Tired")] == date(2024, 1, 5)
    assert state[1][("D2", "2324", "Y")] == date(2024, 1, 5)
    assert [fc.bets for fc in forecasts] == [(betting.Bet(fra.AWAY, 1.0, "WH", 3.8),)]
    # With a tighter bound on the tired team, 3 days of rest is too many.
    forecasts, _ = fra.step(second, upcoming, {"tired_max": 2}, None)
    assert [fc.bets for fc in forecasts] == [()]
    # With a wider bound on the rested team's least rest, 7 days is too few.
    forecasts, _ = fra.step(second, upcoming, {"rested_min": 8}, None)
    assert [fc.bets for fc in forecasts] == [()]
    forecasts, _ = fra.step(second, upcoming, {"rested_max": 6}, None)
    assert [fc.bets for fc in forecasts] == [()]


def test_step_reads_the_last_dates_from_its_state() -> None:
    state = (
        0,
        {("D2", "2324", "Home"): date(2024, 1, 1), ("D2", "2324", "Away"): date(2024, 1, 5)},
    )
    forecasts, _ = fra.step([], [_match(date(2024, 1, 8))], {}, state)
    assert [fc.bets for fc in forecasts] == [(betting.Bet(fra.HOME, 1.0, "WH", 2.1),)]
