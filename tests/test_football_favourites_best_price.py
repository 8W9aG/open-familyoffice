"""Tests for the strong-favourite football strategy (Angelini and De Angelis 2019)."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.pricing import football_favourites_best_price as ffb

Prices = tuple[float, float, float]


def _match(books: dict[str, Prices]) -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    return betting.Match("E0", "2324", date(2024, 1, 6), "Home", "Away", None, None, odds)


def test_a_favourite_at_or_under_the_bound_is_backed_at_the_best_book() -> None:
    # Home: best price 1.67 at WH, at the bound. Away: best 5.5, far over it. Draws aren't bet.
    fc = ffb.forecast(_match({"B365": (1.60, 3.8, 5.5), "WH": (1.67, 3.6, 5.0)}), 1.67)
    assert fc is not None
    assert fc.bets == (betting.Bet(0, 1.0, "WH", 1.67),)
    assert fc.match_key == ("2024-01-06", "Home", "Away")


def test_a_favourite_whose_best_price_is_over_the_bound_is_not_backed() -> None:
    fc = ffb.forecast(_match({"B365": (1.60, 3.8, 5.5), "WH": (1.70, 3.6, 5.0)}), 1.67)
    assert fc is not None
    assert fc.bets == ()


def test_an_away_favourite_is_backed_and_a_short_draw_is_not() -> None:
    fc = ffb.forecast(_match({"PS": (6.0, 1.5, 1.5), "BW": (5.0, 1.4, 1.55)}), 1.67)
    assert fc is not None
    assert fc.bets == (betting.Bet(2, 1.0, "BW", 1.55),)


def test_the_forecast_is_the_mean_implied_probability_scaled_to_one() -> None:
    # B365: 1/2, 1/4, 1/4. WH: 1/2.5, 1/3.2, 1/4 = 0.4, 0.3125, 0.25. Means 0.45, 0.28125, 0.25.
    fc = ffb.forecast(_match({"B365": (2.0, 4.0, 4.0), "WH": (2.5, 3.2, 4.0)}), 1.67)
    assert fc is not None
    total = 0.45 + 0.28125 + 0.25
    assert fc.probs == pytest.approx((0.45 / total, 0.28125 / total, 0.25 / total))


def test_summary_columns_and_the_exchange_are_ignored() -> None:
    # Only Avg, Max and the Betfair exchange have prices, so there's no forecast.
    only = {"Avg": (1.5, 4.0, 6.0), "Max": (1.6, 4.2, 6.5), "BFE": (1.62, 4.3, 7.0)}
    assert ffb.forecast(_match(only), 1.67) is None
    # Beside an individual book, their better prices aren't taken.
    fc = ffb.forecast(_match({**only, "B365": (1.55, 4.0, 6.0)}), 1.67)
    assert fc is not None
    assert fc.bets == (betting.Bet(0, 1.0, "B365", 1.55),)


def test_step_reads_max_odds_and_skips_fixtures_without_odds() -> None:
    priced, bare = _match({"B365": (1.80, 3.6, 4.5)}), _match({})
    tight, state = ffb.step([], [priced, bare], {"max_odds": 1.67})
    assert state is None
    assert [fc.bets for fc in tight] == [()]
    loose, _ = ffb.step([], [priced], {"max_odds": 1.80})
    assert loose[0].bets == (betting.Bet(0, 1.0, "B365", 1.80),)
    default, _ = ffb.step([], [priced], {})
    assert default == tight
