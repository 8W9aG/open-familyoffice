"""Tests for the ATP strategy that backs players in the quarter that suited them in past years."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.data import atp
from open_familyoffice.strategies.afl.afl_conversion_luck import AWAY, HOME
from open_familyoffice.strategies.tennis import atp_season_specialists as ss

PARAMS = {"years": 1, "min_matches": 1, "share": 0.5}
MAY = date(2024, 5, 13)
SAME = date(2023, 5, 10)
OTHER = date(2023, 8, 10)
EVEN = {"PS.pre.H": 1.9, "PS.pre.A": 1.9}


def _played(
    winner: str,
    loser: str,
    day: date = SAME,
    odds: dict[str, float] | None = None,
    ended: str = atp.COMPLETED,
    away_won: bool = False,
) -> betting.Match:
    prices = EVEN if odds is None else odds
    if away_won:
        return betting.Match("ATP", "2023", day, loser, winner, 0, 1, prices, ended=ended)
    return betting.Match("ATP", "2023", day, winner, loser, 1, 0, prices, ended=ended)


def _season(player: str, same: date = SAME, other: date = OTHER) -> list[betting.Match]:
    """A win in one quarter and a loss in another, against opponents with one match each."""
    return [_played(player, f"{player}-1", same), _played(f"{player}-2", player, other)]


def _fixture(home: str = "Home", away: str = "Away", day: date = MAY) -> betting.Match:
    odds = {"PS.pre.H": 1.6, "PS.pre.A": 2.4}
    return betting.Match("ATP", "2024", day, home, away, None, None, odds)


def _listed(history: list[betting.Match], **changes: float) -> frozenset[str]:
    _, seasons = ss.step(history, [_fixture()], PARAMS | {"share": 1.0} | changes)
    return seasons.players


@pytest.mark.parametrize("away_won", [False, True])
def test_the_surprise_is_the_result_less_the_chance(away_won):
    odds = {"PS.pre.H": 1.25, "PS.pre.A": 4.0}  # Shin's method gives 0.775 to the home player
    seasons = ss.Seasons()
    seasons.read([_played("W", "L", odds=odds, away_won=away_won)])
    gain = 0.775 if away_won else 0.225
    [(at, won)], [(same, lost)] = seasons.surprises["W"], seasons.surprises["L"]
    assert at == same == 4 * 2023 + 1
    assert (won, lost) == (pytest.approx(gain), pytest.approx(-gain))


def test_the_bet_is_on_the_player_whose_quarter_it_is():
    history = _season("Good") + _season("Bad", OTHER, SAME)
    for home, away, bets in [
        ("Good", "Z", [HOME]),
        ("Z", "Good", [AWAY]),
        ("Bad", "Z", []),
        ("Good", "Bad", [HOME]),
    ]:
        [fc], seasons = ss.step(history, [_fixture(home, away)], PARAMS)
        assert seasons.players == {"Good"}
        assert [b.outcome for b in fc.bets] == bets


def test_the_bet_is_one_unit_at_the_price_now():
    [fc], _ = ss.step(_season("Away"), [_fixture()], PARAMS | {"share": 1.0})
    assert fc.match_key == ("2024-05-13", "Home", "Away")
    assert fc.bets == (betting.Bet(AWAY, 1.0, "PS", 2.4),)
    assert fc.probs == pytest.approx((0.6, 0.0, 0.4))


def test_two_listed_players_get_no_bet():
    history = _season("Home") + _season("Away")
    [fc], seasons = ss.step(history, [_fixture()], PARAMS | {"share": 1.0})
    assert seasons.players == {"Home", "Away"}
    assert fc.bets == ()


def test_a_player_who_wins_all_year_ranks_below_a_specialist():
    always = [_played("Always", "X", SAME), _played("Always", "Y", OTHER)]
    assert _listed(always + _season("Special"), share=0.5) == {"Special"}


def test_the_tilt_is_a_difference_of_means_and_not_of_sums():
    # Often wins 2 of 3 in the quarter, and Once wins 1 of 1. Both lose elsewhere.
    history = [*_season("Often"), _played("Often", "X"), _played("Y", "Often"), *_season("Once")]
    assert _listed(history, share=0.5) == {"Once"}


def test_the_list_is_the_best_share_rounded_down():
    history = _season("B") + _season("A") + _season("C", OTHER, SAME)
    assert _listed(history, share=0.3) == frozenset()
    assert _listed(history, share=0.34) == {"A"}  # equal tilts rank by name
    assert _listed(history, share=0.99) == {"A", "B"}
    assert _listed(history, share=1.0) == {"A", "B", "C"}


def test_a_player_needs_enough_matches_in_both_parts():
    more_same = [*_season("Same"), _played("Same", "S")]
    more_other = [*_season("Other"), _played("Other", "T", OTHER)]
    both = [*_season("Both"), _played("Both", "U"), _played("Both", "V", OTHER)]
    assert _listed(more_same + more_other + both, min_matches=2) == {"Both"}


@pytest.mark.parametrize(
    ("same", "years", "listed"),
    [
        (date(2023, 4, 1), 1, {"Home"}),
        (date(2023, 6, 30), 1, {"Home"}),
        (date(2023, 3, 31), 1, frozenset()),  # another quarter, and outside the window
        (date(2023, 7, 1), 1, frozenset()),  # another quarter, in the window
        (date(2022, 5, 10), 1, frozenset()),
        (date(2022, 5, 10), 2, {"Home"}),
        (date(2024, 5, 1), 1, frozenset()),  # the quarter of the list itself
    ],
)
def test_only_the_same_quarter_of_the_window_s_years_counts(same, years, listed):
    assert _listed(_season("Home", same), years=years) == listed


@pytest.mark.parametrize("bad", [{"ended": atp.RETIRED}, {"ended": atp.WALKOVER}, {"odds": {}}])
def test_only_a_completed_match_with_a_price_counts(bad):
    history = [_played("Home", "X", **bad), *_season("Away")]
    _, seasons = ss.step(history, [_fixture()], PARAMS | {"share": 1.0})
    assert seasons.players == {"Away"}
    assert "Home" not in seasons.surprises


def test_the_list_holds_for_the_quarter_and_then_changes():
    history = _season("Home")
    params = PARAMS | {"share": 1.0}
    _, seasons = ss.step(history, [_fixture()], params)
    assert (seasons.seen, seasons.quarter, seasons.players) == (2, 4 * 2024 + 1, {"Home"})
    history = [*history, _played("Away", "Y", date(2023, 9, 1)), _played("Y", "Away", MAY)]
    [fc], same = ss.step(history, [_fixture(day=date(2024, 6, 30))], params, seasons)
    assert same is seasons
    assert seasons.seen == 4
    assert [b.outcome for b in fc.bets] == [HOME]
    [fc], seasons = ss.step(history, [_fixture(day=date(2024, 7, 1))], params, seasons)
    assert (seasons.quarter, seasons.players) == (4 * 2024 + 2, {"Away", "Y"})
    assert [b.outcome for b in fc.bets] == [AWAY]
    assert len(seasons.surprises["Home"]) == 2  # no match is read twice


def test_a_date_with_no_fixture_reads_the_history_and_makes_no_list():
    forecasts, seasons = ss.step(_season("Home"), [], PARAMS)
    assert forecasts == []
    assert (seasons.seen, seasons.quarter, seasons.players) == (2, None, frozenset())


def test_a_match_without_a_price_is_left_out():
    unpriced = betting.Match("ATP", "2024", MAY, "Home", "Away", None, None, {})
    forecasts, _ = ss.step([], [unpriced, _fixture("A", "B")], PARAMS)
    assert [fc.match_key for fc in forecasts] == [("2024-05-13", "A", "B")]
