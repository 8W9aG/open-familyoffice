"""Tests for the heavy-defeat rebound football strategy."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational import football_heavy_defeat_rebound as fhd

Prices = tuple[float, float, float]
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
PARAMS = {"min_margin": 3}
DAY = date(2024, 1, 6)
LAST = DAY - timedelta(days=7)


def _match(
    home: str,
    away: str,
    goals: tuple[int, int] | None = (1, 0),
    day: date = LAST,
    season: str = "2324",
    division: str = "D2",
    books: dict[str, Prices] | None = None,
) -> betting.Match:
    quotes = BOOKS if books is None else books
    odds = {f"{b}.pre.{o}": p for b, q in quotes.items() for o, p in zip("HDA", q, strict=True)}
    h, a = (None, None) if goals is None else goals
    return betting.Match(division, season, day, home, away, h, a, odds)


# Last results: Crushed lost 0-4 at home, Edged lost 2-0 away, Routed lost 3-0 away.
HISTORY = [
    _match("Crushed", "Rival", (5, 0), LAST - timedelta(days=7)),  # older: replaced below
    _match("Crushed", "Rival", (0, 4)),
    _match("Winner", "Edged", (2, 0)),
    _match("Host", "Routed", (3, 0)),
]


def _records(history: list[betting.Match]) -> fhd.Records:
    records = fhd.Records()
    records.read(history)
    return records


@pytest.mark.parametrize(
    ("team", "beaten"),
    [
        ("Crushed", True),  # lost by 4, at home
        ("Routed", True),  # lost by exactly 3, away
        ("Edged", False),  # lost by 2
        ("Rival", False),  # won by 4
        ("Host", False),  # won by 3
        ("Newcomer", False),  # no previous match
    ],
)
def test_a_heavy_defeat_is_a_loss_by_at_least_the_margin(team: str, beaten: bool) -> None:
    fixture = _match(team, "X", None, DAY)
    assert _records(HISTORY).beaten(fixture, team, 3) is beaten


def test_only_the_last_match_counts() -> None:
    records = _records([*HISTORY, _match("Routed", "Host", (1, 1), DAY - timedelta(days=3))])
    assert not records.beaten(_match("Routed", "X", None, DAY), "Routed", 3)


def test_the_previous_match_is_in_the_same_division_and_season() -> None:
    records = _records(HISTORY)
    assert not records.beaten(_match("Crushed", "X", None, DAY, season="2425"), "Crushed", 3)
    assert not records.beaten(_match("Crushed", "X", None, DAY, division="F2"), "Crushed", 3)


def test_a_match_with_no_result_is_skipped() -> None:
    records = _records([*HISTORY, _match("Crushed", "Rival", None, DAY - timedelta(days=1))])
    assert records.beaten(_match("Crushed", "X", None, DAY), "Crushed", 3)


def test_read_adds_only_the_new_matches() -> None:
    records = _records(HISTORY[:2])
    records.read(HISTORY)
    assert records.seen == len(HISTORY)
    assert records.beaten(_match("Routed", "X", None, DAY), "Routed", 3)


@pytest.mark.parametrize(
    ("home", "away", "side"),
    [
        ("Crushed", "Winner", fhd.HOME),
        ("Winner", "Routed", fhd.AWAY),
        ("Crushed", "Routed", None),  # both beaten heavily
        ("Edged", "Winner", None),  # neither
    ],
)
def test_it_backs_the_only_team_with_a_heavy_defeat(home: str, away: str, side: int | None) -> None:
    forecasts, _ = fhd.step(HISTORY, [_match(home, away, None, DAY)], PARAMS)
    bets = forecasts[0].bets
    assert [b.outcome for b in bets] == ([] if side is None else [side])


def test_the_bet_is_one_unit_at_the_best_price() -> None:
    forecasts, _ = fhd.step(HISTORY, [_match("Winner", "Routed", None, DAY)], PARAMS)
    (bet,) = forecasts[0].bets
    assert (bet.stake, bet.bookmaker, bet.odds) == (1.0, "WH", 3.8)


def test_the_forecast_is_the_scaled_mean_odds() -> None:
    forecasts, _ = fhd.step(HISTORY, [_match("A", "B", None, DAY)], PARAMS)
    mean = [(1 / 2.0 + 1 / 2.1) / 2, (1 / 3.4 + 1 / 3.3) / 2, (1 / 3.6 + 1 / 3.8) / 2]
    assert forecasts[0].probs == pytest.approx([m / sum(mean) for m in mean])
    assert forecasts[0].match_key == (DAY.isoformat(), "A", "B")


def test_a_fixture_with_no_prices_has_no_forecast() -> None:
    forecasts, _ = fhd.step(HISTORY, [_match("Crushed", "B", None, DAY, books={})], PARAMS)
    assert forecasts == []


def test_the_margin_parameter_sets_a_heavy_defeat() -> None:
    forecasts, _ = fhd.step(HISTORY, [_match("Edged", "B", None, DAY)], {"min_margin": 2})
    assert [b.outcome for b in forecasts[0].bets] == [fhd.HOME]


def test_step_keeps_its_records_across_dates() -> None:
    _, records = fhd.step(HISTORY[:2], [], PARAMS)
    forecasts, again = fhd.step(HISTORY, [_match("Winner", "Routed", None, DAY)], PARAMS, records)
    assert again is records
    assert [b.outcome for b in forecasts[0].bets] == [fhd.AWAY]


def test_a_match_with_one_score_missing_is_skipped() -> None:
    half = betting.Match("D2", "2324", DAY - timedelta(days=1), "Crushed", "Rival", 2, None, {})
    records = _records([*HISTORY, half])
    assert records.beaten(_match("Crushed", "X", None, DAY), "Crushed", 3)


def test_results_after_an_unplayed_match_are_read() -> None:
    later = DAY - timedelta(days=1)
    records = _records([*HISTORY[:1], _match("A", "B", None, later), _match("Q", "Routed", (4, 0))])
    assert records.beaten(_match("Routed", "X", None, DAY), "Routed", 3)


def test_the_best_price_is_taken_for_the_side_backed() -> None:
    books = {"B365": (2.0, 3.4, 4.0), "WH": (2.2, 3.3, 3.6)}
    forecasts, _ = fhd.step(HISTORY, [_match("Winner", "Routed", None, DAY, books=books)], PARAMS)
    (bet,) = forecasts[0].bets
    assert (bet.bookmaker, bet.odds) == ("B365", 4.0)
