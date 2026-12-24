"""Tests for the clean-sheet-follow football strategy."""

from __future__ import annotations

from datetime import date, timedelta

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.form import football_clean_sheet_follow as fcf
from open_familyoffice.strategies.football.form.football_clean_sheet_fade import Records
from open_familyoffice.strategies.football.situational.football_season_start_reversion import (
    AWAY,
    HOME,
)

BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
PARAMS = {"min_clean": 2}
DAY = date(2024, 1, 20)


def _match(home: str, away: str, goals: tuple[int, int] | None, day: date = DAY) -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in BOOKS.items() for o, p in zip("HDA", q, strict=True)}
    h, a = (None, None) if goals is None else goals
    return betting.Match("P1", "2324", day, home, away, h, a, odds)


def _ago(days: int) -> date:
    return DAY - timedelta(days=days)


def test_side_backs_the_only_team_with_a_run() -> None:
    records = Records()
    records.runs[("P1", "2324", "Wall")] = 2
    records.runs[("P1", "2324", "Also")] = 3
    assert fcf.side(_match("Wall", "A", None), records, 2) == HOME
    assert fcf.side(_match("A", "Wall", None), records, 2) == AWAY
    assert fcf.side(_match("Wall", "Also", None), records, 2) is None
    assert fcf.side(_match("A", "B", None), records, 2) is None
    assert fcf.side(_match("Wall", "Also", None), records, 3) == AWAY


def test_step_backs_the_team_with_the_run_at_the_best_price() -> None:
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
    forecasts, state = fcf.step(history, upcoming, PARAMS, None)
    assert [fc.bets for fc in forecasts] == [
        (betting.Bet(AWAY, 1.0, "WH", 3.8),),
        (betting.Bet(HOME, 1.0, "WH", 2.1),),
        (),
        (),
    ]
    assert state.seen == 4
    forecasts, records = fcf.step(history, upcoming, {"min_clean": 3}, state)
    assert records is state
    assert [fc.bets for fc in forecasts] == [(), (), (), ()]
