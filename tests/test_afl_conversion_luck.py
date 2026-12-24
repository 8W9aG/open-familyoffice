"""Tests for the AFL strategy that backs the team with the worse luck in front of goal."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.afl import afl_conversion_luck as acl

DAY = date(2024, 5, 2)
PARAMS = {"window": 2, "min_gap": 10}


def _played(home: str, away: str, home_score: tuple[int, int], away_score: tuple[int, int],
            ago: int, season: str = "2024") -> betting.Match:  # fmt: skip
    """A played match from each team's ``(goals, behinds)``."""
    (hg, hb), (ag, ab) = home_score, away_score
    return betting.Match("AFL", season, DAY - timedelta(days=ago), home, away,
                         6 * hg + hb, 6 * ag + ab, {}, hg + hb, ag + ab)  # fmt: skip


def _fixture(home: str, away: str, day: date = DAY, book: str = "PS") -> betting.Match:
    odds = {f"{book}.pre.H": 1.6, f"{book}.pre.A": 2.4}
    return betting.Match("AFL", "2024", day, home, away, None, None, odds)


# Lucky kicks 15.5 against 5.15 twice: 20 shots each, 95 points against 45.
HISTORY = [
    _played("Lucky", "Dry", (15, 5), (5, 15), 14),
    _played("Dry", "Lucky", (5, 15), (15, 5), 7),
]


def test_conversion_is_points_a_shot_over_the_last_year():
    assert acl.conversion(HISTORY, DAY) == 140 / 40
    # A match 365 days before counts, and one a day earlier doesn't.
    edge = _played("A", "B", (10, 0), (0, 0), 365, "2023")
    old = _played("A", "B", (10, 0), (0, 0), 366, "2023")
    assert acl.conversion([old, edge, *HISTORY], DAY) == (280 + 60) / (80 + 10)
    # A match without shots is left out, points and all.
    no_shots = betting.Match("AFL", "2024", DAY - timedelta(days=3), "A", "B", 50, 40, {})
    assert acl.conversion([*HISTORY, no_shots], DAY) == 140 / 40
    assert acl.conversion([no_shots], DAY) is None
    assert acl.conversion([], DAY) is None


def test_luck_is_the_margin_that_shots_do_not_explain():
    assert acl.records(HISTORY, DAY, "2024", 2) == {"Lucky": 50.0, "Dry": -50.0}
    assert acl.records(HISTORY, DAY, "2024", 3) == {}  # too few matches
    assert acl.records([], DAY, "2024", 2) == {}
    # More shots at the league's conversion is strength, not luck: 7 points a pair of shots.
    strong = [_played("Strong", "Weak", (10, 10), (5, 5), 5)]
    assert acl.records(strong, DAY, "2024", 1) == {"Strong": 0.0, "Weak": 0.0}


def test_a_record_reads_only_the_last_matches_of_the_season():
    before = _played("Lucky", "Dry", (0, 20), (20, 0), 200, "2023")
    early = _played("Lucky", "Dry", (10, 10), (10, 10), 21)
    unshot = betting.Match("AFL", "2024", DAY - timedelta(days=1), "Lucky", "Dry", 9, 0, {})
    found = acl.records([before, early, *HISTORY, unshot], DAY, "2024", 2)
    assert found == {"Lucky": 50.0, "Dry": -50.0}
    assert acl.records([before, early, *HISTORY], DAY, "2024", 4) == {}


@pytest.mark.parametrize("missing", ["home_goals", "away_goals", "home_shots", "away_shots"])
def test_a_match_that_misses_one_field_is_left_out(missing):
    whole = _played("Lucky", "Dry", (20, 0), (0, 0), 1)
    part = replace(whole, **{missing: None})
    assert acl.records([*HISTORY, part], DAY, "2024", 2).keys() == {"Lucky", "Dry"}
    assert acl.records([part], DAY, "2024", 1) == {}
    if missing.endswith("shots"):
        assert acl.conversion([*HISTORY, part], DAY) == 140 / 40


def test_a_scoreless_team_adds_no_points_to_the_conversion():
    assert acl.conversion([_played("A", "B", (0, 0), (10, 0), 1)], DAY) == 6.0
    assert acl.conversion([_played("A", "B", (10, 0), (0, 0), 1)], DAY) == 6.0


@pytest.mark.parametrize(
    ("home", "away", "outcome", "price"),
    [("Lucky", "Dry", acl.AWAY, 2.4), ("Dry", "Lucky", acl.HOME, 1.6)],
)
@pytest.mark.parametrize("book", ["PS", "B365"])
def test_the_bet_is_on_the_unlucky_team_at_the_opening_price(home, away, outcome, price, book):
    fc = acl.forecast(_fixture(home, away, book=book), {"Lucky": 6.0, "Dry": -4.0}, 10)
    assert fc is not None
    assert fc.match_key == ("2024-05-02", home, away)
    assert fc.bets == (betting.Bet(outcome, 1.0, book, price),)
    assert fc.probs == pytest.approx((0.6, 0.0, 0.4))


def test_no_bet_below_the_gap_or_without_a_record_and_no_forecast_without_prices():
    match = _fixture("Lucky", "Dry")
    for luck in ({"Lucky": 5.9, "Dry": -4.0}, {"Lucky": 50.0}, {"Dry": -50.0}):
        fc = acl.forecast(match, luck, 10)
        assert fc is not None and fc.bets == ()
    assert acl.forecast(_fixture("Lucky", "Dry", book="Avg"), {}, 10) is None


def test_the_records_hold_from_the_first_match_date_of_a_month_to_the_next():
    forecasts, state = acl.step(HISTORY, [_fixture("Lucky", "Dry")], PARAMS)
    assert [len(fc.bets) for fc in forecasts] == [1]
    assert state.month == (2024, 5)
    # Two matches of the opposite luck change nothing until June.
    turned = [
        *HISTORY,
        _played("Lucky", "Dry", (5, 15), (15, 5), -7),
        _played("Lucky", "Dry", (5, 15), (15, 5), -14),
    ]
    may = _fixture("Lucky", "Dry", date(2024, 5, 30))
    forecasts, held = acl.step(turned, [may], PARAMS, state)
    assert held is state and forecasts[0].bets[0].outcome == acl.AWAY
    june = _fixture("Lucky", "Dry", date(2024, 6, 1))
    forecasts, new = acl.step(turned, [june], PARAMS, held)
    assert new.month == (2024, 6) and forecasts[0].bets[0].outcome == acl.HOME


def test_a_date_without_fixtures_or_prices_gives_no_forecast():
    assert acl.step(HISTORY, [], PARAMS) == ([], acl.Records())
    unpriced = _fixture("Lucky", "Dry", book="Avg")
    forecasts, state = acl.step(HISTORY, [unpriced], PARAMS)
    assert forecasts == [] and state.month == (2024, 5)
