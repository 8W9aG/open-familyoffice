"""Tests for the clinched-champion fade football strategy."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.football_leader_fade_run_in import Tables
from open_familyoffice.strategies.football.table import football_clinched_champion_fade as fcc

Prices = tuple[float, float, float]
BOOKS = {"B365": (1.5, 4.0, 6.0), "WH": (1.6, 3.8, 5.5)}
DAY = date(2024, 4, 6)


def _match(
    home: str,
    away: str,
    goals: tuple[int, int] | None = None,
    day: date = DAY,
    books: dict[str, Prices] | None = None,
) -> betting.Match:
    quotes = BOOKS if books is None else books
    odds = {f"{b}.pre.{o}": p for b, q in quotes.items() for o, p in zip("HDA", q, strict=True)}
    h, a = (None, None) if goals is None else goals
    return betting.Match("E0", "2324", day, home, away, h, a, odds)


def _days(results: list[tuple[str, str, tuple[int, int]]]) -> list[betting.Match]:
    start = DAY - timedelta(days=7 * (len(results) + 1))
    return [_match(h, a, g, start + timedelta(days=7 * i)) for i, (h, a, g) in enumerate(results)]


def _tables(history: list[betting.Match]) -> Tables:
    tables = Tables()
    tables.read(history)
    return tables


# Three teams, so 4 rounds, and every team must have played 2 matches before a clinch.
CLINCHED = _days([("A", "B", (1, 0)), ("A", "C", (2, 0)), ("B", "A", (0, 1)), ("B", "C", (0, 0))])
# After CLINCHED: A 9 points, 3 played, 1 left. B 1 point, 3 played, 1 left: at most 4.
# C 1 point, 2 played, 2 left: at most 7. 9 > 7, so A has clinched.


def _wins(team: str, others: tuple[str, ...]) -> list[tuple[str, str, tuple[int, int]]]:
    """The team beats each of the others 1-0, at home and away."""
    return [r for o in others for r in ((team, o, (1, 0)), (o, team, (0, 1)))]


@pytest.mark.parametrize(
    "history",
    [
        CLINCHED,
        # Four teams, 6 rounds. A: 18 points, goal difference +6. Y: 3 points, but +7 after
        # 9-0. Y's highest is 12, X's 10 and Z's 7. The leader is first on points, not on
        # goal difference.
        _days([*_wins("A", ("X", "Y", "Z")), ("Y", "Z", (9, 0)), ("X", "Z", (0, 0))]),
        # Three teams with the season over: A 6 points and B 5, with no match left. A team
        # with no match left can't add points.
        _days([("A", "B", (1, 0)), ("B", "A", (0, 0)), ("A", "C", (0, 0)),
               ("C", "A", (0, 0)), ("B", "C", (1, 0)), ("C", "B", (0, 0))]),
    ],
)  # fmt: skip
def test_a_leader_out_of_reach_of_every_team_has_clinched(history: list[betting.Match]) -> None:
    assert fcc.champion(_tables(history), "E0", "2324") == "A"


@pytest.mark.parametrize(
    "history",
    [
        # C can reach 9 too: A 9 points, C 3 points with 2 left. A tie is not a clinch.
        _days([("A", "B", (1, 0)), ("A", "C", (2, 0)), ("B", "A", (0, 1)), ("C", "B", (1, 0))]),
        # Two teams level on points at the top: neither has clinched.
        _days([("A", "B", (1, 0)), ("C", "B", (1, 0)), ("A", "C", (0, 0))]),
        # C has played 1 match, fewer than teams - 1 = 2: too early to say.
        _days([("A", "B", (1, 0)), ("A", "C", (1, 0)), ("B", "A", (0, 1))]),
        # Four teams: A has 18 points and X at most 12, but X has played 2 matches, fewer
        # than teams - 1 = 3.
        _days([*_wins("A", ("X", "Y", "Z")), ("Y", "Z", (1, 0)), ("Z", "Y", (1, 0))]),
        # No match in the season.
        [],
    ],
)
def test_no_team_has_clinched_while_another_can_reach_it_or_too_early(
    history: list[betting.Match],
) -> None:
    assert fcc.champion(_tables(history), "E0", "2324") is None


def test_matches_played_beyond_the_rounds_count_as_none_left() -> None:
    # A: 8 points, 4 played, none left. B: 8 points, 5 played (one beyond the 4 rounds).
    # B's highest is 8, not 8 - 3, so A has not clinched.
    history = _days([("A", "C", (1, 0)), ("C", "A", (0, 1)), ("A", "B", (0, 0)),
                     ("B", "A", (0, 0)), ("B", "C", (1, 0)), ("C", "B", (0, 1)),
                     ("B", "C", (0, 1))])  # fmt: skip
    assert fcc.champion(_tables(history), "E0", "2324") is None


@pytest.mark.parametrize(
    ("fixture", "outcome"),
    [
        (_match("A", "C"), fcc.AWAY),  # the champion at home: back the away team
        (_match("C", "A"), fcc.HOME),  # the champion away: back the home team
        (_match("B", "C"), None),  # the champion doesn't play: no bet
    ],
)
def test_the_side_is_the_champions_opponent(fixture: betting.Match, outcome: int | None) -> None:
    assert fcc.side(fixture, _tables(CLINCHED)) == outcome


def test_step_bets_one_unit_on_the_opponent_at_the_best_price() -> None:
    forecasts, tables = fcc.step(CLINCHED, [_match("C", "A"), _match("B", "C")], {})
    assert isinstance(tables, Tables)
    bets = [fc.bets for fc in forecasts]
    assert bets[0] == (betting.Bet(fcc.HOME, 1.0, "WH", 1.6),)
    assert bets[1] == ()
    assert sum(forecasts[0].probs) == pytest.approx(1.0)


def test_step_reuses_its_state_and_skips_a_fixture_without_prices() -> None:
    _, state = fcc.step(CLINCHED[:2], [], {})
    forecasts, again = fcc.step(CLINCHED, [_match("C", "A", books={})], {}, state)
    assert again is state
    assert forecasts == []
    assert fcc.champion(again, "E0", "2324") == "A"
