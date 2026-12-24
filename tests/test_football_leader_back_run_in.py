"""Tests for the leader back in the run-in football strategy."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football import football_leader_back_run_in as flb
from open_familyoffice.units import Strategy

Prices = tuple[float, float, float]
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
PARAMS = {"run_in": 0.75}
DAY = date(2024, 4, 6)


def _match(
    home: str,
    away: str,
    goals: tuple[int, int] | None = None,
    day: date = DAY,
    season: str = "2324",
    books: dict[str, Prices] | None = None,
) -> betting.Match:
    quotes = BOOKS if books is None else books
    odds = {f"{b}.pre.{o}": p for b, q in quotes.items() for o, p in zip("HDA", q, strict=True)}
    h, a = (None, None) if goals is None else goals
    return betting.Match("E2", season, day, home, away, h, a, odds)


# Three teams, so 4 rounds, and the run-in starts at 3 matches played (0.75 * 4).
# After these, A leads with 7 points from 3 matches, C has 4 from 2, B 0 from 3.
HISTORY = [
    _match("A", "B", (2, 0), DAY - timedelta(days=28)),
    _match("C", "A", (1, 1), DAY - timedelta(days=21)),
    _match("B", "C", (0, 1), DAY - timedelta(days=14)),
    _match("A", "B", (1, 0), DAY - timedelta(days=7)),
]


@pytest.mark.parametrize(
    ("history", "home", "away", "side"),
    [
        (HISTORY, "C", "A", flb.AWAY),  # the leader is away: back the away team
        (HISTORY, "A", "C", flb.HOME),  # the leader is at home: back the home team
        (HISTORY, "B", "C", None),  # the leader doesn't play
        (HISTORY[:3], "A", "C", None),  # the leader has played 2 of 4 rounds: not yet the run-in
        ([_match("X", "Y", (1, 1))], "X", "Y", None),  # level on all three: no leader
    ],
)
def test_it_backs_the_leader_in_its_run_in(
    history: list[betting.Match], home: str, away: str, side: int | None
) -> None:
    forecasts, _ = flb.step(history, [_match(home, away)], PARAMS)
    assert [b.outcome for b in forecasts[0].bets] == ([] if side is None else [side])


def test_the_run_in_parameter_sets_where_the_run_in_starts() -> None:
    forecasts, _ = flb.step(HISTORY, [_match("A", "C")], {"run_in": 0.8})
    assert forecasts[0].bets == ()
    forecasts, _ = flb.step(HISTORY[:3], [_match("A", "C")], {"run_in": 0.5})
    assert [b.outcome for b in forecasts[0].bets] == [flb.HOME]


def test_a_fixture_of_another_season_is_not_bet() -> None:
    forecasts, _ = flb.step(HISTORY, [_match("A", "C", season="2425")], PARAMS)
    assert forecasts[0].bets == ()


def test_the_bet_is_one_unit_at_the_best_price() -> None:
    forecasts, _ = flb.step(HISTORY, [_match("A", "C")], PARAMS)
    (bet,) = forecasts[0].bets
    assert (bet.stake, bet.bookmaker, bet.odds) == (1.0, "WH", 2.1)


def test_a_fixture_with_no_prices_has_no_forecast() -> None:
    forecasts, _ = flb.step(HISTORY, [_match("A", "C", books={})], PARAMS)
    assert forecasts == []


def test_step_keeps_its_tables_across_dates() -> None:
    _, tables = flb.step(HISTORY[:2], [], PARAMS)
    forecasts, again = flb.step(HISTORY, [_match("C", "A")], PARAMS, tables)
    assert again is tables
    assert tables.seen == len(HISTORY)
    assert [b.outcome for b in forecasts[0].bets] == [flb.AWAY]


def test_the_other_divisions_revision_loads_the_same_step() -> None:
    """The revision's unit id loads this unit's ``step``, with no change to the rule."""
    unit = Strategy(
        "football-leader-back-run-in-other-divisions",
        "In the divisions the family hasn't tested",
        "The revision on E0, D1, I1, I2, SP1, SP2, G1 and P1.",
        "quarterly",
        "prelive",
        ("E0", "D1", "I1", "I2", "SP1", "SP2", "G1", "P1"),
        (),
        {},
        benchmark="cash",
    )
    assert betting.step_for(unit) is flb.step
