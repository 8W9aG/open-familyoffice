"""Tests for the rule that backs the favourite at a soft price above Pinnacle's own price."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football import football_favourites_beat_pinnacle_price as fbp

Prices = tuple[float, float, float]
# Pinnacle's prices with a 4% margin: the scaled probabilities are 0.6, 0.25 and 0.15. Its own home
# price is 1 / 0.6 / 1.04, about 1.603; the fair home odds are 1 / 0.6, about 1.667.
PINNACLE = (1.0 / 0.6 / 1.04, 1.0 / 0.25 / 1.04, 1.0 / 0.15 / 1.04)


def _match(
    books: dict[str, Prices], division: str = "E3", played: date = date(2024, 1, 6)
) -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    return betting.Match(division, "2324", played, "Home", "Away", None, None, odds)


def test_a_price_above_pinnacles_own_is_backed_at_the_best_soft_price() -> None:
    match = _match({"PS": PINNACLE, "B365": (1.65, 3.4, 5.5), "WH": (1.62, 3.5, 7.5)})
    fc = fbp.forecast(match)
    assert fc is not None and fc.match_key == match.key
    # Both prices are above Pinnacle's 1.603 but under the fair 1.667; the best one is bet.
    # The away price of 7.5 is above Pinnacle's too, but only the favourite is bet.
    assert fc.bets == (betting.Bet(0, 1.0, "B365", 1.65),)
    assert fc.probs == pytest.approx((0.6, 0.25, 0.15))


def test_an_away_favourite_is_backed() -> None:
    match = _match({"PS": PINNACLE[::-1], "B365": (8.0, 4.0, 1.7)})
    fc = fbp.forecast(match)
    assert fc is not None and fc.bets == (betting.Bet(2, 1.0, "B365", 1.7),)


def test_a_price_at_or_under_pinnacles_own_is_not_backed() -> None:
    for price in (PINNACLE[0], 1.55):
        fc = fbp.forecast(_match({"PS": PINNACLE, "B365": (price, 3.5, 6.0)}))
        assert fc is not None and fc.bets == ()


def test_a_draw_favourite_has_no_bet() -> None:
    # Scaled probabilities 0.3, 0.4 and 0.3: the draw is the favourite.
    draw_fav = (1.0 / 0.3 / 1.02, 1.0 / 0.4 / 1.02, 1.0 / 0.3 / 1.02)
    fc = fbp.forecast(_match({"PS": draw_fav, "B365": (4.0, 3.0, 4.0)}))
    assert fc is not None and fc.bets == ()


def test_no_bet_without_pinnacle_or_from_its_stale_date() -> None:
    soft = {"B365": (1.9, 3.5, 6.0)}
    without = fbp.forecast(_match(soft))
    assert without is not None and without.bets == ()
    stale = fbp.forecast(_match({"PS": PINNACLE, **soft}, played=date(2025, 7, 23)))
    assert stale is not None and stale.bets == ()
    before = fbp.forecast(_match({"PS": PINNACLE, **soft}, played=date(2025, 7, 22)))
    assert before is not None and before.bets == (betting.Bet(0, 1.0, "B365", 1.9),)


def test_pinnacle_alone_gives_a_forecast_with_no_bet() -> None:
    fc = fbp.forecast(_match({"PS": PINNACLE}))
    assert fc is not None and fc.bets == ()
    assert fc.probs == pytest.approx((0.6, 0.25, 0.15))


def test_no_forecast_when_no_bookmaker_has_all_three_prices() -> None:
    assert fbp.forecast(_match({})) is None


def test_step_forecasts_each_fixture_that_has_prices() -> None:
    priced = _match({"PS": PINNACLE, "B365": (1.7, 3.5, 6.0)})
    forecasts, state = fbp.step([], [priced, _match({})], {})
    assert state is None
    assert [fc.bets for fc in forecasts] == [(betting.Bet(0, 1.0, "B365", 1.7),)]
