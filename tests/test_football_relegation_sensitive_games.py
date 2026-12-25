"""Tests for the sensitive last-day football strategy (Elaad, Kantor and Krumer 2018)."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational import (
    football_relegation_sensitive_games as frs,
)
from open_familyoffice.units import Strategy

Prices = tuple[float, float, float]
DAY = date(2024, 5, 1)
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
PARAMS = {"E1_relegated": 1, "E1_top": 1}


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


def _season(results: dict[tuple[str, str], tuple[int, int]]) -> list[betting.Match]:
    start = date(2023, 8, 1)
    return [
        _match(h, a, g, played=start + timedelta(days=i))
        for i, ((h, a), g) in enumerate(results.items())
    ]


# Four teams; one match, Bot v Top, is left. Before it: Top 13, Low 6, Mid 5 and Bot 5.
RESULTS = {
    ("Top", "Mid"): (1, 0), ("Mid", "Top"): (0, 2), ("Top", "Low"): (3, 0),
    ("Low", "Top"): (1, 1), ("Top", "Bot"): (2, 0),
    ("Mid", "Bot"): (0, 1), ("Bot", "Mid"): (0, 0), ("Mid", "Low"): (2, 1),
    ("Low", "Mid"): (0, 0), ("Bot", "Low"): (0, 1), ("Low", "Bot"): (0, 0),
}  # fmt: skip


def test_the_table_counts_points_and_matches_left() -> None:
    history = [*_season(RESULTS), _match("X", "Y", (1, 0), division="E2")]
    standing = frs.table(history, "E1", "2324")
    assert dict(standing.points) == {"Top": 13, "Mid": 5, "Bot": 5, "Low": 6}
    assert dict(standing.left) == {"Top": 1, "Mid": 0, "Bot": 1, "Low": 0}
    assert standing.highest("Bot") == 8


def test_unplayed_and_other_seasons_are_left_out_of_the_table() -> None:
    history = [_match("A", "B", (1, 1)), _match("A", "C"), _match("A", "B", (2, 0), season="2223")]
    standing = frs.table(history, "E1", "2324")
    assert dict(standing.points) == {"A": 1, "B": 1}


def test_a_team_in_danger_against_a_team_with_nothing_at_stake_is_backed() -> None:
    standing = frs.table(_season(RESULTS), "E1", "2324")
    # Bot (5) can finish bottom, and a win (8) lifts it above Low and Mid. Top can't drop.
    assert frs.team_a(standing, _match("Bot", "Top"), 1, 0, 1) == frs.HOME
    # With one top place, Top can still reach it, so the result matters to Top.
    assert frs.team_a(standing, _match("Bot", "Top"), 1, 1, 1) is None


def test_the_home_team_in_danger_is_backed() -> None:
    standing = frs.Table({"A": 0, "B": 10, "C": 1, "D": 20}, {"A": 1, "B": 1, "C": 1, "D": 1})
    assert frs.team_a(standing, _match("A", "B"), 1, 1, 1) == frs.HOME
    assert frs.team_a(standing, _match("B", "A"), 1, 1, 1) == frs.AWAY


@pytest.mark.parametrize(
    ("points", "left", "sensitive"),
    [
        ({"A": 0, "B": 10, "C": 1, "D": 20}, {"A": 1, "B": 1, "C": 1, "D": 1}, True),
        ({"A": 0, "B": 10, "C": 1, "D": 20}, {"A": 2, "B": 1, "C": 1, "D": 1}, False),  # not last
        ({"A": 0, "B": 10, "C": 4, "D": 20}, {"A": 1, "B": 1, "C": 1, "D": 1}, False),  # A is down
        ({"A": 3, "B": 10, "C": 0, "D": 20}, {"A": 1, "B": 1, "C": 0, "D": 1}, False),  # A is safe
        ({"A": 0, "B": 3, "C": 1, "D": 20}, {"A": 1, "B": 1, "C": 1, "D": 1}, False),  # B can drop
        ({"A": 0, "B": 18, "C": 1, "D": 20}, {"A": 1, "B": 1, "C": 1, "D": 1}, False),  # B can top
        (
            {"A": 3, "B": 10, "C": 6, "D": 20},
            {"A": 1, "B": 1, "C": 1, "D": 1},
            True,
        ),  # A can pass C
    ],
)
def test_each_condition_of_a_sensitive_match(
    points: dict[str, int], left: dict[str, int], sensitive: bool
) -> None:
    standing = frs.Table(points, left)
    assert (frs.team_a(standing, _match("A", "B"), 1, 1, 1) is not None) is sensitive


def test_a_team_not_in_the_table_gives_no_bet() -> None:
    standing = frs.Table({"A": 0}, {"A": 1})
    assert frs.team_a(standing, _match("A", "New"), 1, 1, 1) is None


def test_step_backs_team_a_at_the_best_price_and_reads_each_division() -> None:
    history = _season(RESULTS)
    upcoming = [
        _match("Bot", "Top", books={"B365": (2.0, 3.4, 3.6), "WH": (1.9, 3.3, 3.8)}),
        _match("Bot", "Top", division="E2"),
        _match("P", "Q", books={}),
    ]
    forecasts, state = frs.step(history, upcoming, {"E1_relegated": 1, "E1_top": 0})
    assert state is None
    assert [fc.bets for fc in forecasts] == [
        (betting.Bet(frs.HOME, 1.0, "B365", 2.0),),  # the best home price, not the best away
        (),  # E2 has no relegated count, so no bet
    ]
    assert forecasts[0].match_key == ("2024-05-01", "Bot", "Top")


def test_step_uses_the_relegated_count_for_the_seasons_number_of_teams() -> None:
    history = _season(RESULTS)
    upcoming = [_match("Bot", "Top")]
    # Four teams: E1_4_relegated (0) wins over E1_relegated (1), and nobody can drop.
    params = {"E1_relegated": 1, "E1_4_relegated": 0, "E1_top": 0}
    forecasts, _ = frs.step(history, upcoming, params)
    assert forecasts[0].bets == ()


def test_step_counts_matches_left_with_rounds_left() -> None:
    history = _season(RESULTS)
    params = {"E1_relegated": 1, "E1_top": 0, "rounds_left": 0}
    forecasts, _ = frs.step(history, [_match("Bot", "Top")], params)
    assert forecasts[0].bets == ()


def test_the_forecast_is_the_mean_implied_probability_scaled_to_one() -> None:
    quotes = [("B365", (2.0, 4.0, 4.0)), ("WH", (2.5, 3.2, 4.0))]
    total = 0.45 + 0.28125 + 0.25
    assert frs.mean_probs(quotes) == pytest.approx((0.45 / total, 0.28125 / total, 0.25 / total))


def test_out_of_the_top_counts_each_team_certainly_above_once_and_not_a_level_one() -> None:
    standing = frs.Table({"A": 0, "B": 10, "C": 13, "D": 20}, {"A": 1, "B": 1, "C": 0, "D": 0})
    assert standing.out_of_top("B", 1)  # D (20) is above B's highest (13)
    assert not standing.out_of_top("B", 2)  # C (13) is only level with it


def test_a_match_of_another_division_before_the_season_does_not_stop_the_table() -> None:
    history = [_match("X", "Y", (1, 0), division="E2"), *_season(RESULTS)]
    assert frs.table(history, "E1", "2324").points["Top"] == 13


def test_step_with_no_top_places_given_takes_none() -> None:
    forecasts, _ = frs.step(_season(RESULTS), [_match("Bot", "Top")], {"E1_relegated": 1})
    assert forecasts[0].bets == (betting.Bet(frs.HOME, 1.0, "WH", 2.1),)


def test_step_skips_a_fixture_without_odds_and_goes_on_to_the_next() -> None:
    upcoming = [_match("P", "Q", books={}), _match("Bot", "Top")]
    forecasts, _ = frs.step(_season(RESULTS), upcoming, {"E1_relegated": 1, "E1_top": 0})
    assert [fc.match_key for fc in forecasts] == [("2024-05-01", "Bot", "Top")]
    assert forecasts[0].probs == pytest.approx(frs.mean_probs(list(BOOKS.items())))


def test_step_reads_the_divisions_top_places() -> None:
    # With one top place, Top can still reach it, so the match isn't sensitive.
    forecasts, _ = frs.step(
        _season(RESULTS), [_match("Bot", "Top")], {"E1_relegated": 1, "E1_top": 1}
    )
    assert forecasts[0].bets == ()


def test_step_builds_a_divisions_table_once_for_its_fixtures() -> None:
    upcoming = [_match("Bot", "Top"), _match("Top", "Bot")]
    forecasts, _ = frs.step(_season(RESULTS), upcoming, {"E1_relegated": 1, "E1_top": 0})
    assert [fc.bets for fc in forecasts] == [
        (betting.Bet(frs.HOME, 1.0, "WH", 2.1),),
        (betting.Bet(frs.AWAY, 1.0, "WH", 3.8),),
    ]


def test_the_second_divisions_revision_loads_the_same_step() -> None:
    """The revision's unit id loads the first trial's ``step``, with no change to the rule."""
    unit = Strategy(
        "football-relegation-sensitive-games-second-divisions",
        "Second divisions",
        "The revision on SP2 and I2.",
        "weekly",
        "prelive",
        ("SP2", "I2"),
        (),
        {},
        benchmark="cash",
    )
    assert betting.step_for(unit) is frs.step
