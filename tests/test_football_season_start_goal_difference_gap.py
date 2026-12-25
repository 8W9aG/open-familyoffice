"""Tests for the season-start goal-difference-gap football strategy."""

from __future__ import annotations

import math
from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football import football_season_start_goal_difference as fsg
from open_familyoffice.strategies.football import football_season_start_goal_difference_gap as gap
from open_familyoffice.strategies.football.situational import football_season_start_reversion as fss

Prices = tuple[float, float, float]
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
START = date(2023, 8, 1)
PARAMS = {"window_days": 31, "min_gd_gap": 0.5, "unit_stake": 0.01}


def _match(
    home: str,
    away: str,
    goals: tuple[int, int] | None = (1, 0),
    season: str = "2324",
    day: date = START,
    books: dict[str, Prices] | None = None,
) -> betting.Match:
    quotes = BOOKS if books is None else books
    odds = {f"{b}.pre.{o}": p for b, q in quotes.items() for o, p in zip("HDA", q, strict=True)}
    h, a = (None, None) if goals is None else goals
    return betting.Match("D2", season, day, home, away, h, a, odds)


# Season 2223 in D2, as (points per match, goal difference per match):
# Lucky (2.0, -1.0), Unlucky (1.0, +1.0), Top (3.0, +3.0) and Bottom (0.0, -3.0).
LAST = [
    _match("Lucky", "Unlucky", (1, 0), "2223"),
    _match("Lucky", "Unlucky", (1, 0), "2223"),
    _match("Unlucky", "Lucky", (5, 0), "2223"),
    _match("Top", "Bottom", (3, 0), "2223"),
]


def _records() -> fsg.Records:
    records = fsg.Records()
    records.read([*LAST, _match("X", "Y", day=START)])
    return records


@pytest.mark.parametrize(
    ("home", "away", "days", "bet"),
    [
        ("Lucky", "Unlucky", 0, betting.Bet(2, 1.0, "WH", 3.8)),  # away's goal difference
        ("Unlucky", "Lucky", 30, betting.Bet(0, 1.0, "WH", 2.1)),  # last day of the window
        ("Unlucky", "Lucky", 31, None),  # past the window
        ("Top", "Unlucky", 0, betting.Bet(0, 1.0, "WH", 2.1)),  # the records agree: bet too
        ("Bottom", "Lucky", 0, betting.Bet(2, 1.0, "WH", 3.8)),  # points are not read
        ("New", "Lucky", 0, None),  # New has no record
        ("Unlucky", "New", 0, None),  # New has no record
    ],
)
def test_last_seasons_better_goal_difference_is_backed_in_the_first_month(
    home: str, away: str, days: int, bet: betting.Bet | None
) -> None:
    fixture = _match(home, away, None, day=START + timedelta(days=days))
    fc = gap.forecast(fixture, _records(), 31, 0.5)
    plain = fss.forecast(fixture, _records(), 31, math.inf)
    assert fc is not None and plain is not None
    assert fc.bets == (() if bet is None else (bet,))
    assert fc.match_key == plain.match_key
    assert fc.probs == plain.probs


@pytest.mark.parametrize(("min_gd_gap", "side"), [(2.0, 0), (2.01, None)])
def test_a_goal_difference_gap_equal_to_min_gd_gap_is_bet(
    min_gd_gap: float, side: int | None
) -> None:
    records = _records()
    assert gap.stronger(_match("Unlucky", "Lucky", None), records, min_gd_gap) == side
    assert gap.stronger(_match("Lucky", "Unlucky", None), records, min_gd_gap) == (
        None if side is None else 2
    )


def test_the_bet_is_at_the_best_price_of_any_book_for_the_stronger_team() -> None:
    books = {"B365": (2.1, 3.4, 3.9), "WH": (2.4, 3.3, 3.7), "Max": (9.0, 9.0, 9.0)}
    fc = gap.forecast(_match("Lucky", "Unlucky", None, books=books), _records(), 31, 0.5)
    assert fc is not None
    assert fc.bets == (betting.Bet(2, 1.0, "B365", 3.9),)  # not the best home price


def test_a_fixture_with_no_bookmaker_has_no_forecast() -> None:
    books = {"Max": (9.0, 9.0, 9.0), "BFE": (9.0, 9.0, 9.0)}
    assert gap.forecast(_match("Lucky", "Unlucky", None, books=books), _records(), 31, 0.5) is None


def test_step_reads_history_once_and_forecasts_each_priced_fixture() -> None:
    history = [*LAST, _match("X", "Y", day=START)]
    upcoming = [
        _match("Lucky", "Unlucky", None, day=START + timedelta(days=7)),
        _match("Top", "Bottom", None, day=START + timedelta(days=7), books={}),
    ]
    forecasts, records = gap.step(history, upcoming, PARAMS)
    assert [fc.match_key[1] for fc in forecasts] == ["Lucky"]
    assert forecasts[0].bets == (betting.Bet(2, 1.0, "WH", 3.8),)
    assert records.seen == len(history)
    more = [*history, _match("Unlucky", "Lucky", (0, 2), day=START + timedelta(days=7))]
    again, same = gap.step(more, [], PARAMS, records)
    assert again == []
    assert same is records
    assert records.goals[("D2", "2324", "Unlucky")] == [-2]
