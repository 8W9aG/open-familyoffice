"""Tests for the open-outcomes revision of the match significance football strategy."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational.football_relegation_sensitive_games import (
    Table,
    mean_probs,
)
from open_familyoffice.strategies.football.table import (
    football_match_significance_open_outcomes as fmo,
)

Prices = tuple[float, float, float]
DAY = date(2024, 5, 1)
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}


def _match(
    home: str,
    away: str,
    goals: tuple[int, int] | None = None,
    books: dict[str, Prices] | None = None,
    *,
    played: date = DAY,
    division: str = "E1",
) -> betting.Match:
    quotes = BOOKS if books is None else books
    odds = {f"{b}.pre.{o}": p for b, q in quotes.items() for o, p in zip("HDA", q, strict=True)}
    hg, ag = goals if goals else (None, None)
    return betting.Match(division, "2324", played, home, away, hg, ag, odds)


# Four teams; Bot v Top is left. Before it: Top 13, Low 6, Mid 5 and Bot 5. Top has won the
# title for certain: no other team's highest total reaches 13. Bot can still be relegated.
RESULTS = {
    ("Top", "Mid"): (1, 0), ("Mid", "Top"): (0, 2), ("Top", "Low"): (3, 0),
    ("Low", "Top"): (1, 1), ("Top", "Bot"): (2, 0),
    ("Mid", "Bot"): (0, 1), ("Bot", "Mid"): (0, 0), ("Mid", "Low"): (2, 1),
    ("Low", "Mid"): (0, 0), ("Bot", "Low"): (0, 1), ("Low", "Bot"): (0, 0),
}  # fmt: skip
PARAMS = {"title": 1, "E1_top": 1, "E1_relegated": 1}


def _season() -> list[betting.Match]:
    start = date(2023, 8, 1)
    return [
        _match(h, a, g, played=start + timedelta(days=i))
        for i, ((h, a), g) in enumerate(RESULTS.items())
    ]


# Highest: A 23, B 21, C 8, D 3. Projected: A 21, B 19, C 6, D 1. Every team has 1 match left.
STANDING = Table({"A": 20, "B": 18, "C": 5, "D": 0}, {"A": 1, "B": 1, "C": 1, "D": 1})
# The same, but A has 4 matches left, more than n - 1 = 3, so no outcome is certain yet.
EARLY = Table({"A": 20, "B": 18, "C": 5, "D": 0}, {"A": 4, "B": 1, "C": 1, "D": 1})


@pytest.mark.parametrize(("standing", "settled"), [(STANDING, True), (EARLY, False)])
def test_settled_table_needs_every_team_to_have_at_most_n_minus_1_matches_left(
    standing: Table, settled: bool
) -> None:
    assert fmo.settled_table(standing) is settled


def test_settled_table_allows_exactly_n_minus_1_matches_left() -> None:
    assert fmo.settled_table(Table({"X": 0, "Y": 0, "Z": 0}, {"X": 2, "Y": 2, "Z": 2}))


@pytest.mark.parametrize(("top", "sure"), [(1, False), (2, True)])
def test_sure_top_counts_the_others_who_can_reach_the_teams_points(top: int, sure: bool) -> None:
    # B's highest (21) can pass A's 20, so A isn't sure of the title, but is of the top 2.
    assert fmo.sure_top(STANDING, "A", top) is sure


def test_sure_top_counts_a_level_highest_total_as_a_risk() -> None:
    assert not fmo.sure_top(Table({"X": 10, "Y": 7}, {"X": 1, "Y": 1}), "X", 1)  # Y reaches 10
    assert fmo.sure_top(Table({"X": 10, "Y": 6}, {"X": 1, "Y": 1}), "X", 1)


@pytest.mark.parametrize(("team", "relegated", "sure"), [("D", 1, True), ("C", 1, False)])
def test_sure_drop_counts_the_others_above_the_teams_highest_total(
    team: str, relegated: int, sure: bool
) -> None:
    assert fmo.sure_drop(STANDING, team, relegated) is sure


def test_sure_drop_does_not_count_a_level_total() -> None:
    # X's highest is 3. Y has more, Z is level, so only one team is above it for certain.
    assert not fmo.sure_drop(Table({"X": 0, "Y": 4, "Z": 3}, {"X": 1, "Y": 0, "Z": 0}), "X", 1)
    assert fmo.sure_drop(Table({"X": 0, "Y": 4, "Z": 4}, {"X": 1, "Y": 0, "Z": 0}), "X", 1)


@pytest.mark.parametrize(
    ("standing", "team", "tops", "relegated", "stake"),
    [
        (STANDING, "A", [1], 1, True),  # the title is open for A
        (STANDING, "A", [2], 1, False),  # A is sure of the top 2, and can't go down
        (STANDING, "A", [1, 2], 1, True),  # one open tier is enough
        (STANDING, "D", [1], 1, False),  # D is relegated for certain
        (EARLY, "D", [1], 1, True),  # not certain before every team has played n - 1
        (STANDING, "B", [], 3, True),  # B can still go down and isn't sure to
        (STANDING, "D", [], 0, False),  # no relegation places
        (STANDING, "C", [], 1, False),  # C can't reach the top or go down
    ],
)
def test_at_stake_needs_an_outcome_that_is_possible_and_not_certain(
    standing: Table, team: str, tops: list[int], relegated: int, stake: bool
) -> None:
    assert fmo.at_stake(standing, team, tops, relegated) is stake


def test_at_stake_keeps_a_sure_top_tier_open_while_the_table_is_early() -> None:
    assert fmo.at_stake(EARLY, "A", [2], 1)


@pytest.mark.parametrize(
    ("home", "away", "outcome"),
    [
        ("A", "D", fmo.HOME),  # A has the title open; D is relegated
        ("D", "A", fmo.AWAY),
        ("A", "B", None),  # both have the title open
        ("C", "D", None),  # neither has an outcome open
        ("A", "New", None),  # a team not in the table
        ("New", "D", None),
    ],
)
def test_backed_is_the_team_with_an_open_outcome_against_one_with_none(
    home: str, away: str, outcome: int | None
) -> None:
    assert fmo.backed(STANDING, _match(home, away), [1, 2], 1) == outcome


@pytest.mark.parametrize(
    ("params", "tops"),
    [
        ({"title": 1, "E1_up": 2, "E1_top": 6}, [1, 2, 6]),
        ({"title": 1, "E1_top": 6}, [1, 6]),  # no automatic promotion tier
        ({"E1_up": 2, "E1_top": 6}, [2, 6]),  # no title tier
        ({"title": 1, "E1_up": 2}, []),  # a division with no top places isn't bet
    ],
)
def test_tiers_reads_the_title_promotion_and_play_off_places(
    params: dict[str, int], tops: list[int]
) -> None:
    assert fmo.tiers(params, "E1") == tops


def test_step_backs_the_team_in_danger_against_a_champion_that_has_won_the_title() -> None:
    forecasts, state = fmo.step(_season(), [_match("Bot", "Top")], PARAMS)
    assert state is None
    assert forecasts[0].bets == (betting.Bet(fmo.HOME, 1.0, "WH", 2.1),)
    assert forecasts[0].match_key == ("2024-05-01", "Bot", "Top")


def test_step_backs_the_away_team_at_its_best_price() -> None:
    books = {"B365": (2.0, 3.4, 3.9), "WH": (2.1, 3.3, 3.8)}
    forecasts, _ = fmo.step(_season(), [_match("Top", "Bot", books=books)], PARAMS)
    assert forecasts[0].bets == (betting.Bet(fmo.AWAY, 1.0, "B365", 3.9),)


@pytest.mark.parametrize(
    "params",
    [
        {"title": 1, "E1_top": 1},  # no relegation places, so neither team has anything open
        {**PARAMS, "E1_2324_relegated": 0},  # the season's count wins
        {"title": 1, "E1_relegated": 1},  # a division with no top places gets no bets
    ],
)
def test_step_places_no_bet(params: dict[str, int]) -> None:
    forecasts, _ = fmo.step(_season(), [_match("Bot", "Top")], params)
    assert [fc.bets for fc in forecasts] == [()]


def test_step_reads_each_divisions_own_parameters_and_table() -> None:
    upcoming = [_match("Bot", "Top"), _match("Bot", "Top", division="E2")]
    params = {**PARAMS, "E2_top": 1, "E2_relegated": 1}
    forecasts, _ = fmo.step(_season(), upcoming, params)
    # E2 has no results, so neither team has a row in its table.
    assert [fc.bets for fc in forecasts] == [(betting.Bet(fmo.HOME, 1.0, "WH", 2.1),), ()]


def test_step_skips_a_fixture_without_odds_and_forecasts_the_mean_odds() -> None:
    upcoming = [_match("P", "Q", books={}), _match("Bot", "Top")]
    forecasts, _ = fmo.step(_season(), upcoming, PARAMS)
    assert [fc.match_key for fc in forecasts] == [("2024-05-01", "Bot", "Top")]
    assert forecasts[0].probs == pytest.approx(mean_probs(list(BOOKS.items())))


def test_step_builds_a_divisions_table_once_for_its_fixtures() -> None:
    forecasts, _ = fmo.step(_season(), [_match("Bot", "Top"), _match("Top", "Bot")], PARAMS)
    assert [fc.bets for fc in forecasts] == [
        (betting.Bet(fmo.HOME, 1.0, "WH", 2.1),),
        (betting.Bet(fmo.AWAY, 1.0, "WH", 3.8),),
    ]
