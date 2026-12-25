"""Tests for the match significance football strategy (Goddard and Asimakopoulos 2004)."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational import football_match_significance as fms
from open_familyoffice.strategies.football.situational.football_relegation_sensitive_games import (
    Table,
    mean_probs,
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
    season: str = "2324",
) -> betting.Match:
    quotes = BOOKS if books is None else books
    odds = {f"{b}.pre.{o}": p for b, q in quotes.items() for o, p in zip("HDA", q, strict=True)}
    hg, ag = goals if goals else (None, None)
    return betting.Match(division, season, played, home, away, hg, ag, odds)


# Four teams; Bot v Top is left. Before it: Top 13, Low 6, Mid 5 and Bot 5. Top and Bot have one
# match left, so Top is projected to 14 and Bot to 6, with highest totals of 16 and 8.
RESULTS = {
    ("Top", "Mid"): (1, 0), ("Mid", "Top"): (0, 2), ("Top", "Low"): (3, 0),
    ("Low", "Top"): (1, 1), ("Top", "Bot"): (2, 0),
    ("Mid", "Bot"): (0, 1), ("Bot", "Mid"): (0, 0), ("Mid", "Low"): (2, 1),
    ("Low", "Mid"): (0, 0), ("Bot", "Low"): (0, 1), ("Low", "Bot"): (0, 0),
}  # fmt: skip


def _season() -> list[betting.Match]:
    start = date(2023, 8, 1)
    return [
        _match(h, a, g, played=start + timedelta(days=i))
        for i, ((h, a), g) in enumerate(RESULTS.items())
    ]


# Projected: A 2, B 12, C 7, D 22. Highest: A 6, B 16, C 11, D 26.
STANDING = Table({"A": 0, "B": 10, "C": 5, "D": 20}, {"A": 2, "B": 2, "C": 2, "D": 2})


def test_the_projection_adds_one_point_for_each_match_left() -> None:
    assert [fms.projected(STANDING, t) for t in "ABCD"] == [2, 12, 7, 22]


@pytest.mark.parametrize(
    ("team", "top", "can"),
    [("A", 1, False), ("B", 1, False), ("B", 2, True), ("D", 1, True), ("D", 0, False)],
)
def test_can_top_counts_the_others_projected_above_the_teams_highest_total(
    team: str, top: int, can: bool
) -> None:
    assert fms.can_top(STANDING, team, top) is can


def test_can_top_counts_a_level_projection_as_not_above() -> None:
    # X's highest is 3. Y is projected to 3, level, so X can still go top.
    assert fms.can_top(Table({"X": 0, "Y": 2}, {"X": 1, "Y": 1}), "X", 1)
    assert not fms.can_top(Table({"X": 0, "Y": 3}, {"X": 1, "Y": 2}), "X", 1)  # Y is projected 5


def test_can_top_projects_the_others_and_does_not_give_them_every_win() -> None:
    # Y's highest (8) is above X's (6), but its projection (4) is not.
    assert fms.can_top(Table({"X": 0, "Y": 2}, {"X": 2, "Y": 2}), "X", 1)


@pytest.mark.parametrize(
    ("team", "relegated", "can"),
    [("A", 1, True), ("B", 1, False), ("C", 1, False), ("C", 2, True), ("D", 3, False)],
)
def test_can_drop_counts_the_others_projected_level_with_or_above_the_teams_points(
    team: str, relegated: int, can: bool
) -> None:
    assert fms.can_drop(STANDING, team, relegated) is can


def test_can_drop_counts_a_level_projection_and_projects_the_others() -> None:
    assert fms.can_drop(Table({"X": 3, "Y": 2}, {"X": 0, "Y": 1}), "X", 1)  # Y is level at 3
    # Y's highest (6) is above X's points (3), but its projection (2) is not.
    assert not fms.can_drop(Table({"X": 3, "Y": 0}, {"X": 0, "Y": 2}), "X", 1)


@pytest.mark.parametrize(
    ("team", "significant"), [("A", True), ("B", False), ("C", False), ("D", True)]
)
def test_a_match_is_significant_when_the_team_can_go_top_or_down(
    team: str, significant: bool
) -> None:
    assert fms.significant(STANDING, team, 1, 1) is significant


@pytest.mark.parametrize(
    ("home", "away", "outcome"),
    [
        ("A", "B", fms.HOME),  # significant for A only
        ("B", "A", fms.AWAY),
        ("A", "D", None),  # significant for both
        ("B", "C", None),  # significant for neither
        ("A", "New", None),  # a team not in the table
        ("New", "B", None),
    ],
)
def test_backed_is_the_team_for_which_the_match_alone_is_significant(
    home: str, away: str, outcome: int | None
) -> None:
    assert fms.backed(STANDING, _match(home, away), 1, 1) == outcome


def test_step_backs_the_significant_team_at_its_best_price() -> None:
    upcoming = [_match("Bot", "Top", books={"B365": (2.0, 3.4, 3.6), "WH": (1.9, 3.3, 3.8)})]
    # With no top places, Top's match decides nothing, and Bot can still be relegated.
    forecasts, state = fms.step(_season(), upcoming, {"E1_top": 0, "E1_relegated": 1})
    assert state is None
    assert forecasts[0].bets == (betting.Bet(fms.HOME, 1.0, "B365", 2.0),)
    assert forecasts[0].match_key == ("2024-05-01", "Bot", "Top")


def test_step_backs_the_away_team_at_its_best_price() -> None:
    forecasts, _ = fms.step(_season(), [_match("Top", "Bot")], {"E1_top": 0, "E1_relegated": 1})
    assert forecasts[0].bets == (betting.Bet(fms.AWAY, 1.0, "WH", 3.8),)


@pytest.mark.parametrize(
    "params",
    [
        {"E1_top": 1, "E1_relegated": 1},  # Top can still win the title, so both are significant
        {"E1_top": 0},  # no relegation count is 0 relegated, so neither is
        {"E1_top": 0, "E1_relegated": 1, "E1_2324_relegated": 0},  # the season's count wins
        {"E1_relegated": 1},  # a division with no top places gets no bets
    ],
)
def test_step_places_no_bet(params: dict[str, int]) -> None:
    forecasts, _ = fms.step(_season(), [_match("Bot", "Top")], params)
    assert [fc.bets for fc in forecasts] == [()]


def test_step_reads_each_divisions_own_parameters_and_table() -> None:
    upcoming = [_match("Bot", "Top"), _match("Bot", "Top", division="E2")]
    params = {"E1_top": 0, "E1_relegated": 1, "E2_top": 0, "E2_relegated": 1}
    forecasts, _ = fms.step(_season(), upcoming, params)
    # E2 has no results, so neither team has a row in its table.
    assert [fc.bets for fc in forecasts] == [(betting.Bet(fms.HOME, 1.0, "WH", 2.1),), ()]


def test_step_skips_a_fixture_without_odds_and_forecasts_the_mean_odds() -> None:
    upcoming = [_match("P", "Q", books={}), _match("Bot", "Top")]
    forecasts, _ = fms.step(_season(), upcoming, {"E1_top": 0, "E1_relegated": 1})
    assert [fc.match_key for fc in forecasts] == [("2024-05-01", "Bot", "Top")]
    assert forecasts[0].probs == pytest.approx(mean_probs(list(BOOKS.items())))


def test_step_builds_a_divisions_table_once_for_its_fixtures() -> None:
    upcoming = [_match("Bot", "Top"), _match("Top", "Bot")]
    forecasts, _ = fms.step(_season(), upcoming, {"E1_top": 0, "E1_relegated": 1})
    assert [fc.bets for fc in forecasts] == [
        (betting.Bet(fms.HOME, 1.0, "WH", 2.1),),
        (betting.Bet(fms.AWAY, 1.0, "WH", 3.8),),
    ]
