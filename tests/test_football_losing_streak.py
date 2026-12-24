"""Tests for the losing-streak football strategy."""

from __future__ import annotations

from datetime import date, timedelta

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.form import football_losing_streak as fls
from open_familyoffice.strategies.football.situational.football_season_start_reversion import (
    AWAY,
    HOME,
)

Prices = tuple[float, float, float]
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
PARAMS = {"min_losses": 2}
DAY = date(2024, 1, 20)


def _match(
    home: str,
    away: str,
    goals: tuple[int, int] | None = (1, 0),
    day: date = DAY,
    season: str = "2324",
    division: str = "D2",
) -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in BOOKS.items() for o, p in zip("HDA", q, strict=True)}
    h, a = (None, None) if goals is None else goals
    return betting.Match(division, season, day, home, away, h, a, odds)


def _ago(days: int) -> date:
    return DAY - timedelta(days=days)


def test_the_streak_counts_losses_in_a_row_home_and_away() -> None:
    records = fls.Records()
    records.read(
        [
            _match("Slump", "X", (0, 1), _ago(21)),
            _match("Y", "Slump", (2, 0), _ago(14)),
            _match("Slump", "Z", (1, 3), _ago(7)),
        ]
    )
    assert records.streaks[("D2", "2324", "Slump")] == 3
    assert records.streaks[("D2", "2324", "X")] == 0
    assert records.streaks[("D2", "2324", "Y")] == 0
    fixture = _match("Slump", "Y", None)
    assert records.beaten(fixture, "Slump", 3)
    assert not records.beaten(fixture, "Slump", 4)
    assert not records.beaten(fixture, "Nobody", 1)
    assert not records.beaten(_match("Slump", "Y", None, season="2425"), "Slump", 1)


def test_a_draw_or_a_win_ends_the_streak() -> None:
    records = fls.Records()
    records.read(
        [
            _match("Drew", "X", (0, 1), _ago(21)),
            _match("Drew", "X", (1, 1), _ago(14)),
            _match("Away", "X", (1, 0), _ago(21)),
            _match("X", "Away", (2, 2), _ago(14)),
            _match("Won", "X", (0, 2), _ago(21)),
            _match("X", "Won", (0, 1), _ago(14)),
        ]
    )
    assert records.streaks[("D2", "2324", "Drew")] == 0
    assert records.streaks[("D2", "2324", "Won")] == 0
    assert records.streaks[("D2", "2324", "Away")] == 0


def test_unplayed_matches_are_skipped_and_history_is_read_once() -> None:
    records = fls.Records()
    half = betting.Match("D2", "2324", _ago(10), "Slump", "X", 0, None, {})
    history = [
        _match("Slump", "X", None, _ago(14)),
        half,
        _match("Slump", "X", (0, 1), _ago(7)),
    ]
    records.read(history)
    assert records.streaks == {("D2", "2324", "Slump"): 1, ("D2", "2324", "X"): 0}
    assert records.seen == 3
    records.read(history)
    assert records.streaks[("D2", "2324", "Slump")] == 1


def test_step_backs_the_only_team_on_a_streak() -> None:
    history = [
        _match("Slump", "A", (0, 1), _ago(14)),
        _match("B", "Slump", (2, 1), _ago(7)),
        _match("Other", "C", (0, 2), _ago(14)),
        _match("Other", "D", (0, 3), _ago(7)),
    ]
    upcoming = [
        _match("A", "Slump", None),
        _match("Slump", "B", None),
        _match("Other", "Slump", None),
        _match("A", "B", None),
    ]
    forecasts, state = fls.step(history, upcoming, PARAMS, None)
    assert [fc.bets for fc in forecasts] == [
        (betting.Bet(AWAY, 1.0, "WH", 3.8),),
        (betting.Bet(HOME, 1.0, "WH", 2.1),),
        (),
        (),
    ]
    assert state.seen == 4
    # With a longer least streak, no team qualifies.
    forecasts, _ = fls.step(history, upcoming, {"min_losses": 3}, state)
    assert [fc.bets for fc in forecasts] == [(), (), (), ()]


def test_step_reads_the_streaks_from_its_state() -> None:
    state = fls.Records()
    state.streaks[("D2", "2324", "Slump")] = 2
    forecasts, records = fls.step([], [_match("Slump", "A", None)], PARAMS, state)
    assert records is state
    assert [fc.bets for fc in forecasts] == [(betting.Bet(HOME, 1.0, "WH", 2.1),)]
