"""Tests for the away-favourite football strategy (Vlastakis, Dotsis and Markellos 2009)."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.pricing import football_away_favourites as faf

Prices = tuple[float, float, float]


def _match(books: dict[str, Prices]) -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    return betting.Match("D1", "2324", date(2024, 1, 6), "Home", "Away", None, None, odds)


def test_an_away_favourite_is_backed_at_the_best_away_price() -> None:
    fc = faf.forecast(_match({"B365": (3.6, 3.4, 2.0), "WH": (3.8, 3.3, 2.1)}))
    assert fc is not None
    assert fc.bets == (betting.Bet(2, 1.0, "WH", 2.1),)
    assert fc.match_key == ("2024-01-06", "Home", "Away")


def test_a_home_favourite_is_not_bet() -> None:
    fc = faf.forecast(_match({"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}))
    assert fc is not None
    assert fc.bets == ()


def test_equal_mean_odds_are_not_an_away_favourite() -> None:
    fc = faf.forecast(_match({"B365": (2.6, 3.0, 2.8), "WH": (2.8, 3.0, 2.6)}))
    assert fc is not None
    assert fc.bets == ()


def test_the_favourite_is_set_by_the_mean_not_by_one_book() -> None:
    # WH's away price is below its home price, but the mean away odds are above the mean home odds.
    fc = faf.forecast(_match({"B365": (2.0, 3.4, 3.6), "WH": (2.9, 3.3, 2.8)}))
    assert fc is not None
    assert fc.bets == ()
    # The mean away odds (2.55) are below the mean home odds (2.6), though B365 has home shorter.
    fc = faf.forecast(_match({"B365": (2.4, 3.4, 2.5), "WH": (2.8, 3.3, 2.6)}))
    assert fc is not None
    assert fc.bets == (betting.Bet(2, 1.0, "WH", 2.6),)


def test_the_forecast_is_the_mean_implied_probability_scaled_to_one() -> None:
    # B365: 1/2, 1/4, 1/4. WH: 1/2.5, 1/3.2, 1/4 = 0.4, 0.3125, 0.25. Means 0.45, 0.28125, 0.25.
    fc = faf.forecast(_match({"B365": (2.0, 4.0, 4.0), "WH": (2.5, 3.2, 4.0)}))
    assert fc is not None
    total = 0.45 + 0.28125 + 0.25
    assert fc.probs == pytest.approx((0.45 / total, 0.28125 / total, 0.25 / total))


def test_summary_columns_and_the_exchange_are_ignored() -> None:
    only = {"Avg": (3.6, 3.4, 2.0), "Max": (3.9, 3.6, 2.2), "BFE": (4.0, 3.7, 2.3)}
    assert faf.forecast(_match(only)) is None
    fc = faf.forecast(_match({**only, "B365": (3.6, 3.4, 2.0)}))
    assert fc is not None
    assert fc.bets == (betting.Bet(2, 1.0, "B365", 2.0),)


def test_step_bets_each_fixture_and_skips_fixtures_without_odds() -> None:
    away = _match({"B365": (3.6, 3.4, 2.0)})
    home = _match({"B365": (2.0, 3.4, 3.6)})
    forecasts, state = faf.step([], [away, _match({}), home], {"unit_stake": 0.01})
    assert state is None
    assert [fc.bets for fc in forecasts] == [(betting.Bet(2, 1.0, "B365", 2.0),), ()]


def test_the_best_away_price_wins_whatever_the_book_name() -> None:
    # B365 sorts first by name and has the best away price; WH sorts last.
    fc = faf.forecast(_match({"B365": (3.6, 3.4, 2.2), "WH": (3.8, 3.5, 2.0)}))
    assert fc is not None
    assert fc.bets == (betting.Bet(2, 1.0, "B365", 2.2),)
