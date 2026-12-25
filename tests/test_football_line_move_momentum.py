"""Tests for the line-move momentum football strategy."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.pricing import football_line_move_momentum as flm

Prices = tuple[float, float, float]
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
PARAMS = {"window_days": 31, "min_matches": 2, "min_move": 0.02}


def _odds(books: dict[str, Prices], stage: str = "pre") -> dict[str, float]:
    return {f"{b}.{stage}.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}


def _played(
    played: date, home: str, away: str, pre: Prices, close: Prices | None, division: str = "E0"
) -> betting.Match:
    odds = _odds({"PS": pre})
    if close is not None:
        odds |= _odds({"PS": close}, "closing")
    return betting.Match(division, "2324", played, home, away, 1, 0, odds)


def _fixture(
    played: date, home: str = "Home", away: str = "Away", books: dict[str, Prices] = BOOKS
) -> betting.Match:
    return betting.Match("E0", "2324", played, home, away, None, None, _odds(books))


def test_scaled_takes_out_the_margin() -> None:
    probs = flm.scaled((2.0, 4.0, 4.0))
    assert probs == pytest.approx((0.5, 0.25, 0.25))
    uneven = flm.scaled((2.0, 3.2, 4.0))
    total = 0.5 + 0.3125 + 0.25
    assert uneven == pytest.approx((0.5 / total, 0.3125 / total, 0.25 / total))


def test_moves_are_closing_less_pre_closing_for_each_team() -> None:
    match = _played(date(2024, 1, 1), "H", "A", (2.0, 4.0, 4.0), (2.5, 4.0, 2.5))
    found = flm.moves(match)
    assert found is not None
    close = flm.scaled((2.5, 4.0, 2.5))
    assert found == pytest.approx((close[0] - 0.5, close[2] - 0.25))


def test_moves_need_both_stages() -> None:
    assert flm.moves(_played(date(2024, 1, 1), "H", "A", (2.0, 4.0, 4.0), None)) is None
    no_pre = betting.Match(
        "E0", "2324", date(2024, 1, 1), "H", "A", 1, 0, _odds({"PS": (2.0, 4.0, 4.0)}, "closing")
    )
    assert flm.moves(no_pre) is None


def test_momentum_reads_the_window_and_needs_enough_matches() -> None:
    shorten = ((2.0, 4.0, 4.0), (1.8, 4.0, 4.6))  # the home side shortens
    history = [
        _played(date(2023, 12, 1), "Team", "X", *shorten),  # 31 days before: out
        _played(date(2023, 12, 10), "Team", "Y", *shorten),
        _played(date(2023, 12, 20), "Z", "Team", (2.0, 4.0, 4.0), (2.0, 4.0, 4.0)),
        _played(date(2023, 12, 25), "Team", "W", (2.0, 4.0, 4.0), None),  # no closing odds
        _played(date(2023, 12, 26), "Team", "V", *shorten, division="E1"),  # other division
        _played(date(2024, 1, 1), "Team", "U", *shorten),  # same day: out
    ]
    found = flm.Moves()
    found.read(history)
    move = flm.moves(history[1])
    assert move is not None
    played = date(2024, 1, 1)
    assert found.momentum("E0", "Team", played, 31, 2) == pytest.approx(move[0] / 2)
    assert found.momentum("E0", "Team", played, 31, 3) is None
    assert found.momentum("E0", "Team", played, 32, 3) == pytest.approx(2 * move[0] / 3)
    assert found.momentum("E0", "Nobody", played, 31, 1) is None
    assert found.momentum("E1", "Team", played, 31, 1) == pytest.approx(move[0])
    # The match of the day before counts.
    assert found.momentum("E0", "Team", date(2024, 1, 2), 31, 3) == pytest.approx(move[0] * 2 / 3)


def test_read_adds_only_the_new_matches() -> None:
    first = _played(date(2023, 12, 10), "Team", "Y", (2.0, 4.0, 4.0), (1.8, 4.0, 4.6))
    second = _played(date(2023, 12, 20), "Team", "Z", (2.0, 4.0, 4.0), (1.8, 4.0, 4.6))
    found = flm.Moves()
    found.read([first])
    found.read([first, second])
    assert len(found.moves[("E0", "Team")]) == 2
    assert found.seen == 2


@pytest.mark.parametrize(
    ("home", "away", "backed"),
    [
        (0.02, None, flm.HOME),
        (0.05, 0.01, flm.HOME),
        (None, 0.02, flm.AWAY),
        (-0.03, 0.03, flm.AWAY),
        (0.03, 0.03, None),
        (0.019, 0.0, None),
        (None, None, None),
    ],
)
def test_side_backs_only_a_lone_team_over_the_bound(
    home: float | None, away: float | None, backed: int | None
) -> None:
    assert flm.side(home, away, 0.02) == backed


def test_forecast_bets_the_backed_side_at_the_best_book() -> None:
    books = {"B365": (2.0, 3.4, 3.9), "WH": (2.1, 3.3, 3.8)}
    away = flm.forecast(_fixture(date(2024, 1, 8), books=books), flm.AWAY)
    assert away is not None
    assert away.bets == (betting.Bet(flm.AWAY, 1.0, "B365", 3.9),)
    assert away.match_key == ("2024-01-08", "Home", "Away")
    home = flm.forecast(_fixture(date(2024, 1, 8), books=books), flm.HOME)
    assert home is not None
    assert home.bets == (betting.Bet(flm.HOME, 1.0, "WH", 2.1),)
    none = flm.forecast(_fixture(date(2024, 1, 8), books=books), None)
    assert none is not None
    assert none.bets == ()
    assert none.probs == away.probs


def test_forecast_is_the_mean_odds_scaled() -> None:
    books = {"B365": (2.0, 4.0, 4.0), "WH": (2.5, 3.2, 4.0)}
    fc = flm.forecast(_fixture(date(2024, 1, 8), books=books), None)
    assert fc is not None
    total = 0.45 + 0.28125 + 0.25
    assert fc.probs == pytest.approx((0.45 / total, 0.28125 / total, 0.25 / total))


def test_forecast_needs_a_bookmaker_with_all_prices() -> None:
    match = betting.Match("E0", "2324", date(2024, 1, 8), "Home", "Away", None, None, {})
    assert flm.forecast(match, flm.HOME) is None


def _shortening_history(team: str, days: tuple[date, ...]) -> list[betting.Match]:
    return [_played(d, team, f"X{i}", (2.0, 4.0, 4.0), (1.8, 4.0, 4.6)) for i, d in enumerate(days)]


def test_step_backs_the_team_with_momentum_and_keeps_state() -> None:
    history = _shortening_history("Home", (date(2024, 1, 1), date(2024, 1, 4)))
    fixture = _fixture(date(2024, 1, 8))
    forecasts, state = flm.step(history, [fixture], PARAMS)
    assert [fc.bets[0].outcome for fc in forecasts] == [flm.HOME]
    assert state.seen == 2
    again, same = flm.step(history, [fixture], PARAMS, state)
    assert same is state
    assert again == forecasts


def test_step_places_no_bet_once_pinnacle_is_stale() -> None:
    days = (date(2025, 7, 15), date(2025, 7, 18))
    history = _shortening_history("Home", days)
    fresh = _fixture(date(2025, 7, 22))
    stale = _fixture(flm.PINNACLE_STALE_FROM)
    forecasts, _ = flm.step(history, [fresh, stale], PARAMS)
    assert [fc.bets for fc in forecasts][0] != ()
    assert forecasts[1].bets == ()


def test_step_skips_a_fixture_with_no_prices() -> None:
    empty = betting.Match("E0", "2324", date(2024, 1, 8), "Home", "Away", None, None, {})
    forecasts, _ = flm.step([], [empty, _fixture(date(2024, 1, 8))], PARAMS)
    assert len(forecasts) == 1
    assert forecasts[0].bets == ()


def test_step_backs_the_away_team_and_not_both() -> None:
    # The away team's price shortened in two E0 matches; the home team's did not move.
    days = (date(2024, 1, 1), date(2024, 1, 4))
    away = _shortening_history("Away", days)
    flat = [
        _played(d, "Home", f"Y{i}", (2.0, 4.0, 4.0), (2.0, 4.0, 4.0)) for i, d in enumerate(days)
    ]
    fixture = _fixture(date(2024, 1, 8))
    forecasts, _ = flm.step([*away, *flat], [fixture], PARAMS)
    assert [fc.bets[0].outcome for fc in forecasts] == [flm.AWAY]
    both = [*away, *_shortening_history("Home", days)]
    forecasts, _ = flm.step(both, [fixture], PARAMS)
    assert forecasts[0].bets == ()
    # Moves in another division don't count for the away team.
    other = [
        _played(d, "Away", f"Z{i}", (2.0, 4.0, 4.0), (1.8, 4.0, 4.6), "E1")
        for i, d in enumerate(days)
    ]
    forecasts, _ = flm.step(other, [fixture], PARAMS)
    assert forecasts[0].bets == ()
