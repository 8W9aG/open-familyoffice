"""Tests for the goal-drought football strategy."""

from __future__ import annotations

from datetime import date, timedelta

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.form import football_goal_drought as fgd
from open_familyoffice.strategies.football.situational.football_season_start_reversion import (
    AWAY,
    HOME,
)

BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
PARAMS = {"min_blanks": 2}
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


def test_the_drought_counts_blank_matches_in_a_row_home_and_away() -> None:
    records = fgd.Records()
    records.read(
        [
            _match("Dry", "X", (0, 1), _ago(21)),
            _match("Y", "Dry", (0, 0), _ago(14)),
            _match("Dry", "Z", (0, 3), _ago(7)),
        ]
    )
    assert records.droughts[("P1", "2324", "Dry")] == 3
    assert records.droughts[("P1", "2324", "X")] == 0
    assert records.droughts[("P1", "2324", "Y")] == 1
    assert records.droughts[("P1", "2324", "Z")] == 0
    fixture = _match("Dry", "Y", None)
    assert records.beaten(fixture, "Dry", 3)
    assert not records.beaten(fixture, "Dry", 4)
    assert not records.beaten(fixture, "Nobody", 1)
    assert not records.beaten(_match("Dry", "Y", None, season="2425"), "Dry", 1)
    assert not records.beaten(_match("Dry", "Y", None, division="F2"), "Dry", 1)


def test_a_goal_ends_the_drought_even_in_a_defeat() -> None:
    records = fgd.Records()
    records.read(
        [
            _match("Lost", "X", (0, 1), _ago(21)),
            _match("Lost", "X", (3, 4), _ago(14)),
            _match("X", "Away", (2, 0), _ago(21)),
            _match("X", "Away", (2, 1), _ago(14)),
        ]
    )
    assert records.droughts[("P1", "2324", "Lost")] == 0
    assert records.droughts[("P1", "2324", "Away")] == 0


def test_unplayed_matches_are_skipped_and_history_is_read_once() -> None:
    records = fgd.Records()
    half = betting.Match("P1", "2324", _ago(10), "Dry", "X", 0, None, {})
    history = [
        _match("Dry", "X", None, _ago(14)),
        half,
        _match("Dry", "X", (0, 1), _ago(7)),
    ]
    records.read(history)
    assert records.droughts == {("P1", "2324", "Dry"): 1, ("P1", "2324", "X"): 0}
    assert records.seen == 3
    records.read(history)
    assert records.droughts[("P1", "2324", "Dry")] == 1


def test_step_backs_the_only_team_in_a_drought() -> None:
    history = [
        _match("Dry", "A", (0, 0), _ago(14)),
        _match("B", "Dry", (2, 0), _ago(7)),
        _match("Other", "C", (0, 2), _ago(14)),
        _match("Other", "D", (0, 3), _ago(7)),
    ]
    upcoming = [
        _match("A", "Dry", None),
        _match("Dry", "B", None),
        _match("Other", "Dry", None),
        _match("A", "B", None),
    ]
    forecasts, state = fgd.step(history, upcoming, PARAMS, None)
    assert [fc.bets for fc in forecasts] == [
        (betting.Bet(AWAY, 1.0, "WH", 3.8),),
        (betting.Bet(HOME, 1.0, "WH", 2.1),),
        (),
        (),
    ]
    assert state.seen == 4
    # With a longer least drought, no team qualifies.
    forecasts, _ = fgd.step(history, upcoming, {"min_blanks": 3}, state)
    assert [fc.bets for fc in forecasts] == [(), (), (), ()]


def test_step_reads_the_droughts_from_its_state() -> None:
    state = fgd.Records()
    state.droughts[("P1", "2324", "Dry")] = 2
    forecasts, records = fgd.step([], [_match("Dry", "A", None)], PARAMS, state)
    assert records is state
    assert [fc.bets for fc in forecasts] == [(betting.Bet(HOME, 1.0, "WH", 2.1),)]
