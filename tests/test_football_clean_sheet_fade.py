"""Tests for the clean-sheet-fade football strategy."""

from __future__ import annotations

from datetime import date, timedelta

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.form import football_clean_sheet_fade as fcs
from open_familyoffice.strategies.football.situational.football_season_start_reversion import (
    AWAY,
    HOME,
)

BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
PARAMS = {"min_clean": 2}
DAY = date(2024, 1, 20)


def _match(
    home: str,
    away: str,
    goals: tuple[int, int] | None = (1, 0),
    day: date = DAY,
    season: str = "2324",
    division: str = "P1",
) -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in BOOKS.items() for o, p in zip("HDA", q, strict=True)}
    h, a = (None, None) if goals is None else goals
    return betting.Match(division, season, day, home, away, h, a, odds)


def _ago(days: int) -> date:
    return DAY - timedelta(days=days)


def test_the_run_counts_clean_sheets_in_a_row_home_and_away() -> None:
    records = fcs.Records()
    records.read(
        [
            _match("Wall", "X", (1, 0), _ago(21)),
            _match("Y", "Wall", (0, 0), _ago(14)),
            _match("Z", "Wall", (0, 2), _ago(7)),
        ]
    )
    assert records.runs[("P1", "2324", "Wall")] == 3
    assert records.runs[("P1", "2324", "X")] == 0
    assert records.runs[("P1", "2324", "Y")] == 1
    assert records.runs[("P1", "2324", "Z")] == 0
    fixture = _match("Wall", "Y", None)
    assert records.clean(fixture, "Wall", 3)
    assert not records.clean(fixture, "Wall", 4)
    assert not records.clean(fixture, "Nobody", 1)
    assert not records.clean(_match("Wall", "Y", None, season="2425"), "Wall", 1)
    assert not records.clean(_match("Wall", "Y", None, division="F2"), "Wall", 1)


def test_a_goal_against_ends_the_run_even_in_a_win() -> None:
    records = fcs.Records()
    records.read(
        [
            _match("Won", "X", (1, 0), _ago(21)),
            _match("Won", "X", (4, 3), _ago(14)),
            _match("Away", "X", (0, 2), _ago(21)),
            _match("Away", "X", (1, 2), _ago(14)),
        ]
    )
    assert records.runs[("P1", "2324", "Won")] == 0
    assert records.runs[("P1", "2324", "Away")] == 0


def test_unplayed_matches_are_skipped_and_history_is_read_once() -> None:
    records = fcs.Records()
    half = betting.Match("P1", "2324", _ago(10), "Wall", "X", None, 0, {})
    history = [
        _match("Wall", "X", None, _ago(14)),
        half,
        _match("Wall", "X", (1, 0), _ago(7)),
    ]
    records.read(history)
    assert records.runs == {("P1", "2324", "Wall"): 1, ("P1", "2324", "X"): 0}
    assert records.seen == 3
    records.read(history)
    assert records.runs[("P1", "2324", "Wall")] == 1


def test_step_backs_the_opponent_of_the_only_team_with_a_run() -> None:
    history = [
        _match("Wall", "A", (0, 0), _ago(14)),
        _match("B", "Wall", (0, 2), _ago(7)),
        _match("Other", "C", (2, 0), _ago(14)),
        _match("Other", "D", (3, 0), _ago(7)),
    ]
    upcoming = [
        _match("A", "Wall", None),
        _match("Wall", "B", None),
        _match("Other", "Wall", None),
        _match("A", "B", None),
    ]
    forecasts, state = fcs.step(history, upcoming, PARAMS, None)
    assert [fc.bets for fc in forecasts] == [
        (betting.Bet(HOME, 1.0, "WH", 2.1),),
        (betting.Bet(AWAY, 1.0, "WH", 3.8),),
        (),
        (),
    ]
    assert state.seen == 4
    # With a longer least run, no team qualifies.
    forecasts, _ = fcs.step(history, upcoming, {"min_clean": 3}, state)
    assert [fc.bets for fc in forecasts] == [(), (), (), ()]


def test_step_reads_the_runs_from_its_state() -> None:
    state = fcs.Records()
    state.runs[("P1", "2324", "Wall")] = 2
    forecasts, records = fcs.step([], [_match("Wall", "A", None)], PARAMS, state)
    assert records is state
    assert [fc.bets for fc in forecasts] == [(betting.Bet(AWAY, 1.0, "WH", 3.8),)]
