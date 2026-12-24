"""Tests for the season-start goal-difference football strategy."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football import football_season_start_goal_difference as fsg

Prices = tuple[float, float, float]
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
START = date(2023, 8, 1)
PARAMS = {"window_days": 31, "min_gd_gap": 0.2, "unit_stake": 0.01}


def _match(
    home: str,
    away: str,
    goals: tuple[int, int] | None = (1, 0),
    season: str = "2324",
    division: str = "D2",
    day: date = START,
    books: dict[str, Prices] | None = None,
) -> betting.Match:
    quotes = BOOKS if books is None else books
    odds = {f"{b}.pre.{o}": p for b, q in quotes.items() for o, p in zip("HDA", q, strict=True)}
    h, a = (None, None) if goals is None else goals
    return betting.Match(division, season, day, home, away, h, a, odds)


# Season 2223 in D2, as (points per match, goal difference per match):
# Lucky (2.0, -1.0), Unlucky (1.0, +1.0), Top (3.0, +3.0) and Bottom (0.0, -3.0).
LAST = [
    _match("Lucky", "Unlucky", (1, 0), "2223"),
    _match("Lucky", "Unlucky", (1, 0), "2223"),
    _match("Unlucky", "Lucky", (5, 0), "2223"),
    _match("Top", "Bottom", (3, 0), "2223"),
]


def _records(history: list[betting.Match]) -> fsg.Records:
    records = fsg.Records()
    records.read(history)
    return records


def test_a_record_holds_goal_difference_per_match_the_season_before() -> None:
    records = _records([*LAST, _match("Top", "Bottom", None, "2223")])  # unplayed: no goals
    assert records.last_goal_difference("D2", "2324", "Lucky") == -1.0
    assert records.last_goal_difference("D2", "2324", "Unlucky") == 1.0
    assert records.last_goal_difference("D2", "2324", "Top") == 3.0
    assert records.last_goal_difference("D2", "2324", "Bottom") == -3.0
    assert records.last_goal_difference("D2", "2425", "Top") is None  # two seasons on
    assert records.last_goal_difference("D1", "2324", "Top") is None  # another division
    assert records.last_season("D2", "2324", "Lucky") == 2.0  # the parent's points


def test_an_unplayed_match_does_not_stop_the_reading() -> None:
    records = _records([_match("Top", "Bottom", None, "2223"), *LAST])
    assert records.last_goal_difference("D2", "2324", "Top") == 3.0


def test_a_match_with_one_score_missing_is_not_read() -> None:
    half = betting.Match("D2", "2223", START, "Top", "Bottom", 2, None, {})
    records = _records([half, *LAST])
    assert records.goals[("D2", "2223", "Top")] == [3]


def test_each_match_is_read_once_over_calls() -> None:
    records = _records(LAST[:2])
    records.read(LAST)
    assert records.goals[("D2", "2223", "Lucky")] == [1, 1, -5]
    assert records.seen == len(LAST)


@pytest.mark.parametrize(
    ("home", "away", "days", "bet"),
    [
        ("Lucky", "Unlucky", 0, betting.Bet(2, 1.0, "WH", 3.8)),  # away was unlucky
        ("Unlucky", "Lucky", 30, betting.Bet(0, 1.0, "WH", 2.1)),  # last day of the window
        ("Unlucky", "Lucky", 31, None),  # past the window
        ("Top", "Unlucky", 0, None),  # the records agree: Top is better on both
        ("Unlucky", "Bottom", 0, None),  # the records agree: Unlucky is better on both
        ("New", "Lucky", 0, None),  # New has no record
        ("Unlucky", "New", 0, None),  # New has no record
    ],
)
def test_last_seasons_unlucky_team_is_backed_in_the_first_month(
    home: str, away: str, days: int, bet: betting.Bet | None
) -> None:
    records = _records([*LAST, _match("X", "Y", day=START)])
    fixture = _match(home, away, None, day=START + timedelta(days=days))
    fc = fsg.forecast(fixture, records, 31, 0.2)
    assert fc is not None
    assert fc.bets == (() if bet is None else (bet,))
    assert fc.match_key == (fixture.played.isoformat(), home, away)


@pytest.mark.parametrize(("gap", "side"), [(2.0, 0), (2.01, None)])
def test_a_goal_difference_gap_equal_to_min_gd_gap_is_bet(gap: float, side: int | None) -> None:
    records = _records(LAST)
    assert fsg.unlucky(_match("Unlucky", "Lucky", None), records, gap) == side
    assert fsg.unlucky(_match("Lucky", "Unlucky", None), records, gap) == (
        None if side is None else 2
    )


def test_equal_points_are_not_bet() -> None:
    # Even and Odd both took 3 points; Even's goal difference is better.
    history = [_match("Even", "Odd", (4, 0), "2223"), _match("Odd", "Even", (1, 0), "2223")]
    records = _records(history)
    assert fsg.unlucky(_match("Even", "Odd", None), records, 0.2) is None
    assert fsg.unlucky(_match("Odd", "Even", None), records, 0.2) is None


def test_the_forecast_is_the_parents_mean_implied_probability() -> None:
    books = {"B365": (2.0, 4.0, 4.0), "WH": (2.5, 3.2, 4.0)}
    fc = fsg.forecast(_match("Lucky", "Unlucky", None, books=books), _records(LAST), 31, 0.2)
    assert fc is not None
    total = 0.45 + 0.28125 + 0.25
    assert fc.probs == pytest.approx((0.45 / total, 0.28125 / total, 0.25 / total))
    assert fc.bets == (betting.Bet(2, 1.0, "B365", 4.0),)


def test_summary_columns_and_the_exchange_are_ignored() -> None:
    books = {"Max": (9.0, 9.0, 9.0), "BFE": (9.0, 9.0, 9.0)}
    fixture = _match("Lucky", "Unlucky", None, books=books)
    assert fsg.forecast(fixture, _records(LAST), 31, 0.2) is None


def test_step_reads_history_once_and_forecasts_each_priced_fixture() -> None:
    history = [*LAST, _match("X", "Y", day=START)]
    upcoming = [
        _match("Unlucky", "Lucky", None, day=START + timedelta(days=7)),
        _match("Top", "Bottom", None, day=START + timedelta(days=7), books={}),
    ]
    forecasts, records = fsg.step(history, upcoming, PARAMS)
    assert [fc.match_key[1] for fc in forecasts] == ["Unlucky"]
    assert forecasts[0].bets == (betting.Bet(0, 1.0, "WH", 2.1),)
    assert records.seen == len(history)
    more = [*history, _match("Unlucky", "Lucky", (0, 2), day=START + timedelta(days=7))]
    again, same = fsg.step(more, [], PARAMS, records)
    assert again == []
    assert same is records
    assert records.goals[("D2", "2324", "Unlucky")] == [-2]
