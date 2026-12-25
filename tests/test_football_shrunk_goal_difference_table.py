"""Tests for the shrunk goal difference against the table football strategy."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational.football_goal_difference_table import (
    Record,
    Tables,
)
from open_familyoffice.strategies.football.table import football_shrunk_goal_difference_table as sgd

Prices = tuple[float, float, float]
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
DAY = date(2024, 3, 1)


def _match(
    home: str,
    away: str,
    goals: tuple[int | None, int | None] = (None, None),
    played: date = DAY,
    season: str = "2324",
    books: dict[str, Prices] | None = None,
) -> betting.Match:
    quotes = BOOKS if books is None else books
    odds = {f"{b}.pre.{o}": p for b, q in quotes.items() for o, p in zip("HDA", q, strict=True)}
    return betting.Match("SP2", season, played, home, away, goals[0], goals[1], odds)


def _rec(played: int, goal_difference: int, points: int) -> Record:
    return Record(played=played, goal_difference=goal_difference, points=points)


def test_previous_season_steps_back_one_year_and_wraps_the_century() -> None:
    assert sgd.previous_season("2324") == "2223"
    assert sgd.previous_season("0001") == "9900"
    assert sgd.previous_season("1011") == "0910"


def test_shrunk_weights_last_season_as_prior_matches() -> None:
    # This season +10 over 10 matches (1.0 a match); last season -38 over 38 (-1.0 a match).
    # (10 + 14 * -1.0) / (10 + 14) = -4 / 24.
    assert sgd.shrunk(_rec(10, 10, 30), _rec(38, -38, 20), 14) == pytest.approx(-4 / 24)
    assert sgd.shrunk(_rec(10, 10, 30), _rec(38, -38, 20), 0) == pytest.approx(1.0)


# The home team: +0.5 a match this season and +0.5 last season, with 1 point a match.
# The away team: 0 a match this season and 0 last season, with 2 points a match.
GOOD = (_rec(10, 5, 10), _rec(38, 19, 50))
LUCKY = (_rec(10, 0, 20), _rec(38, 0, 50))


def test_favoured_backs_the_better_shrunk_goal_difference_with_fewer_points() -> None:
    assert sgd.favoured(GOOD, LUCKY, 10, 0.2, 14) == sgd.HOME
    assert sgd.favoured(LUCKY, GOOD, 10, 0.2, 14) == sgd.AWAY


def test_favoured_needs_a_record_last_season_for_both_teams() -> None:
    promoted = (GOOD[0], Record())
    assert sgd.favoured(promoted, LUCKY, 10, 0.2, 14) is None
    assert sgd.favoured(GOOD, (LUCKY[0], Record()), 10, 0.2, 14) is None


def test_favoured_needs_the_least_matches_this_season() -> None:
    assert sgd.favoured(GOOD, LUCKY, 11, 0.2, 14) is None
    assert sgd.favoured(GOOD, LUCKY, 10, 0.2, 14) == sgd.HOME  # exactly the least is enough


def test_favoured_needs_the_gap_and_a_table_that_disagrees() -> None:
    assert sgd.favoured(GOOD, LUCKY, 10, 0.51, 14) is None  # the gap is 0.5
    assert sgd.favoured(GOOD, LUCKY, 10, 0.5, 14) == sgd.HOME  # exactly the gap is enough
    agree = (_rec(10, 0, 5), LUCKY[1])  # fewer points and the worse goal difference
    assert sgd.favoured(GOOD, agree, 10, 0.2, 14) is None
    level = (_rec(10, 0, 10), LUCKY[1])  # the same points a match
    assert sgd.favoured(GOOD, level, 10, 0.2, 14) is None
    assert sgd.favoured(level, GOOD, 10, 0.2, 14) is None


def test_favoured_shrinks_a_short_run_toward_last_season() -> None:
    # The home team was 0.3 a match better this season but 1.0 a match worse last season.
    home = (_rec(10, 3, 10), _rec(38, -38, 30))
    away = (_rec(10, 0, 20), _rec(38, 0, 50))
    assert sgd.favoured(home, away, 10, 0.2, 0) == sgd.HOME  # raw goal difference bets
    assert sgd.favoured(home, away, 10, 0.2, 14) is None  # the shrunk one does not


def test_records_read_this_season_and_last_season_in_the_division() -> None:
    tables = Tables()
    tables.read(
        [
            _match("A", "B", (2, 0), date(2023, 3, 1), season="2223"),
            _match("A", "B", (0, 1), date(2023, 9, 1)),
        ]
    )
    now, before = sgd.records(_match("A", "B"), tables, "A")
    assert (now.played, now.goal_difference, now.points) == (1, -1, 0)
    assert (before.played, before.goal_difference, before.points) == (1, 2, 3)
    _, none = sgd.records(_match("C", "A"), tables, "C")
    assert none.played == 0


def _history() -> list[betting.Match]:
    """Last season G beat L by 1 twice; this season G wins 1-0 and loses 0-3, L draws 0-0."""
    out = [
        _match("G", "L", (1, 0), date(2023, 3, 1), season="2223"),
        _match("L", "G", (0, 1), date(2023, 3, 8), season="2223"),
    ]
    start = date(2023, 9, 1)
    for i in range(10):
        day = start + timedelta(days=7 * i)
        out.append(_match("G", f"X{i}", (1, 0) if i % 2 else (0, 3), day))
        out.append(_match("L", f"Y{i}", (0, 0), day))
    return out


def test_step_does_not_bet_when_the_table_agrees() -> None:
    # G: 15 points and -10 in 10 matches, +1 a match last season: shrunk (-10 + 14) / 24.
    # L: 10 points and 0 in 10 matches, -1 a match last season: shrunk -14 / 24.
    # G has the better shrunk goal difference and the more points, so the table agrees.
    params = {"min_matches": 10, "min_gd_gap": 0.2, "prior_matches": 14}
    forecasts, tables = sgd.step(_history(), [_match("L", "G")], params)
    assert isinstance(tables, Tables)
    [fc] = forecasts
    assert fc.match_key == (DAY.isoformat(), "L", "G")
    assert sum(fc.probs) == pytest.approx(1.0)
    assert fc.bets == ()


def test_step_bets_when_the_table_disagrees_and_keeps_its_state() -> None:
    history = [
        _match("G", "L", (3, 0), date(2023, 3, 1), season="2223"),
        _match("L", "G", (0, 3), date(2023, 3, 8), season="2223"),
    ]
    start = date(2023, 9, 1)
    for i in range(10):
        day = start + timedelta(days=7 * i)
        history.append(_match("G", f"X{i}", (0, 0), day))  # 1 point a match, 0 a match
        history.append(_match("L", f"Y{i}", (1, 0) if i % 2 else (0, 1), day))  # 1.5 a match
    books = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
    forecasts, tables = sgd.step(history, [_match("L", "G", books=books)], {})
    [fc] = forecasts
    [bet] = fc.bets
    assert (bet.outcome, bet.stake, bet.bookmaker, bet.odds) == (sgd.AWAY, 1.0, "WH", 3.8)
    again, same = sgd.step(history, [_match("G", "L", books=books)], {}, tables)
    assert same is tables
    [bet] = again[0].bets
    assert (bet.outcome, bet.bookmaker, bet.odds) == (sgd.HOME, "WH", 2.1)


def test_step_skips_a_fixture_with_no_full_prices() -> None:
    forecasts, _ = sgd.step([], [_match("A", "B", books={})], {})
    assert forecasts == []


def test_favoured_backs_the_away_team_at_exactly_the_gap() -> None:
    assert sgd.favoured(LUCKY, GOOD, 10, 0.5, 14) == sgd.AWAY


def _disagreement() -> list[betting.Match]:
    """Last season G beat L 3-0 twice; this season G draws 0-0 ten times and L wins half."""
    history = [
        _match("G", "L", (3, 0), date(2023, 3, 1), season="2223"),
        _match("L", "G", (0, 3), date(2023, 3, 8), season="2223"),
    ]
    start = date(2023, 9, 1)
    for i in range(10):
        day = start + timedelta(days=7 * i)
        history.append(_match("G", f"X{i}", (0, 0), day))
        history.append(_match("L", f"Y{i}", (1, 0) if i % 2 else (0, 1), day))
    return history


def test_step_takes_the_best_price_whichever_book_offers_it() -> None:
    books = {"B365": (2.0, 3.4, 4.0), "WH": (2.1, 3.3, 3.8)}
    forecasts, _ = sgd.step(_disagreement(), [_match("L", "G", books=books)], {})
    [bet] = forecasts[0].bets
    assert (bet.outcome, bet.bookmaker, bet.odds) == (sgd.AWAY, "B365", 4.0)


@pytest.mark.parametrize(
    "params",
    [{"min_matches": 11}, {"min_gd_gap": 4.0}, {"prior_matches": 0}],
)
def test_step_reads_each_parameter(params: dict[str, float]) -> None:
    # G's shrunk goal difference is 1.75 and L's -1.75 with the defaults. With no prior
    # matches both are 0, so no team is favoured.
    forecasts, _ = sgd.step(_disagreement(), [_match("L", "G")], params)
    assert forecasts[0].bets == ()
