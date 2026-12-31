"""Tests for the pooled quadratic calibration that reads and bets only Pinnacle's price."""

# Reads data: units

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice import units
from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.calibration import (
    football_flb_calibration_pinnacle_quadratic_pooled as mod,
)
from open_familyoffice.strategies.football.calibration import (
    football_flb_calibration_quadratic_pooled as pooled,
)

UNIT = "football-flb-calibration-pinnacle-quadratic-pooled"
BEST = "football-flb-calibration-quadratic-pooled"
DAY = date(2020, 1, 1)
PRICES = [(1.5, 4.5, 7.0), (2.0, 4.0, 5.0), (3.0, 3.4, 2.5)]
PARAMS = {"min_matches": 30, "refit_days": 90, "z_score": 0.0}


def _odds(book: str, stage: str, odds: tuple[float, float, float]) -> dict[str, float]:
    return {f"{book}.{stage}.{side}": o for side, o in zip("HDA", odds, strict=True)}


def _match(
    day: date, idx: int, quotes: dict[str, float], outcome: int | None = None, division: str = "E0"
) -> betting.Match:
    goals = {0: (1, 0), 1: (1, 1), 2: (0, 1)}.get(outcome, (None, None))
    return betting.Match(division, "2020-21", day, f"H{idx}", f"A{idx}", *goals, quotes)


def _history(extra: dict[str, float] | None = None) -> list[betting.Match]:
    """Thirty matches of two divisions, whose results don't follow Pinnacle's prices."""
    return [
        _match(
            DAY + timedelta(days=k),
            k,
            _odds("PS", "pre", PRICES[k % 3]) | (extra or {}),
            (0, 0, 2, 0, 1)[k % 5],
            ("E0", "D1")[k % 2],
        )
        for k in range(30)
    ]


def test_the_unit_loads_this_step_and_differs_from_the_best_price_unit_only_in_its_price() -> None:
    registry = units.load().strategies
    assert betting.step_for(registry[UNIT]) is mod.step
    assert registry[UNIT].tickers == registry[BEST].tickers
    assert registry[UNIT].parameters == registry[BEST].parameters
    assert registry[UNIT].benchmark == registry[BEST].benchmark


def test_pinnacle_only_keeps_nothing_but_pinnacles_pre_match_odds() -> None:
    pre = _odds("PS", "pre", (2.0, 4.0, 5.0))
    others = _odds("B365", "pre", (2.5, 4.5, 6.0)) | _odds("PS", "close", (2.1, 4.1, 5.1))
    match = _match(DAY, 1, pre | others, 0)
    kept = mod.pinnacle_only(match)
    assert kept.odds == pre
    assert (kept.key, kept.outcome, kept.division) == (match.key, 0, "E0")
    assert match.odds == pre | others


def test_read_takes_pinnacles_probabilities_and_skips_a_match_without_them() -> None:
    quotes = _odds("PS", "pre", (2.0, 4.0, 5.0)) | _odds("B365", "pre", (9.0, 9.0, 9.0))
    history = [_match(DAY, 0, quotes, 0), _match(DAY, 1, _odds("B365", "pre", PRICES[0]), 0)]
    state = mod.State()
    state.read(history)
    first = pytest.approx((0.5 / 0.95, 1.0, 0.2 / 0.95, 0.0))
    assert state.pairs == [first]
    assert state.seen == 2
    # A longer history adds only its new match.
    state.read([*history, _match(DAY, 2, quotes, 2, "D1")])
    assert state.pairs == [first, pytest.approx((0.5 / 0.95, 0.0, 0.2 / 0.95, 1.0))]
    assert state.seen == 3


def test_step_ignores_a_better_price_at_another_bookmaker() -> None:
    better = _odds("B365", "pre", (9.0, 9.0, 9.0))
    today = DAY + timedelta(days=40)
    pinnacle = _odds("PS", "pre", PRICES[0])
    forecasts, state = mod.step(_history(better), [_match(today, 90, pinnacle | better)], PARAMS)
    alone, _ = pooled.step(_history(), [_match(today, 90, pinnacle)], PARAMS)
    assert forecasts == alone
    assert [(b.bookmaker, b.odds) for b in forecasts[0].bets] == [("PS", 7.0)]
    # The state is kept: the next date reads no match twice.
    again, same = mod.step(_history(better), [_match(today, 90, pinnacle)], PARAMS, state)
    assert same is state
    assert again == alone
    assert len(state.pairs) == 30


def test_step_needs_pinnacles_price_and_a_fixture() -> None:
    other = [_match(DAY + timedelta(days=40), 90, _odds("B365", "pre", PRICES[0]))]
    assert mod.step(_history(), other, PARAMS)[0] == []
    none, state = mod.step(_history(), [], PARAMS)
    assert none == []
    assert state.seen == 30


def test_no_bet_from_the_day_when_pinnacles_odds_are_stale() -> None:
    stale = mod.PINNACLE_STALE_FROM
    quotes = _odds("PS", "pre", PRICES[0])
    before, _ = mod.step(_history(), [_match(stale - timedelta(days=1), 90, quotes)], PARAMS)
    after, _ = mod.step(_history(), [_match(stale, 90, quotes)], PARAMS)
    assert before[0].bets != ()
    assert after[0].bets == ()
    assert after[0].probs == before[0].probs
