"""Tests for the favourites-by-league rule with Pinnacle's fair odds as a price check."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.pricing import football_favourites_best_price as ffb
from open_familyoffice.strategies.football.pricing import football_favourites_pinnacle_value as fpv

Prices = tuple[float, float, float]
PARAMS = {"SP1_min_odds": 1.09, "SP1_max_odds": 3.12, "I1_max_odds": 1.67, "min_edge": 0.0}
# Pinnacle's prices with a margin: the scaled probabilities are 0.6, 0.25 and 0.15.
PINNACLE = (1.0 / 0.6 / 1.02, 1.0 / 0.25 / 1.02, 1.0 / 0.15 / 1.02)
FAIR_HOME = 1.0 / 0.6


def _match(
    books: dict[str, Prices], division: str = "I1", played: date = date(2024, 1, 6)
) -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    return betting.Match(division, "2324", played, "Home", "Away", None, None, odds)


def test_fair_probs_take_out_pinnacles_margin() -> None:
    probs = fpv.fair_probs(_match({"PS": PINNACLE}))
    assert probs == pytest.approx((0.6, 0.25, 0.15))
    assert fpv.fair_probs(_match({"B365": (1.5, 4.0, 6.0)})) is None


def test_a_price_above_the_fair_odds_is_backed_with_its_bookmaker() -> None:
    match = _match({"PS": PINNACLE, "B365": (1.62, 3.5, 6.0), "WH": (1.67, 3.4, 5.5)})
    fc = fpv.forecast(match, 0.0, 1.67, 0.0)
    assert fc is not None
    assert fc.bets == (betting.Bet(0, 1.0, "WH", 1.67),)
    assert fc.probs == pytest.approx((0.6, 0.25, 0.15))


def test_a_price_at_or_under_the_fair_odds_is_not_backed() -> None:
    at_fair = _match({"PS": PINNACLE, "B365": (FAIR_HOME, 3.5, 6.0)})
    under = _match({"PS": PINNACLE, "B365": (1.6, 3.5, 6.0)})
    for match in (at_fair, under):
        fc = fpv.forecast(match, 0.0, 1.7, 0.0)
        assert fc is not None and fc.bets == ()


def test_min_edge_raises_the_bar() -> None:
    match = _match({"PS": PINNACLE, "B365": (1.7, 3.5, 6.0)})  # 2% above the fair odds
    small, large = fpv.forecast(match, 0.0, 2.0, 0.01), fpv.forecast(match, 0.0, 2.0, 0.03)
    assert small is not None and small.bets == (betting.Bet(0, 1.0, "B365", 1.7),)
    assert large is not None and large.bets == ()


def test_pinnacles_own_price_is_never_the_bet() -> None:
    # Pinnacle's own price is the longest, but it is under its fair odds, so nothing is bet.
    fc = fpv.forecast(_match({"PS": PINNACLE, "B365": (1.5, 3.0, 5.0)}), 0.0, 2.0, 0.0)
    assert fc is not None and fc.bets == ()


def test_a_value_price_outside_the_range_is_not_backed() -> None:
    match = _match({"PS": PINNACLE, "B365": (1.7, 3.5, 6.0)})
    over, under = fpv.forecast(match, 0.0, 1.69, 0.0), fpv.forecast(match, 1.71, 2.0, 0.0)
    assert over is not None and over.bets == ()
    assert under is not None and under.bets == ()


def test_the_away_team_is_backed_too() -> None:
    pinnacle = (PINNACLE[2], PINNACLE[1], PINNACLE[0])  # the away team is the favourite
    fc = fpv.forecast(_match({"PS": pinnacle, "B365": (6.0, 3.5, 1.7)}), 0.0, 1.8, 0.0)
    assert fc is not None and fc.bets == (betting.Bet(2, 1.0, "B365", 1.7),)


def test_without_pinnacle_the_parents_forecast_is_kept_and_nothing_is_bet() -> None:
    match = _match({"B365": (1.2, 6.0, 12.0), "WH": (1.25, 5.5, 11.0)})
    fc, base = fpv.forecast(match, 0.0, 3.0, 0.0), ffb.forecast(match, 0.0)
    assert fc == base
    assert fc is not None and fc.bets == ()


def test_with_only_pinnacle_there_is_a_forecast_and_no_bet() -> None:
    fc = fpv.forecast(_match({"PS": PINNACLE}), 0.0, 3.0, 0.0)
    assert fc is not None
    assert fc.bets == ()
    assert fc.probs == pytest.approx((0.6, 0.25, 0.15))


def test_no_bet_from_the_day_pinnacles_odds_went_stale() -> None:
    books = {"PS": PINNACLE, "B365": (1.7, 3.5, 6.0)}
    before = fpv.forecast(_match(books, played=date(2025, 7, 22)), 0.0, 2.0, 0.0)
    stale = fpv.forecast(_match(books, played=fpv.PINNACLE_STALE_FROM), 0.0, 2.0, 0.0)
    assert before is not None and len(before.bets) == 1
    assert stale is not None and stale.bets == ()


def test_a_fixture_without_odds_has_no_forecast() -> None:
    assert fpv.forecast(_match({}), 0.0, 3.0, 0.0) is None
    assert fpv.step([], [_match({})], PARAMS) == ([], None)


def test_step_reads_each_divisions_range_and_the_edge() -> None:
    books = {"PS": PINNACLE, "B365": (1.7, 3.5, 6.0)}
    italy, spain, england = _match(books, "I1"), _match(books, "SP1"), _match(books, "E0")
    forecasts, state = fpv.step([], [italy, spain, england], PARAMS)
    assert state is None
    # 1.7 is over Italy's 1.67 and inside Spain's range. England has no range.
    assert [fc.bets for fc in forecasts] == [(), (betting.Bet(0, 1.0, "B365", 1.7),), ()]
    strict, _ = fpv.step([], [spain], {**PARAMS, "min_edge": 0.05})
    assert strict[0].bets == ()


def test_step_without_min_edge_takes_any_excess() -> None:
    spain = _match({"PS": PINNACLE, "B365": (1.67, 3.5, 6.0)}, "SP1")
    forecasts, _ = fpv.step([], [spain], {"SP1_min_odds": 1.09, "SP1_max_odds": 3.12})
    assert forecasts[0].bets == (betting.Bet(0, 1.0, "B365", 1.67),)


def test_each_team_takes_its_own_best_price_and_the_lower_bound_is_included() -> None:
    # WH has the longer home price, B365 the longer away price: the away bet is with B365.
    pinnacle = (PINNACLE[2], PINNACLE[1], PINNACLE[0])
    match = _match({"PS": pinnacle, "B365": (5.0, 3.5, 1.75), "WH": (6.0, 3.5, 1.7)})
    fc = fpv.forecast(match, 1.75, 1.8, 0.0)
    assert fc is not None
    assert fc.match_key == match.key
    assert fc.bets == (betting.Bet(2, 1.0, "B365", 1.75),)
