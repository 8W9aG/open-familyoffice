"""Tests for the television-slot underdog strategy with a check on Pinnacle's fair odds."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting, odds
from open_familyoffice.strategies.football.pricing import (
    football_favourites_best_price as best_price,
)
from open_familyoffice.strategies.football.seasonal import (
    football_tv_slot_underdogs_pinnacle_value as tvp,
)

Prices = tuple[float, float, float]
MONDAY = date(2024, 1, 15)
FRIDAY = date(2024, 1, 19)
SATURDAY = date(2024, 1, 20)
SHARP: Prices = (1.85, 3.7, 4.6)  # Shin's fair price on the away team is about 4.79
PARAMS = {"max_matches": 2, "min_edge": 0.0}
HOME, AWAY = 0, 2


def _match(
    soft: dict[str, Prices],
    sharp: Prices | None = SHARP,
    day: date = MONDAY,
    division: str = "E0",
    home: str = "Home",
) -> betting.Match:
    books = soft if sharp is None else {**soft, "PS": sharp}
    quoted = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    return betting.Match(division, "2324", day, home, "Away", None, None, quoted)


LONG = {"B365": (1.75, 3.6, 5.0), "WH": (1.8, 3.5, 4.9)}


def _bets(*matches: betting.Match, **params: float) -> list[tuple[betting.Bet, ...]]:
    forecasts, state = tvp.step([], matches, {**PARAMS, **params})
    assert state is None
    return [fc.bets for fc in forecasts]


def test_a_monday_underdog_is_backed_at_the_best_soft_price_above_the_fair_odds() -> None:
    assert _bets(_match(LONG)) == [(betting.Bet(AWAY, 1.0, "B365", 5.0),)]


def test_a_friday_home_underdog_is_backed() -> None:
    soft = {"B365": (4.9, 3.5, 1.8), "WH": (5.0, 3.6, 1.75)}
    match = _match(soft, (4.6, 3.7, 1.85), FRIDAY)
    assert _bets(match) == [(betting.Bet(HOME, 1.0, "WH", 5.0),)]


def test_the_fair_odds_are_shins_and_not_scaled() -> None:
    # 4.75 beats the scaled fair odds, and not Shin's, which give a longshot less.
    scaled, _ = odds.probabilities(SHARP, "basic")
    fair = tvp.fair_probs(_match({}))
    assert fair is not None
    assert fair == pytest.approx(odds.probabilities(SHARP)[0])
    assert 1.0 / scaled[AWAY] < 4.75 < 1.0 / fair[AWAY]
    assert _bets(_match({"B365": (1.8, 3.6, 4.75)})) == [()]


def test_a_price_must_beat_the_fair_odds_by_more_than_the_edge() -> None:
    fair = tvp.fair_probs(_match({}))
    assert fair is not None
    edge = 5.0 * fair[AWAY] - 1.0
    assert _bets(_match(LONG), min_edge=edge - 0.001) == [(betting.Bet(AWAY, 1.0, "B365", 5.0),)]
    assert _bets(_match(LONG), min_edge=edge + 0.001) == [()]


def test_a_price_equal_to_the_fair_odds_is_not_bet() -> None:
    # Pinnacle at (2, 4, 4) has no margin, so its fair odds are its prices. Home is the favourite.
    assert _bets(_match({"B365": (1.9, 3.8, 4.0)}, (2.0, 4.0, 4.0))) == [()]


def test_pinnacles_own_price_is_never_the_bet() -> None:
    assert _bets(_match({"B365": (1.7, 3.4, 4.0)})) == [()]


def test_a_saturday_match_is_forecast_but_not_bet() -> None:
    forecasts, _ = tvp.step([], [_match(LONG, day=SATURDAY)], PARAMS)
    assert [fc.bets for fc in forecasts] == [()]
    assert forecasts[0].probs == tvp.fair_probs(_match({}))
    assert forecasts[0].match_key == _match(LONG, day=SATURDAY).key


def test_the_bound_counts_each_division_apart_and_includes_its_limit() -> None:
    e0 = [_match(LONG, home=f"A{i}") for i in range(2)]
    e1 = [_match(LONG, home=f"B{i}", division="E1") for i in range(3)]
    assert [len(b) for b in _bets(*e0, *e1)] == [1, 1, 0, 0, 0]
    assert [len(b) for b in _bets(*e0, *e1, max_matches=3)] == [1, 1, 1, 1, 1]


def test_no_bet_from_the_day_pinnacles_odds_are_out_of_date() -> None:
    # Monday 21 July 2025 is the last slot day before 23 July; Friday 25 July is after it.
    assert [len(b) for b in _bets(_match(LONG, day=date(2025, 7, 21)))] == [1]
    assert _bets(_match(LONG, day=date(2025, 7, 25))) == [()]
    first_stale = tvp.forecast(_match(LONG, day=date(2025, 7, 23)), True, 0.0)
    assert first_stale is not None
    assert first_stale.bets == ()


def test_equal_teams_have_no_underdog_and_no_bet() -> None:
    assert _bets(_match({"B365": (3.2, 3.2, 3.2)}, (2.8, 3.3, 2.8))) == [()]


def test_without_a_soft_price_there_is_a_forecast_and_no_bet() -> None:
    assert _bets(_match({})) == [()]


def test_without_pinnacle_the_forecast_is_the_mean_odds_and_there_is_no_bet() -> None:
    match = _match(LONG, None)
    forecasts, _ = tvp.step([], [match], PARAMS)
    assert forecasts == [best_price.forecast(match, 0.0)]
    assert forecasts[0].bets == ()


def test_pinnacle_odds_with_no_margin_are_read_and_below_it_are_not() -> None:
    assert tvp.fair_probs(_match({}, (2.0, 4.0, 4.0))) == pytest.approx((0.5, 0.25, 0.25))
    assert tvp.fair_probs(_match({}, (2.1, 4.0, 4.0))) is None


def test_a_fixture_without_odds_has_no_forecast() -> None:
    assert tvp.step([], [_match({}, None)], PARAMS) == ([], None)
