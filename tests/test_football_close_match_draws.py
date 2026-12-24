"""Tests for the close-match draw football strategy."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.pricing import football_close_match_draws as fcd

Prices = tuple[float, float, float]


def _match(books: dict[str, Prices]) -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    return betting.Match("I2", "2324", date(2024, 1, 6), "Home", "Away", None, None, odds)


CLOSE = {"B365": (2.6, 3.0, 3.0), "WH": (2.7, 3.2, 2.9)}


def test_a_close_match_backs_the_draw_at_the_best_book() -> None:
    fc = fcd.forecast(_match(CLOSE), 0.10)
    assert fc is not None
    assert fc.bets == (betting.Bet(1, 1.0, "WH", 3.2),)
    assert fc.match_key == ("2024-01-06", "Home", "Away")


def test_a_clear_favourite_is_not_bet() -> None:
    fc = fcd.forecast(_match({"B365": (1.5, 4.0, 7.0)}), 0.10)
    assert fc is not None
    assert fc.bets == ()


def test_the_gap_is_strictly_below_the_bound() -> None:
    # Probabilities 0.5, 0.25 and 0.25 before scaling: the gap is exactly 0.25.
    match = _match({"B365": (2.0, 4.0, 4.0)})
    at = fcd.forecast(match, 0.25)
    above = fcd.forecast(match, 0.2501)
    assert at is not None and above is not None
    assert at.bets == ()
    assert above.bets == (betting.Bet(1, 1.0, "B365", 4.0),)


def test_the_forecast_is_the_mean_implied_probability_scaled_to_one() -> None:
    fc = fcd.forecast(_match({"B365": (2.0, 4.0, 4.0), "WH": (2.5, 3.2, 4.0)}), 0.10)
    assert fc is not None
    total = 0.45 + 0.28125 + 0.25
    assert fc.probs == pytest.approx((0.45 / total, 0.28125 / total, 0.25 / total))


def test_summary_columns_and_the_exchange_are_ignored() -> None:
    only = {"Avg": (2.8, 3.1, 2.8), "Max": (3.0, 3.6, 3.0), "BFE": (3.1, 3.8, 3.1)}
    assert fcd.forecast(_match(only), 0.10) is None
    fc = fcd.forecast(_match({**only, "B365": (2.8, 3.1, 2.8)}), 0.10)
    assert fc is not None
    assert fc.bets == (betting.Bet(1, 1.0, "B365", 3.1),)


def test_step_reads_the_gap_and_skips_fixtures_without_odds() -> None:
    lopsided = _match({"B365": (2.0, 3.4, 4.0)})
    default, state = fcd.step([], [lopsided, _match({})], {})
    assert state is None
    assert [fc.bets for fc in default] == [()]
    wide, _ = fcd.step([], [lopsided], {"max_gap": 0.5})
    assert [fc.bets for fc in wide] == [(betting.Bet(1, 1.0, "B365", 3.4),)]


def test_the_best_draw_price_wins_whatever_the_book_name() -> None:
    # B365 sorts first and has the best draw price; WH sorts last and has the better home price.
    fc = fcd.forecast(_match({"B365": (2.6, 3.4, 3.0), "WH": (2.7, 3.2, 2.9)}), 0.10)
    assert fc is not None
    assert fc.bets == (betting.Bet(1, 1.0, "B365", 3.4),)
