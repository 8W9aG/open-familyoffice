"""Tests for the leader fade in the run-in football strategy."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football import football_leader_fade_run_in as flf

Prices = tuple[float, float, float]
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
PARAMS = {"run_in": 0.75}
DAY = date(2024, 4, 6)


def _match(
    home: str,
    away: str,
    goals: tuple[int, int] | None = None,
    day: date = DAY,
    season: str = "2324",
    division: str = "E2",
    books: dict[str, Prices] | None = None,
) -> betting.Match:
    quotes = BOOKS if books is None else books
    odds = {f"{b}.pre.{o}": p for b, q in quotes.items() for o, p in zip("HDA", q, strict=True)}
    h, a = (None, None) if goals is None else goals
    return betting.Match(division, season, day, home, away, h, a, odds)


# Three teams, so 4 rounds, and the run-in starts at 3 matches played (0.75 * 4).
# After these, A has 7 points from 3 matches, C 4 from 2, B 0 from 3.
HISTORY = [
    _match("A", "B", (2, 0), DAY - timedelta(days=28)),
    _match("C", "A", (1, 1), DAY - timedelta(days=21)),
    _match("B", "C", (0, 1), DAY - timedelta(days=14)),
    _match("A", "B", (1, 0), DAY - timedelta(days=7)),
]


def _tables(history: list[betting.Match]) -> flf.Tables:
    tables = flf.Tables()
    tables.read(history)
    return tables


def test_the_table_counts_points_goal_difference_goals_and_matches() -> None:
    rows = _tables(HISTORY).rows[("E2", "2324")]
    assert rows == {"A": [7, 3, 4, 3], "B": [0, -4, 0, 3], "C": [4, 1, 2, 2]}


def test_an_unplayed_match_is_skipped_and_the_matches_after_it_are_read() -> None:
    half = _match("C", "B", (1, 0))
    half = betting.Match(half.division, half.season, half.played, "C", "B", 1, None, half.odds)
    tables = _tables([_match("C", "B", None), half, *HISTORY])
    assert tables.rows[("E2", "2324")]["C"] == [4, 1, 2, 2]


@pytest.mark.parametrize(
    ("history", "leader"),
    [
        # points first: P has 6 points and +2, R 4 points and +5
        ([_match("P", "Q", (1, 0)), _match("P", "Q", (1, 0)),
          _match("R", "S", (5, 0)), _match("R", "S", (0, 0))], "P"),
        # then goal difference: level on 3 points, X +3, Y +2
        ([_match("X", "Z", (3, 0)), _match("Y", "W", (2, 0))], "X"),
        # then goals scored: level on 3 points and +2, X scored 3, Y 2
        ([_match("X", "Z", (3, 1)), _match("Y", "W", (2, 0))], "X"),
        # two teams only: the winner leads
        ([_match("X", "Y", (1, 0))], "X"),
        # level on all three: no leader
        ([_match("X", "Y", (1, 1))], None),
        # no match in the season: no leader
        ([], None),
    ],
)  # fmt: skip
def test_the_leader_is_first_on_points_then_goal_difference_then_goals(
    history: list[betting.Match], leader: str | None
) -> None:
    assert _tables(history).leader("E2", "2324") == leader


def test_the_leader_is_read_in_its_own_division_and_season() -> None:
    tables = _tables(HISTORY)
    assert tables.leader("E2", "2223") is None
    assert tables.leader("F2", "2324") is None


@pytest.mark.parametrize(
    ("history", "home", "away", "side"),
    [
        (HISTORY, "C", "A", flf.HOME),  # the leader is away: back the home team
        (HISTORY, "A", "C", flf.AWAY),  # the leader is at home: back the away team
        (HISTORY, "B", "C", None),  # the leader doesn't play
        (HISTORY[:3], "A", "C", None),  # the leader has played 2 of 4 rounds: not yet the run-in
    ],
)
def test_it_backs_the_opponent_of_the_leader_in_its_run_in(
    history: list[betting.Match], home: str, away: str, side: int | None
) -> None:
    forecasts, _ = flf.step(history, [_match(home, away)], PARAMS)
    assert [b.outcome for b in forecasts[0].bets] == ([] if side is None else [side])


def test_the_run_in_parameter_sets_where_the_run_in_starts() -> None:
    forecasts, _ = flf.step(HISTORY, [_match("A", "C")], {"run_in": 0.8})
    assert forecasts[0].bets == ()
    forecasts, _ = flf.step(HISTORY[:3], [_match("A", "C")], {"run_in": 0.5})
    assert [b.outcome for b in forecasts[0].bets] == [flf.AWAY]


def test_a_fixture_of_another_season_is_not_bet() -> None:
    forecasts, _ = flf.step(HISTORY, [_match("A", "C", season="2425")], PARAMS)
    assert forecasts[0].bets == ()


def test_the_bet_is_one_unit_at_the_best_price() -> None:
    forecasts, _ = flf.step(HISTORY, [_match("A", "C")], PARAMS)
    (bet,) = forecasts[0].bets
    assert (bet.stake, bet.bookmaker, bet.odds) == (1.0, "WH", 3.8)


def test_a_fixture_with_no_prices_has_no_forecast() -> None:
    forecasts, _ = flf.step(HISTORY, [_match("A", "C", books={})], PARAMS)
    assert forecasts == []


def test_step_keeps_its_tables_across_dates() -> None:
    _, tables = flf.step(HISTORY[:2], [], PARAMS)
    forecasts, again = flf.step(HISTORY, [_match("C", "A")], PARAMS, tables)
    assert again is tables
    assert tables.seen == len(HISTORY)
    assert [b.outcome for b in forecasts[0].bets] == [flf.HOME]
