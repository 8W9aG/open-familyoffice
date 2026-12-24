"""Tests for the odds-dispersion rule at Kalshi's asks (#3719)."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.pricing import football_odds_dispersion_kalshi as fdk

Odds = tuple[float, float, float]


def _match(books: dict[str, Odds]) -> betting.Match:
    odds = {
        f"{b}.pre.{o}": p for b, prices in books.items() for o, p in zip("HDA", prices, strict=True)
    }
    return betting.Match("E0", "2627", date(2026, 12, 5), "Home", "Away", None, None, odds)


def test_an_outcome_is_bought_when_kalshis_odds_are_over_the_bound() -> None:
    # Home: pcons = 0.5, bound 2.222. Draw and away: pcons = 0.25, bound 5.0.
    # B365's prices are over every bound, and the rule must not read them.
    books = {"Avg": (2.0, 4.0, 4.0), "KALSHI": (2.30, 4.9, 5.2), "B365": (9.0, 9.0, 9.0)}
    fc = fdk.forecast(_match(books), 0.05)
    assert fc is not None
    assert fc.bets == (betting.Bet(0, 1.0, "KALSHI", 2.30), betting.Bet(2, 1.0, "KALSHI", 5.2))
    assert fc.probs == pytest.approx((0.5, 0.25, 0.25))
    assert fc.match_key == ("2026-12-05", "Home", "Away")


def test_the_forecast_is_the_consensus_scaled_to_one() -> None:
    fc = fdk.forecast(_match({"Avg": (1.8, 3.6, 4.5), "KALSHI": (1.9, 3.7, 4.6)}), 0.05)
    assert fc is not None
    assert sum(fc.probs) == pytest.approx(1.0)
    assert fc.probs[0] == pytest.approx((1 / 1.8) / (1 / 1.8 + 1 / 3.6 + 1 / 4.5))
    assert fc.bets == ()


def test_an_outcome_whose_consensus_is_not_over_alpha_is_never_bought() -> None:
    # Away: pcons = 1/20 = 0.05, equal to alpha, so it has no bound, however high the price.
    fc = fdk.forecast(_match({"Avg": (1.2, 8.0, 20.0), "KALSHI": (1.2, 8.0, 1000.0)}), 0.05)
    assert fc is not None
    assert fc.bets == ()


@pytest.mark.parametrize("books", [{"KALSHI": (2.0, 3.0, 4.0)}, {"Avg": (2.0, 3.0, 4.0)}])
def test_a_match_without_the_consensus_or_an_offer_has_no_forecast(books: dict[str, Odds]) -> None:
    assert fdk.forecast(_match(books), 0.05) is None


def test_step_reads_alpha_and_skips_matches_without_prices() -> None:
    priced = _match({"Avg": (2.0, 4.0, 4.0), "KALSHI": (2.30, 4.50, 5.00)})
    wide, state = fdk.step([], [priced, _match({})], {})
    assert state is None
    assert [[b.outcome for b in fc.bets] for fc in wide] == [[0]]
    # At alpha 0.01, home's bound is 2.04, and the draw's and the away team's are 4.17.
    narrow, _ = fdk.step([], [priced], {"alpha": 0.01})
    assert [[b.outcome for b in fc.bets] for fc in narrow] == [[0, 1, 2]]
