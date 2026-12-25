"""Tests for backing the draw on the last day when a draw keeps both teams up."""

from __future__ import annotations

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational import (
    football_relegation_sensitive_games as frs,
)
from open_familyoffice.strategies.football.table import football_mutual_draw_last_day as fmd
from open_familyoffice.units import Strategy
from tests.test_football_relegation_sensitive_games import _match, _season

PARAMS = {"E1_relegated": 1}
LEFT = {"A": 1, "B": 1, "C": 0, "D": 0}

# Four teams; one match, A v B, is left. Before it: C 8, A 7, B 7 and D 7.
RESULTS = {
    ("A", "C"): (1, 0), ("A", "D"): (1, 0), ("B", "A"): (1, 0), ("B", "C"): (1, 0),
    ("B", "D"): (0, 0), ("C", "A"): (1, 0), ("C", "B"): (1, 0), ("C", "D"): (0, 0),
    ("D", "A"): (0, 0), ("D", "B"): (1, 0), ("D", "C"): (0, 0),
}  # fmt: skip


def _table(points: dict[str, int], left: dict[str, int] = LEFT) -> frs.Table:
    return frs.Table(points, left)


@pytest.mark.parametrize(
    ("points", "safe"),
    [
        # A draw gives A 5. C (5) and B (4 + 1) reach it, D (4) can't: 2 < 3.
        ({"A": 4, "B": 4, "C": 5, "D": 4}, True),
        # D (5) also reaches it: 3 teams, not < 3.
        ({"A": 4, "B": 4, "C": 5, "D": 5}, False),
        # B with a draw (6) is above A's 5, and so are C and D: 3.
        ({"A": 4, "B": 5, "C": 5, "D": 5}, False),
        # B with a draw (3) is below A's 5, so only C and D reach it: 2 < 3.
        ({"A": 4, "B": 2, "C": 5, "D": 5}, True),
        # B with a draw (4) is one below A's 5, so only C and D reach it: 2 < 3.
        ({"A": 4, "B": 3, "C": 5, "D": 5}, True),
    ],
)
def test_safe_with_draw_counts_the_opponents_draw_and_the_others_wins(
    points: dict[str, int], safe: bool
) -> None:
    assert fmd.safe_with_draw(_table(points), "A", "B", 1) is safe


def test_safe_with_draw_counts_a_third_teams_matches_left() -> None:
    # D (4) can win its match left (7), so it reaches A's 5.
    standing = _table({"A": 4, "B": 4, "C": 5, "D": 4}, {**LEFT, "D": 1})
    assert not fmd.safe_with_draw(standing, "A", "B", 1)


def test_more_relegated_places_make_a_draw_safe_more_often() -> None:
    standing = _table({"A": 4, "B": 4, "C": 5, "D": 5})
    assert not fmd.safe_with_draw(standing, "A", "B", 1)
    assert fmd.safe_with_draw(standing, "A", "B", 0)


def test_mutual_holds_when_both_are_in_danger_and_a_draw_saves_both() -> None:
    standing = _table({"A": 4, "B": 4, "C": 5, "D": 4})
    assert fmd.mutual(standing, _match("A", "B"), 1, 1)
    assert fmd.mutual(standing, _match("B", "A"), 1, 1)


@pytest.mark.parametrize(
    ("points", "left", "teams"),
    [
        # A draw doesn't save A: D (5) also reaches its 5.
        ({"A": 4, "B": 4, "C": 5, "D": 5}, LEFT, ("A", "B")),
        # A (7) can't drop: only B can reach 7, and 3 must. So A isn't in danger.
        ({"A": 7, "B": 4, "C": 5, "D": 4}, LEFT, ("A", "B")),
        # A has two matches left, more than the one round.
        ({"A": 4, "B": 4, "C": 5, "D": 4}, {**LEFT, "A": 2}, ("A", "B")),
        # B, the away team, has two matches left.
        ({"A": 4, "B": 4, "C": 5, "D": 4}, {**LEFT, "B": 2}, ("A", "B")),
        # B (0) can't stay up: A, C and D finish above its highest total, 3.
        ({"A": 4, "B": 0, "C": 5, "D": 4}, LEFT, ("A", "B")),
        # E isn't in the table.
        ({"A": 4, "B": 4, "C": 5, "D": 4}, LEFT, ("A", "E")),
    ],
)
def test_mutual_fails_when_one_condition_fails(
    points: dict[str, int], left: dict[str, int], teams: tuple[str, str]
) -> None:
    assert not fmd.mutual(_table(points, left), _match(*teams), 1, 1)


def test_mutual_reads_the_rounds() -> None:
    standing = _table({"A": 4, "B": 4, "C": 5, "D": 4}, {**LEFT, "A": 2, "B": 2})
    assert not fmd.mutual(standing, _match("A", "B"), 1, 1)
    assert fmd.mutual(standing, _match("A", "B"), 1, 2)


def test_relegated_places_takes_the_season_size_value_first() -> None:
    standing = _table({"A": 4, "B": 4, "C": 5, "D": 4})
    assert fmd.relegated_places(standing, "E1", {"E1_relegated": 2, "E1_4_relegated": 1}) == 1
    assert fmd.relegated_places(standing, "E1", {"E1_relegated": 2, "E1_5_relegated": 1}) == 2
    assert fmd.relegated_places(standing, "E1", {"E2_relegated": 2}) is None


def test_step_backs_the_draw_at_the_best_price() -> None:
    books = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
    forecasts, state = fmd.step(_season(RESULTS), [_match("A", "B", books=books)], PARAMS)
    assert state is None
    assert forecasts[0].match_key == ("2024-05-01", "A", "B")
    assert forecasts[0].bets == (betting.Bet(1, 1.0, "B365", 3.4),)
    assert forecasts[0].probs == pytest.approx(frs.mean_probs(list(books.items())))


def test_step_places_no_bet_when_a_draw_is_not_enough() -> None:
    # With two relegated, a draw gives A 8, and C (8) and B (8) reach it: 2 teams, not < 2.
    forecasts, _ = fmd.step(_season(RESULTS), [_match("A", "B")], {"E1_relegated": 2})
    assert forecasts[0].bets == ()


def test_step_places_no_bet_without_a_relegated_count_or_odds() -> None:
    upcoming = [_match("A", "B", division="E2"), _match("P", "Q", books={}), _match("A", "B")]
    forecasts, _ = fmd.step(_season(RESULTS), upcoming, {"E2_relegated": 1})
    assert [fc.bets for fc in forecasts] == [(), ()]  # E2 has no table; E1 has no count


def test_step_reads_rounds_left() -> None:
    forecasts, _ = fmd.step(_season(RESULTS), [_match("A", "B")], {**PARAMS, "rounds_left": 0})
    assert forecasts[0].bets == ()


def test_step_builds_a_divisions_table_once_for_its_fixtures() -> None:
    upcoming = [_match("A", "B"), _match("B", "A")]
    forecasts, _ = fmd.step(_season(RESULTS), upcoming, PARAMS)
    assert [len(fc.bets) for fc in forecasts] == [1, 1]


def test_the_unit_id_loads_this_step() -> None:
    unit = Strategy(
        "football-mutual-draw-last-day",
        "Mutual draw",
        "The draw that keeps both teams up.",
        "monthly",
        "prelive",
        ("E1",),
        (),
        {},
        benchmark="cash",
    )
    assert betting.step_for(unit) is fmd.step
