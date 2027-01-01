"""Tests for the odds-dispersion rule at named bookmakers' prices at or under Max."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.pricing import (
    football_odds_dispersion_named_within_max as fdw,
)

Odds = tuple[float, float, float]
BEFORE = date(2024, 1, 6)
AFTER = date(2025, 8, 9)


def _match(books: dict[str, Odds], played: date = BEFORE) -> betting.Match:
    odds = {
        f"{b}.pre.{o}": p for b, prices in books.items() for o, p in zip("HDA", prices, strict=True)
    }
    return betting.Match("E0", "2526", played, "Home", "Away", None, None, odds)


def test_only_named_prices_at_or_under_max_are_backed() -> None:
    # Home: pcons = 0.5, bound 2.222. B365 (2.40) is above Max (2.30) and skipped; WH (2.30)
    # equals Max and is backed.
    # Draw: pcons = 0.25, bound 5.0. Both named books are above Max (4.10), so none qualifies.
    # Away: pcons = 0.25, bound 5.0. B365 (5.30) <= Max (5.50), WH (5.10) <= Max (5.50) -> B365
    # wins by price even though "WH" > "B365" alphabetically.
    books = {
        "Avg": (2.0, 4.0, 4.0),
        "Max": (2.30, 4.10, 5.50),
        "B365": (2.40, 5.20, 5.30),
        "WH": (2.30, 5.30, 5.10),
    }
    fc = fdw.forecast(_match(books), 0.05)
    assert fc is not None
    assert fc.bets == (betting.Bet(0, 1.0, "WH", 2.30), betting.Bet(2, 1.0, "B365", 5.30))
    assert fc.probs == pytest.approx((0.5, 0.25, 0.25))
    assert fc.match_key == ("2024-01-06", "Home", "Away")


def test_boundary_conditions_on_alpha_and_bound() -> None:
    # Home: pcons = 0.5, bound 1/0.45 = 2.222...; 2.22 is under bound.
    # Draw: pcons = 0.25, bound 5.0; exactly 5.0 is not strictly above 5.0.
    # Away: pcons = 0.05 == alpha -> never backed even when price <= Max is huge.
    books = {
        "Avg": (2.0, 4.0, 20.0),
        "Max": (3.0, 6.0, 1000.0),
        "B365": (2.22, 5.0, 1000.0),
    }
    fc = fdw.forecast(_match(books), 0.05)
    assert fc is not None
    assert fc.bets == ()


@pytest.mark.parametrize(
    "books",
    [
        {"Max": (2.5, 4.5, 4.5), "B365": (2.0, 3.0, 4.0)},  # missing Avg
        {"Avg": (2.0, 3.0, 4.0), "B365": (2.0, 3.0, 4.0)},  # missing Max
        {"Avg": (2.0, 3.0, 4.0), "Max": (3.0, 4.0, 5.0)},  # no named book
    ],
)
def test_missing_avg_max_or_named_books_returns_none(books: dict[str, Odds]) -> None:
    assert fdw.forecast(_match(books), 0.05) is None


def test_pinnacle_is_excluded_from_stale_date_onward() -> None:
    books = {
        "Avg": (2.0, 4.0, 4.0),
        "Max": (2.50, 4.50, 4.50),
        "PS": (2.30, 4.0, 4.0),
        "B365": (2.25, 4.0, 4.0),
    }
    before = fdw.forecast(_match(books, BEFORE), 0.05)
    after = fdw.forecast(_match(books, AFTER), 0.05)
    assert before is not None and after is not None
    assert before.bets == (betting.Bet(0, 1.0, "PS", 2.30),)
    assert after.bets == (betting.Bet(0, 1.0, "B365", 2.25),)


def test_step_reads_alpha_and_scales_forecast_probs() -> None:
    priced = _match({"Avg": (2.0, 3.2, 5.0), "Max": (2.5, 4.0, 6.0), "B365": (2.30, 3.50, 5.50)})
    bare = _match({})
    wide, state = fdw.step([], [priced, bare], {"alpha": 0.05})
    assert state is None
    assert len(wide) == 1
    assert wide[0].probs == pytest.approx((0.5 / 1.0125, 0.3125 / 1.0125, 0.2 / 1.0125))
    assert [b.outcome for b in wide[0].bets] == [0]
    narrow, _ = fdw.step([], [priced], {"alpha": 0.01})
    assert [b.outcome for b in narrow[0].bets] == [0, 1, 2]
    default, _ = fdw.step([], [priced], {})
    assert default == wide
