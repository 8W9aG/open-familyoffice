"""Tests for the relegation-zone home run-in football strategy."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.football_leader_fade_run_in import Tables
from open_familyoffice.strategies.football.table import football_relegation_zone_home_run_in as rz

Prices = tuple[float, float, float]
BOOKS = {"B365": (3.0, 3.4, 2.4), "WH": (3.2, 3.3, 2.3)}
DAY = date(2024, 4, 6)
ONE = {"run_in": 0.5, "E0_relegated": 1}  # four teams, 6 rounds: the run-in starts at 3 played
TWO = {"run_in": 0.5, "E0_relegated": 2}


def _match(
    home: str,
    away: str,
    goals: tuple[int, int] | None = None,
    day: date = DAY,
    books: dict[str, Prices] | None = None,
) -> betting.Match:
    quotes = BOOKS if books is None else books
    odds = {f"{b}.pre.{o}": p for b, q in quotes.items() for o, p in zip("HDA", q, strict=True)}
    h, a = (None, None) if goals is None else goals
    return betting.Match("E0", "2324", day, home, away, h, a, odds)


def _days(results: list[tuple[str, str, tuple[int, int]]]) -> list[betting.Match]:
    start = DAY - timedelta(days=7 * (len(results) + 1))
    return [_match(h, a, g, start + timedelta(days=7 * i)) for i, (h, a, g) in enumerate(results)]


def _tables(history: list[betting.Match]) -> Tables:
    tables = Tables()
    tables.read(history)
    return tables


# After LOW, each team has played 3: A 9 points, B 6, C 3, Z 0. Z is last and can still reach
# 9, so it is not doomed. C is third.
LOW = _days([("A", "Z", (1, 0)), ("B", "C", (1, 0)), ("A", "B", (1, 0)), ("C", "Z", (1, 0)),
             ("A", "C", (1, 0)), ("B", "Z", (1, 0))])  # fmt: skip
# After LEVEL, each team has played 3: A 9, B 3, C 3, Z 3. B, C and Z each have goal
# difference -1 and 1 goal scored, so all three are level on every count.
LEVEL = _days([("A", "Z", (1, 0)), ("A", "B", (1, 0)), ("A", "C", (1, 0)), ("B", "C", (1, 0)),
               ("C", "Z", (1, 0)), ("Z", "B", (1, 0))])  # fmt: skip
# After DOOMED, Z has 0 points with 1 match left (at most 3), and A, B and C have 8, 8 and 5.
DOOMED = _days([("A", "Z", (1, 0)), ("B", "Z", (1, 0)), ("C", "Z", (1, 0)), ("Z", "A", (0, 1)),
                ("Z", "B", (0, 1)), ("A", "B", (0, 0)), ("C", "A", (0, 0)),
                ("C", "B", (1, 1))])  # fmt: skip


@pytest.mark.parametrize(
    ("history", "relegated", "places"),
    [
        (LOW, 1, {"Z"}),
        (LOW, 2, {"C", "Z"}),
        (LEVEL, 1, {"B", "C", "Z"}),  # level with the team just above the place: all in it
        ([], 1, set()),  # no match in the season
    ],
)
def test_the_places_are_the_teams_with_enough_teams_level_or_above(
    history: list[betting.Match], relegated: int, places: set[str]
) -> None:
    assert rz.in_places(_tables(history), "E0", "2324", relegated) == places


@pytest.mark.parametrize(
    ("history", "fixture", "params", "outcome"),
    [
        (LOW, _match("Z", "A"), ONE, rz.HOME),  # in the place at home, in the run-in
        (LOW, _match("A", "Z"), ONE, None),  # in the place away: no bet
        (LOW, _match("Z", "C"), TWO, None),  # both in the places: no bet
        (LOW, _match("C", "A"), TWO, rz.HOME),
        (LOW, _match("B", "A"), ONE, None),  # the home team is safe
        (LOW, _match("Z", "A"), {"run_in": 0.75, "E0_relegated": 1}, None),  # before the run-in
        (DOOMED, _match("Z", "C"), ONE, None),  # doomed: it can't escape
        (LOW, _match("Z", "A"), {"run_in": 0.5, "E1_relegated": 1}, None),  # no places for E0
        (LOW, _match("N", "A"), ONE, None),  # a team with no match yet is in no place
    ],
)
def test_the_side_is_the_home_team_in_danger(
    history: list[betting.Match],
    fixture: betting.Match,
    params: dict[str, float],
    outcome: int | None,
) -> None:
    assert rz.side(fixture, _tables(history), params) == outcome


def test_step_bets_one_unit_on_the_home_team_at_the_best_price() -> None:
    forecasts, tables = rz.step(LOW, [_match("Z", "A"), _match("B", "A")], ONE)
    assert isinstance(tables, Tables)
    assert forecasts[0].bets == (betting.Bet(rz.HOME, 1.0, "WH", 3.2),)
    assert forecasts[1].bets == ()
    assert sum(forecasts[0].probs) == pytest.approx(1.0)


def test_step_reuses_its_state_and_skips_a_fixture_without_prices() -> None:
    _, state = rz.step(LOW[:2], [], ONE)
    forecasts, again = rz.step(LOW, [_match("Z", "A", books={})], ONE, state)
    assert again is state
    assert forecasts == []
    assert rz.in_places(again, "E0", "2324", 1) == {"Z"}
