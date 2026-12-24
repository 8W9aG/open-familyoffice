"""Tests for the rule that backs the favourite in every division at a price above Pinnacle's."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football import (
    football_favourites_pinnacle_value_all_divisions as fpa,
)

Prices = tuple[float, float, float]
# Pinnacle's prices with a margin: the scaled probabilities are 0.6, 0.25 and 0.15.
PINNACLE = (1.0 / 0.6 / 1.02, 1.0 / 0.25 / 1.02, 1.0 / 0.15 / 1.02)


def _match(
    books: dict[str, Prices], division: str = "E3", played: date = date(2024, 1, 6)
) -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    return betting.Match(division, "2324", played, "Home", "Away", None, None, odds)


def test_the_favourite_above_its_fair_odds_is_backed_at_the_best_soft_price() -> None:
    match = _match({"PS": PINNACLE, "B365": (1.62, 3.5, 7.5), "WH": (1.7, 3.4, 5.5)})
    fc = fpa.forecast(match, 0.0)
    assert fc is not None
    # The away price of 7.5 is above its fair odds too, but only the favourite is bet.
    assert fc.bets == (betting.Bet(0, 1.0, "WH", 1.7),)
    assert fc.probs == pytest.approx((0.6, 0.25, 0.15))


def test_an_away_favourite_is_backed() -> None:
    match = _match({"PS": PINNACLE[::-1], "B365": (8.0, 4.0, 1.7)})
    fc = fpa.forecast(match, 0.0)
    assert fc is not None and fc.bets == (betting.Bet(2, 1.0, "B365", 1.7),)


def test_a_favourite_at_or_under_its_fair_odds_is_not_backed() -> None:
    for price in (1.0 / 0.6, 1.6):
        fc = fpa.forecast(_match({"PS": PINNACLE, "B365": (price, 3.5, 6.0)}), 0.0)
        assert fc is not None and fc.bets == ()


def test_min_edge_raises_the_bar() -> None:
    match = _match({"PS": PINNACLE, "B365": (1.7, 3.5, 6.0)})  # 2% above the fair odds
    small, large = fpa.forecast(match, 0.01), fpa.forecast(match, 0.03)
    assert small is not None and small.bets == (betting.Bet(0, 1.0, "B365", 1.7),)
    assert large is not None and large.bets == ()


def test_a_draw_favourite_has_no_bet() -> None:
    # Scaled probabilities 0.3, 0.4 and 0.3: the draw is the favourite.
    draw_fav = (1.0 / 0.3 / 1.02, 1.0 / 0.4 / 1.02, 1.0 / 0.3 / 1.02)
    fc = fpa.forecast(_match({"PS": draw_fav, "B365": (4.0, 3.0, 4.0)}), 0.0)
    assert fc is not None and fc.bets == ()


def test_no_bet_without_pinnacle_or_from_its_stale_date() -> None:
    soft = {"B365": (1.9, 3.5, 6.0)}
    without = fpa.forecast(_match(soft), 0.0)
    assert without is not None and without.bets == ()
    stale = fpa.forecast(_match({"PS": PINNACLE, **soft}, played=date(2025, 7, 23)), 0.0)
    assert stale is not None and stale.bets == ()
    before = fpa.forecast(_match({"PS": PINNACLE, **soft}, played=date(2025, 7, 22)), 0.0)
    assert before is not None and before.bets == (betting.Bet(0, 1.0, "B365", 1.9),)


def test_pinnacles_own_price_is_never_the_bet() -> None:
    fc = fpa.forecast(_match({"PS": PINNACLE, "B365": (1.5, 3.0, 5.0)}), 0.0)
    assert fc is not None and fc.bets == ()
    assert fpa.forecast(_match({"PS": PINNACLE}), 0.0) is not None


def test_no_forecast_when_no_bookmaker_has_all_three_prices() -> None:
    assert fpa.forecast(_match({}), 0.0) is None


def test_step_forecasts_each_priced_fixture_in_any_division() -> None:
    priced = _match({"PS": PINNACLE, "B365": (1.7, 3.5, 6.0)}, division="D2")
    forecasts, state = fpa.step([], [priced, _match({})], {"min_edge": 0.0})
    assert state is None
    assert [fc.bets for fc in forecasts] == [(betting.Bet(0, 1.0, "B365", 1.7),)]
    assert fpa.step([], [priced], {"min_edge": 0.05})[0][0].bets == ()


def test_the_book_with_the_longest_favourite_price_is_taken_whatever_its_name() -> None:
    # WH sorts after B365 and has the longer draw and away prices, but the shorter home price.
    match = _match({"PS": PINNACLE, "B365": (1.72, 3.0, 5.0), "WH": (1.7, 9.0, 9.0)})
    fc = fpa.forecast(match, 0.0)
    assert fc is not None
    assert fc.match_key == match.key
    assert fc.bets == (betting.Bet(0, 1.0, "B365", 1.72),)


def test_step_takes_a_min_edge_of_0_when_none_is_set() -> None:
    priced = _match({"PS": PINNACLE, "B365": (1.7, 3.5, 6.0)})  # 2% above the fair odds
    forecasts, _ = fpa.step([], [priced], {})
    assert forecasts[0].bets == (betting.Bet(0, 1.0, "B365", 1.7),)
