"""Tests for the odds beaters football strategy."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football import football_odds_beaters as fob

Prices = tuple[float, float, float]
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
EVEN = {"B365": (3.0, 3.0, 3.0)}  # each outcome a third: 4/3 expected points to each team
START = date(2023, 8, 1)
PARAMS = {"window": 2, "min_excess": 0.5, "unit_stake": 0.01}


def _match(
    home: str,
    away: str,
    goals: tuple[int, int] | None = (1, 0),
    day: date = START,
    books: dict[str, Prices] | None = None,
) -> betting.Match:
    quotes = BOOKS if books is None else books
    odds = {f"{b}.pre.{o}": p for b, q in quotes.items() for o, p in zip("HDA", q, strict=True)}
    h, a = (None, None) if goals is None else goals
    return betting.Match("E1", "2324", day, home, away, h, a, odds)


def test_expected_points_come_from_the_best_prices_scaled_to_one() -> None:
    implied = [1 / 2.1, 1 / 3.4, 1 / 3.8]  # the best of B365 and WH on each outcome
    h, d, a = (x / sum(implied) for x in implied)
    assert fob.expected_points(_match("A", "B")) == pytest.approx((3 * h + d, 3 * a + d))
    assert fob.expected_points(_match("A", "B", books=EVEN)) == pytest.approx((4 / 3, 4 / 3))
    assert fob.expected_points(_match("A", "B", books={"Max": (9.0, 9.0, 9.0)})) is None


# The window is 2 and the odds are even. So a win gives 3 - 4/3 = 5/3, a draw gives
# 1 - 4/3 = -1/3 and a loss gives -4/3. Up wins its last two: 5/3. Flat draws and loses: -5/6.
# Bare's last match had no prices. Once has one match only. A fixture with no result is skipped.
HISTORY = [
    _match("Up", "Flat", (0, 2), books=EVEN),
    _match("Up", "Flat", (2, 1), books=EVEN),
    _match("Flat", "Up", (0, 1), books=EVEN),
    _match("Flat", "Bare", (1, 1), books=EVEN),
    _match("Up", "Flat", None, books=EVEN),
    _match("Bare", "Once", (1, 0), books={}),
]


def _records() -> fob.Records:
    records = fob.Records(2)
    records.read(HISTORY)
    return records


def test_the_record_keeps_the_last_window_of_excess_points() -> None:
    records = _records()
    assert list(records.excess["Up"]) == pytest.approx([5 / 3, 5 / 3])
    assert records.mean_excess("Up") == pytest.approx(5 / 3)
    assert records.mean_excess("Flat") == pytest.approx((-4 / 3 - 1 / 3) / 2)
    assert list(records.excess["Bare"]) == [pytest.approx(-1 / 3), None]
    assert records.mean_excess("Bare") is None  # a match without prices
    assert records.mean_excess("Once") is None  # too few matches
    assert records.mean_excess("Nobody") is None
    assert records.seen == len(HISTORY)


def test_the_list_is_made_when_the_month_changes_and_kept_within_it() -> None:
    records = _records()
    records.relist((2023, 8), 0.5)
    assert records.month == (2023, 8)
    assert records.listed == frozenset({"Up"})
    records.relist((2023, 8), -1.0)  # the same month: the list holds
    assert records.listed == frozenset({"Up"})
    records.relist((2023, 9), -5 / 6)  # at the least: listed
    assert records.listed == frozenset({"Up", "Flat"})
    records.relist((2023, 10), 5 / 3 + 0.01)
    assert records.listed == frozenset()
    top = records.mean_excess("Up")
    assert top is not None
    records.relist((2023, 11), top)  # exactly at the least: listed
    assert records.listed == frozenset({"Up"})


@pytest.mark.parametrize(
    ("listed", "bets"),
    [
        (frozenset(), ()),
        (frozenset({"Up"}), (betting.Bet(0, 1.0, "WH", 2.1),)),
        (frozenset({"Flat"}), (betting.Bet(2, 1.0, "WH", 3.8),)),
        (
            frozenset({"Up", "Flat"}),
            (betting.Bet(0, 1.0, "WH", 2.1), betting.Bet(2, 1.0, "WH", 3.8)),
        ),
    ],
)
def test_each_listed_team_is_backed_at_its_best_price(
    listed: frozenset[str], bets: tuple[betting.Bet, ...]
) -> None:
    fc = fob.forecast(_match("Up", "Flat", None), listed)
    assert fc is not None
    assert fc.bets == bets
    assert fc.match_key == (START.isoformat(), "Up", "Flat")
    mean = [(0.5 + 1 / 2.1) / 2, (1 / 3.4 + 1 / 3.3) / 2, (1 / 3.6 + 1 / 3.8) / 2]
    assert fc.probs == pytest.approx(tuple(p / sum(mean) for p in mean))


def test_the_bet_takes_the_book_with_the_best_price_on_its_side() -> None:
    books = {"B365": (2.4, 3.4, 3.1), "WH": (2.1, 3.3, 4.7), "Max": (9.0, 9.0, 9.0)}
    fc = fob.forecast(_match("Up", "Flat", None, books=books), frozenset({"Up", "Flat"}))
    assert fc is not None
    assert fc.bets == (betting.Bet(0, 1.0, "B365", 2.4), betting.Bet(2, 1.0, "WH", 4.7))


def test_a_fixture_with_no_bookmaker_has_no_forecast() -> None:
    books = {"Max": (9.0, 9.0, 9.0), "BFE": (9.0, 9.0, 9.0)}
    assert fob.forecast(_match("Up", "Flat", None, books=books), frozenset({"Up"})) is None


def test_step_lists_once_a_month_and_forecasts_each_priced_fixture() -> None:
    later = START + timedelta(days=7)
    upcoming = [
        _match("Up", "Flat", None, day=later),
        _match("Bare", "Up", None, day=later, books={}),
    ]
    forecasts, records = fob.step(HISTORY, upcoming, PARAMS)
    assert [fc.match_key[1] for fc in forecasts] == ["Up"]
    assert forecasts[0].bets == (betting.Bet(0, 1.0, "WH", 2.1),)
    assert records.window == 2
    assert records.month == (2023, 8)
    # Up loses twice later in August, but the list holds until September.
    more = [
        *HISTORY,
        _match("Up", "Flat", (0, 3), day=later, books=EVEN),
        _match("Flat", "Up", (2, 0), day=later, books=EVEN),
    ]
    again, same = fob.step(
        more, [_match("Flat", "Up", None, day=later + timedelta(days=3))], PARAMS, records
    )
    assert same is records
    assert records.mean_excess("Up") == pytest.approx(-4 / 3)
    assert again[0].bets == (betting.Bet(2, 1.0, "WH", 3.8),)
    september = [_match("Flat", "Up", None, day=date(2023, 9, 2))]
    last, _ = fob.step(more, september, PARAMS, records)
    assert records.month == (2023, 9)
    assert last[0].bets == (betting.Bet(0, 1.0, "WH", 2.1),)  # Flat now beats its odds


def test_step_with_no_fixtures_reads_history_only() -> None:
    forecasts, records = fob.step(HISTORY, [], PARAMS)
    assert forecasts == []
    assert records.seen == len(HISTORY)
    assert records.month is None
