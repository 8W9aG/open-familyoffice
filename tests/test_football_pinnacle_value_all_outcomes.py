"""Tests for the rule that backs any outcome priced above Pinnacle's fair odds (#4813)."""

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.pricing import (
    football_odds_dispersion_22_divisions as dispersion,
)
from open_familyoffice.strategies.football.pricing import football_odds_dispersion_named_books
from open_familyoffice.strategies.football.pricing import (
    football_pinnacle_value_all_outcomes as fpa,
)

# Pinnacle's prices with a margin: the scaled probabilities are 0.5, 0.3 and 0.2.
PINNACLE = (1 / 0.5 / 1.02, 1 / 0.3 / 1.02, 1 / 0.2 / 1.02)
PARAMS = {"min_edge": 0.0, "kelly_fraction": 0.5, "unit_stake": 0.01}


def _match(books, played=date(2024, 1, 6)):
    odds = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    return betting.Match("SC0", "2324", played, "Home", "Away", None, None, odds)


def _bets(books, played=date(2024, 1, 6), **changed):
    (fc,), state = fpa.step([], [_match(books, played)], PARAMS | changed)
    assert state is None
    return fc.bets


def test_each_outcome_above_its_fair_odds_is_a_bet_at_the_best_soft_price():
    soft = {"B365": (2.1, 3.0, 5.2), "WH": (2.05, 3.5, 5.1)}
    home, draw, away = _bets({"PS": PINNACLE, **soft})
    assert (home.outcome, home.bookmaker, home.odds) == (0, "B365", 2.1)
    assert (draw.outcome, draw.bookmaker, draw.odds) == (1, "WH", 3.5)
    assert (away.outcome, away.bookmaker, away.odds) == (2, "B365", 5.2)
    # Half of Kelly's stake, in units of 1% of the bankroll.
    assert home.stake == pytest.approx(0.5 * (0.5 * 2.1 - 1) / 1.1 / 0.01)
    assert draw.stake == pytest.approx(0.5 * (0.3 * 3.5 - 1) / 2.5 / 0.01)
    assert away.stake == pytest.approx(0.5 * (0.2 * 5.2 - 1) / 4.2 / 0.01)
    (first, *_) = _bets({"PS": PINNACLE, **soft}, kelly_fraction=0.25, unit_stake=0.02)
    assert first.stake == pytest.approx(home.stake / 4)


def test_a_price_at_or_under_the_fair_odds_and_the_edge_is_no_bet():
    assert _bets({"PS": PINNACLE, "B365": (1.9, 3.3, 4.9)}) == ()
    (bet,) = _bets({"PS": PINNACLE, "B365": (2.1, 3.4, 4.9)}, min_edge=0.03)
    assert bet.outcome == 0
    # The edge itself is not enough: 0.5 * 2.5 is exactly 1.25.
    fair = {"PS": (2.0, 4.0, 4.0)}
    assert _bets(fair | {"B365": (2.5, 3.0, 3.0)}, min_edge=0.25) == ()
    assert _bets(fair | {"B365": (2.5, 3.0, 3.0)}, kelly_fraction=0.0) == ()


def test_no_bet_from_the_day_that_pinnacles_prices_are_stale_or_with_no_soft_price():
    books = {"PS": PINNACLE, "B365": (2.1, 3.0, 4.0)}
    assert len(_bets(books, date(2025, 7, 22))) == 1
    assert _bets(books, date(2025, 7, 23)) == ()
    assert _bets({"PS": PINNACLE}) == ()


def test_the_forecast_is_pinnacles_or_the_mean_of_the_other_bookmakers():
    (fc,), _ = fpa.step([], [_match({"PS": PINNACLE}), _match({})], PARAMS)
    assert fc.match_key == _match({}).key
    assert fc.probs == pytest.approx((0.5, 0.3, 0.2))
    other = fpa.forecast(_match({"B365": (2.0, 4.0, 4.0)}), 0.0, 0.5, 0.01)
    assert other is not None
    assert other.probs == pytest.approx((0.5, 0.25, 0.25))
    assert other.bets == ()


def test_the_22_divisions_use_the_live_rules_step():
    assert dispersion.step is football_odds_dispersion_named_books.step
