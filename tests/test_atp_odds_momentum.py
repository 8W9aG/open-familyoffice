"""Tests for the ATP strategy that backs the players who beat their odds over twelve months."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.data import atp
from open_familyoffice.strategies.tennis import atp_odds_momentum as om

PARAMS = {"window": 12, "min_matches": 1, "share": 0.5}
MAY = date(2024, 5, 13)
EVEN = {"PS.pre.H": 1.9, "PS.pre.A": 1.9}


def _played(
    winner: str,
    loser: str,
    day: date = date(2024, 2, 1),
    odds: dict[str, float] | None = None,
    ended: str = atp.COMPLETED,
    away_won: bool = False,
) -> betting.Match:
    prices = EVEN if odds is None else odds
    if away_won:
        return betting.Match("ATP", "2024", day, loser, winner, 0, 1, prices, ended=ended)
    return betting.Match("ATP", "2024", day, winner, loser, 1, 0, prices, ended=ended)


def _fixture(home: str = "Home", away: str = "Away", day: date = MAY) -> betting.Match:
    odds = {"PS.pre.H": 1.6, "PS.pre.A": 2.4}
    return betting.Match("ATP", "2024", day, home, away, None, None, odds)


def _listed(history: list[betting.Match], **changes: float) -> frozenset[str]:
    _, form = om.step(history, [_fixture()], PARAMS | changes)
    return form.players


@pytest.mark.parametrize(
    ("day", "number"),
    [
        (date(2023, 12, 31), 24287),
        (date(2024, 1, 1), 24288),
        (date(2024, 1, 31), 24288),
        (date(2024, 12, 1), 24299),
    ],
)
def test_the_months_are_numbered_in_order(day, number):
    assert om.month(day) == number


def test_the_chance_is_shin_s_at_the_first_bookmaker_with_both_prices():
    # With two outcomes, Shin's method takes half the margin from each inverse price.
    prices = {"PS.pre.H": 1.25, "PS.pre.A": 4.0, "B365.pre.H": 2.0, "B365.pre.A": 1.8}
    assert om.home_chance(_played("A", "B", odds=prices)) == pytest.approx(0.775)
    del prices["PS.pre.A"]
    assert om.home_chance(_played("A", "B", odds=prices)) == pytest.approx(0.5 - 0.05 / 1.8)


@pytest.mark.parametrize("odds", [{}, {"PS.pre.H": 2.1, "PS.pre.A": 2.1}])
def test_a_match_without_a_usable_price_has_no_chance(odds):
    assert om.home_chance(_played("A", "B", odds=odds)) is None


def test_a_market_with_no_margin_has_a_chance():
    assert om.home_chance(_played("A", "B", odds={"PS.pre.H": 2.0, "PS.pre.A": 2.0})) == 0.5


@pytest.mark.parametrize("away_won", [False, True])
def test_the_surprise_is_the_result_less_the_chance(away_won):
    odds = {"PS.pre.H": 1.25, "PS.pre.A": 4.0}
    form = om.Form()
    form.read([_played("W", "L", odds=odds, away_won=away_won)])
    gain = 0.775 if away_won else 0.225
    [(at, won)], [(same, lost)] = form.surprises["W"], form.surprises["L"]
    assert at == same == 24289
    assert (won, lost) == (pytest.approx(gain), pytest.approx(-gain))


@pytest.mark.parametrize("away_won", [False, True])
def test_the_bet_is_on_the_player_who_beat_his_odds(away_won):
    history = [_played("Good", "Bad", away_won=away_won)]
    for home, away, bets in [
        ("Good", "Z", [om.HOME]),
        ("Z", "Good", [om.AWAY]),
        ("Bad", "Z", []),
    ]:
        [fc], _ = om.step(history, [_fixture(home, away)], PARAMS)
        assert [b.outcome for b in fc.bets] == bets


def test_the_bet_is_one_unit_at_the_price_now():
    [fc], _ = om.step([_played("Away", "Z")], [_fixture()], PARAMS)
    assert fc.match_key == ("2024-05-13", "Home", "Away")
    assert fc.bets == (betting.Bet(om.AWAY, 1.0, "PS", 2.4),)
    assert fc.probs == pytest.approx((0.6, 0.0, 0.4))


def test_two_listed_players_get_no_bet():
    history = [_played("Home", "Y"), _played("Away", "Z")]
    [fc], form = om.step(history, [_fixture()], PARAMS)
    assert form.players == {"Home", "Away"}
    assert fc.bets == ()


def test_the_list_is_the_best_share_rounded_down():
    long, short = {"PS.pre.H": 4.0, "PS.pre.A": 1.25}, {"PS.pre.H": 1.25, "PS.pre.A": 4.0}
    history = [_played("A", "D", odds=long), _played("B", "C", odds=short)]
    assert _listed(history, share=0.49) == {"A"}
    assert _listed(history, share=0.5) == {"A", "B"}
    assert _listed(history, share=0.75) == {"A", "B", "C"}
    assert _listed(history, share=0.2) == frozenset()


def test_the_rank_is_the_mean_and_not_the_sum():
    long = {"PS.pre.H": 4.0, "PS.pre.A": 1.25}
    history = [_played("Often", "X", date(2024, 2, n)) for n in range(1, 4)]
    history.append(_played("Once", "Y", date(2024, 3, 1), odds=long))
    assert _listed(history, share=0.25) == {"Once"}


def test_equal_means_rank_by_name():
    assert _listed([_played("B", "Y"), _played("A", "Z")], share=0.25) == {"A"}


def test_a_player_with_too_few_matches_has_no_rank():
    history = [_played("Twice", "X"), _played("Twice", "Y"), _played("Once", "Z")]
    assert _listed(history, min_matches=2, share=1.0) == {"Twice"}


@pytest.mark.parametrize(
    ("day", "listed"),
    [
        (date(2023, 4, 30), frozenset()),
        (date(2023, 5, 1), {"Home"}),
        (date(2024, 4, 30), {"Home"}),
        (date(2024, 5, 1), frozenset()),
    ],
)
def test_only_the_months_of_the_window_count(day, listed):
    assert _listed([_played("Home", "Z", day)]) == listed


@pytest.mark.parametrize("ended", [atp.RETIRED, atp.WALKOVER])
def test_only_a_completed_match_with_a_price_counts(ended):
    history = [
        _played("Home", "Y", ended=ended),
        _played("Home", "Y", odds={}),
        _played("Away", "Z"),
    ]
    assert _listed(history, share=1.0) == {"Away", "Z"}


def test_the_list_holds_for_the_month_and_then_changes():
    history = [_played("Home", "Z", date(2023, 5, 20))]
    _, form = om.step(history, [_fixture()], PARAMS)
    assert (form.seen, form.month, form.players) == (1, 24292, {"Home"})
    history = [*history, _played("Away", "Y", MAY)]
    [fc], same = om.step(history, [_fixture(day=date(2024, 5, 31))], PARAMS, form)
    assert same is form
    assert [b.outcome for b in fc.bets] == [om.HOME]
    assert form.seen == 2
    [fc], form = om.step(history, [_fixture(day=date(2024, 6, 1))], PARAMS, form)
    assert (form.month, form.players) == (24293, {"Away"})
    assert [b.outcome for b in fc.bets] == [om.AWAY]
    assert len(form.surprises["Home"]) == 1  # no match is read twice


def test_a_date_with_no_fixture_reads_the_history_and_keeps_the_list():
    forecasts, form = om.step([_played("Home", "Z")], [], PARAMS)
    assert forecasts == []
    assert (form.seen, form.month, form.players) == (1, None, frozenset())


def test_a_match_without_a_price_is_left_out():
    unpriced = betting.Match("ATP", "2024", MAY, "Home", "Away", None, None, {})
    forecasts, _ = om.step([], [unpriced, _fixture("A", "B")], PARAMS)
    assert [fc.match_key for fc in forecasts] == [("2024-05-13", "A", "B")]
