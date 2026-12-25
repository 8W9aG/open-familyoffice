"""Tests for the low-scoring draws football strategy."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.pricing import football_low_scoring_draws as fld

Prices = tuple[float, float, float]
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
PARAMS = {"window": 3, "max_goals": 2.0}
DAY = date(2024, 1, 6)


def _match(
    home: str,
    away: str,
    goals: tuple[int, int] | None,
    day: date = DAY,
    season: str = "2324",
    division: str = "F2",
    books: dict[str, Prices] | None = None,
) -> betting.Match:
    quotes = BOOKS if books is None else books
    odds = {f"{b}.pre.{o}": p for b, q in quotes.items() for o, p in zip("HDA", q, strict=True)}
    h, a = (None, None) if goals is None else goals
    return betting.Match(division, season, day, home, away, h, a, odds)


def _ago(days: int) -> date:
    return DAY - timedelta(days=days)


# Dull: totals 1, 2, 3 (mean 2.0). Tight: totals 0, 2, 1 (mean 1.0), its first in last season.
# Open: totals 4, 3, 2 (mean 3.0). Short: two matches only.
HISTORY = [
    _match("Tight", "X1", (0, 0), _ago(40), season="2223"),
    _match("Dull", "X2", (1, 0), _ago(30)),
    _match("X3", "Tight", (1, 1), _ago(30)),
    _match("Open", "X4", (2, 2), _ago(30)),
    _match("Dull", "X5", (1, 1), _ago(20)),
    _match("Tight", "X6", (1, 0), _ago(20)),
    _match("X7", "Open", (2, 1), _ago(20)),
    _match("Short", "X8", (0, 0), _ago(20)),
    _match("X9", "Dull", (2, 1), _ago(10)),
    _match("Open", "X10", (1, 1), _ago(10)),
    _match("Short", "X11", (1, 0), _ago(10)),
]


def _records(history: list[betting.Match], window: int = 3) -> fld.Records:
    records = fld.Records(window)
    records.read(history)
    return records


@pytest.mark.parametrize(
    ("team", "low"),
    [
        ("Dull", True),  # mean exactly 2.0
        ("Tight", True),  # mean 1.0, with a match from last season
        ("Open", False),  # mean 3.0
        ("Short", False),  # only two matches
        ("Newcomer", False),  # no matches
    ],
)
def test_a_low_scoring_team_has_a_full_window_at_or_below_the_limit(team: str, low: bool) -> None:
    fixture = _match(team, "Y", None)
    assert _records(HISTORY).low_scoring(fixture, team, 2.0) is low


def test_only_the_last_matches_of_the_window_count() -> None:
    records = _records([*HISTORY, _match("Open", "Y", (0, 0), _ago(5))])
    # Open's last three totals are now 3, 2 and 0: a mean of 5/3.
    assert records.low_scoring(_match("Open", "Y", None), "Open", 2.0)


def test_matches_in_another_division_do_not_count() -> None:
    records = _records(HISTORY)
    assert not records.low_scoring(_match("Dull", "Y", None, division="I2"), "Dull", 2.0)


def test_a_match_with_a_score_missing_is_skipped() -> None:
    half = betting.Match("F2", "2324", _ago(1), "Dull", "Y", 5, None, {})
    unplayed = _match("Dull", "Y", None, _ago(1))
    records = _records([*HISTORY, half, unplayed])
    assert records.low_scoring(_match("Dull", "Y", None), "Dull", 2.0)


def test_read_adds_only_the_new_matches() -> None:
    records = _records(HISTORY[:5])
    records.read(HISTORY)
    assert records.seen == len(HISTORY)
    assert records.goals[("F2", "Dull")] == fld.deque([1, 2, 3])


@pytest.mark.parametrize(
    ("home", "away", "bet"),
    [
        ("Dull", "Tight", True),
        ("Tight", "Dull", True),
        ("Dull", "Open", False),  # the away team is not low-scoring
        ("Open", "Tight", False),  # the home team is not low-scoring
        ("Short", "Tight", False),  # the home team has too few matches
    ],
)
def test_it_backs_the_draw_when_both_teams_are_low_scoring(home: str, away: str, bet: bool) -> None:
    forecasts, _ = fld.step(HISTORY, [_match(home, away, None)], PARAMS)
    assert [b.outcome for b in forecasts[0].bets] == ([fld.DRAW] if bet else [])


def test_the_bet_is_one_unit_at_the_best_draw_price() -> None:
    books = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8), "PS": (2.2, 3.2, 4.0)}
    forecasts, _ = fld.step(HISTORY, [_match("Dull", "Tight", None, books=books)], PARAMS)
    (bet,) = forecasts[0].bets
    assert (bet.stake, bet.bookmaker, bet.odds) == (1.0, "B365", 3.4)


def test_the_forecast_is_the_scaled_mean_odds() -> None:
    forecasts, _ = fld.step(HISTORY, [_match("A", "B", None)], PARAMS)
    mean = [(1 / 2.0 + 1 / 2.1) / 2, (1 / 3.4 + 1 / 3.3) / 2, (1 / 3.6 + 1 / 3.8) / 2]
    assert forecasts[0].probs == pytest.approx([m / sum(mean) for m in mean])
    assert forecasts[0].match_key == (DAY.isoformat(), "A", "B")
    assert forecasts[0].bets == ()


def test_a_fixture_with_no_prices_has_no_forecast() -> None:
    forecasts, _ = fld.step(HISTORY, [_match("Dull", "Tight", None, books={})], PARAMS)
    assert forecasts == []


def test_the_parameters_set_the_window_and_the_limit() -> None:
    fixture = [_match("Dull", "Open", None)]
    forecasts, _ = fld.step(HISTORY, fixture, {"window": 3, "max_goals": 3.0})
    assert [b.outcome for b in forecasts[0].bets] == [fld.DRAW]
    forecasts, _ = fld.step(HISTORY, [_match("Short", "Tight", None)], {**PARAMS, "window": 2})
    assert [b.outcome for b in forecasts[0].bets] == [fld.DRAW]


def test_step_keeps_its_records_across_dates() -> None:
    _, records = fld.step(HISTORY[:5], [], PARAMS)
    forecasts, again = fld.step(HISTORY, [_match("Dull", "Tight", None)], PARAMS, records)
    assert again is records
    assert [b.outcome for b in forecasts[0].bets] == [fld.DRAW]


def test_results_after_an_unplayed_match_are_read() -> None:
    later = [_match("Dull", "Y", None, _ago(5)), _match("Open", "Y", (0, 0), _ago(4))]
    records = _records([*HISTORY, *later])
    # Open's last three totals are 3, 2 and 0 only when the result after the gap is read.
    assert records.low_scoring(_match("Open", "Y", None), "Open", 2.0)
