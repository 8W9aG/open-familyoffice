"""Tests for the ghost-games away football strategy (Winkelmann, Deutscher and Ötting 2021)."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational import football_ghost_games_away as fga

Prices = tuple[float, float, float]
START, END = date(2020, 5, 1), date(2021, 6, 30)
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}


def _match(books: dict[str, Prices], played: date) -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    return betting.Match("D1", "1920", played, "Home", "Away", None, None, odds)


@pytest.mark.parametrize(
    ("played", "bet"),
    [
        (date(2020, 4, 30), False),
        (START, True),
        (date(2020, 5, 16), True),
        (END, True),
        (date(2021, 7, 1), False),
    ],
)
def test_only_matches_in_the_window_are_bet(played: date, bet: bool) -> None:
    fc = fga.forecast(_match(BOOKS, played), START, END)
    assert fc is not None
    assert fc.match_key == (played.isoformat(), "Home", "Away")
    assert fc.bets == ((betting.Bet(2, 1.0, "WH", 3.8),) if bet else ())


def test_the_forecast_outside_the_window_is_the_mean_implied_probability() -> None:
    fc = fga.forecast(
        _match({"B365": (2.0, 4.0, 4.0), "WH": (2.5, 3.2, 4.0)}, date(2019, 1, 5)), START, END
    )
    assert fc is not None
    total = 0.45 + 0.28125 + 0.25
    assert fc.probs == pytest.approx((0.45 / total, 0.28125 / total, 0.25 / total))
    assert fc.bets == ()


def test_a_fixture_without_odds_has_no_forecast() -> None:
    assert fga.forecast(_match({}, date(2020, 6, 1)), START, END) is None


def test_step_reads_the_window_from_strings_dates_or_the_defaults() -> None:
    inside, outside, bare = (
        _match(BOOKS, date(2020, 6, 1)),
        _match(BOOKS, date(2022, 6, 1)),
        _match({}, date(2020, 6, 1)),
    )
    default, state = fga.step([], [inside, outside, bare], {})
    assert state is None
    assert [len(fc.bets) for fc in default] == [1, 0]
    as_text, _ = fga.step([], [inside, outside], {"start": "2022-01-01", "end": "2022-12-31"})
    assert [len(fc.bets) for fc in as_text] == [0, 1]
    as_dates, _ = fga.step(
        [], [inside, outside], {"start": date(2020, 6, 1), "end": date(2020, 6, 1)}
    )
    assert [len(fc.bets) for fc in as_dates] == [1, 0]
