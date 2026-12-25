"""Tests for the season-start continuity football strategy."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football import football_season_start_continuity as fsc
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
    day: date = START,
    books: dict[str, Prices] | None = None,
) -> betting.Match:
    quotes = BOOKS if books is None else books
    odds = {f"{b}.pre.{o}": p for b, q in quotes.items() for o, p in zip("HDA", q, strict=True)}
    h, a = (None, None) if goals is None else goals
    return betting.Match("D2", season, day, home, away, h, a, odds)


# Season 2223 in D2, in points per match: Strong 3.0, Mid 1.25, Other 1.0 and Weak 1/3.
LAST = [
    _match("Strong", "Weak", (2, 0), "2223"),
    _match("Mid", "Strong", (0, 1), "2223"),
    _match("Mid", "Other", (1, 1), "2223"),
    _match("Weak", "Mid", (1, 1), "2223"),
    _match("Mid", "Weak", (2, 0), "2223"),
]


def _records() -> fss.Records:
    records = fss.Records()
    records.read([*LAST, _match("X", "Y", day=START)])
    return records


@pytest.mark.parametrize(
    ("home", "away", "days", "bet"),
    [
        ("Weak", "Strong", 0, betting.Bet(2, 1.0, "WH", 3.8)),  # away far stronger: away
        ("Strong", "Weak", 30, betting.Bet(0, 1.0, "WH", 2.1)),  # last day of the window
        ("Strong", "Weak", 31, None),  # past the window
        ("Mid", "Other", 0, None),  # gap 0.25: below min_gap
        ("Strong", "New", 0, None),  # New has no record
    ],
)
def test_last_seasons_stronger_team_is_backed_in_the_first_month(
    home: str, away: str, days: int, bet: betting.Bet | None
) -> None:
    fixture = _match(home, away, None, day=START + timedelta(days=days))
    fc = fsc.forecast(fixture, _records(), 31, 0.5)
    plain = fss.forecast(fixture, _records(), 31, 0.5)
    assert fc is not None and plain is not None
    assert fc.bets == (() if bet is None else (bet,))
    assert fc.match_key == plain.match_key
    assert fc.probs == plain.probs


def test_the_bet_is_at_the_best_price_of_any_book_for_the_stronger_team() -> None:
    books = {"B365": (2.1, 3.4, 3.9), "WH": (2.4, 3.3, 3.7), "Max": (9.0, 9.0, 9.0)}
    fc = fsc.forecast(_match("Weak", "Strong", None, books=books), _records(), 31, 0.5)
    assert fc is not None
    assert fc.bets == (betting.Bet(2, 1.0, "B365", 3.9),)  # not the best home price


def test_a_fixture_with_no_bookmaker_has_no_forecast() -> None:
    books = {"Max": (9.0, 9.0, 9.0), "BFE": (9.0, 9.0, 9.0)}
    assert fsc.forecast(_match("Weak", "Strong", None, books=books), _records(), 31, 0.5) is None


def test_step_reads_history_once_and_forecasts_each_priced_fixture() -> None:
    history = [*LAST, _match("X", "Y", day=START)]
    upcoming = [
        _match("Weak", "Strong", None, day=START + timedelta(days=7)),
        _match("Mid", "Other", None, day=START + timedelta(days=7), books={}),
    ]
    forecasts, records = fsc.step(history, upcoming, PARAMS)
    assert [fc.match_key[1] for fc in forecasts] == ["Weak"]
    assert forecasts[0].bets == (betting.Bet(2, 1.0, "WH", 3.8),)
    assert records.seen == len(history)
    more = [*history, _match("Weak", "Strong", (0, 0), day=START + timedelta(days=7))]
    again, same = fsc.step(more, [], PARAMS, records)
    assert again == []
    assert same is records
    assert records.seen == len(more)
