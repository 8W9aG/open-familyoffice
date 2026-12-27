"""Tests for the rule that backs the opponent of a lucky promoted club early in the season."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.clubs import football_lucky_promoted_club_fade as lucky

Prices = tuple[float, float, float]
START = date(2023, 8, 11)
BOOKS: dict[str, Prices] = {"B365": (1.6, 4.0, 8.0), "WH": (1.7, 3.9, 7.5)}


def _match(
    home: str,
    away: str,
    goals: tuple[int, int] | None = None,
    season: str = "2324",
    division: str = "E0",
    played: date = START,
    books: dict[str, Prices] | None = None,
) -> betting.Match:
    odds = {
        f"{b}.pre.{o}": p for b, q in (books or {}).items() for o, p in zip("HDA", q, strict=True)
    }
    scored = goals or (None, None)
    return betting.Match(division, season, played, home, away, *scored, odds)


def _below(home: str, away: str, goals: tuple[int, int]) -> betting.Match:
    return _match(home, away, goals, "2223", "E1", date(2023, 1, 7))


# Lucky and Unlucky have the same goal difference per match, and Lucky has more points.
LAST_SEASON = [
    _below("Lucky", "Mid", (1, 0)),
    _below("Low", "Lucky", (0, 1)),
    _below("Unlucky", "Low", (3, 0)),
    _below("Mid", "Unlucky", (1, 0)),
    _below("Mid", "Low", (0, 0)),
]


def _records(history: list[betting.Match] | None = None) -> lucky.Records:
    records = lucky.Records()
    records.read(LAST_SEASON if history is None else history)
    return records


def test_luck_is_the_residual_from_the_line_of_the_tier_below() -> None:
    records = _records()
    # By hand. Points: Lucky 3, Unlucky 1.5, Mid 4/3, Low 1/3.
    # Goal difference: Lucky 1, Unlucky 1, Mid 0, Low -4/3.
    xs, ys = [1.0, 1.0, 0.0, -4 / 3], [3.0, 1.5, 4 / 3, 1 / 3]
    mx, my = sum(xs) / 4, sum(ys) / 4
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True)) / sum(
        (x - mx) ** 2 for x in xs
    )
    for club, x, y in zip(("Lucky", "Unlucky", "Mid", "Low"), xs, ys, strict=True):
        assert records.luck("E0", "2324", club) == pytest.approx(y - my - slope * (x - mx))


def test_a_club_with_no_match_in_the_tier_below_has_no_luck() -> None:
    records = _records()
    assert records.luck("E0", "2324", "Stay") is None
    assert records.luck("E0", "2425", "Lucky") is None
    assert records.luck("E1", "2324", "Lucky") is None


def test_no_line_without_a_spread_of_goal_differences() -> None:
    records = _records([_below("Lucky", "Mid", (1, 1))])
    assert records.luck("E0", "2324", "Lucky") is None


def test_a_match_with_no_result_adds_no_club() -> None:
    records = _records([*LAST_SEASON, _match("Void", "Mid", None, "2223", "E1")])
    assert records.luck("E0", "2324", "Void") is None


@pytest.mark.parametrize(
    ("home", "away", "bets"),
    [
        ("Lucky", "Stay", (betting.Bet(2, 1.0, "B365", 8.0),)),
        ("Stay", "Lucky", (betting.Bet(0, 1.0, "WH", 1.7),)),
        ("Unlucky", "Stay", ()),
        ("Stay", "Unlucky", ()),
        ("Lucky", "Unlucky", ()),  # two promoted clubs
        ("Unlucky", "Lucky", ()),
        ("Stay", "Other", ()),
    ],
)
def test_only_the_opponent_of_a_lucky_promoted_club_is_backed(
    home: str, away: str, bets: tuple[betting.Bet, ...]
) -> None:
    match = _match(home, away, books=BOOKS)
    fc = lucky.forecast(match, _records(), 31)
    assert fc is not None
    assert fc.match_key == match.key
    assert fc.bets == bets
    assert sum(fc.probs) == pytest.approx(1.0)
    assert fc.probs[0] > fc.probs[1] > fc.probs[2]


def test_a_club_on_the_line_is_not_lucky() -> None:
    # Two clubs only, so the line passes through both.
    records = _records([_below("Lucky", "Mid", (1, 0))])
    assert records.luck("E0", "2324", "Lucky") == 0.0
    for home, away in (("Lucky", "Stay"), ("Stay", "Lucky")):
        assert lucky.lucky_opponent(_match(home, away), records) is None


def test_the_window_ends_window_days_after_the_season_start() -> None:
    records = _records([*LAST_SEASON, _match("Stay", "Other", (0, 0))])
    for days, count in ((30, 1), (31, 0)):
        match = _match("Lucky", "Stay", played=START + timedelta(days=days), books=BOOKS)
        fc = lucky.forecast(match, records, 31)
        assert fc is not None
        assert len(fc.bets) == count


def test_step_reads_only_new_history_and_forecasts_only_bet_divisions() -> None:
    fixture = _match("Lucky", "Stay", books=BOOKS)
    day = [
        fixture,
        _match("Lucky", "Stay", books=BOOKS, division="E3"),
        _match("Lucky", "Stay"),  # no prices
    ]
    forecasts, first = lucky.step([], day, {"window_days": 31})
    assert [fc.bets for fc in forecasts] == [()]  # no season before yet
    forecasts, state = lucky.step(LAST_SEASON, day, {"window_days": 31}, first)
    assert state is first
    assert state.seen == len(LAST_SEASON)
    assert [fc.match_key for fc in forecasts] == [fixture.key]
    assert forecasts[0].bets == (betting.Bet(2, 1.0, "B365", 8.0),)
    forecasts, state = lucky.step(LAST_SEASON, day, {"window_days": 0}, state)
    assert forecasts[0].bets == ()
    assert len(state.points[("E1", "2223", "Mid")]) == 3


def test_step_finds_the_module_by_the_strategy_id() -> None:
    class _Unit:
        id = "football-lucky-promoted-club-fade"

    assert betting.step_for(_Unit()) is lucky.step  # type: ignore[arg-type]
