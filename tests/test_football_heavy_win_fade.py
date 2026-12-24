"""Tests for the heavy-win fade football strategy."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football import football_heavy_win_fade as fhw

Prices = tuple[float, float, float]
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
PARAMS = {"min_margin": 3}
DAY = date(2024, 1, 6)
LAST = DAY - timedelta(days=7)


def _match(
    home: str,
    away: str,
    goals: tuple[int, int] | None = (1, 0),
    day: date = LAST,
    season: str = "2324",
    division: str = "E2",
    books: dict[str, Prices] | None = None,
) -> betting.Match:
    quotes = BOOKS if books is None else books
    odds = {f"{b}.pre.{o}": p for b, q in quotes.items() for o, p in zip("HDA", q, strict=True)}
    h, a = (None, None) if goals is None else goals
    return betting.Match(division, season, day, home, away, h, a, odds)


# Last results: Rout won 4-0 at home, Away3 won 0-3 away, Edge won 2-0, the others lost or drew.
HISTORY = [
    _match("Rout", "Lost", (0, 5), LAST - timedelta(days=7)),  # older: replaced below
    _match("Rout", "Lost", (4, 0)),
    _match("Edge", "Beaten", (2, 0)),
    _match("Host", "Away3", (0, 3)),
    _match("Drew", "Drew2", (1, 1)),
]


def _records(history: list[betting.Match]) -> fhw.Records:
    records = fhw.Records()
    records.read(history)
    return records


@pytest.mark.parametrize(
    ("team", "big"),
    [
        ("Rout", True),  # won by 4, at home
        ("Away3", True),  # won by exactly 3, away
        ("Edge", False),  # won by 2
        ("Lost", False),  # lost by 4
        ("Host", False),  # lost by 3
        ("Drew", False),  # drew
        ("Newcomer", False),  # no previous match
    ],
)
def test_a_heavy_win_is_a_win_by_at_least_the_margin(team: str, big: bool) -> None:
    fixture = _match(team, "X", None, DAY)
    assert fhw.won_big(_records(HISTORY), fixture, team, 3) is big


def test_the_previous_match_is_in_the_same_division_and_season() -> None:
    records = _records(HISTORY)
    assert not fhw.won_big(records, _match("Rout", "X", None, DAY, season="2425"), "Rout", 3)
    assert not fhw.won_big(records, _match("Rout", "X", None, DAY, division="F2"), "Rout", 3)


@pytest.mark.parametrize(
    ("home", "away", "side"),
    [
        ("Rout", "Edge", fhw.AWAY),  # the home team won big: back the away team
        ("Edge", "Away3", fhw.HOME),  # the away team won big: back the home team
        ("Rout", "Away3", None),  # both won big
        ("Edge", "Lost", None),  # neither
    ],
)
def test_it_backs_the_opponent_of_the_only_big_winner(
    home: str, away: str, side: int | None
) -> None:
    forecasts, _ = fhw.step(HISTORY, [_match(home, away, None, DAY)], PARAMS)
    assert [b.outcome for b in forecasts[0].bets] == ([] if side is None else [side])


def test_the_bet_is_one_unit_at_the_best_price() -> None:
    forecasts, _ = fhw.step(HISTORY, [_match("Rout", "Edge", None, DAY)], PARAMS)
    (bet,) = forecasts[0].bets
    assert (bet.stake, bet.bookmaker, bet.odds) == (1.0, "WH", 3.8)


def test_a_fixture_with_no_prices_has_no_forecast() -> None:
    forecasts, _ = fhw.step(HISTORY, [_match("Rout", "B", None, DAY, books={})], PARAMS)
    assert forecasts == []


def test_the_margin_parameter_sets_a_heavy_win() -> None:
    forecasts, _ = fhw.step(HISTORY, [_match("Edge", "B", None, DAY)], {"min_margin": 2})
    assert [b.outcome for b in forecasts[0].bets] == [fhw.AWAY]


def test_step_keeps_its_records_across_dates() -> None:
    _, records = fhw.step(HISTORY[:2], [], PARAMS)
    forecasts, again = fhw.step(HISTORY, [_match("Edge", "Away3", None, DAY)], PARAMS, records)
    assert again is records
    assert [b.outcome for b in forecasts[0].bets] == [fhw.HOME]
