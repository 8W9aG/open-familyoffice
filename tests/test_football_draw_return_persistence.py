"""Tests for the draw-return persistence football strategy."""

from __future__ import annotations

from datetime import date

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.calibration import (
    football_draw_return_persistence as fdp,
)

PARAMS = {"window_months": 12, "min_matches": 2, "min_return": 0.0, "unit_stake": 0.01}
PRICES = {"B365": (2.5, 3.2, 2.9), "WH": (2.4, 3.5, 3.0)}


def _odds(books: dict[str, tuple[float, float, float]]) -> dict[str, float]:
    return {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}


def _match(
    played: date,
    goals: tuple[int, int] | None,
    division: str = "D2",
    books: dict[str, tuple[float, float, float]] | None = None,
) -> betting.Match:
    home, away = goals if goals is not None else (None, None)
    odds = _odds(PRICES if books is None else books)
    return betting.Match(division, "1516", played, f"H{played}", "Away", home, away, odds)


def test_month_index_counts_months_in_order() -> None:
    dec = fdp.month_index(_match(date(2015, 12, 31), None))
    jan = fdp.month_index(_match(date(2016, 1, 1), None))
    assert jan - dec == 1
    assert dec == 2015 * 12 + 11


def test_records_sum_draw_returns_at_the_best_price_by_month() -> None:
    records = fdp.Records()
    history = [
        _match(date(2015, 9, 1), None),  # unplayed: not counted
        _match(date(2015, 9, 2), (0, 0), books={"Avg": (2.5, 3.2, 2.9)}),  # no book: skipped
        _match(date(2015, 9, 5), (1, 1)),  # a draw at WH's 3.5: +2.5
        _match(date(2015, 9, 12), (2, 0)),  # not a draw: -1
    ]
    records.read(history)
    sep = fdp.month_index(history[2])
    assert records.count[("D2", sep)] == 2
    assert abs(records.total[("D2", sep)] - 1.5) < 1e-12
    assert records.seen == 4
    records.read(history)  # a second read of the same matches adds nothing
    assert records.count[("D2", sep)] == 2


def test_window_reads_only_the_months_before_the_fixture() -> None:
    records = fdp.Records()
    records.read(
        [
            _match(date(2014, 9, 30), (1, 1)),  # thirteen months before: outside the window
            _match(date(2014, 10, 1), (2, 1)),  # first month of the window
            _match(date(2015, 9, 30), (1, 1)),  # last month of the window
            _match(date(2015, 10, 3), (1, 1)),  # the fixture's own month: outside
        ]
    )
    count, total = records.window("D2", fdp.month_index(_match(date(2015, 10, 14), None)), 12)
    assert count == 2
    assert abs(total - 1.5) < 1e-12
    assert records.window("E0", fdp.month_index(_match(date(2015, 10, 14), None)), 12) == (0, 0)


def test_step_bets_the_draw_after_a_window_with_a_positive_draw_return() -> None:
    history = [_match(date(2015, 3, 7), (1, 1)), _match(date(2015, 4, 4), (2, 0))]
    fixture = _match(date(2015, 10, 14), None)
    forecasts, records = fdp.step(history, [fixture], PARAMS)
    (fc,) = forecasts
    assert fc.match_key == fixture.key
    assert fc.bets == (betting.Bet(1, 1.0, "WH", 3.5),)
    assert abs(sum(fc.probs) - 1.0) < 1e-12
    again, kept = fdp.step(history, [fixture], PARAMS, records)
    assert kept is records
    assert again[0].bets == fc.bets


def test_step_skips_the_draw_after_a_window_with_a_negative_draw_return() -> None:
    history = [_match(date(2015, 3, 7), (1, 0)), _match(date(2015, 4, 4), (2, 0))]
    fixture = _match(date(2015, 10, 14), None)
    (fc,), _ = fdp.step(history, [fixture], PARAMS)
    assert fc.match_key == fixture.key
    assert fc.bets == ()
    assert abs(sum(fc.probs) - 1.0) < 1e-12


def test_step_compares_the_mean_draw_return_with_the_threshold() -> None:
    # The window sums to +1.5 over 2 matches: a mean of 0.75, below a threshold of 1.
    history = [_match(date(2015, 3, 7), (1, 1)), _match(date(2015, 4, 4), (2, 0))]
    fixture = _match(date(2015, 10, 14), None)
    (fc,), _ = fdp.step(history, [fixture], {**PARAMS, "min_return": 1.0})
    assert fc.bets == ()
    (fc,), _ = fdp.step(history, [fixture], {**PARAMS, "min_return": 0.7})
    assert fc.bets == (betting.Bet(1, 1.0, "WH", 3.5),)


def test_step_skips_the_draw_at_a_return_of_exactly_the_threshold() -> None:
    # A draw at 2.0 returns +1 and a loss -1: the mean is 0, which is not above 0.
    even = {"B365": (2.0, 2.0, 2.0)}
    history = [_match(date(2015, 3, 7), (1, 1), books=even), _match(date(2015, 4, 4), (2, 0))]
    (fc,), _ = fdp.step(history, [_match(date(2015, 10, 14), None)], PARAMS)
    assert fc.bets == ()


def test_step_skips_the_draw_with_too_few_matches_in_the_window() -> None:
    history = [_match(date(2015, 3, 7), (1, 1))]
    (fc,), _ = fdp.step(history, [_match(date(2015, 10, 14), None)], PARAMS)
    assert fc.bets == ()


def test_step_reads_only_the_fixtures_own_division() -> None:
    history = [_match(date(2015, 3, 7), (1, 1), "E0"), _match(date(2015, 4, 4), (1, 1), "E0")]
    fixture = _match(date(2015, 10, 14), None, "D2")
    (fc,), _ = fdp.step(history, [fixture], PARAMS)
    assert fc.bets == ()


def test_step_skips_a_fixture_without_three_prices() -> None:
    bare = _match(date(2015, 10, 14), None, books={"Avg": (2.5, 3.2, 2.9)})
    forecasts, _ = fdp.step([], [bare], PARAMS)
    assert forecasts == []


def test_step_finds_the_module_by_the_strategy_id() -> None:
    class _Unit:
        id = "football-draw-return-persistence"

    assert betting.step_for(_Unit()) is fdp.step  # type: ignore[arg-type]
