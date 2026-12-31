"""Tests for the winter-quarter home football strategy."""

# Reads data: units

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice import units
from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.seasonal import football_winter_home as fwh

Prices = tuple[float, float, float]
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}


def _match(books: dict[str, Prices], played: date) -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    return betting.Match("P1", "2324", played, "Home", "Away", None, None, odds)


@pytest.mark.parametrize(
    ("played", "bet"),
    [
        (date(2023, 11, 30), False),
        (date(2023, 12, 1), True),
        (date(2024, 1, 15), True),
        (date(2024, 2, 29), True),
        (date(2024, 3, 1), False),
        (date(2023, 8, 12), False),
    ],
)
def test_only_winter_home_teams_are_bet_at_the_best_price(played: date, bet: bool) -> None:
    fc = fwh.forecast(_match(BOOKS, played), fwh.MONTHS)
    assert fc is not None
    assert fc.match_key == (played.isoformat(), "Home", "Away")
    assert fc.bets == ((betting.Bet(0, 1.0, "WH", 2.1),) if bet else ())
    assert fc.probs == pytest.approx(fwh.forecast(_match(BOOKS, date(2024, 1, 6)), {1}).probs)
    assert sum(fc.probs) == pytest.approx(1.0)


def test_the_bet_takes_the_best_home_price_not_the_last_book() -> None:
    books = {"B365": (2.3, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
    fc = fwh.forecast(_match(books, date(2024, 1, 6)), fwh.MONTHS)
    assert fc is not None
    assert fc.bets == (betting.Bet(0, 1.0, "B365", 2.3),)


def test_the_forecast_is_the_mean_implied_probability() -> None:
    fc = fwh.forecast(
        _match({"B365": (2.0, 4.0, 4.0), "WH": (2.5, 3.2, 4.0)}, date(2024, 1, 6)), fwh.MONTHS
    )
    assert fc is not None
    total = 0.45 + 0.28125 + 0.25
    assert fc.probs == pytest.approx((0.45 / total, 0.28125 / total, 0.25 / total))
    assert fc.bets == (betting.Bet(0, 1.0, "WH", 2.5),)


def test_a_fixture_without_odds_has_no_forecast() -> None:
    assert fwh.forecast(_match({}, date(2024, 1, 6)), fwh.MONTHS) is None


def test_step_reads_the_months_or_the_default() -> None:
    winter, spring, bare = (
        _match(BOOKS, date(2024, 1, 6)),
        _match(BOOKS, date(2024, 4, 6)),
        _match({}, date(2024, 1, 6)),
    )
    default, state = fwh.step([], [winter, spring, bare], {})
    assert state is None
    assert [len(fc.bets) for fc in default] == [1, 0]
    april, _ = fwh.step([], [winter, spring], {"first_month": "4", "span": "1"})
    assert [len(fc.bets) for fc in april] == [0, 1]
    march, _ = fwh.step([], [winter, spring], {"first_month": 3, "span": 1})
    assert [len(fc.bets) for fc in march] == [0, 0]


@pytest.mark.parametrize(
    ("first_month", "span", "months"),
    [(12, 3, {12, 1, 2}), (1, 3, {1, 2, 3}), (11, 2, {11, 12}), (10, 12, set(range(1, 13)))],
)
def test_months_from_wraps_over_the_turn_of_the_year(
    first_month: int, span: int, months: set[int]
) -> None:
    assert fwh.months_from(first_month, span) == months
    assert fwh.months_from(fwh.FIRST_MONTH, fwh.SPAN) == fwh.MONTHS


def test_sc3_opening_quarter_uses_the_best_home_price() -> None:
    unit = units.load().strategies["football-sc3-opening-home"]
    step = betting.step_for(unit)
    assert step is fwh.step
    for month in range(1, 13):
        match = _match(BOOKS, date(2024, month, 1))
        forecasts, _ = step([], [match], unit.parameters)
        expected = (betting.Bet(0, 1.0, "WH", 2.1),) if 8 <= month <= 10 else ()
        assert forecasts[0].bets == expected
