"""Tests for the consecutive-draw streak football strategy."""

from __future__ import annotations

from datetime import date, timedelta

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.form import football_draw_streak as fds
from open_familyoffice.strategies.football.situational.football_season_start_reversion import DRAW

BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
PARAMS = {"min_draws": 2}
DAY = date(2024, 1, 20)


def _match(
    home: str,
    away: str,
    goals: tuple[int, int] | None = (1, 0),
    day: date = DAY,
    season: str = "2324",
    division: str = "T1",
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


def test_draw_streak_counts_consecutive_draws_and_resets_on_result() -> None:
    records = fds.Records()
    records.read(
        [
            _match("Tied", "X", (1, 1), _ago(21)),
            _match("Y", "Tied", (0, 0), _ago(14)),
            _match("Tied", "Z", (2, 2), _ago(7)),
            _match("Reset", "W", (1, 1), _ago(14)),
            _match("Reset", "V", (2, 1), _ago(7)),
        ]
    )
    assert records.streaks[("T1", "2324", "Tied")] == 3
    assert records.streaks[("T1", "2324", "X")] == 1
    assert records.streaks[("T1", "2324", "Y")] == 1
    assert records.streaks[("T1", "2324", "Z")] == 1
    assert records.streaks[("T1", "2324", "Reset")] == 0
    assert records.streaks[("T1", "2324", "V")] == 0

    assert records.on_draw_streak(_match("Tied", "Reset", None), 3)
    assert records.on_draw_streak(_match("Reset", "Tied", None), 3)
    assert not records.on_draw_streak(_match("Tied", "Reset", None), 4)
    assert not records.on_draw_streak(_match("Reset", "Nobody", None), 1)
    assert not records.on_draw_streak(_match("Tied", "Reset", None, season="2425"), 1)
    assert not records.on_draw_streak(_match("Tied", "Reset", None, division="N1"), 1)


def test_unplayed_matches_are_skipped_and_history_is_read_once() -> None:
    records = fds.Records()
    half_home = betting.Match("T1", "2324", _ago(14), "A", "B", None, 1, {})
    half_away = betting.Match("T1", "2324", _ago(10), "A", "B", 1, None, {})
    history = [
        _match("A", "B", (0, 0), _ago(21)),
        half_home,
        half_away,
        _match("A", "B", (1, 1), _ago(7)),
    ]
    records.read(history)
    assert records.streaks == {("T1", "2324", "A"): 2, ("T1", "2324", "B"): 2}
    assert records.seen == 4
    records.read(history)
    assert records.streaks[("T1", "2324", "A")] == 2


def test_step_backs_draw_when_either_or_both_teams_are_on_streak() -> None:
    history = [
        _match("HomeTied", "A", (1, 1), _ago(14)),
        _match("B", "HomeTied", (0, 0), _ago(7)),
        _match("AwayTied", "C", (2, 2), _ago(14)),
        _match("D", "AwayTied", (1, 1), _ago(7)),
        _match("Fresh", "Other", (2, 0), _ago(7)),
    ]
    upcoming = [
        _match("HomeTied", "Fresh", None),
        _match("Fresh", "AwayTied", None),
        _match("HomeTied", "AwayTied", None),
        _match("Fresh", "Other", None),
        _match("HomeTied", "Fresh", None, priced=False),
    ]
    forecasts, state = fds.step(history, upcoming, PARAMS, None)
    assert len(forecasts) == 4
    assert [fc.bets for fc in forecasts] == [
        (betting.Bet(DRAW, 1.0, "B365", 3.4),),
        (betting.Bet(DRAW, 1.0, "B365", 3.4),),
        (betting.Bet(DRAW, 1.0, "B365", 3.4),),
        (),
    ]
    assert state.seen == 5
    forecasts, _ = fds.step(history, upcoming, {"min_draws": 3}, state)
    assert [fc.bets for fc in forecasts] == [(), (), (), ()]


def test_step_reuses_state_without_rereading_empty_history() -> None:
    state = fds.Records()
    state.streaks[("T1", "2324", "Tied")] = 2
    forecasts, records = fds.step([], [_match("Tied", "A", None)], PARAMS, state)
    assert records is state
    assert [fc.bets for fc in forecasts] == [(betting.Bet(DRAW, 1.0, "B365", 3.4),)]
