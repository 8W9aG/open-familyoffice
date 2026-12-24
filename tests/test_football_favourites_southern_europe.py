"""Tests for the favourites-by-league football strategy (Angelini and De Angelis 2019)."""

from __future__ import annotations

from datetime import date

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.pricing import football_favourites_best_price as ffb
from open_familyoffice.strategies.football.pricing import football_favourites_southern_europe as ffs

Prices = tuple[float, float, float]
RANGES = {"SP1_min_odds": 1.09, "SP1_max_odds": 3.12, "I1_max_odds": 1.67}


def _match(books: dict[str, Prices], division: str = "SP1") -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    return betting.Match(division, "2324", date(2024, 1, 6), "Home", "Away", None, None, odds)


def test_only_teams_in_the_range_are_backed_with_the_bounds_included() -> None:
    # Home 1.09 is at the lower bound and away 3.12 at the upper: both are backed.
    fc = ffs.forecast(_match({"B365": (1.09, 3.5, 3.12)}), 1.09, 3.12)
    assert fc is not None
    assert fc.bets == (betting.Bet(0, 1.0, "B365", 1.09), betting.Bet(2, 1.0, "B365", 3.12))


def test_a_team_under_the_lower_bound_or_over_the_upper_is_not_backed() -> None:
    fc = ffs.forecast(_match({"B365": (1.08, 9.0, 3.13)}), 1.09, 3.12)
    assert fc is not None
    assert fc.bets == ()


def test_the_forecast_is_the_best_price_rules_forecast() -> None:
    match = _match({"B365": (2.0, 4.0, 4.0), "WH": (2.5, 3.2, 4.0)})
    fc, base = ffs.forecast(match, 1.0, 3.0), ffb.forecast(match, 3.0)
    assert fc is not None and base is not None
    assert fc.probs == base.probs
    assert fc.match_key == base.match_key


def test_a_fixture_without_odds_has_no_forecast() -> None:
    assert ffs.forecast(_match({}), 1.0, 3.0) is None
    assert ffs.step([], [_match({})], RANGES) == ([], None)


def test_step_reads_each_divisions_range() -> None:
    # The same prices: in Spain 1.08 is under the range, in Italy there is no lower bound.
    prices = {"PS": (1.08, 8.0, 2.5)}
    spain, italy = _match(prices, "SP1"), _match(prices, "I1")
    forecasts, state = ffs.step([], [spain, italy], RANGES)
    assert state is None
    assert [fc.bets for fc in forecasts] == [
        (betting.Bet(2, 1.0, "PS", 2.5),),
        (betting.Bet(0, 1.0, "PS", 1.08),),
    ]


def test_a_division_with_no_range_gets_a_forecast_and_no_bet() -> None:
    forecasts, _ = ffs.step([], [_match({"PS": (1.2, 6.0, 9.0)}, "E0")], RANGES)
    assert len(forecasts) == 1
    assert forecasts[0].bets == ()
