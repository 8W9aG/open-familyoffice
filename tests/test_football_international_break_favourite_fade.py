"""Tests for the football strategy that bets against favourites after an international break."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.seasonal import (
    football_international_break_favourite_fade as fib,
)

STRONG_HOME = (1.4, 4.8, 8.0)  # a home probability of about 0.68
STRONG_AWAY = (8.0, 4.8, 1.4)  # an away probability of about 0.68
CLOSE = (2.5, 3.2, 3.0)  # no team at 0.6


def _odds(books: dict[str, tuple[float, float, float]]) -> dict[str, float]:
    return {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}


def _match(day: date, home: str = "Big", prices=STRONG_HOME, division: str = "E0") -> betting.Match:
    return betting.Match(division, "2425", day, home, "Small", 1, 0, _odds({"B365": prices}))


def _fixture(day: date, books: dict[str, tuple[float, float, float]], division: str = "E0"):
    return betting.Match(division, "2425", day, "Big", "Small", None, None, _odds(books))


def _bets(history, fixture, params=None, state=None):
    (fc,), breaks = fib.step(history, [fixture], params or {}, state)
    assert fc.match_key == fixture.key
    assert sum(fc.probs) == pytest.approx(1.0)
    return fc.bets, breaks


def test_the_first_date_after_a_gap_bets_against_the_home_favourite() -> None:
    history = [_match(date(2024, 9, 1))]
    fixture = _fixture(date(2024, 9, 14), {"B365": STRONG_HOME, "WH": (1.38, 5.0, 7.5)})
    bets, breaks = _bets(history, fixture)
    assert isinstance(breaks, fib.Breaks)
    draw, away = bets
    assert (draw.outcome, draw.bookmaker, draw.odds) == (1, "WH", 5.0)
    assert (away.outcome, away.bookmaker, away.odds) == (2, "B365", 8.0)
    assert draw.stake + away.stake == pytest.approx(1.0)
    assert draw.stake * draw.odds == pytest.approx(away.stake * away.odds)


def test_an_away_favourite_is_faded_with_the_home_team_and_the_draw() -> None:
    bets, _ = _bets([_match(date(2024, 9, 1))], _fixture(date(2024, 9, 14), {"B365": STRONG_AWAY}))
    assert [b.outcome for b in bets] == [0, 1]


@pytest.mark.parametrize(
    ("label", "last", "day", "prices"),
    [
        ("an ordinary week", date(2024, 9, 7), date(2024, 9, 14), STRONG_HOME),
        ("a gap one day short", date(2024, 9, 3), date(2024, 9, 14), STRONG_HOME),
        ("a winter break", date(2024, 12, 29), date(2025, 1, 18), STRONG_HOME),
        ("a break in February", date(2025, 1, 25), date(2025, 2, 8), STRONG_HOME),
        ("a break in December", date(2024, 11, 20), date(2024, 12, 7), STRONG_HOME),
        ("no favourite", date(2024, 9, 1), date(2024, 9, 14), CLOSE),
    ],
)
def test_no_bet_without_a_break_or_a_favourite(label, last, day, prices) -> None:
    bets, _ = _bets([_match(last)], _fixture(day, {"B365": prices}))
    assert bets == (), label


def test_a_gap_of_exactly_min_gap_days_is_a_break() -> None:
    bets, _ = _bets([_match(date(2024, 9, 2))], _fixture(date(2024, 9, 14), {"B365": STRONG_HOME}))
    assert len(bets) == 2
    bets, _ = _bets(
        [_match(date(2024, 9, 2))], _fixture(date(2024, 9, 14), {"B365": STRONG_HOME}),
        {"min_gap_days": 13},
    )  # fmt: skip
    assert bets == ()


def test_a_seasons_first_round_is_never_after_a_break() -> None:
    bets, _ = _bets([], _fixture(date(2024, 8, 17), {"B365": STRONG_HOME}))
    assert bets == ()


def test_a_break_in_another_division_or_season_does_not_count() -> None:
    other = [_match(date(2024, 9, 1), division="D1")]
    bets, _ = _bets(other, _fixture(date(2024, 9, 14), {"B365": STRONG_HOME}))
    assert bets == ()
    last_season = [betting.Match("E0", "2324", date(2024, 5, 19), "A", "B", 1, 0, {})]
    bets, _ = _bets(last_season, _fixture(date(2024, 8, 17), {"B365": STRONG_HOME}))
    assert bets == ()


def test_the_round_runs_round_days_after_the_breaks_end() -> None:
    history = [_match(date(2024, 9, 1)), _match(date(2024, 9, 14), home="Early")]
    breaks = None
    for day, bet in [
        (date(2024, 9, 15), True),
        (date(2024, 9, 17), True),
        (date(2024, 9, 18), False),
    ]:
        bets, breaks = _bets(history, _fixture(day, {"B365": STRONG_HOME}), state=breaks)
        assert bool(bets) is bet, day
    assert breaks is not None
    assert breaks.ends[("E0", "2425")] == date(2024, 9, 14)
    fresh, _ = _bets(history, _fixture(date(2024, 9, 17), {"B365": STRONG_HOME}), {"round_days": 2})
    assert fresh == ()


def test_the_next_break_replaces_the_last_one() -> None:
    history = [
        _match(date(2024, 9, 1)),
        _match(date(2024, 9, 14)),
        _match(date(2024, 10, 5)),
        _match(date(2024, 10, 19)),
    ]
    bets, breaks = _bets(history, _fixture(date(2024, 10, 20), {"B365": STRONG_HOME}))
    assert breaks.ends[("E0", "2425")] == date(2024, 10, 19)
    assert len(bets) == 2


def test_state_reads_only_the_new_matches() -> None:
    first = [_match(date(2024, 9, 1))]
    _, breaks = _bets(first, _fixture(date(2024, 9, 7), {"B365": STRONG_HOME}))
    assert breaks.seen == 1
    later = [*first, _match(date(2024, 9, 7))]
    bets, again = _bets(later, _fixture(date(2024, 9, 14), {"B365": STRONG_HOME}), state=breaks)
    assert again is breaks
    assert again.seen == 2
    assert bets == ()  # the gap from 7 September is only 7 days


def test_min_prob_sets_the_favourite() -> None:
    history = [_match(date(2024, 9, 1))]
    fixture = _fixture(date(2024, 9, 14), {"B365": STRONG_HOME})
    (fc,), _ = fib.step(history, [fixture], {})
    home = fc.probs[0]
    bets, _ = _bets(history, fixture, {"min_prob": home})
    assert len(bets) == 2  # the bound is included
    bets, _ = _bets(history, fixture, {"min_prob": home + 0.01})
    assert bets == ()


def test_step_skips_a_fixture_without_three_prices() -> None:
    bare = _fixture(date(2024, 9, 14), {"Avg": STRONG_HOME})
    forecasts, _ = fib.step([_match(date(2024, 9, 1))], [bare], {})
    assert forecasts == []
