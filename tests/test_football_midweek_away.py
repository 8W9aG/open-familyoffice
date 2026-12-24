"""Tests for the midweek away football strategy (Krumer and Lechner 2018)."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational import football_midweek_away as fma

Prices = tuple[float, float, float]
MONDAY, TUESDAY, THURSDAY, FRIDAY, SATURDAY = (
    date(2024, 1, 1),
    date(2024, 1, 2),
    date(2024, 1, 4),
    date(2024, 1, 5),
    date(2024, 1, 6),
)


def _match(books: dict[str, Prices], played: date = TUESDAY) -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    return betting.Match("E1", "2324", played, "Home", "Away", None, None, odds)


BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}


def test_a_midweek_away_team_is_backed_at_the_best_book() -> None:
    fc = fma.forecast(_match(BOOKS), 1, 3)
    assert fc is not None
    assert fc.bets == (betting.Bet(2, 1.0, "WH", 3.8),)
    assert fc.match_key == ("2024-01-02", "Home", "Away")


@pytest.mark.parametrize(
    ("played", "bet"),
    [(MONDAY, False), (TUESDAY, True), (THURSDAY, True), (FRIDAY, False), (SATURDAY, False)],
)
def test_only_matches_from_the_first_to_the_last_day_are_bet(played: date, bet: bool) -> None:
    fc = fma.forecast(_match(BOOKS, played), 1, 3)
    assert fc is not None
    assert bool(fc.bets) is bet


def test_the_forecast_is_the_mean_implied_probability_scaled_to_one() -> None:
    # B365: 1/2, 1/4, 1/4. WH: 1/2.5, 1/3.2, 1/4 = 0.4, 0.3125, 0.25. Means 0.45, 0.28125, 0.25.
    fc = fma.forecast(_match({"B365": (2.0, 4.0, 4.0), "WH": (2.5, 3.2, 4.0)}, SATURDAY), 1, 3)
    assert fc is not None
    total = 0.45 + 0.28125 + 0.25
    assert fc.probs == pytest.approx((0.45 / total, 0.28125 / total, 0.25 / total))
    assert fc.bets == ()


def test_summary_columns_and_the_exchange_are_ignored() -> None:
    only = {"Avg": (2.0, 3.4, 4.0), "Max": (2.2, 3.6, 4.5), "BFE": (2.3, 3.7, 4.8)}
    assert fma.forecast(_match(only), 1, 3) is None
    fc = fma.forecast(_match({**only, "B365": (2.0, 3.4, 3.6)}), 1, 3)
    assert fc is not None
    assert fc.bets == (betting.Bet(2, 1.0, "B365", 3.6),)


def test_step_reads_the_days_and_skips_fixtures_without_odds() -> None:
    monday, bare = _match(BOOKS, MONDAY), _match({}, MONDAY)
    default, state = fma.step([], [monday, bare], {})
    assert state is None
    assert [fc.bets for fc in default] == [()]
    wide, _ = fma.step([], [monday, _match(BOOKS, FRIDAY)], {"first_day": 0, "last_day": 4})
    assert [fc.bets for fc in wide] == [(betting.Bet(2, 1.0, "WH", 3.8),)] * 2


def test_the_best_away_price_wins_whatever_the_book_name_or_home_price() -> None:
    # B365 sorts first and has the best away price; WH has the better home and draw prices.
    fc = fma.forecast(_match({"B365": (1.9, 3.2, 4.2), "WH": (2.2, 3.5, 3.9)}), 1, 3)
    assert fc is not None
    assert fc.bets == (betting.Bet(2, 1.0, "B365", 4.2),)
