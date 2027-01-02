"""Tests for the AFL strategy that backs the team that lost more of its close matches."""

from __future__ import annotations

from dataclasses import replace
from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.afl import afl_close_match_luck as cml
from open_familyoffice.strategies.tennis.atp_odds_momentum import month

DAY = date(2024, 5, 2)
NOW = month(DAY)
PARAMS = {"window": 12, "close_max": 12, "min_matches": 2, "min_gap": 3}
HOME, AWAY = 0, 2


def _played(home: str, away: str, margin: int, day: date = date(2024, 4, 6)) -> betting.Match:
    """A played match that the home team won by ``margin`` points, or lost when it is below 0."""
    return betting.Match("AFL", str(day.year), day, home, away, 80 + margin, 80, {})


def _fixture(home: str, away: str, day: date = DAY, book: str = "PS") -> betting.Match:
    odds = {f"{book}.pre.H": 1.6, f"{book}.pre.A": 2.4}
    return betting.Match("AFL", "2024", day, home, away, None, None, odds)


# Lucky won two close matches against Dry, one at home and one away.
HISTORY = [_played("Lucky", "Dry", 5), _played("Dry", "Lucky", -12)]


def _records(history: list[betting.Match], least: int = 1) -> dict[str, int]:
    return cml.records(history, NOW, 12, 12, least)


def test_a_record_is_the_close_wins_less_the_close_losses():
    assert _records(HISTORY) == {"Lucky": 2, "Dry": -2}
    assert _records([*HISTORY, _played("Dry", "Lucky", 1)]) == {"Lucky": 1, "Dry": -1}


@pytest.mark.parametrize(
    ("margin", "record"), [(0, 0), (1, 1), (12, 1), (13, 0), (-1, -1), (-12, -1), (-13, 0)]
)
def test_only_a_margin_of_one_to_the_most_points_is_close(margin, record):
    assert _records([_played("A", "B", margin)]) == {"A": record, "B": -record}


@pytest.mark.parametrize(
    ("day", "counts"),
    [
        (date(2023, 4, 30), False),
        (date(2023, 5, 1), True),
        (date(2024, 4, 30), True),
        (date(2024, 5, 1), False),
    ],
)
def test_only_the_months_of_the_window_count(day, counts):
    later = _played("C", "D", 1)
    found = _records([_played("A", "B", 1, day), later])
    assert found == ({"A": 1, "B": -1, "C": 1, "D": -1} if counts else {"C": 1, "D": -1})


def test_a_team_with_too_few_matches_has_no_record():
    # A match that was not close counts as a match.
    history = [*HISTORY, _played("Lucky", "Other", 60)]
    assert _records(history, 3) == {"Lucky": 2}
    assert _records(history, 4) == {}


@pytest.mark.parametrize("missing", ["home_goals", "away_goals"])
def test_a_match_without_a_result_is_left_out(missing):
    part = replace(_played("A", "B", 1), **{missing: None})
    assert _records([part, *HISTORY]) == {"Lucky": 2, "Dry": -2}


@pytest.mark.parametrize(
    ("home", "away", "outcome"),
    [(3, 0, AWAY), (0, 3, HOME), (2, 0, None), (0, 2, None), (1, -2, AWAY), (4, 4, None)],
)
def test_the_bet_is_on_the_lower_record(home, away, outcome):
    assert cml.side(_fixture("A", "B"), {"A": home, "B": away}, 3) == outcome


@pytest.mark.parametrize("net", [{"A": 5}, {"B": 5}, {}])
def test_a_team_without_a_record_has_no_bet(net):
    assert cml.side(_fixture("A", "B"), net, 3) is None


@pytest.mark.parametrize("book", ["PS", "B365"])
def test_the_bet_is_one_unit_at_the_opening_price(book):
    match = _fixture("Lucky", "Dry", book=book)
    [fc], kept = cml.step(HISTORY, [match], PARAMS)
    assert fc.match_key == match.key
    assert fc.bets == (betting.Bet(AWAY, 1.0, book, 2.4),)
    assert fc.probs == pytest.approx((0.6, 0.0, 0.4))
    assert kept == cml.Records(NOW, {"Lucky": 2, "Dry": -2})


@pytest.mark.parametrize("change", [{"window": 0}, {"close_max": 4}, {"min_matches": 3},
                                    {"min_gap": 5}])  # fmt: skip
def test_each_parameter_reaches_the_rule(change):
    [fc], _ = cml.step(HISTORY, [_fixture("Lucky", "Dry")], PARAMS | change)
    assert fc.bets == ()


def test_a_match_without_an_opening_price_is_left_out():
    priced = _fixture("Dry", "Lucky")
    forecasts, _ = cml.step(HISTORY, [_fixture("A", "B", book="Avg"), priced], PARAMS)
    assert [(fc.match_key, fc.bets[0].outcome) for fc in forecasts] == [(priced.key, HOME)]


def test_the_records_hold_for_the_month_and_change_in_the_next():
    _, kept = cml.step(HISTORY, [_fixture("Lucky", "Dry")], PARAMS)
    longer = [*HISTORY, *[_played("Dry", "Lucky", 1, DAY)] * 2]
    [fc], same = cml.step(longer, [_fixture("Lucky", "Dry", date(2024, 5, 31))], PARAMS, kept)
    assert same is kept
    assert [b.outcome for b in fc.bets] == [AWAY]
    [fc], later = cml.step(longer, [_fixture("Lucky", "Dry", date(2024, 6, 1))], PARAMS, kept)
    assert later == cml.Records(NOW + 1, {"Lucky": 0, "Dry": 0})
    assert fc.bets == ()


def test_a_date_without_fixtures_keeps_the_records():
    kept = cml.Records(NOW, {"Lucky": 1})
    assert cml.step(HISTORY, [], PARAMS, kept) == ([], kept)
    assert cml.step(HISTORY, [], PARAMS) == ([], cml.Records())
