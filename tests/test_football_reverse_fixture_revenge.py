"""Tests for the reverse-fixture football strategy."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational import (
    football_reverse_fixture_revenge as frf,
)

Prices = tuple[float, float, float]
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
PARAMS = {"min_margin": 2}
DAY = date(2024, 3, 2)
FIRST = date(2023, 10, 7)


def _match(
    home: str,
    away: str,
    goals: tuple[int, int] | None = (1, 0),
    day: date = FIRST,
    season: str = "2324",
    division: str = "E2",
    books: dict[str, Prices] | None = None,
) -> betting.Match:
    quotes = BOOKS if books is None else books
    odds = {f"{b}.pre.{o}": p for b, q in quotes.items() for o, p in zip("HDA", q, strict=True)}
    h, a = (None, None) if goals is None else goals
    return betting.Match(division, season, day, home, away, h, a, odds)


# The first meetings. Hosts beat Visitors 3-0. Losers lost 0-2 at home to Winners.
# Close drew 1-1 with Level. Narrow lost 1-2 to Edge.
HISTORY = [
    _match("Hosts", "Visitors", (3, 0)),
    _match("Losers", "Winners", (0, 2)),
    _match("Close", "Level", (1, 1)),
    _match("Narrow", "Edge", (1, 2)),
]


def _meetings(history: list[betting.Match]) -> frf.Meetings:
    meetings = frf.Meetings()
    meetings.read(history)
    return meetings


def _bets(home: str, away: str, history: list[betting.Match] = HISTORY) -> list[int]:
    forecasts, _ = frf.step(history, [_match(home, away, None, DAY)], PARAMS)
    return [b.outcome for b in forecasts[0].bets]


@pytest.mark.parametrize(
    ("home", "away", "side"),
    [
        ("Visitors", "Hosts", frf.HOME),  # the home team lost 0-3 away
        ("Winners", "Losers", frf.AWAY),  # the away team lost 0-2 at home
        ("Hosts", "Visitors", frf.AWAY),  # the same ground as before
        ("Level", "Close", None),  # a draw
        ("Edge", "Narrow", None),  # a loss by one goal
        ("Hosts", "Winners", None),  # the teams have not met
    ],
)
def test_it_backs_the_team_that_lost_the_reverse_fixture_heavily(
    home: str, away: str, side: int | None
) -> None:
    assert _bets(home, away) == ([] if side is None else [side])


def test_the_margin_is_read_for_each_team() -> None:
    meetings = _meetings(HISTORY)
    fixture = _match("Visitors", "Hosts", None, DAY)
    assert meetings.margin(fixture, "Visitors", "Hosts") == -3
    assert meetings.margin(fixture, "Hosts", "Visitors") == 3
    assert meetings.margin(fixture, "Hosts", "Winners") is None


def test_only_the_last_meeting_counts() -> None:
    again = _match("Visitors", "Hosts", (1, 1), DAY - timedelta(days=7))
    assert _bets("Visitors", "Hosts", [*HISTORY, again]) == []


def test_the_meeting_is_in_the_same_division_and_season() -> None:
    meetings = _meetings(HISTORY)
    for fixture in (
        _match("Visitors", "Hosts", None, DAY, season="2425"),
        _match("Visitors", "Hosts", None, DAY, division="E3"),
    ):
        assert meetings.margin(fixture, "Visitors", "Hosts") is None


def test_a_match_with_no_result_is_skipped() -> None:
    unplayed = _match("Visitors", "Hosts", None, DAY - timedelta(days=1))
    assert _bets("Visitors", "Hosts", [*HISTORY, unplayed]) == [frf.HOME]


def test_a_match_with_one_score_missing_is_skipped() -> None:
    half = betting.Match("E2", "2324", DAY - timedelta(days=1), "Visitors", "Hosts", 2, None, {})
    assert _bets("Visitors", "Hosts", [*HISTORY, half]) == [frf.HOME]


def test_results_after_an_unplayed_match_are_read() -> None:
    later = [_match("A", "B", None, FIRST), _match("Q", "R", (0, 2), FIRST)]
    assert _bets("Q", "R", [*HISTORY[:1], *later]) == [frf.HOME]


def test_read_adds_only_the_new_matches() -> None:
    meetings = _meetings(HISTORY[:1])
    meetings.read(HISTORY)
    assert meetings.seen == len(HISTORY)
    assert meetings.margin(_match("A", "B"), "Winners", "Losers") == 2


def test_the_bet_is_one_unit_at_the_best_price() -> None:
    forecasts, _ = frf.step(HISTORY, [_match("Winners", "Losers", None, DAY)], PARAMS)
    (bet,) = forecasts[0].bets
    assert (bet.stake, bet.bookmaker, bet.odds) == (1.0, "WH", 3.8)


def test_the_best_price_is_taken_for_the_side_backed() -> None:
    books = {"B365": (2.0, 3.4, 4.0), "WH": (2.2, 3.3, 3.6)}
    forecasts, _ = frf.step(HISTORY, [_match("Winners", "Losers", None, DAY, books=books)], PARAMS)
    (bet,) = forecasts[0].bets
    assert (bet.bookmaker, bet.odds) == ("B365", 4.0)


def test_the_forecast_is_the_scaled_mean_odds() -> None:
    forecasts, _ = frf.step(HISTORY, [_match("A", "B", None, DAY)], PARAMS)
    mean = [(1 / 2.0 + 1 / 2.1) / 2, (1 / 3.4 + 1 / 3.3) / 2, (1 / 3.6 + 1 / 3.8) / 2]
    assert forecasts[0].probs == pytest.approx([m / sum(mean) for m in mean])
    assert forecasts[0].match_key == (DAY.isoformat(), "A", "B")


def test_a_fixture_with_no_prices_has_no_forecast() -> None:
    forecasts, _ = frf.step(HISTORY, [_match("Visitors", "Hosts", None, DAY, books={})], PARAMS)
    assert forecasts == []


def test_the_margin_parameter_sets_a_heavy_loss() -> None:
    forecasts, _ = frf.step(HISTORY, [_match("Edge", "Narrow", None, DAY)], {"min_margin": 1})
    assert [b.outcome for b in forecasts[0].bets] == [frf.AWAY]


def test_step_keeps_its_meetings_across_dates() -> None:
    _, meetings = frf.step(HISTORY[:1], [], PARAMS)
    forecasts, again = frf.step(HISTORY, [_match("Winners", "Losers", None, DAY)], PARAMS, meetings)
    assert again is meetings
    assert [b.outcome for b in forecasts[0].bets] == [frf.AWAY]
