"""Tests for the rule that stakes the Pinnacle-value favourite by a fraction of Kelly."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football import football_favourites_pinnacle_value_kelly as fpk

Prices = tuple[float, float, float]
# Pinnacle's prices with a margin: the scaled probabilities are 0.6, 0.25 and 0.15.
PINNACLE = (1.0 / 0.6 / 1.02, 1.0 / 0.25 / 1.02, 1.0 / 0.15 / 1.02)


def _match(books: dict[str, Prices], played: date = date(2024, 1, 6)) -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    return betting.Match("E3", "2324", played, "Home", "Away", None, None, odds)


def test_kelly_stake_is_the_fraction_of_the_full_kelly_stake() -> None:
    # Full Kelly at p 0.6 and odds 1.8: (1.08 - 1) / 0.8 = 0.1.
    assert fpk.kelly_stake(0.6, 1.8, 0.5) == pytest.approx(0.05)
    assert fpk.kelly_stake(0.6, 1.8, 0.25) == pytest.approx(0.025)
    assert fpk.kelly_stake(0.55, 1.9, 0.5) == pytest.approx(0.5 * (0.55 * 1.9 - 1.0) / 0.9)


def test_kelly_stake_is_0_without_an_edge_and_capped_at_max_stake() -> None:
    assert fpk.kelly_stake(0.5, 1.8, 0.5) == 0.0
    assert fpk.kelly_stake(1.0 / 1.8, 1.8, 0.5) == pytest.approx(0.0)
    assert fpk.kelly_stake(0.9, 1.8, 1.0) == fpk.MAX_STAKE
    assert fpk.kelly_stake(0.9, 1.8, 0.01) < fpk.MAX_STAKE


def test_the_bet_is_the_flat_rules_bet_with_a_kelly_stake_in_units() -> None:
    match = _match({"PS": PINNACLE, "B365": (1.7, 3.5, 7.5)})
    fc = fpk.forecast(match, 0.0, 0.5, 0.01)
    assert fc is not None
    assert fc.match_key == match.key
    assert fc.probs == pytest.approx((0.6, 0.25, 0.15))
    (bet,) = fc.bets
    assert (bet.outcome, bet.bookmaker, bet.odds) == (0, "B365", 1.7)
    # Half of (0.6 * 1.7 - 1) / 0.7 of the bankroll, in units of 1% of it.
    assert bet.stake == pytest.approx(0.5 * 0.02 / 0.7 / 0.01)
    larger = fpk.forecast(match, 0.0, 0.5, 0.005)
    assert larger is not None and larger.bets[0].stake == pytest.approx(2 * bet.stake)


def test_no_bet_when_the_flat_rule_has_none() -> None:
    fc = fpk.forecast(_match({"PS": PINNACLE, "B365": (1.6, 3.5, 6.0)}), 0.0, 0.5, 0.01)
    assert fc is not None and fc.bets == ()
    assert fpk.forecast(_match({}), 0.0, 0.5, 0.01) is None


def test_a_bet_whose_stake_rounds_to_0_is_dropped() -> None:
    match = _match({"PS": PINNACLE, "B365": (1.7, 3.5, 6.0)})
    fc = fpk.forecast(match, 0.0, 0.0, 0.01)
    assert fc is not None and fc.bets == ()


def test_step_reads_its_parameters_and_their_defaults() -> None:
    priced = _match({"PS": PINNACLE, "B365": (1.7, 3.5, 6.0)})
    forecasts, state = fpk.step([], [priced, _match({})], {})
    assert state is None
    assert len(forecasts) == 1
    assert forecasts[0].bets[0].stake == pytest.approx(0.5 * 0.02 / 0.7 / betting.UNIT_STAKE)
    params = {"min_edge": 0.0, "kelly_fraction": 0.25, "unit_stake": 0.02}
    (fc,), _ = fpk.step([], [priced], params)
    assert fc.bets[0].stake == pytest.approx(0.25 * 0.02 / 0.7 / 0.02)
    assert fpk.step([], [priced], {"min_edge": 0.05})[0][0].bets == ()
