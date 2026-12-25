"""Tests for backing the desired result in a sensitive match (Elaad, Kantor & Krumer, 2018)."""

from __future__ import annotations

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational import (
    football_relegation_desired_result as fdr,
)
from open_familyoffice.strategies.football.situational import (
    football_relegation_sensitive_games as frs,
)
from open_familyoffice.units import Strategy
from tests.test_football_relegation_sensitive_games import RESULTS, _match, _season

PARAMS = {"E1_relegated": 1, "E1_top": 0}


@pytest.mark.parametrize(
    ("points", "left", "enough"),
    [
        # A draw gives A 2. B (20) and C (highest 3) reach it, D (highest 1) can't: 2 < 3.
        ({"A": 1, "B": 20, "C": 0, "D": 1}, {"A": 1, "B": 0, "C": 1, "D": 0}, True),
        # D (highest 2) is level with A's 2, which counts as reaching it: 3 teams, not < 3.
        ({"A": 1, "B": 20, "C": 0, "D": 2}, {"A": 1, "B": 0, "C": 1, "D": 0}, False),
        # D can win its last match (1 + 3 = 4), so it reaches A's 2.
        ({"A": 1, "B": 20, "C": 0, "D": 1}, {"A": 1, "B": 0, "C": 1, "D": 1}, False),
    ],
)
def test_a_draw_is_enough_only_when_too_few_teams_can_reach_it(
    points: dict[str, int], left: dict[str, int], enough: bool
) -> None:
    assert fdr.draw_enough(frs.Table(points, left), "A", 1) is enough


def test_more_relegated_places_need_fewer_teams_below() -> None:
    standing = frs.Table({"A": 1, "B": 20, "C": 0, "D": 1}, {"A": 1, "B": 0, "C": 1, "D": 0})
    assert not fdr.draw_enough(standing, "A", 2)  # 2 teams reach it, and 2 must not


def test_dutch_splits_one_unit_so_that_each_outcome_pays_the_same() -> None:
    bets = fdr.dutch({frs.HOME: ("WH", 2.0), fdr.DRAW: ("B365", 4.0)})
    assert [(b.outcome, b.bookmaker, b.odds) for b in bets] == [
        (frs.HOME, "WH", 2.0),
        (fdr.DRAW, "B365", 4.0),
    ]
    assert [b.stake for b in bets] == pytest.approx([2 / 3, 1 / 3])
    assert bets[0].stake * 2.0 == pytest.approx(bets[1].stake * 4.0)


def test_dutch_on_one_outcome_stakes_the_whole_unit() -> None:
    assert fdr.dutch({frs.AWAY: ("WH", 3.8)}) == (betting.Bet(frs.AWAY, 1.0, "WH", 3.8),)


def test_step_backs_the_win_and_the_draw_when_a_draw_is_enough() -> None:
    # Bot (5) is in danger. A draw gives it 6, and only Top and Low (6) reach that: 2 < 3.
    books = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
    forecasts, state = fdr.step(_season(RESULTS), [_match("Bot", "Top", books=books)], PARAMS)
    assert state is None
    win, draw = forecasts[0].bets
    assert (win.outcome, win.bookmaker, win.odds) == (frs.HOME, "WH", 2.1)
    assert (draw.outcome, draw.bookmaker, draw.odds) == (fdr.DRAW, "B365", 3.4)
    assert win.stake + draw.stake == pytest.approx(1.0)
    assert win.stake * 2.1 == pytest.approx(draw.stake * 3.4)
    assert forecasts[0].probs == pytest.approx(frs.mean_probs(list(books.items())))


def test_step_backs_the_away_team_in_danger_and_its_draw() -> None:
    forecasts, _ = fdr.step(_season(RESULTS), [_match("Top", "Bot")], PARAMS)
    assert [(b.outcome, b.bookmaker) for b in forecasts[0].bets] == [
        (frs.AWAY, "WH"),
        (fdr.DRAW, "B365"),
    ]


def test_step_backs_only_the_win_when_a_draw_is_not_enough() -> None:
    # With two relegated, a draw (6) leaves Bot level with Low, so it can still drop.
    params = {"E1_relegated": 2, "E1_top": 0}
    forecasts, _ = fdr.step(_season(RESULTS), [_match("Bot", "Top")], params)
    assert forecasts[0].bets == (betting.Bet(frs.HOME, 1.0, "WH", 2.1),)


def test_step_places_no_bet_on_a_match_that_is_not_sensitive() -> None:
    upcoming = [_match("Bot", "Top", division="E2"), _match("P", "Q", books={})]
    forecasts, _ = fdr.step(_season(RESULTS), upcoming, PARAMS)
    assert [fc.bets for fc in forecasts] == [()]  # E2 has no relegated count; P v Q no odds


def test_step_reads_rounds_left() -> None:
    params = {**PARAMS, "rounds_left": 0}
    forecasts, _ = fdr.step(_season(RESULTS), [_match("Bot", "Top")], params)
    assert forecasts[0].bets == ()


def test_step_builds_a_divisions_table_once_for_its_fixtures() -> None:
    upcoming = [_match("Bot", "Top"), _match("Top", "Bot")]
    forecasts, _ = fdr.step(_season(RESULTS), upcoming, PARAMS)
    assert [len(fc.bets) for fc in forecasts] == [2, 2]


def test_sensitive_gives_team_as_outcome_and_the_relegated_count() -> None:
    standing = frs.table(_season(RESULTS), "E1", "2324")
    params = {"E1_relegated": 2, "E1_4_relegated": 1, "E1_top": 0}
    assert fdr.sensitive(standing, _match("Bot", "Top"), params, 1) == (frs.HOME, 1)
    assert fdr.sensitive(standing, _match("Bot", "Top"), {"E1_top": 0}, 1) is None
    assert fdr.sensitive(standing, _match("Bot", "Top"), {**params, "E1_top": 1}, 1) is None


def test_best_takes_the_highest_price_on_the_outcome() -> None:
    quotes = [("B365", (2.0, 3.4, 3.6)), ("WH", (2.1, 3.3, 3.8))]
    assert fdr.best(quotes, frs.HOME)[0] == "WH"
    assert fdr.best(quotes, fdr.DRAW)[0] == "B365"


def test_the_unit_id_loads_this_step() -> None:
    unit = Strategy(
        "football-relegation-desired-result",
        "Desired result",
        "The revision on five second divisions.",
        "weekly",
        "prelive",
        ("E1", "D2", "F2", "SP2", "I2"),
        (),
        {},
        benchmark="cash",
    )
    assert betting.step_for(unit) is fdr.step


def test_sensitive_with_no_top_places_given_takes_none() -> None:
    standing = frs.table(_season(RESULTS), "E1", "2324")
    # With no E1_top, Top may still reach a top place of 1 or more, and that isn't asked.
    assert fdr.sensitive(standing, _match("Bot", "Top"), {"E1_relegated": 1}, 1) == (frs.HOME, 1)


def test_step_tests_the_draw_for_the_away_team_in_danger() -> None:
    # With two relegated, a draw is not enough for Bot. It would be enough for Top.
    params = {"E1_relegated": 2, "E1_top": 0}
    forecasts, _ = fdr.step(_season(RESULTS), [_match("Top", "Bot")], params)
    assert forecasts[0].bets == (betting.Bet(frs.AWAY, 1.0, "WH", 3.8),)


def test_step_goes_on_after_a_fixture_without_odds() -> None:
    upcoming = [_match("P", "Q", books={}), _match("Bot", "Top")]
    forecasts, _ = fdr.step(_season(RESULTS), upcoming, PARAMS)
    assert [fc.match_key for fc in forecasts] == [("2024-05-01", "Bot", "Top")]
    assert len(forecasts[0].bets) == 2
