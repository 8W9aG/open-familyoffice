"""Tests for the odds-dispersion football strategy (Kaunitz, Zhong and Kreiner 2017)."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.pricing import football_odds_dispersion as fod

Odds = tuple[float, float, float] | None


def _match(avg: Odds, best: Odds) -> betting.Match:
    odds: dict[str, float] = {}
    for book, prices in (("Avg", avg), ("Max", best)):
        if prices is not None:
            odds |= {f"{book}.pre.{o}": p for o, p in zip("HDA", prices, strict=True)}
    return betting.Match("E0", "2324", date(2024, 1, 6), "Home", "Away", None, None, odds)


def test_a_best_price_over_the_bound_is_backed_at_that_price() -> None:
    # Home: pcons = 0.5, bound 1 / 0.45 = 2.222; the best price 2.30 is over it.
    # Draw: pcons = 0.25, bound 5.0; 4.50 is under it.
    # Away: pcons = 0.25, bound 5.0; 5.00 is not over it.
    fc = fod.forecast(_match((2.0, 4.0, 4.0), (2.30, 4.50, 5.00)), 0.05)
    assert fc is not None
    assert fc.bets == (betting.Bet(0, 1.0, "Max", 2.30),)
    assert fc.match_key == ("2024-01-06", "Home", "Away")


def test_the_forecast_is_the_consensus_scaled_to_one() -> None:
    fc = fod.forecast(_match((2.0, 4.0, 4.0), (2.0, 4.0, 4.0)), 0.05)
    assert fc is not None
    assert fc.probs == pytest.approx((0.5, 0.25, 0.25))
    assert fc.bets == ()
    margin = fod.forecast(_match((2.0, 3.2, 4.0), (2.0, 3.2, 4.0)), 0.05)
    assert margin is not None
    # 1/2 + 1/3.2 + 1/4 = 1.0625, the bookmakers' margin, which the scaling takes out.
    assert margin.probs == pytest.approx((0.5 / 1.0625, 0.3125 / 1.0625, 0.25 / 1.0625))


def test_an_outcome_whose_consensus_is_under_alpha_is_never_backed() -> None:
    # Away: pcons = 1/25 = 0.04 < alpha, so no bound exists, however high the best price.
    fc = fod.forecast(_match((1.2, 8.0, 25.0), (1.2, 8.0, 1000.0)), 0.05)
    assert fc is not None
    assert fc.bets == ()
    # Away: pcons = 1/20 = 0.05, equal to alpha, has no bound either.
    edge = fod.forecast(_match((1.2, 8.0, 20.0), (1.2, 8.0, 1000.0)), 0.05)
    assert edge is not None
    assert edge.bets == ()


@pytest.mark.parametrize("avg,best", [(None, (2.0, 3.0, 4.0)), ((2.0, 3.0, 4.0), None)])
def test_a_fixture_without_mean_or_best_odds_has_no_forecast(avg, best) -> None:  # type: ignore[no-untyped-def]
    assert fod.forecast(_match(avg, best), 0.05) is None


def test_step_reads_alpha_and_skips_fixtures_without_odds() -> None:
    priced, bare = _match((2.0, 4.0, 4.0), (2.30, 4.50, 5.00)), _match(None, None)
    wide, state = fod.step([], [priced, bare], {"alpha": 0.05})
    assert state is None
    assert [len(fc.bets) for fc in wide] == [1]
    # A smaller margin backs more: at alpha 0.01, home's bound is 2.04 and draw's 4.17.
    narrow, _ = fod.step([], [priced], {"alpha": 0.01})
    assert [b.outcome for b in narrow[0].bets] == [0, 1, 2]
    default, _ = fod.step([], [priced], {})
    assert default == wide
