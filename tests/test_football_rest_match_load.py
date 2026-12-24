"""Tests for the match-load football strategy."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.seasonal import football_rest_match_load as frl

Prices = tuple[float, float, float]
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
DAY = date(2024, 1, 15)


def _match(
    played: date,
    home: str = "Home",
    away: str = "Away",
    books: dict[str, Prices] = BOOKS,
    season: str = "2324",
) -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    return betting.Match("E2", season, played, home, away, None, None, odds)


@pytest.mark.parametrize(
    ("home_load", "away_load", "side"),
    [
        (2, 4, frl.HOME),
        (0, 5, frl.HOME),
        (4, 2, frl.AWAY),
        (6, 1, frl.AWAY),
        (3, 4, None),
        (2, 3, None),
        (4, 3, None),
        (4, 4, None),
        (2, 2, None),
        (None, 4, None),
        (4, None, None),
    ],
)
def test_the_light_side_needs_both_bounds(
    home_load: int | None, away_load: int | None, side: int | None
) -> None:
    assert frl.light_side(home_load, away_load, 2, 4) == side


def test_load_counts_matches_from_1_to_window_days_before() -> None:
    dates = [DAY - timedelta(days=n) for n in (15, 14, 7, 1, 0)]
    played = {("E2", "2324", "Home"): dates}
    match = _match(DAY)
    # 14, 7 and 1 days before count. 15 days is outside, and 0 is the match day itself.
    assert frl.load(played, match, "Home", 14) == 3
    assert frl.load(played, match, "Home", 13) == 2
    assert frl.load(played, match, "Away", 14) is None
    assert frl.load(played, _match(DAY, season="2425"), "Home", 14) is None
    old = {("E2", "2324", "Home"): [DAY - timedelta(days=30)]}
    assert frl.load(old, match, "Home", 14) == 0


def _history(team: str, days_before: list[int]) -> list[betting.Match]:
    return [_match(DAY - timedelta(days=n), team, f"Other{n}") for n in sorted(days_before)[::-1]]


def test_step_reads_new_history_only_and_bets_the_light_team() -> None:
    light = _history("Light", [30, 12, 5])
    heavy = _history("Heavy", [13, 10, 6, 3])
    history = sorted([*light, *heavy], key=lambda m: m.played)
    forecasts, state = frl.step(history[:3], [], {}, None)
    assert forecasts == []
    assert state[0] == 3
    upcoming = [_match(DAY, "Heavy", "Light")]
    forecasts, state = frl.step(history, upcoming, {}, state)
    assert state[0] == 7
    assert len(state[1][("E2", "2324", "Heavy")]) == 4
    assert len(state[1][("E2", "2324", "Light")]) == 3
    # The away team's match is counted too.
    assert state[1][("E2", "2324", "Other3")] == [DAY - timedelta(days=3)]
    assert [fc.bets for fc in forecasts] == [(betting.Bet(frl.AWAY, 1.0, "WH", 3.8),)]
    # With a shorter window, the heavy team has 3 matches, too few.
    forecasts, _ = frl.step(history, upcoming, {"window_days": 12}, None)
    assert [fc.bets for fc in forecasts] == [()]
    # With a tighter bound on the light team, its 2 matches are too many.
    forecasts, _ = frl.step(history, upcoming, {"light_max": 1}, None)
    assert [fc.bets for fc in forecasts] == [()]
    forecasts, _ = frl.step(history, upcoming, {"heavy_min": 5}, None)
    assert [fc.bets for fc in forecasts] == [()]


def test_the_home_light_team_is_backed_at_the_best_home_price() -> None:
    state = (
        0,
        {
            ("E2", "2324", "Home"): [DAY - timedelta(days=7)],
            ("E2", "2324", "Away"): [DAY - timedelta(days=n) for n in (11, 8, 4, 1)],
        },
    )
    forecasts, _ = frl.step([], [_match(DAY)], {}, state)
    assert [fc.bets for fc in forecasts] == [(betting.Bet(frl.HOME, 1.0, "WH", 2.1),)]


def test_a_fixture_with_no_bookmaker_is_not_forecast() -> None:
    only = {"Avg": (2.0, 3.4, 4.0), "BFE": (2.3, 3.7, 4.8)}
    forecasts, _ = frl.step([], [_match(DAY, books=only)], {}, None)
    assert forecasts == []
