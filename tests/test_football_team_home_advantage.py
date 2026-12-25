"""Tests for the team home advantage football strategy."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football import football_team_home_advantage as fha

Prices = tuple[float, float, float]
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
START = date(2023, 8, 1)
PARAMS = {"window": 2, "min_advantage": 1.0, "unit_stake": 0.01}


def _match(
    home: str,
    away: str,
    goals: tuple[int, int] | None = (1, 0),
    day: date = START,
    books: dict[str, Prices] | None = None,
) -> betting.Match:
    quotes = BOOKS if books is None else books
    odds = {f"{b}.pre.{o}": p for b, q in quotes.items() for o, p in zip("HDA", q, strict=True)}
    h, a = (None, None) if goals is None else goals
    return betting.Match("D2", "2324", day, home, away, h, a, odds)


# With a window of 2, the first of Fort's 3 home matches drops out. Fort wins the other 2
# and draws and loses away, so 3.0 - 0.5 = 2.5. Even draws one and wins one at home and
# away, so 0.0. Thin has one away match only, and C has no away match. A fixture with no
# result is skipped, and the matches after it are read.
HISTORY = [
    _match("Fort", "A", (0, 1)),
    _match("Fort", "B", (2, 0)),
    _match("C", "Fort", (1, 1)),
    _match("Fort", "D", (3, 1)),
    _match("E", "Fort", (2, 0)),
    _match("Even", "A", (1, 1)),
    _match("Even", "B", (1, 0)),
    _match("C", "Even", (0, 1)),
    _match("D", "Even", (2, 2)),
    _match("Fort", "Even", None),
    _match("Thin", "A", (1, 0)),
    _match("Thin", "B", (1, 0)),
    _match("C", "Thin", (2, 0)),
]


def _records() -> fha.Records:
    records = fha.Records(2)
    records.read(HISTORY)
    return records


def test_the_record_keeps_the_last_window_of_points_home_and_away() -> None:
    records = _records()
    assert list(records.home["Fort"]) == [3, 3]
    assert list(records.away["Fort"]) == [1, 0]
    assert list(records.away["A"]) == [1, 0]  # the win at Fort drops out
    assert records.advantage("Fort") == 2.5
    assert records.advantage("Even") == 0.0
    assert list(records.away["Thin"]) == [0]
    assert records.advantage("Thin") is None
    assert records.advantage("C") is None
    assert records.advantage("Nobody") is None
    assert records.seen == len(HISTORY)


@pytest.mark.parametrize(
    ("home", "least", "bet"),
    [
        ("Fort", 1.0, betting.Bet(0, 1.0, "WH", 2.1)),  # 2.5 above the least: home
        ("Fort", 2.5, betting.Bet(0, 1.0, "WH", 2.1)),  # at the least: home
        ("Fort", 2.6, None),  # below the least
        ("Even", 0.0, betting.Bet(0, 1.0, "WH", 2.1)),
        ("Even", 1.0, None),
        ("Thin", -9.0, None),  # no full record
    ],
)
def test_the_home_team_is_backed_when_its_advantage_is_large(
    home: str, least: float, bet: betting.Bet | None
) -> None:
    fc = fha.forecast(_match(home, "Away", None), _records(), least)
    assert fc is not None
    assert fc.bets == (() if bet is None else (bet,))
    assert fc.match_key == (START.isoformat(), home, "Away")
    mean = [(0.5 + 1 / 2.1) / 2, (1 / 3.4 + 1 / 3.3) / 2, (1 / 3.6 + 1 / 3.8) / 2]
    assert fc.probs == pytest.approx(tuple(p / sum(mean) for p in mean))


def test_the_bet_is_at_the_best_home_price_of_any_book() -> None:
    books = {"B365": (2.4, 3.4, 3.9), "WH": (2.1, 3.3, 4.7), "Max": (9.0, 9.0, 9.0)}
    fc = fha.forecast(_match("Fort", "Away", None, books=books), _records(), 1.0)
    assert fc is not None
    assert fc.bets == (betting.Bet(0, 1.0, "B365", 2.4),)


def test_a_fixture_with_no_bookmaker_has_no_forecast() -> None:
    books = {"Max": (9.0, 9.0, 9.0), "BFE": (9.0, 9.0, 9.0)}
    assert fha.forecast(_match("Fort", "Away", None, books=books), _records(), 1.0) is None


def test_step_reads_history_once_and_forecasts_each_priced_fixture() -> None:
    later = START + timedelta(days=7)
    upcoming = [
        _match("Fort", "Even", None, day=later),
        _match("Even", "Fort", None, day=later),
        _match("Thin", "Fort", None, day=later, books={}),
    ]
    forecasts, records = fha.step(HISTORY, upcoming, PARAMS)
    assert [fc.match_key[1] for fc in forecasts] == ["Fort", "Even"]
    assert [fc.bets for fc in forecasts] == [(betting.Bet(0, 1.0, "WH", 2.1),), ()]
    assert records.window == 2
    assert records.seen == len(HISTORY)
    more = [*HISTORY, _match("Even", "Fort", (0, 3), day=later)]
    again, same = fha.step(more, [], PARAMS, records)
    assert again == []
    assert same is records
    assert list(records.home["Even"]) == [3, 0]
    assert list(records.away["Fort"]) == [0, 3]
