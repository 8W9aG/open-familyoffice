"""Tests for the goal-difference-against-the-table football strategy (Heuer and Rubner 2009)."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational import football_goal_difference_table as gdt

Prices = tuple[float, float, float]
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
DAY = date(2023, 12, 20)
START = date(2023, 8, 1)


def _match(
    home: str,
    away: str,
    goals: tuple[int | None, int | None] = (None, None),
    played: date = DAY,
    books: dict[str, Prices] | None = None,
    season: str = "2324",
) -> betting.Match:
    quotes = BOOKS if books is None else books
    odds = {f"{b}.pre.{o}": p for b, q in quotes.items() for o, p in zip("HDA", q, strict=True)}
    return betting.Match("SP2", season, played, home, away, goals[0], goals[1], odds)


def _record(played: int, goal_difference: int, points: int) -> gdt.Record:
    return gdt.Record(played, goal_difference, points)


def _history(n: int = 10) -> list[betting.Match]:
    """``Gd`` wins 4-0 and loses 0-1; ``Pts`` wins 1-0 and loses 0-4, against fillers.

    Over ``n`` matches each, Gd has the better goal difference and Pts has more points.
    """
    out: list[betting.Match] = []
    for i in range(n):
        day = START + timedelta(days=7 * i)
        gd_win = i < n // 2 - 1  # Gd wins fewer matches than Pts
        out.append(_match("Gd", f"F{i}", (4, 0) if gd_win else (0, 1), day))
        out.append(_match("Pts", f"G{i}", (1, 0) if i < n // 2 else (0, 4), day))
    return out


def _tables(history: list[betting.Match]) -> gdt.Tables:
    tables = gdt.Tables()
    tables.read(history)
    return tables


@pytest.mark.parametrize(("scored", "conceded", "points"), [(2, 1, 3), (1, 1, 1), (0, 3, 0)])
def test_a_record_counts_points_and_goal_difference(
    scored: int, conceded: int, points: int
) -> None:
    record = gdt.Record()
    record.add(scored, conceded)
    assert record == gdt.Record(1, scored - conceded, points)


def test_the_tables_hold_each_season_and_skip_unplayed_matches() -> None:
    history = [
        _match("A", "B", (3, 1)),
        _match("A", "B", (None, None)),
        _match("A", "C", (0, 0), season="2223"),
    ]
    tables = _tables(history)
    fixture = _match("A", "B")
    assert tables.record(fixture, "A") == gdt.Record(1, 2, 3)
    assert tables.record(fixture, "B") == gdt.Record(1, -2, 0)
    assert tables.record(fixture, "Nobody") == gdt.Record()
    assert tables.seen == 3


@pytest.mark.parametrize(
    ("home", "away", "side"),
    [
        (_record(10, 10, 14), _record(10, 0, 16), gdt.HOME),  # goal difference backs home
        (_record(10, 0, 16), _record(10, 10, 14), gdt.AWAY),  # goal difference backs away
        (_record(10, 10, 16), _record(10, 0, 14), None),  # the table agrees
        (_record(10, 0, 16), _record(10, 10, 16), None),  # equal points: no disagreement
        (_record(10, 1, 14), _record(10, 0, 16), None),  # a gap of 0.1 is under 0.2
        (_record(10, 2, 14), _record(10, 0, 16), gdt.HOME),  # a gap of exactly 0.2 counts
        (_record(9, 10, 14), _record(10, 0, 16), None),  # home has too few matches
        (_record(10, 10, 14), _record(9, 0, 16), None),  # away has too few matches
    ],
)
def test_favoured_backs_goal_difference_against_the_table(
    home: gdt.Record, away: gdt.Record, side: int | None
) -> None:
    assert gdt.favoured(home, away, 10, 0.2) == side


def test_favoured_compares_per_match_rates_not_totals() -> None:
    # Home: 12 matches, +12 (1.0 a match), 18 points (1.5). Away: 10, +5 (0.5), 16 (1.6).
    assert gdt.favoured(_record(12, 12, 18), _record(10, 5, 16), 10, 0.2) == gdt.HOME


def test_the_team_goal_difference_favours_is_backed_at_the_best_book() -> None:
    tables = _tables(_history())
    fc = gdt.forecast(_match("Gd", "Pts"), tables, 10, 0.2)
    assert fc is not None
    assert fc.bets == (betting.Bet(gdt.HOME, 1.0, "WH", 2.1),)
    away = gdt.forecast(_match("Pts", "Gd"), tables, 10, 0.2)
    assert away is not None
    assert away.bets == (betting.Bet(gdt.AWAY, 1.0, "WH", 3.8),)


def test_no_bet_before_the_minimum_matches() -> None:
    fc = gdt.forecast(_match("Gd", "Pts"), _tables(_history(8)), 10, 0.2)
    assert fc is not None and fc.bets == ()


def test_the_forecast_is_the_mean_implied_probability_scaled_to_one() -> None:
    books = {"B365": (2.0, 4.0, 4.0), "WH": (2.5, 3.2, 4.0)}
    fc = gdt.forecast(_match("A", "B", books=books), gdt.Tables(), 10, 0.2)
    assert fc is not None
    total = 0.45 + 0.28125 + 0.25
    assert fc.probs == pytest.approx((0.45 / total, 0.28125 / total, 0.25 / total))
    assert fc.bets == ()
    assert fc.match_key == ("2023-12-20", "A", "B")


def test_summary_columns_and_the_exchange_are_ignored() -> None:
    tables = _tables(_history())
    only = {"Avg": (2.0, 3.4, 4.0), "Max": (2.6, 3.6, 4.5), "BFE": (2.7, 3.7, 4.8)}
    assert gdt.forecast(_match("Gd", "Pts", books=only), tables, 10, 0.2) is None
    fc = gdt.forecast(_match("Gd", "Pts", books={**only, "B365": (2.0, 3.4, 3.6)}), tables, 10, 0.2)
    assert fc is not None
    assert fc.bets == (betting.Bet(gdt.HOME, 1.0, "B365", 2.0),)


def test_step_reads_only_new_history_and_its_parameters() -> None:
    history = _history()
    fixture, bare = _match("Gd", "Pts"), _match("Gd", "Pts", books={})
    forecasts, state = gdt.step([], [fixture, bare], {})
    assert state.seen == 0
    assert [fc.bets for fc in forecasts] == [()]
    first = state
    forecasts, state = gdt.step(history, [fixture], {}, state)
    assert state is first  # the state carries on, so each call reads only the new matches
    assert state.seen == len(history)
    assert state.record(fixture, "Gd").played == 10
    assert [fc.bets for fc in forecasts] == [(betting.Bet(gdt.HOME, 1.0, "WH", 2.1),)]
    late, _ = gdt.step(history, [fixture], {"min_matches": 11}, state)
    assert [fc.bets for fc in late] == [()]
    wide, _ = gdt.step(history, [fixture], {"min_gd_gap": 9.0}, state)
    assert [fc.bets for fc in wide] == [()]


def test_a_record_adds_up_over_matches() -> None:
    record = gdt.Record()
    record.add(3, 0)
    record.add(1, 2)
    assert record == gdt.Record(2, 2, 3)


@pytest.mark.parametrize("goals", [(1, None), (None, 1)])
def test_a_match_with_one_score_missing_is_skipped(goals: tuple[int | None, int | None]) -> None:
    tables = _tables([_match("A", "B", goals)])
    assert tables.record(_match("A", "B"), "A") == gdt.Record()


@pytest.mark.parametrize(
    ("home", "away", "side"),
    [
        (_record(10, 10, 16), _record(10, 0, 16), None),  # equal points: no disagreement
        (_record(10, 0, 16), _record(10, 2, 14), gdt.AWAY),  # a gap of exactly 0.2 counts
    ],
)
def test_favoured_is_symmetric_at_its_edges(
    home: gdt.Record, away: gdt.Record, side: int | None
) -> None:
    assert gdt.favoured(home, away, 10, 0.2) == side


def test_the_best_price_is_on_the_side_backed_not_the_whole_quote() -> None:
    books = {"B365": (2.1, 3.3, 3.8), "WH": (2.2, 3.2, 3.6)}
    fc = gdt.forecast(_match("Pts", "Gd", books=books), _tables(_history()), 10, 0.2)
    assert fc is not None
    assert fc.bets == (betting.Bet(gdt.AWAY, 1.0, "B365", 3.8),)
