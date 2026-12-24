"""Tests for Italy and Greece favourites against Shin consensus odds."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting, odds
from open_familyoffice.strategies.football.pricing import football_favourites_pinnacle_value as fpv
from open_familyoffice.strategies.football.pricing import football_favourites_shin_consensus as fsc

Prices = tuple[float, float, float]
PARAMS = {"I1_max_odds": 1.67, "G1_max_odds": 2.08, "min_edge": 0.0}
# Shin example from Strumbelj (2014): booksum ~1.053, Shin probs ~(0.535, 0.250, 0.215).
AVG: Prices = (1.80, 3.75, 4.33)
SHIN_PROBS, _ = odds.probabilities(AVG)
FAIR_HOME = 1.0 / SHIN_PROBS[0]


def _match(
    books: dict[str, Prices], division: str = "I1", played: date = date(2024, 1, 6)
) -> betting.Match:
    prices = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    return betting.Match(division, "2324", played, "Home", "Away", None, None, prices)


def test_fair_probs_uses_shin_on_avg_and_rejects_missing_or_sub_one_booksum() -> None:
    assert fsc.fair_probs(_match({"Avg": AVG})) == pytest.approx(SHIN_PROBS)
    # Booksum == 1.0 is accepted (zero margin); booksum < 1.0 is rejected.
    assert fsc.fair_probs(_match({"Avg": (2.0, 4.0, 4.0)})) == pytest.approx((0.5, 0.25, 0.25))
    assert fsc.fair_probs(_match({"Avg": (2.5, 4.0, 4.0)})) is None
    assert fsc.fair_probs(_match({"B365": AVG})) is None


def test_price_above_shin_fair_odds_is_backed_with_best_bookmaker() -> None:
    match = _match({"Avg": AVG, "B365": (1.88, 3.7, 4.2), "WH": (1.92, 3.6, 4.1)})
    fc = fsc.forecast(match, 0.0, 2.08, 0.0)
    assert fc is not None
    assert fc.bets == (betting.Bet(0, 1.0, "WH", 1.92),)
    assert fc.probs == pytest.approx(SHIN_PROBS)


def test_price_at_or_below_shin_fair_odds_is_not_backed() -> None:
    at_fair = _match({"Avg": AVG, "B365": (FAIR_HOME, 3.7, 4.2)})
    below = _match({"Avg": AVG, "B365": (1.80, 3.7, 4.2)})
    for match in (at_fair, below):
        fc = fsc.forecast(match, 0.0, 2.5, 0.0)
        assert fc is not None and fc.bets == ()


def test_shin_differs_from_basic_normalisation_on_favourites() -> None:
    # Basic fair odds for AVG home are ~1.895, whereas Shin fair odds are ~1.869.
    # A quote of 1.88 beats Shin fair odds but would fail basic normalisation.
    match = _match({"Avg": AVG, "B365": (1.88, 3.7, 4.2)})
    fc = fsc.forecast(match, 0.0, 2.08, 0.0)
    assert fc is not None
    assert fc.bets == (betting.Bet(0, 1.0, "B365", 1.88),)


def test_min_edge_raises_the_bar() -> None:
    price = FAIR_HOME * 1.02
    match = _match({"Avg": AVG, "B365": (price, 3.7, 4.2)})
    small = fsc.forecast(match, 0.0, 2.5, 0.01)
    large = fsc.forecast(match, 0.0, 2.5, 0.03)
    assert small is not None and small.bets == (betting.Bet(0, 1.0, "B365", price),)
    assert large is not None and large.bets == ()


def test_bounds_are_inclusive_and_prices_outside_are_skipped() -> None:
    match = _match({"Avg": AVG, "B365": (1.90, 3.7, 4.2)})
    at_high = fsc.forecast(match, 0.0, 1.90, 0.0)
    at_low = fsc.forecast(match, 1.90, 2.50, 0.0)
    over = fsc.forecast(match, 0.0, 1.89, 0.0)
    under = fsc.forecast(match, 1.91, 2.50, 0.0)
    assert at_high is not None and len(at_high.bets) == 1
    assert at_low is not None and len(at_low.bets) == 1
    assert over is not None and over.bets == ()
    assert under is not None and under.bets == ()


def test_pinnacle_is_eligible_before_stale_date_and_excluded_from_it() -> None:
    books = {"Avg": AVG, "PS": (1.95, 3.7, 4.2), "B365": (1.90, 3.7, 4.2)}
    before = fsc.forecast(_match(books, played=date(2025, 7, 22)), 0.0, 2.08, 0.0)
    stale = fsc.forecast(_match(books, played=fpv.PINNACLE_STALE_FROM), 0.0, 2.08, 0.0)
    assert before is not None and before.bets == (betting.Bet(0, 1.0, "PS", 1.95),)
    assert stale is not None and stale.bets == (betting.Bet(0, 1.0, "B365", 1.90),)


def test_away_favourite_and_separate_best_bookmakers() -> None:
    away_avg: Prices = (AVG[2], AVG[1], AVG[0])
    match = _match({"Avg": away_avg, "B365": (4.0, 3.7, 1.92), "WH": (4.5, 3.7, 1.88)})
    fc = fsc.forecast(match, 0.0, 2.08, 0.0)
    assert fc is not None
    assert fc.match_key == match.key
    assert fc.bets == (betting.Bet(2, 1.0, "B365", 1.92),)


def test_avg_without_individual_books_emits_forecast_with_no_bets() -> None:
    fc = fsc.forecast(_match({"Avg": AVG}), 0.0, 2.5, 0.0)
    assert fc is not None
    assert fc.bets == ()
    assert fc.probs == pytest.approx(SHIN_PROBS)


def test_fixture_without_avg_returns_none() -> None:
    assert fsc.forecast(_match({"B365": AVG}), 0.0, 2.5, 0.0) is None
    assert fsc.step([], [_match({"B365": AVG})], PARAMS) == ([], None)


def test_step_reads_division_ranges_and_min_edge() -> None:
    books = {"Avg": AVG, "B365": (1.90, 3.7, 4.2)}
    italy, greece, spain = _match(books, "I1"), _match(books, "G1"), _match(books, "SP1")
    forecasts, state = fsc.step([], [italy, greece, spain], PARAMS)
    assert state is None
    # 1.90 exceeds Italy's 1.67, fits Greece's 2.08, and Spain has no range.
    assert [fc.bets for fc in forecasts] == [(), (betting.Bet(0, 1.0, "B365", 1.90),), ()]
    strict, _ = fsc.step([], [greece], {**PARAMS, "min_edge": 0.05})
    assert strict[0].bets == ()


def test_step_defaults_min_edge_to_zero() -> None:
    greece = _match({"Avg": AVG, "B365": (1.90, 3.7, 4.2)}, "G1")
    forecasts, _ = fsc.step([], [greece], {"G1_max_odds": 2.08})
    assert forecasts[0].bets == (betting.Bet(0, 1.0, "B365", 1.90),)
