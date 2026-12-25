"""Tests for the AFL strategy that backs the rested team when the tired one has flown."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.afl import afl_short_break_travel as sbt

DAY = date(2024, 5, 10)
PARAMS = {"tired_max": 6, "rested_min": 7, "rested_max": 10}
HOME, AWAY = 0, 2


def _played(home: str, away: str, ago: int, season: str = "2024") -> betting.Match:
    return betting.Match("AFL", season, DAY - timedelta(days=ago), home, away, 90, 80, {})


def _fixture(home: str, away: str, day: date = DAY, book: str = "PS") -> betting.Match:
    odds = {f"{book}.pre.H": 1.6, f"{book}.pre.A": 2.4}
    return betting.Match("AFL", "2024", day, home, away, None, None, odds)


def _outcomes(history: list[betting.Match], match: betting.Match) -> list[int]:
    """The outcomes that the rule backs in one fixture."""
    forecasts, _ = sbt.step(history, [match], PARAMS)
    return [b.outcome for b in forecasts[0].bets]


@pytest.mark.parametrize(
    ("history", "home", "away", "outcome"),
    [
        # Sydney is tired, and flies to Geelong for this match only.
        ([("Geelong", "Carlton", 7), ("Sydney", "Essendon", 6)], "Geelong", "Sydney", HOME),
        # Carlton is tired, and flew to Sydney for its last match only.
        ([("Geelong", "Essendon", 7), ("Sydney", "Carlton", 6)], "Geelong", "Carlton", HOME),
        # Carlton is tired and at home, and flew to Sydney for its last match.
        ([("Geelong", "Essendon", 7), ("Sydney", "Carlton", 6)], "Carlton", "Geelong", AWAY),
        # Carlton is tired, and has not left Victoria.
        ([("Geelong", "Essendon", 7), ("Hawthorn", "Carlton", 6)], "Geelong", "Carlton", None),
        # Carlton is tired and at home. Only the rested Sydney flies.
        ([("Sydney", "Essendon", 7), ("Hawthorn", "Carlton", 6)], "Carlton", "Sydney", None),
        # Carlton is tired, and its last opponent flew, not Carlton.
        ([("Geelong", "Essendon", 7), ("Carlton", "Sydney", 6)], "Geelong", "Carlton", None),
        # Sydney flies, and has a full week of rest.
        ([("Geelong", "Carlton", 7), ("Sydney", "Essendon", 7)], "Geelong", "Sydney", None),
        # Sydney is tired and flies, and Geelong comes from a bye.
        ([("Geelong", "Carlton", 11), ("Sydney", "Essendon", 6)], "Geelong", "Sydney", None),
    ],
)
def test_the_bet_needs_a_tired_team_that_has_flown(history, home, away, outcome):
    played = [_played(*row) for row in history]
    assert _outcomes(played, _fixture(home, away)) == ([] if outcome is None else [outcome])


@pytest.mark.parametrize("book", ["PS", "B365"])
def test_the_bet_is_one_unit_at_the_opening_price(book):
    history = [_played("Geelong", "Carlton", 7), _played("Sydney", "Essendon", 6)]
    match = _fixture("Geelong", "Sydney", book=book)
    [fc], _ = sbt.step(history, [match], PARAMS)
    assert fc.match_key == match.key
    assert fc.bets == (betting.Bet(HOME, 1.0, book, 1.6),)
    assert fc.probs == pytest.approx((0.6, 0.0, 0.4))


def test_a_match_without_an_opening_price_is_left_out():
    unpriced = _fixture("Geelong", "Sydney", book="Avg")
    priced = _fixture("Essendon", "Carlton")
    forecasts, _ = sbt.step([], [unpriced, priced], PARAMS)
    assert [(fc.match_key, fc.bets) for fc in forecasts] == [(priced.key, ())]


def test_the_first_match_of_a_season_has_no_bet():
    history = [_played("Geelong", "Carlton", 7, "2023"), _played("Sydney", "Essendon", 6, "2023")]
    assert _outcomes(history, _fixture("Geelong", "Sydney")) == []


def test_the_state_carries_the_last_match_of_each_team_to_the_next_date():
    history = [_played("Geelong", "Essendon", 7), _played("Sydney", "Carlton", 6)]
    _, state = sbt.step(history, [], PARAMS)
    assert state[0] == 2
    assert state[1][("AFL", "2024", "Carlton")] == DAY - timedelta(days=6)
    assert state[2] == {
        ("AFL", "2024", "Geelong"): False, ("AFL", "2024", "Essendon"): False,
        ("AFL", "2024", "Sydney"): False, ("AFL", "2024", "Carlton"): True,
    }  # fmt: skip
    # Carlton then plays at home, so its flight is no longer in its last break.
    longer = [*history, _played("Geelong", "Essendon", 1), _played("Carlton", "Hawthorn", 0)]
    later = _fixture("Geelong", "Carlton", DAY + timedelta(days=6))
    forecasts, state = sbt.step(longer, [later], PARAMS, state)
    assert state[0] == 4
    assert state[2][("AFL", "2024", "Carlton")] is False
    assert forecasts[0].bets == ()


def test_matches_already_read_are_not_read_again():
    history = [_played("Geelong", "Essendon", 7), _played("Hawthorn", "Carlton", 6)]
    _, (seen, last, flew) = sbt.step(history, [], PARAMS)
    flew[("AFL", "2024", "Carlton")] = True
    [fc], _ = sbt.step(history, [_fixture("Geelong", "Carlton")], PARAMS, (seen, last, flew))
    assert [b.outcome for b in fc.bets] == [HOME]
