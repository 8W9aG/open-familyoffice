"""Tests for the line-move reversal football strategy."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.pricing import football_line_move_momentum as flm
from open_familyoffice.strategies.football.pricing import football_line_move_reversal as flr
from open_familyoffice.strategies.football.pricing.football_favourites_pinnacle_value import (
    PINNACLE_STALE_FROM,
)

Prices = tuple[float, float, float]
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
PARAMS = {"window_days": 31, "min_matches": 2, "min_move": 0.02}
DRIFT = ((2.0, 4.0, 4.0), (2.3, 4.0, 3.4))  # the home side's price lengthens


def _odds(books: dict[str, Prices], stage: str = "pre") -> dict[str, float]:
    return {f"{b}.{stage}.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}


def _played(
    played: date, home: str, away: str, pre: Prices, close: Prices, division: str = "E0"
) -> betting.Match:
    odds = _odds({"PS": pre}) | _odds({"PS": close}, "closing")
    return betting.Match(division, "2324", played, home, away, 1, 0, odds)


def _fixture(played: date) -> betting.Match:
    return betting.Match("E0", "2324", played, "Home", "Away", None, None, _odds(BOOKS))


def _drifting(team: str, days: tuple[date, ...], division: str = "E0") -> list[betting.Match]:
    return [_played(d, team, f"X{i}", *DRIFT, division) for i, d in enumerate(days)]


@pytest.mark.parametrize(
    ("home", "away", "backed"),
    [
        (-0.02, None, flr.HOME),
        (-0.05, 0.01, flr.HOME),
        (None, -0.02, flr.AWAY),
        (0.03, -0.03, flr.AWAY),
        (-0.03, -0.03, None),
        (-0.019, 0.0, None),
        (0.05, None, None),
        (None, None, None),
    ],
)
def test_side_backs_only_a_lone_team_under_the_bound(
    home: float | None, away: float | None, backed: int | None
) -> None:
    assert flr.side(home, away, 0.02) == backed


def test_step_backs_the_drifting_team_at_the_best_price_and_keeps_state() -> None:
    history = _drifting("Home", (date(2024, 1, 1), date(2024, 1, 4)))
    fixture = _fixture(date(2024, 1, 8))
    forecasts, state = flr.step(history, [fixture], PARAMS)
    assert [fc.bets for fc in forecasts] == [(betting.Bet(flr.HOME, 1.0, "WH", 2.1),)]
    assert forecasts[0] == flm.forecast(fixture, flr.HOME)
    assert state.seen == 2
    again, same = flr.step(history, [fixture], PARAMS, state)
    assert same is state
    assert again == forecasts


def test_step_backs_the_away_team_and_not_both_or_the_shortening_one() -> None:
    days = (date(2024, 1, 1), date(2024, 1, 4))
    fixture = _fixture(date(2024, 1, 8))
    # The away team is the home side of its drifting matches, so its own price lengthened.
    forecasts, _ = flr.step(_drifting("Away", days), [fixture], PARAMS)
    assert [fc.bets[0].outcome for fc in forecasts] == [flr.AWAY]
    both = [*_drifting("Away", days), *_drifting("Home", days)]
    forecasts, _ = flr.step(both, [fixture], PARAMS)
    assert forecasts[0].bets == ()
    # The away side of a drifting match shortened: that team is not backed.
    shortened = [_played(d, f"Y{i}", "Home", *DRIFT) for i, d in enumerate(days)]
    forecasts, _ = flr.step(shortened, [fixture], PARAMS)
    assert forecasts[0].bets == ()
    # One match is fewer than min_matches.
    forecasts, _ = flr.step(_drifting("Home", days[:1]), [fixture], PARAMS)
    assert forecasts[0].bets == ()


def test_step_places_no_bet_once_pinnacle_is_stale() -> None:
    history = _drifting("Home", (date(2025, 7, 15), date(2025, 7, 18)))
    fresh = _fixture(date(2025, 7, 22))
    stale = _fixture(PINNACLE_STALE_FROM)
    forecasts, _ = flr.step(history, [fresh, stale], PARAMS)
    assert forecasts[0].bets != ()
    assert forecasts[1].bets == ()


def test_step_skips_a_fixture_with_no_prices() -> None:
    empty = betting.Match("E0", "2324", date(2024, 1, 8), "Home", "Away", None, None, {})
    forecasts, _ = flr.step([], [empty, _fixture(date(2024, 1, 8))], PARAMS)
    assert len(forecasts) == 1
    assert forecasts[0].bets == ()
