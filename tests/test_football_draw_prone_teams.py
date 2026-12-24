"""Tests for the draw-prone teams football strategy."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.form import football_draw_prone_teams as fdp

Prices = tuple[float, float, float]
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
PARAMS = {"window": 3, "min_draws": 2}
DAY = date(2024, 1, 6)


def _match(
    home: str,
    away: str,
    goals: tuple[int, int] | None,
    day: date = DAY,
    season: str = "2324",
    division: str = "P1",
    books: dict[str, Prices] | None = None,
) -> betting.Match:
    quotes = BOOKS if books is None else books
    odds = {f"{b}.pre.{o}": p for b, q in quotes.items() for o, p in zip("HDA", q, strict=True)}
    h, a = (None, None) if goals is None else goals
    return betting.Match(division, season, day, home, away, h, a, odds)


def _ago(days: int) -> date:
    return DAY - timedelta(days=days)


# Even: draw, win, draw (2 of 3). Level: draw (last season), draw, loss (2 of 3).
# Decisive: win, draw, loss (1 of 3). Short: two draws only.
HISTORY = [
    _match("Level", "X1", (1, 1), _ago(40), season="2223"),
    _match("Even", "X2", (0, 0), _ago(30)),
    _match("X3", "Level", (2, 2), _ago(30)),
    _match("Decisive", "X4", (2, 0), _ago(30)),
    _match("Even", "X5", (2, 1), _ago(20)),
    _match("Level", "X6", (0, 1), _ago(20)),
    _match("X7", "Decisive", (1, 1), _ago(20)),
    _match("Short", "X8", (0, 0), _ago(20)),
    _match("X9", "Even", (1, 1), _ago(10)),
    _match("Decisive", "X10", (0, 3), _ago(10)),
    _match("Short", "X11", (2, 2), _ago(10)),
]


def _records(history: list[betting.Match], window: int = 3) -> fdp.Records:
    records = fdp.Records(window)
    records.read(history)
    return records


@pytest.mark.parametrize(
    ("team", "prone"),
    [
        ("Even", True),  # exactly 2 draws of 3
        ("Level", True),  # 2 of 3, with a draw from last season
        ("Decisive", False),  # 1 of 3
        ("Short", False),  # only two matches
        ("Newcomer", False),  # no matches
    ],
)
def test_a_draw_prone_team_has_a_full_window_with_enough_draws(team: str, prone: bool) -> None:
    fixture = _match(team, "Y", None)
    assert _records(HISTORY).draw_prone(fixture, team, 2) is prone


def test_only_the_last_matches_of_the_window_count() -> None:
    records = _records([*HISTORY, _match("Even", "Y", (3, 0), _ago(5))])
    # Even's last three are now win, draw, win: 1 draw.
    assert not records.draw_prone(_match("Even", "Y", None), "Even", 2)


def test_matches_in_another_division_do_not_count() -> None:
    records = _records(HISTORY)
    assert not records.draw_prone(_match("Even", "Y", None, division="G1"), "Even", 2)


def test_a_match_with_a_score_missing_is_skipped() -> None:
    half = betting.Match("P1", "2324", _ago(1), "Even", "Y", 5, None, {})
    unplayed = _match("Even", "Y", None, _ago(1))
    records = _records([*HISTORY, half, unplayed])
    assert records.draw_prone(_match("Even", "Y", None), "Even", 2)


def test_read_adds_only_the_new_matches() -> None:
    records = _records(HISTORY[:5])
    records.read(HISTORY)
    assert records.seen == len(HISTORY)
    assert records.draws[("P1", "Even")] == fdp.deque([True, False, True])


@pytest.mark.parametrize(
    ("home", "away", "bet"),
    [
        ("Even", "Level", True),
        ("Level", "Even", True),
        ("Even", "Decisive", False),  # the away team is not draw-prone
        ("Decisive", "Level", False),  # the home team is not draw-prone
        ("Short", "Level", False),  # the home team has too few matches
    ],
)
def test_it_backs_the_draw_when_both_teams_are_draw_prone(home: str, away: str, bet: bool) -> None:
    forecasts, _ = fdp.step(HISTORY, [_match(home, away, None)], PARAMS)
    assert [b.outcome for b in forecasts[0].bets] == ([fdp.DRAW] if bet else [])


def test_the_bet_is_one_unit_at_the_best_draw_price() -> None:
    books = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8), "PS": (2.2, 3.2, 4.0)}
    forecasts, _ = fdp.step(HISTORY, [_match("Even", "Level", None, books=books)], PARAMS)
    (bet,) = forecasts[0].bets
    assert (bet.stake, bet.bookmaker, bet.odds) == (1.0, "B365", 3.4)


def test_the_forecast_is_the_scaled_mean_odds() -> None:
    forecasts, _ = fdp.step(HISTORY, [_match("A", "B", None)], PARAMS)
    mean = [(1 / 2.0 + 1 / 2.1) / 2, (1 / 3.4 + 1 / 3.3) / 2, (1 / 3.6 + 1 / 3.8) / 2]
    assert forecasts[0].probs == pytest.approx([m / sum(mean) for m in mean])
    assert forecasts[0].match_key == (DAY.isoformat(), "A", "B")
    assert forecasts[0].bets == ()


def test_a_fixture_with_no_prices_has_no_forecast() -> None:
    forecasts, _ = fdp.step(HISTORY, [_match("Even", "Level", None, books={})], PARAMS)
    assert forecasts == []


def test_the_parameters_set_the_window_and_the_least_draws() -> None:
    fixture = [_match("Even", "Decisive", None)]
    forecasts, _ = fdp.step(HISTORY, fixture, {"window": 3, "min_draws": 1})
    assert [b.outcome for b in forecasts[0].bets] == [fdp.DRAW]
    forecasts, _ = fdp.step(
        HISTORY, [_match("Short", "Level", None)], {"window": 2, "min_draws": 1}
    )
    assert [b.outcome for b in forecasts[0].bets] == [fdp.DRAW]


def test_step_keeps_its_records_across_dates() -> None:
    _, records = fdp.step(HISTORY[:5], [], PARAMS)
    forecasts, again = fdp.step(HISTORY, [_match("Even", "Level", None)], PARAMS, records)
    assert again is records
    assert [b.outcome for b in forecasts[0].bets] == [fdp.DRAW]


def test_results_after_an_unplayed_match_are_read() -> None:
    later = [_match("Decisive", "Y", None, _ago(5)), _match("Decisive", "Y", (0, 0), _ago(4))]
    records = _records([*HISTORY, *later])
    # Decisive's last three are draw, loss, draw only when the result after the gap is read.
    assert records.draw_prone(_match("Decisive", "Y", None), "Decisive", 2)
