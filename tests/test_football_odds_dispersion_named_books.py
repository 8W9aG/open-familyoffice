"""Tests for the odds-dispersion rule at the named bookmakers' best price."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.pricing import (
    football_odds_dispersion_named_books as fdn,
)

Odds = tuple[float, float, float]
BEFORE = date(2024, 1, 6)  # before Pinnacle's prices went out of date
AFTER = date(2025, 8, 9)  # after them


def _match(books: dict[str, Odds], played: date = BEFORE) -> betting.Match:
    odds = {
        f"{b}.pre.{o}": p for b, prices in books.items() for o, p in zip("HDA", prices, strict=True)
    }
    return betting.Match("E0", "2526", played, "Home", "Away", None, None, odds)


def test_each_outcome_is_backed_at_its_best_named_price_over_the_bound() -> None:
    # Home: pcons = 0.5, bound 2.222; B365's 2.30 is the best named price and over it.
    # Draw: pcons = 0.25, bound 5.0; WH's 4.50 is the best and under it.
    # Away: pcons = 0.25, bound 5.0; WH's 5.20 is over it. Max's 9.0 names no bookmaker.
    books = {
        "Avg": (2.0, 4.0, 4.0),
        "Max": (9.0, 9.0, 9.0),
        "B365": (2.30, 4.0, 4.0),
        "WH": (2.1, 4.5, 5.2),
    }
    m = _match(books)
    fc = fdn.forecast(m, 0.05)
    assert fc is not None
    assert fc.bets == (betting.Bet(0, 1.0, "B365", 2.30), betting.Bet(2, 1.0, "WH", 5.2))
    assert fc.probs == pytest.approx((0.5, 0.25, 0.25))
    assert fc.match_key == ("2024-01-06", "Home", "Away")


def test_an_outcome_whose_consensus_is_not_over_alpha_is_never_backed() -> None:
    # Away: pcons = 1/20 = 0.05, equal to alpha, so it has no bound, however high the price.
    m = _match({"Avg": (1.2, 8.0, 20.0), "B365": (1.2, 8.0, 1000.0)})
    fc = fdn.forecast(m, 0.05)
    assert fc is not None
    assert fc.bets == ()


@pytest.mark.parametrize(
    "books",
    [{"B365": (2.0, 3.0, 4.0)}, {"Avg": (2.0, 3.0, 4.0), "Max": (3.0, 4.0, 5.0)}],
)
def test_a_fixture_without_mean_odds_or_a_named_price_has_no_forecast(books) -> None:  # type: ignore[no-untyped-def]
    assert fdn.forecast(_match(books), 0.05) is None


def test_pinnacle_is_read_only_before_its_prices_went_out_of_date() -> None:
    books = {"Avg": (2.0, 4.0, 4.0), "PS": (2.30, 4.0, 4.0), "B365": (2.25, 4.0, 4.0)}
    before = fdn.forecast(_match(books, BEFORE), 0.05)
    after = fdn.forecast(_match(books, AFTER), 0.05)
    assert before is not None and after is not None
    assert before.bets == (betting.Bet(0, 1.0, "PS", 2.30),)
    assert after.bets == (betting.Bet(0, 1.0, "B365", 2.25),)
    assert "PS" in fdn.named_books(_match(books, BEFORE))
    assert "PS" not in fdn.named_books(_match(books, AFTER))
    only_pinnacle = {"Avg": (2.0, 4.0, 4.0), "PS": (2.30, 4.0, 4.0)}
    assert fdn.forecast(_match(only_pinnacle, AFTER), 0.05) is None


def test_step_reads_alpha_and_skips_fixtures_without_odds() -> None:
    priced = _match({"Avg": (2.0, 4.0, 4.0), "B365": (2.30, 4.50, 5.00)})
    bare = _match({})
    wide, state = fdn.step([], [priced, bare], {"alpha": 0.05})
    assert state is None
    assert [[b.outcome for b in fc.bets] for fc in wide] == [[0]]
    # At alpha 0.01, home's bound is 2.04, draw's 4.17 and away's 4.17.
    narrow, _ = fdn.step([], [priced], {"alpha": 0.01})
    assert [b.outcome for b in narrow[0].bets] == [0, 1, 2]
    default, _ = fdn.step([], [priced], {})
    assert default == wide


def test_the_forecast_takes_the_margin_out_of_the_consensus() -> None:
    # 1/2 + 1/3.2 + 1/5 = 1.0125, the bookmakers' margin, which the scaling takes out.
    fc = fdn.forecast(_match({"Avg": (2.0, 3.2, 5.0), "B365": (2.0, 3.2, 5.0)}), 0.05)
    assert fc is not None
    assert fc.probs == pytest.approx((0.5 / 1.0125, 0.3125 / 1.0125, 0.2 / 1.0125))


def test_pinnacle_is_left_out_from_the_day_its_prices_went_out_of_date() -> None:
    on_the_day = _match({}, fdn.PINNACLE_STALE_FROM)
    assert "PS" not in fdn.named_books(on_the_day)
