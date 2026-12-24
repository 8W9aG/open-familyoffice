"""Tests for the rule that backs strong favourites at Pinnacle's own pre-closing price."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football import (
    football_strong_favourites_other_divisions as fsf,
)

Prices = tuple[float, float, float]
# Pinnacle's prices with a margin: the scaled probabilities are 0.65, 0.22 and 0.13.
PINNACLE = (1.0 / 0.65 / 1.02, 1.0 / 0.22 / 1.02, 1.0 / 0.13 / 1.02)


def _match(
    books: dict[str, Prices], division: str = "P1", played: date = date(2024, 1, 6)
) -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    return betting.Match(division, "2324", played, "Home", "Away", None, None, odds)


def test_a_home_team_over_the_floor_is_backed_at_pinnacles_price() -> None:
    match = _match({"PS": PINNACLE, "B365": (1.6, 4.0, 8.0)})
    fc = fsf.forecast(match, 0.6)
    assert fc is not None
    assert fc.match_key == match.key
    assert fc.bets == (betting.Bet(0, 1.0, "PS", PINNACLE[0]),)
    assert fc.probs == pytest.approx((0.65, 0.22, 0.13))


def test_an_away_team_over_the_floor_is_backed() -> None:
    fc = fsf.forecast(_match({"PS": PINNACLE[::-1]}), 0.6)
    assert fc is not None and fc.bets == (betting.Bet(2, 1.0, "PS", PINNACLE[0]),)


def test_a_team_under_the_floor_is_not_backed() -> None:
    assert (fc := fsf.forecast(_match({"PS": PINNACLE}), 0.66)) is not None
    assert fc.bets == ()
    assert (low := fsf.forecast(_match({"PS": PINNACLE}), 0.64)) is not None
    assert low.bets == (betting.Bet(0, 1.0, "PS", PINNACLE[0]),)


def test_a_team_exactly_at_the_floor_is_not_backed() -> None:
    # Implied probabilities 0.5, 0.25 and 0.25 sum to 1, so the fair home probability is 0.5.
    assert (fc := fsf.forecast(_match({"PS": (2.0, 4.0, 4.0)}), 0.5)) is not None
    assert fc.bets == ()


def test_the_draw_is_never_backed() -> None:
    draw = (1.0 / 0.2 / 1.02, 1.0 / 0.7 / 1.02, 1.0 / 0.1 / 1.02)
    assert (fc := fsf.forecast(_match({"PS": draw}), 0.6)) is not None
    assert fc.bets == ()


def test_no_bet_without_pinnacle_or_from_its_stale_date() -> None:
    soft = {"B365": (1.3, 5.0, 9.0)}
    without = fsf.forecast(_match(soft), 0.6)
    assert without is not None and without.bets == ()
    stale = fsf.forecast(_match({"PS": PINNACLE}, played=date(2025, 7, 23)), 0.6)
    assert stale is not None and stale.bets == ()
    before = fsf.forecast(_match({"PS": PINNACLE}, played=date(2025, 7, 22)), 0.6)
    assert before is not None and before.bets == (betting.Bet(0, 1.0, "PS", PINNACLE[0]),)


def test_no_forecast_when_no_bookmaker_has_all_three_prices() -> None:
    assert fsf.forecast(_match({}), 0.6) is None


def test_step_forecasts_each_priced_fixture_and_reads_min_prob() -> None:
    priced = _match({"PS": PINNACLE}, division="E3")
    forecasts, state = fsf.step([], [priced, _match({})], {"min_prob": 0.6})
    assert state is None
    assert [fc.bets for fc in forecasts] == [(betting.Bet(0, 1.0, "PS", PINNACLE[0]),)]
    assert fsf.step([], [priced], {"min_prob": 0.7})[0][0].bets == ()


def test_step_takes_a_floor_of_0_6_when_none_is_set() -> None:
    near = (1.0 / 0.61 / 1.02, 1.0 / 0.25 / 1.02, 1.0 / 0.14 / 1.02)
    assert fsf.step([], [_match({"PS": near})], {})[0][0].bets[0].outcome == 0
    under = (1.0 / 0.59 / 1.02, 1.0 / 0.25 / 1.02, 1.0 / 0.16 / 1.02)
    assert fsf.step([], [_match({"PS": under})], {})[0][0].bets == ()
