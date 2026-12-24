"""Tests for the rule that backs the draw at a soft price above Pinnacle's fair odds."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.pricing import football_draws_pinnacle_value as fdp

Prices = tuple[float, float, float]
# Pinnacle's prices with a margin: the scaled probabilities are 0.5, 0.25 and 0.25.
PINNACLE = (1.0 / 0.5 / 1.02, 1.0 / 0.25 / 1.02, 1.0 / 0.25 / 1.02)


def _match(books: dict[str, Prices], played: date = date(2024, 1, 6)) -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    return betting.Match("E3", "2324", played, "Home", "Away", None, None, odds)


def _bets(
    books: dict[str, Prices], min_edge: float = 0.0, played: date = date(2024, 1, 6)
) -> tuple[betting.Bet, ...]:
    fc = fdp.forecast(_match(books, played), min_edge)
    assert fc is not None
    return fc.bets


def test_the_draw_above_its_fair_odds_is_backed_at_the_best_soft_price() -> None:
    # The home price of 2.2 and the away price of 4.5 beat the fair odds too, but aren't bet.
    match = _match({"PS": PINNACLE, "B365": (1.9, 4.2, 3.5), "WH": (2.2, 4.1, 4.5)})
    fc = fdp.forecast(match, 0.0)
    assert fc is not None
    assert fc.match_key == match.key
    assert fc.probs == pytest.approx((0.5, 0.25, 0.25))
    assert fc.bets == (betting.Bet(1, 1.0, "B365", 4.2),)


def test_a_draw_at_or_under_its_fair_odds_is_not_backed() -> None:
    for price in (4.0 - 1e-9, 3.9):
        assert _bets({"PS": PINNACLE, "B365": (2.2, price, 4.5)}) == ()


def test_a_draw_exactly_at_its_fair_odds_is_not_backed() -> None:
    # Pinnacle's prices with no margin, so the fair draw odds are exactly 4.
    assert _bets({"PS": (2.0, 4.0, 4.0), "B365": (1.9, 4.0, 3.5)}) == ()


def test_min_edge_raises_the_bar() -> None:
    books = {"PS": PINNACLE, "B365": (1.9, 4.1, 3.5)}  # 2.5% above the fair odds
    assert _bets(books, 0.02) == (betting.Bet(1, 1.0, "B365", 4.1),)
    assert _bets(books, 0.03) == ()


def test_pinnacles_own_price_is_never_the_bet() -> None:
    assert _bets({"PS": PINNACLE}) == ()


def test_no_bet_without_pinnacle_and_the_forecast_is_the_mean_odds() -> None:
    fc = fdp.forecast(_match({"B365": (2.0, 4.0, 4.0)}), 0.0)
    assert fc is not None and fc.bets == ()
    assert fc.probs == pytest.approx((0.5, 0.25, 0.25))


def test_no_bet_from_pinnacles_stale_date() -> None:
    books = {"PS": PINNACLE, "B365": (1.9, 4.2, 3.5)}
    assert _bets(books, played=date(2025, 7, 23)) == ()
    assert _bets(books, played=date(2025, 7, 22)) == (betting.Bet(1, 1.0, "B365", 4.2),)


def test_step_forecasts_each_priced_fixture_with_a_min_edge_of_0_by_default() -> None:
    # 0.5% above the fair odds, so a default above 0.005 would place no bet.
    priced = _match({"PS": PINNACLE, "B365": (1.9, 4.02, 3.5)})
    forecasts, state = fdp.step([], [_match({}), priced], {})
    assert state is None
    assert [fc.bets for fc in forecasts] == [(betting.Bet(1, 1.0, "B365", 4.02),)]
    assert fdp.step([], [priced], {"min_edge": 0.05})[0][0].bets == ()


def test_step_finds_the_module_by_the_strategy_id() -> None:
    class _Unit:
        id = "football-draws-pinnacle-value"

    assert betting.step_for(_Unit()) is fdp.step  # type: ignore[arg-type]
