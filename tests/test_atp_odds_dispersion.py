"""Tests for the ATP strategy that backs a named price above the bookmakers' consensus."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.tennis import atp_odds_dispersion as od

HOME, AWAY = 0, 2
PARAMS = {"alpha": 0.05}
MEAN = (2.0, 2.0)  # with alpha at 0.05, the price must be above 1 / 0.45 = 2.222...


def _match(**books: tuple[float, float]) -> betting.Match:
    odds = {f"{b}.pre.{s}": p for b, q in books.items() for s, p in zip("HA", q, strict=True)}
    return betting.Match("ATP", "2024", date(2024, 5, 13), "Home", "Away", None, None, odds)


def _bets(match: betting.Match, alpha: float = 0.05) -> tuple[betting.Bet, ...]:
    [fc], state = od.step([], [match], {"alpha": alpha})
    assert state is None
    return fc.bets


def test_a_price_above_the_bound_gets_one_unit_with_its_bookmaker():
    home = _match(Avg=MEAN, Max=(2.5, 2.5), PS=(2.3, 1.8), B365=(1.9, 1.9))
    assert _bets(home) == (betting.Bet(HOME, 1.0, "PS", 2.3),)
    away = _match(Avg=MEAN, Max=(2.5, 2.5), PS=(1.9, 1.9), B365=(1.8, 2.4))
    assert _bets(away) == (betting.Bet(AWAY, 1.0, "B365", 2.4),)


def test_the_bet_is_at_the_highest_named_price():
    match = _match(Avg=MEAN, Max=(2.5, 2.5), PS=(2.3, 1.8), LB=(2.4, 1.7), SJ=(2.35, 1.7))
    assert _bets(match) == (betting.Bet(HOME, 1.0, "LB", 2.4),)


def test_the_two_players_can_have_two_bookmakers():
    match = _match(Avg=MEAN, Max=(2.5, 2.5), PS=(2.3, 1.7), EX=(1.7, 2.4))
    assert _bets(match) == (betting.Bet(HOME, 1.0, "PS", 2.3), betting.Bet(AWAY, 1.0, "EX", 2.4))


def test_a_price_at_the_bound_gets_no_bet():
    """With alpha at 0.25, the bound is exactly 1 / (0.5 - 0.25) = 4."""
    assert _bets(_match(Avg=MEAN, Max=(9.0, 9.0), PS=(4.0, 1.5)), 0.25) == ()
    [bet] = _bets(_match(Avg=MEAN, Max=(9.0, 9.0), PS=(4.01, 1.5)), 0.25)
    assert bet.odds == 4.01


def test_a_price_above_the_markets_highest_gets_no_bet():
    assert len(_bets(_match(Avg=MEAN, Max=(2.3, 2.3), PS=(2.3, 1.8)))) == 1
    assert _bets(_match(Avg=MEAN, Max=(2.29, 2.3), PS=(2.3, 1.8))) == ()


def test_the_guard_reads_the_best_named_price_only():
    """A wrong best price blocks the player. The next price is not taken in its place."""
    match = _match(Avg=MEAN, Max=(2.4, 2.4), PS=(5.5, 1.8), B365=(2.3, 1.8))
    assert _bets(match) == ()


@pytest.mark.parametrize("mean", [20.0, 25.0])
def test_a_player_with_a_chance_of_alpha_or_less_gets_no_bet(mean):
    assert _bets(_match(Avg=(mean, 1.01), Max=(500.0, 1.02), PS=(400.0, 1.01))) == ()


def test_the_forecast_is_the_scaled_consensus():
    match = _match(Avg=(1.5, 2.5), Max=(1.6, 2.6), PS=(1.5, 2.5))
    [fc], _ = od.step([], [match], PARAMS)
    assert fc.match_key == ("2024-05-13", "Home", "Away")
    assert fc.probs == pytest.approx((0.625, 0.0, 0.375))
    assert fc.bets == ()


@pytest.mark.parametrize(
    "books",
    [
        {"PS": (2.3, 1.8)},  # no highest odds
        {"Max": (2.5, 2.5)},  # no named bookmaker
        {"Max": (2.5, 2.5), "BFE": (2.4, 1.8)},  # only the exchange
    ],
)
def test_a_match_without_a_price_to_check_has_a_forecast_and_no_bet(books):
    [fc], _ = od.step([], [_match(Avg=MEAN, **books)], PARAMS)
    assert fc == betting.Forecast(("2024-05-13", "Home", "Away"), (0.5, 0.0, 0.5))


def test_a_match_without_the_mean_is_left_out():
    unpriced = _match(Max=(2.5, 2.5), PS=(2.3, 1.8))
    priced = _match(Avg=MEAN)
    forecasts, _ = od.step([], [unpriced, priced], PARAMS)
    assert len(forecasts) == 1


def test_a_bookmaker_with_one_price_is_not_read():
    match = _match(Avg=MEAN, Max=(2.5, 2.5), B365=(1.9, 1.9))
    odds = {**match.odds, "PS.pre.H": 2.4}
    half = betting.Match("ATP", "2024", match.played, "Home", "Away", None, None, odds)
    assert _bets(half) == ()
