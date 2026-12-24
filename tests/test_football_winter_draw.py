"""Tests for the winter-quarter draw football strategy."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.seasonal import football_winter_draw as fwd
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
def test_only_winter_draws_are_bet_at_the_best_price(played: date, bet: bool) -> None:
    fc = fwd.forecast(_match(BOOKS, played), fwh.MONTHS)
    assert fc is not None
    assert fc.match_key == (played.isoformat(), "Home", "Away")
    assert fc.bets == ((betting.Bet(1, 1.0, "B365", 3.4),) if bet else ())
    assert sum(fc.probs) == pytest.approx(1.0)


def test_the_bet_takes_the_best_draw_price_not_the_best_home_price() -> None:
    books = {"B365": (2.3, 3.2, 3.6), "WH": (2.1, 3.5, 3.8)}
    fc = fwd.forecast(_match(books, date(2024, 1, 6)), fwh.MONTHS)
    assert fc is not None
    assert fc.bets == (betting.Bet(1, 1.0, "WH", 3.5),)


def test_the_forecast_is_the_mean_implied_probability() -> None:
    fc = fwd.forecast(
        _match({"B365": (2.0, 4.0, 4.0), "WH": (2.5, 3.2, 4.0)}, date(2024, 1, 6)), fwh.MONTHS
    )
    assert fc is not None
    total = 0.45 + 0.28125 + 0.25
    assert fc.probs == pytest.approx((0.45 / total, 0.28125 / total, 0.25 / total))
    assert fc.bets == (betting.Bet(1, 1.0, "B365", 4.0),)


def test_a_fixture_without_odds_has_no_forecast() -> None:
    assert fwd.forecast(_match({}, date(2024, 1, 6)), fwh.MONTHS) is None


def test_step_reads_the_months_or_the_default() -> None:
    winter, spring, bare = (
        _match(BOOKS, date(2024, 1, 6)),
        _match(BOOKS, date(2024, 4, 6)),
        _match({}, date(2024, 1, 6)),
    )
    default, state = fwd.step([], [winter, spring, bare], {})
    assert state is None
    assert [len(fc.bets) for fc in default] == [1, 0]
    april, _ = fwd.step([], [winter, spring], {"first_month": "4", "span": "1"})
    assert [len(fc.bets) for fc in april] == [0, 1]
    march, _ = fwd.step([], [winter, spring], {"first_month": 3, "span": 1})
    assert [len(fc.bets) for fc in march] == [0, 0]
    two, _ = fwd.step([], [winter, spring], {"first_month": 1, "span": 4})
    assert [len(fc.bets) for fc in two] == [1, 1]
