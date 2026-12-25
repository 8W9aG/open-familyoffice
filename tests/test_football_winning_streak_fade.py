"""Tests for the winning-streak fade football strategy."""

from __future__ import annotations

from datetime import date, timedelta

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.form import football_winning_streak_fade as fws
from open_familyoffice.strategies.football.situational.football_season_start_reversion import (
    AWAY,
    HOME,
)

BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
PARAMS = {"min_wins": 2}
DAY = date(2024, 1, 20)


def _match(
    home: str,
    away: str,
    goals: tuple[int, int] | None = (1, 0),
    day: date = DAY,
    season: str = "2324",
) -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in BOOKS.items() for o, p in zip("HDA", q, strict=True)}
    h, a = (None, None) if goals is None else goals
    return betting.Match("P1", season, day, home, away, h, a, odds)


def _ago(days: int) -> date:
    return DAY - timedelta(days=days)


def test_the_streak_counts_wins_in_a_row_home_and_away() -> None:
    records = fws.Records()
    records.read(
        [
            _match("Hot", "X", (1, 0), _ago(21)),
            _match("Y", "Hot", (0, 2), _ago(14)),
            _match("Hot", "Z", (3, 1), _ago(7)),
        ]
    )
    assert records.streaks[("P1", "2324", "Hot")] == 3
    assert records.streaks[("P1", "2324", "X")] == 0
    assert records.streaks[("P1", "2324", "Y")] == 0
    fixture = _match("Hot", "Y", None)
    assert records.on_streak(fixture, "Hot", 3)
    assert not records.on_streak(fixture, "Hot", 4)
    assert not records.on_streak(fixture, "Nobody", 1)
    assert not records.on_streak(_match("Hot", "Y", None, season="2425"), "Hot", 1)


def test_a_draw_or_a_loss_ends_the_streak() -> None:
    records = fws.Records()
    records.read(
        [
            _match("Drew", "X", (1, 0), _ago(21)),
            _match("Drew", "X", (1, 1), _ago(14)),
            _match("Lost", "X", (2, 0), _ago(21)),
            _match("X", "Lost", (1, 0), _ago(14)),
            _match("Y", "AwayDrew", (0, 1), _ago(21)),
            _match("Y", "AwayDrew", (2, 2), _ago(14)),
        ]
    )
    assert records.streaks[("P1", "2324", "Drew")] == 0
    assert records.streaks[("P1", "2324", "Lost")] == 0
    assert records.streaks[("P1", "2324", "AwayDrew")] == 0


def test_unplayed_matches_are_skipped_and_history_is_read_once() -> None:
    records = fws.Records()
    half = betting.Match("P1", "2324", _ago(10), "Hot", "X", 1, None, {})
    history = [_match("Hot", "X", None, _ago(14)), half, _match("Hot", "X", (1, 0), _ago(7))]
    records.read(history)
    assert records.streaks == {("P1", "2324", "Hot"): 1, ("P1", "2324", "X"): 0}
    assert records.seen == 3
    records.read(history)
    assert records.streaks[("P1", "2324", "Hot")] == 1


def test_step_backs_the_opponent_of_the_only_team_on_a_streak() -> None:
    history = [
        _match("Hot", "A", (1, 0), _ago(14)),
        _match("B", "Hot", (1, 2), _ago(7)),
        _match("Other", "C", (2, 0), _ago(14)),
        _match("D", "Other", (0, 3), _ago(7)),
    ]
    upcoming = [
        _match("A", "Hot", None),
        _match("Hot", "B", None),
        _match("Other", "Hot", None),
        _match("A", "B", None),
    ]
    forecasts, state = fws.step(history, upcoming, PARAMS, None)
    assert [fc.bets for fc in forecasts] == [
        (betting.Bet(HOME, 1.0, "WH", 2.1),),
        (betting.Bet(AWAY, 1.0, "WH", 3.8),),
        (),
        (),
    ]
    assert state.seen == 4
    # With a longer least streak, no team qualifies.
    forecasts, _ = fws.step(history, upcoming, {"min_wins": 3}, state)
    assert [fc.bets for fc in forecasts] == [(), (), (), ()]


def test_step_reads_the_streaks_from_its_state_and_skips_unpriced_fixtures() -> None:
    state = fws.Records()
    state.streaks[("P1", "2324", "Hot")] = 2
    bare = betting.Match("P1", "2324", DAY, "Hot", "C", None, None, {})
    forecasts, records = fws.step([], [_match("Hot", "A", None), bare], PARAMS, state)
    assert records is state
    assert [fc.bets for fc in forecasts] == [(betting.Bet(AWAY, 1.0, "WH", 3.8),)]


def test_step_finds_the_module_by_the_strategy_id() -> None:
    class _Unit:
        id = "football-winning-streak-fade"

    assert betting.step_for(_Unit()) is fws.step  # type: ignore[arg-type]
