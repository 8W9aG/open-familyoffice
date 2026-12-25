"""Tests for the every-draw football strategy on the divisions other than D1."""

from __future__ import annotations

from datetime import date

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football import football_draws_other_divisions as fdo


def _odds(books: dict[str, tuple[float, float, float]]) -> dict[str, float]:
    return {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}


def _fixture(home: str, books: dict[str, tuple[float, float, float]]) -> betting.Match:
    return betting.Match("E0", "2425", date(2024, 9, 1), home, "Away", None, None, _odds(books))


def test_step_bets_the_draw_at_the_best_price_even_with_a_heavy_favourite() -> None:
    lopsided = _fixture("Big", {"B365": (1.10, 9.0, 21.0), "WH": (1.12, 9.5, 19.0)})
    forecasts, state = fdo.step([], [lopsided], {"unit_stake": 0.01})
    assert state is None
    (fc,) = forecasts
    assert fc.match_key == lopsided.key
    assert fc.bets == (betting.Bet(1, 1.0, "WH", 9.5),)
    assert abs(sum(fc.probs) - 1.0) < 1e-12
    assert fc.probs[0] > 0.8


def test_step_skips_a_fixture_without_three_prices() -> None:
    priced = _fixture("Priced", {"B365": (2.5, 3.2, 2.9)})
    bare = _fixture("Bare", {"Avg": (2.5, 3.2, 2.9)})  # a summary, not an individual book
    forecasts, _ = fdo.step([], [priced, bare], {})
    assert [fc.match_key for fc in forecasts] == [priced.key]
    assert forecasts[0].bets == (betting.Bet(1, 1.0, "B365", 3.2),)


def test_step_finds_the_module_by_the_strategy_id() -> None:
    class _Unit:
        id = "football-draws-other-divisions"

    assert betting.step_for(_Unit()) is fdo.step  # type: ignore[arg-type]
