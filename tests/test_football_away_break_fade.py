"""Tests for the consecutive away-break football strategy."""

from __future__ import annotations

from datetime import date, timedelta

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.fixtures import football_away_break_fade as fabf
from open_familyoffice.strategies.football.situational.football_season_start_reversion import HOME

BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
PARAMS = {"min_away_run": 1}
DAY = date(2024, 1, 20)


def _match(
    home: str,
    away: str,
    goals: tuple[int, int] | None = (1, 0),
    day: date = DAY,
    season: str = "2324",
    division: str = "P1",
    priced: bool = True,
) -> betting.Match:
    odds = (
        {f"{b}.pre.{o}": p for b, q in BOOKS.items() for o, p in zip("HDA", q, strict=True)}
        if priced
        else {}
    )
    h, a = (None, None) if goals is None else goals
    return betting.Match(division, season, day, home, away, h, a, odds)


def _ago(days: int) -> date:
    return DAY - timedelta(days=days)


def test_away_run_counts_consecutive_away_matches_and_resets_at_home() -> None:
    records = fabf.Records()
    records.read(
        [
            _match("X", "Road", (1, 1), _ago(21)),
            _match("Y", "Road", (0, 2), _ago(14)),
            _match("Z", "Reset", (1, 0), _ago(14)),
            _match("Reset", "W", (2, 1), _ago(7)),
        ]
    )
    assert records.away_runs[("P1", "2324", "Road")] == 2
    assert records.away_runs[("P1", "2324", "Reset")] == 0
    assert records.away_runs[("P1", "2324", "W")] == 1
    assert records.away_runs[("P1", "2324", "X")] == 0

    fixture = _match("Home", "Road", None)
    assert records.on_away_break(fixture, 2)
    assert not records.on_away_break(fixture, 3)
    assert not records.on_away_break(_match("Home", "Reset", None), 1)
    assert not records.on_away_break(_match("Home", "Nobody", None), 1)
    assert not records.on_away_break(_match("Home", "Road", None, season="2425"), 1)
    assert not records.on_away_break(_match("Home", "Road", None, division="I1"), 1)


def test_unplayed_matches_are_skipped_and_history_is_read_once() -> None:
    records = fabf.Records()
    half_home = betting.Match("P1", "2324", _ago(14), "X", "Road", None, 1, {})
    half_away = betting.Match("P1", "2324", _ago(10), "X", "Road", 1, None, {})
    history = [
        half_home,
        half_away,
        _match("X", "Road", (2, 0), _ago(7)),
    ]
    records.read(history)
    assert records.away_runs == {("P1", "2324", "X"): 0, ("P1", "2324", "Road"): 1}
    assert records.seen == 3
    records.read(history)
    assert records.away_runs[("P1", "2324", "Road")] == 1


def test_step_backs_home_team_when_away_team_is_on_away_break() -> None:
    history = [
        _match("A", "Road", (1, 0), _ago(7)),
        _match("HomeLast", "B", (2, 1), _ago(7)),
    ]
    upcoming = [
        _match("C", "Road", None),
        _match("D", "HomeLast", None),
        _match("E", "Road", None, priced=False),
    ]
    forecasts, state = fabf.step(history, upcoming, PARAMS, None)
    assert len(forecasts) == 2
    assert [fc.bets for fc in forecasts] == [
        (betting.Bet(HOME, 1.0, "WH", 2.1),),
        (),
    ]
    assert state.seen == 2
    forecasts, _ = fabf.step(history, upcoming, {"min_away_run": 2}, state)
    assert [fc.bets for fc in forecasts] == [(), ()]


def test_step_reuses_state_without_rereading_empty_history() -> None:
    state = fabf.Records()
    state.away_runs[("P1", "2324", "Road")] = 1
    forecasts, records = fabf.step([], [_match("Home", "Road", None)], PARAMS, state)
    assert records is state
    assert [fc.bets for fc in forecasts] == [(betting.Bet(HOME, 1.0, "WH", 2.1),)]
