"""Tests for the doomed-team fade football strategy."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.football_leader_fade_run_in import Tables
from open_familyoffice.strategies.football.table import football_doomed_team_fade as fdt

Prices = tuple[float, float, float]
BOOKS = {"B365": (1.5, 4.0, 6.0), "WH": (1.6, 3.8, 5.5)}
DAY = date(2024, 4, 6)
ONE = {"E0_relegated": 1}  # four teams with one place down: 3 teams must be out of reach
TWO = {"E0_relegated": 2}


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


# Four teams, so 6 rounds, and every team must have played 3 matches before a team is doomed.
# After DOOMED: Z 0 points, 5 played, 1 left: at most 3. A 8 points, B 8, C 5: three teams
# above 3, so Z is doomed with one place down. C's highest is 5 + 9 = 14: not doomed.
DOOMED = _days([("A", "Z", (1, 0)), ("B", "Z", (1, 0)), ("C", "Z", (1, 0)), ("Z", "A", (0, 1)),
                ("Z", "B", (0, 1)), ("A", "B", (0, 0)), ("C", "A", (0, 0)),
                ("C", "B", (1, 1))])  # fmt: skip
# After BOTH: A and B 12 points, Y and Z 1 point with 1 left: at most 4. With two places
# down, two teams are above each of Y and Z, so both are doomed.
BOTH = _days([("A", "Y", (1, 0)), ("Y", "A", (0, 1)), ("B", "Y", (1, 0)), ("Y", "B", (0, 1)),
              ("A", "Z", (1, 0)), ("Z", "A", (0, 1)), ("B", "Z", (1, 0)), ("Z", "B", (0, 1)),
              ("Y", "Z", (0, 0))])  # fmt: skip


@pytest.mark.parametrize(
    ("history", "relegated", "down"),
    [
        (DOOMED, 1, {"Z"}),
        (DOOMED, 2, {"Z"}),  # more places down: Z is still doomed, C is still not
        (BOTH, 2, {"Y", "Z"}),
        (BOTH, 1, set()),  # one place down: only A and B are above Y and Z, not 3 teams
    ],
)
def test_a_team_below_enough_teams_out_of_its_reach_is_doomed(
    history: list[betting.Match], relegated: int, down: set[str]
) -> None:
    assert fdt.doomed(_tables(history), "E0", "2324", relegated) == down


@pytest.mark.parametrize(
    "history",
    [
        # C has 3 points, equal to Z's highest: a tie is not out of reach.
        _days([("A", "Z", (1, 0)), ("B", "Z", (1, 0)), ("C", "Z", (1, 0)), ("Z", "A", (0, 1)),
               ("Z", "B", (0, 1)), ("A", "B", (0, 0)), ("C", "A", (0, 1)),
               ("C", "B", (0, 1))]),
        # C has played 2 matches, fewer than teams - 1 = 3: too early to say.
        DOOMED[:7],
        # No match in the season.
        [],
    ],
)  # fmt: skip
def test_no_team_is_doomed_on_a_tie_or_too_early(history: list[betting.Match]) -> None:
    assert fdt.doomed(_tables(history), "E0", "2324", 1) == frozenset()


def test_matches_played_beyond_the_rounds_count_as_none_left() -> None:
    # Three teams, 4 rounds, one place down. C: 4 points, 5 played (one beyond the 4
    # rounds), so its highest is 4, not 4 - 3. A has 6 points and B 4: B is not above C.
    history = _days([("A", "C", (1, 0)), ("C", "A", (0, 1)), ("C", "B", (1, 0)),
                     ("C", "B", (0, 0)), ("C", "B", (0, 1))])  # fmt: skip
    assert fdt.doomed(_tables(history), "E0", "2324", 1) == frozenset()
    # C: 2 points, 5 played, highest 2. A has 6 and B 5, both above, so C is doomed.
    beaten = _days([("A", "C", (1, 0)), ("C", "A", (0, 1)), ("C", "B", (0, 0)),
                    ("C", "B", (0, 0)), ("B", "C", (1, 0))])  # fmt: skip
    assert fdt.doomed(_tables(beaten), "E0", "2324", 1) == {"C"}


@pytest.mark.parametrize(
    ("history", "fixture", "params", "outcome"),
    [
        (DOOMED, _match("A", "Z"), ONE, fdt.HOME),  # doomed away: back the home team
        (DOOMED, _match("Z", "C"), ONE, fdt.AWAY),  # doomed at home: back the away team
        (DOOMED, _match("A", "B"), ONE, None),  # no doomed team plays: no bet
        (BOTH, _match("Y", "Z"), TWO, None),  # both doomed: no bet
        (BOTH, _match("A", "Y"), TWO, fdt.HOME),
        (DOOMED, _match("A", "Z"), {"E1_relegated": 1}, None),  # no places for E0: no bet
    ],
)
def test_the_side_is_the_doomed_teams_opponent(
    history: list[betting.Match],
    fixture: betting.Match,
    params: dict[str, int],
    outcome: int | None,
) -> None:
    assert fdt.side(fixture, _tables(history), params) == outcome


def test_step_bets_one_unit_on_the_opponent_at_the_best_price() -> None:
    fixtures = [_match("A", "Z"), _match("Z", "C"), _match("A", "B")]
    forecasts, tables = fdt.step(DOOMED, fixtures, ONE)
    assert isinstance(tables, Tables)
    bets = [fc.bets for fc in forecasts]
    assert bets[0] == (betting.Bet(fdt.HOME, 1.0, "WH", 1.6),)
    assert bets[1] == (betting.Bet(fdt.AWAY, 1.0, "B365", 6.0),)
    assert bets[2] == ()
    assert sum(forecasts[0].probs) == pytest.approx(1.0)


def test_step_reuses_its_state_and_skips_a_fixture_without_prices() -> None:
    _, state = fdt.step(DOOMED[:2], [], ONE)
    forecasts, again = fdt.step(DOOMED, [_match("A", "Z", books={})], ONE, state)
    assert again is state
    assert forecasts == []
    assert fdt.doomed(again, "E0", "2324", 1) == {"Z"}
