"""Tests for the season-start reversion football strategy."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational import football_season_start_reversion as fss

Prices = tuple[float, float, float]
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
START = date(2023, 8, 1)
PARAMS = {"window_days": 31, "min_gap": 0.5, "unit_stake": 0.01}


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


# Season 2223 in D2, in points per match: Strong 3.0, Mid 1.25, Other 1.0 and Weak 1/3.
LAST = [
    _match("Strong", "Weak", (2, 0), "2223"),
    _match("Mid", "Strong", (0, 1), "2223"),
    _match("Mid", "Other", (1, 1), "2223"),
    _match("Weak", "Mid", (1, 1), "2223"),
    _match("Mid", "Weak", (2, 0), "2223"),
]


def _records(history: list[betting.Match]) -> fss.Records:
    records = fss.Records()
    records.read(history)
    return records


def test_a_record_is_points_per_match_in_the_same_division_the_season_before() -> None:
    records = _records([*LAST, _match("Strong", "Weak", None, "2223")])  # unplayed: no points
    assert records.last_season("D2", "2324", "Strong") == 3.0
    assert records.last_season("D2", "2324", "Weak") == pytest.approx(1 / 3)
    assert records.last_season("D2", "2324", "Mid") == pytest.approx(5 / 4)
    assert records.last_season("D2", "2324", "Other") == 1.0
    assert records.last_season("D2", "2425", "Strong") is None  # two seasons on
    assert records.last_season("D1", "2324", "Strong") is None  # another division


def test_the_season_start_is_the_first_date_read_or_the_fixtures_own() -> None:
    first = _match("A", "B", day=START)
    records = _records([*LAST, first, _match("C", "D", day=START + timedelta(days=7))])
    later = _match("Strong", "Weak", day=START + timedelta(days=20))
    assert records.start(later) == START
    fresh = _match("A", "B", season="2425", day=date(2024, 8, 9))
    assert records.start(fresh) == date(2024, 8, 9)


@pytest.mark.parametrize(
    ("home", "away", "days", "bet"),
    [
        ("Weak", "Strong", 0, betting.Bet(0, 1.0, "WH", 2.1)),  # home far weaker: home
        ("Strong", "Weak", 30, betting.Bet(2, 1.0, "WH", 3.8)),  # last day of the window
        ("Strong", "Weak", 31, None),  # past the window
        ("Strong", "Mid", 0, betting.Bet(2, 1.0, "WH", 3.8)),  # gap 1.75
        ("Mid", "Other", 0, None),  # gap 0.25: below min_gap
        ("Strong", "New", 0, None),  # New has no record
        ("New", "Weak", 0, None),  # New has no record
    ],
)
def test_last_seasons_weaker_team_is_backed_in_the_first_month(
    home: str, away: str, days: int, bet: betting.Bet | None
) -> None:
    records = _records([*LAST, _match("X", "Y", day=START)])
    fixture = _match(home, away, None, day=START + timedelta(days=days))
    fc = fss.forecast(fixture, records, 31, 0.5)
    assert fc is not None
    assert fc.bets == (() if bet is None else (bet,))
    assert fc.match_key == (fixture.played.isoformat(), home, away)


def test_a_gap_equal_to_min_gap_is_bet() -> None:
    records = _records([*LAST, _match("X", "Y", day=START)])
    # Mid 1.25 against Other 1.0: a gap of exactly 0.25
    fc = fss.forecast(_match("Other", "Mid", None), records, 31, 0.25)
    assert fc is not None
    assert fc.bets == (betting.Bet(0, 1.0, "WH", 2.1),)


def test_the_forecast_is_the_mean_implied_probability_scaled_to_one() -> None:
    books = {"B365": (2.0, 4.0, 4.0), "WH": (2.5, 3.2, 4.0)}
    fc = fss.forecast(_match("Mid", "Other", None, books=books), _records(LAST), 31, 0.5)
    assert fc is not None
    total = 0.45 + 0.28125 + 0.25
    assert fc.probs == pytest.approx((0.45 / total, 0.28125 / total, 0.25 / total))


def test_summary_columns_and_the_exchange_are_ignored() -> None:
    books = {"Max": (9.0, 9.0, 9.0), "BFE": (9.0, 9.0, 9.0)}
    fixture = _match("Weak", "Strong", None, books=books)
    assert fss.forecast(fixture, _records(LAST), 31, 0.5) is None


def test_step_reads_history_once_and_forecasts_each_priced_fixture() -> None:
    history = [*LAST, _match("X", "Y", day=START)]
    upcoming = [
        _match("Weak", "Strong", None, day=START + timedelta(days=7)),
        _match("Mid", "Other", None, day=START + timedelta(days=7), books={}),
    ]
    forecasts, records = fss.step(history, upcoming, PARAMS)
    assert [fc.match_key[1] for fc in forecasts] == ["Weak"]
    assert forecasts[0].bets == (betting.Bet(0, 1.0, "WH", 2.1),)
    assert records.seen == len(history)
    more = [*history, _match("Weak", "Strong", (0, 0), day=START + timedelta(days=7))]
    again, same = fss.step(more, [], PARAMS, records)
    assert again == []
    assert same is records
    assert records.seen == len(more)
    assert records.points[("D2", "2324", "Weak")] == [1]


def test_an_unplayed_match_does_not_stop_the_reading() -> None:
    records = _records([_match("Strong", "Weak", None, "2223"), *LAST])
    assert records.last_season("D2", "2324", "Strong") == 3.0


def test_the_bet_is_at_the_best_price_of_any_book() -> None:
    books = {"B365": (2.4, 3.4, 3.9), "WH": (2.1, 3.3, 3.8)}
    fixture = _match("Weak", "Strong", None, books=books)
    fc = fss.forecast(fixture, _records(LAST), 31, 0.5)
    assert fc is not None
    assert fc.bets == (betting.Bet(0, 1.0, "B365", 2.4),)
