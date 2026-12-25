"""Tests for the Elo-disagreement football strategy."""

from __future__ import annotations

import math
from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.pricing import football_elo_disagreement as fed

Prices = tuple[float, float, float]
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}


def _match(
    home: str = "Home",
    away: str = "Away",
    goals: tuple[int, int] | None = None,
    division: str = "D1",
    season: str = "2324",
    played: date = date(2024, 1, 6),
    books: dict[str, Prices] = BOOKS,
) -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    hg, ag = goals if goals is not None else (None, None)
    return betting.Match(division, season, played, home, away, hg, ag, odds)


def test_pools_join_first_and_second_divisions() -> None:
    assert fed.pool("D1") == fed.pool("D2") == "D"
    assert fed.pool("SP1") == fed.pool("SP2") == "SP"
    assert fed.pool("F2") == "F2"
    assert fed.pool("G1") == "G1"


def test_a_first_match_moves_the_ratings_by_k_times_the_margin() -> None:
    r = fed.Ratings()
    r.update(_match(goals=(2, 0)), 10.0)
    # E is 0.5 with equal ratings and no home advantage; k is 10 * (1 + 2) = 30.
    assert r.rating[("D", "Home")] == pytest.approx(1515.0)
    assert r.rating[("D", "Away")] == pytest.approx(1485.0)
    assert r.played == {("D", "Home"): 1, ("D", "Away"): 1}
    assert r.home_score == {"D": 1.0}
    assert r.matches == {"D": 1}
    assert r.seasons == {"D": {"2324": {"Home", "Away"}}}


def test_a_draw_and_an_away_win_score_half_and_nothing() -> None:
    r = fed.Ratings()
    r.update(_match(goals=(1, 1)), 10.0)
    assert r.rating[("D", "Home")] == pytest.approx(1500.0)
    r.update(_match("X", "Y", goals=(0, 1)), 10.0)
    # The pool's mean home score is 0.5 after the draw, so H is 0.
    assert r.rating[("D", "X")] == pytest.approx(1490.0)
    assert r.home_score["D"] == pytest.approx(0.5)


def test_a_match_with_no_result_is_not_rated() -> None:
    r = fed.Ratings()
    r.update(_match(), 10.0)
    assert r == fed.Ratings()


def test_the_home_advantage_follows_the_mean_home_score() -> None:
    r = fed.Ratings()
    assert r.advantage("D") == 0.0
    r.home_score["D"], r.matches["D"] = 3.0, 4
    assert r.advantage("D") == pytest.approx(400 * math.log10(3.0))
    r.home_score["D"] = 4.0
    assert r.advantage("D") == 0.0
    r.home_score["D"] = 0.0
    assert r.advantage("D") == 0.0


def test_the_expected_score_reads_both_ratings_and_the_advantage() -> None:
    r = fed.Ratings()
    r.rating[("D", "Home")], r.rating[("D", "Away")] = 1600.0, 1500.0
    r.home_score["D"], r.matches["D"] = 1.0, 2
    assert r.expected(_match()) == pytest.approx(1 / (1 + 10 ** (-100 / 400)))
    r.home_score["D"] = 1.5
    gap = 100 + 400 * math.log10(3.0)
    assert r.expected(_match()) == pytest.approx(1 / (1 + 10 ** (-gap / 400)))
    # A D2 match reads the same pool's ratings.
    assert r.expected(_match(division="D2")) == pytest.approx(1 / (1 + 10 ** (-gap / 400)))


def test_a_new_team_starts_at_the_mean_of_the_three_lowest_of_last_season() -> None:
    r = fed.Ratings()
    assert r.entry("D", "2324") == fed.START
    teams = {"A": 1400.0, "B": 1450.0, "C": 1480.0, "E": 1600.0}
    for t, v in teams.items():
        r.rating[("D", t)] = v
    r.seasons["D"] = {"2223": set(teams), "2324": {"A", "B"}}
    assert r.entry("D", "2324") == pytest.approx((1400 + 1450 + 1480) / 3)
    assert r.of("D", "2324", "New") == pytest.approx((1400 + 1450 + 1480) / 3)
    assert r.of("D", "2324", "E") == 1600.0
    # In the first season seen, there is no earlier one.
    assert r.entry("D", "2223") == fed.START
    # The last season before, not the first.
    r.seasons["D"] = {"2122": {"E"}, "2223": set(teams), "2324": set()}
    assert r.entry("D", "2324") == pytest.approx((1400 + 1450 + 1480) / 3)


def test_a_new_team_keeps_its_entry_rating_when_rated() -> None:
    r = fed.Ratings()
    r.update(_match("A", "B", goals=(1, 1), season="2223"), 10.0)
    r.update(_match("C", "A", goals=(1, 1), season="2324"), 10.0)
    assert r.rating[("D", "C")] == pytest.approx(1500.0)
    assert set(r.seasons["D"]) == {"2223", "2324"}


def test_ready_needs_enough_matches_for_both_teams() -> None:
    r = fed.Ratings()
    r.played[("D", "Home")] = 20
    assert not r.ready(_match(), 20)
    r.played[("D", "Away")] = 19
    assert not r.ready(_match(), 20)
    r.played[("D", "Away")] = 20
    assert r.ready(_match(), 20)
    assert not r.ready(_match(division="F2"), 20)


@pytest.mark.parametrize(
    ("elo", "market", "backed"),
    [(0.70, 0.60, fed.HOME), (0.71, 0.60, fed.HOME), (0.50, 0.60, fed.AWAY),
     (0.49, 0.60, fed.AWAY), (0.69, 0.60, None), (0.51, 0.60, None), (0.60, 0.60, None)],
)  # fmt: skip
def test_the_side_needs_the_threshold(elo: float, market: float, backed: int | None) -> None:
    assert fed.side(elo, market, 0.1 - 1e-12) == backed


def test_the_backed_side_gets_the_best_price() -> None:
    # B365: 0.5, 0.25, 0.25. WH: 0.4, 0.3125, 0.25. Mean probabilities sum to 0.98125.
    books = {"B365": (2.0, 4.0, 4.0), "WH": (2.5, 3.2, 4.2)}
    m = _match(books=books)
    total = 0.45 + 0.28125 + (0.25 + 1 / 4.2) / 2
    probs = (0.45 / total, 0.28125 / total, (0.25 + 1 / 4.2) / 2 / total)
    market = probs[0] + 0.5 * probs[1]
    none = fed.forecast(m, None, 0.1)
    assert none is not None
    assert none.probs == pytest.approx(probs)
    assert none.bets == ()
    assert none.match_key == ("2024-01-06", "Home", "Away")
    home = fed.forecast(m, market + 0.1 + 1e-9, 0.1)
    assert home is not None
    assert home.bets == (betting.Bet(fed.HOME, 1.0, "WH", 2.5),)
    away = fed.forecast(m, market - 0.1 - 1e-9, 0.1)
    assert away is not None
    assert away.bets == (betting.Bet(fed.AWAY, 1.0, "WH", 4.2),)
    close = fed.forecast(m, market + 0.05, 0.1)
    assert close is not None
    assert close.bets == ()


def test_no_prices_gives_no_forecast() -> None:
    assert fed.forecast(_match(books={}), 0.9, 0.1) is None


def test_step_rates_history_once_and_bets_ready_fixtures() -> None:
    history = [_match("Strong", "Weak", goals=(4, 0), played=date(2023, 8, d)) for d in range(1, 4)]
    params = {"k0": 10, "threshold": 0.05, "min_matches": 3}
    # Even odds: the market's expected home score is 0.5.
    fixture = _match("Strong", "Weak", books={"B365": (2.8, 3.0, 2.8)})
    forecasts, state = fed.step(history, [fixture], params)
    assert state[0] == 3
    assert state[1].played[("D", "Strong")] == 3
    assert forecasts[0].bets == (betting.Bet(fed.HOME, 1.0, "B365", 2.8),)
    # The same history again rates nothing new.
    again, state2 = fed.step(history, [fixture], params, state)
    assert state2[1].played[("D", "Strong")] == 3
    assert again[0].bets == forecasts[0].bets
    # Too few matches: the forecast has no bet. A fixture with no prices is dropped.
    fewer, _ = fed.step(history[:2], [fixture, _match(books={})], params)
    assert len(fewer) == 1
    assert fewer[0].bets == ()


def test_step_reads_the_defaults() -> None:
    history = [
        _match("Strong", "Weak", goals=(4, 0), played=date(2023, 8, d)) for d in range(1, 21)
    ]
    fixture = _match("Strong", "Weak", books={"B365": (2.8, 3.0, 2.8)})
    forecasts, _ = fed.step(history, [fixture], {})
    assert forecasts[0].bets == (betting.Bet(fed.HOME, 1.0, "B365", 2.8),)
    fewer, _ = fed.step(history[:19], [fixture], {})
    assert fewer[0].bets == ()


def _two_seasons() -> fed.Ratings:
    r = fed.Ratings()
    for t, v in {"A": 1400.0, "B": 1450.0, "C": 1480.0, "Top": 1700.0}.items():
        r.rating[("D", t)] = v
    r.seasons["D"] = {"2223": {"A", "B", "C"}, "2324": {"Top"}}
    return r


def test_a_new_home_team_is_rated_from_the_season_before_the_match() -> None:
    r = _two_seasons()
    entry = (1400 + 1450 + 1480) / 3
    expected = r.expected(_match("New", "Top"))
    assert expected == pytest.approx(1 / (1 + 10 ** (-(entry - 1700) / 400)))
    # A rated home team against a new away team.
    expected = r.expected(_match("Top", "New"))
    assert expected == pytest.approx(1 / (1 + 10 ** (-(1700 - entry) / 400)))


def test_update_rates_a_new_team_from_the_season_before_the_match() -> None:
    r = _two_seasons()
    entry = (1400 + 1450 + 1480) / 3
    r.update(_match("New", "Top", goals=(1, 1)), 10.0)
    gap = entry - 1700
    move = 10 * (0.5 - 1 / (1 + 10 ** (-gap / 400)))
    assert r.rating[("D", "New")] == pytest.approx(entry + move)
    assert r.rating[("D", "Top")] == pytest.approx(1700 - move)


def test_a_match_with_one_goal_count_missing_is_not_rated() -> None:
    r = fed.Ratings()
    m = betting.Match("D1", "2324", date(2024, 1, 6), "Home", "Away", 1, None, {})
    r.update(m, 10.0)
    assert r == fed.Ratings()


def test_the_pool_counts_every_match() -> None:
    r = fed.Ratings()
    r.update(_match(goals=(1, 0)), 10.0)
    r.update(_match("X", "Y", goals=(0, 0)), 10.0)
    assert r.matches == {"D": 2}


def test_a_team_with_no_match_is_never_ready() -> None:
    r = fed.Ratings()
    r.played[("D", "Home")] = 5
    assert not r.ready(_match(), 1)


def test_a_gap_equal_to_the_threshold_is_bet() -> None:
    assert fed.side(0.75, 0.5, 0.25) == fed.HOME
    assert fed.side(0.25, 0.5, 0.25) == fed.AWAY


def test_a_bet_keeps_the_match_key_and_the_forecast() -> None:
    m = _match(books={"B365": (2.0, 4.0, 4.0)})
    none = fed.forecast(m, None, 0.1)
    bet = fed.forecast(m, 0.99, 0.1)
    assert none is not None
    assert bet is not None
    assert bet.match_key == none.match_key
    assert bet.probs == none.probs
    assert bet.bets == (betting.Bet(fed.HOME, 1.0, "B365", 2.0),)


def test_step_reads_the_state_and_the_threshold() -> None:
    r = fed.Ratings()
    r.rating[("D", "Strong")], r.rating[("D", "Weak")] = 1800.0, 1400.0
    r.played[("D", "Strong")] = r.played[("D", "Weak")] = 30
    fixture = _match("Strong", "Weak", books={"B365": (2.8, 3.0, 2.8)})
    forecasts, _ = fed.step([], [fixture], {}, (0, r))
    assert forecasts[0].bets == (betting.Bet(fed.HOME, 1.0, "B365", 2.8),)
    strict, _ = fed.step([], [fixture], {"threshold": 0.5}, (0, r))
    assert strict[0].bets == ()


def test_a_one_goal_home_win_scores_one() -> None:
    r = fed.Ratings()
    r.update(_match(goals=(1, 0)), 10.0)
    # E is 0.5 and k is 10 * (1 + 1) = 20.
    assert r.rating[("D", "Home")] == pytest.approx(1510.0)
    assert r.home_score == {"D": 1.0}
