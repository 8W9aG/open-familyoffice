"""Tests for the Elo-disagreement football strategy restricted to later rounds of a season."""

from __future__ import annotations

from datetime import date

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.pricing import football_elo_disagreement as fed
from open_familyoffice.strategies.football.pricing import football_elo_in_season as fis

EVEN = {"B365": (2.8, 3.0, 2.8)}  # even odds: the market's expected home score is 0.5


def _match(
    home: str = "Strong",
    away: str = "Weak",
    goals: tuple[int, int] | None = None,
    division: str = "D1",
    season: str = "2324",
    played: date = date(2024, 1, 6),
    books: dict[str, tuple[float, float, float]] = EVEN,
) -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    hg, ag = goals if goals is not None else (None, None)
    return betting.Match(division, season, played, home, away, hg, ag, odds)


def test_count_adds_each_team_in_its_pool_and_season() -> None:
    counts: fis.Counts = {}
    fis.count(counts, _match(goals=(1, 0), division="D2"))
    fis.count(counts, _match(goals=(0, 0), season="2425"))
    assert counts == {
        ("D", "2324", "Strong"): 1,
        ("D", "2324", "Weak"): 1,
        ("D", "2425", "Strong"): 1,
        ("D", "2425", "Weak"): 1,
    }


def test_a_match_with_no_result_is_not_counted() -> None:
    counts: fis.Counts = {}
    fis.count(counts, _match())
    fis.count(counts, betting.Match("D1", "2324", date(2024, 1, 6), "A", "B", 1, None, {}))
    assert counts == {}


def test_in_season_needs_both_teams_at_the_least_count() -> None:
    counts = {("D", "2324", "Strong"): 10, ("D", "2324", "Weak"): 9}
    assert not fis.in_season(counts, _match(), 10)
    counts[("D", "2324", "Weak")] = 10
    assert fis.in_season(counts, _match(), 10)
    # The counts of another season don't count.
    assert not fis.in_season(counts, _match(season="2425"), 10)


def test_step_bets_only_once_the_season_has_enough_matches() -> None:
    last = [_match(goals=(4, 0), season="2223", played=date(2023, 3, d)) for d in range(1, 6)]
    this = [_match(goals=(4, 0), played=date(2023, 9, d)) for d in range(1, 3)]
    params = {"k0": 10, "threshold": 0.05, "min_matches": 3, "season_matches": 2}
    fixture = _match()
    early, _ = fis.step(last + this[:1], [fixture], params)
    assert early[0].bets == ()
    forecasts, state = fis.step(last + this, [fixture, _match(books={})], params)
    assert len(forecasts) == 1
    assert forecasts[0].bets == (betting.Bet(fed.HOME, 1.0, "B365", 2.8),)
    assert state[0] == 7
    assert state[1].played[("D", "Strong")] == 7
    assert state[2][("D", "2324", "Strong")] == 2
    # The same history again reads nothing new.
    again, state2 = fis.step(last + this, [fixture], params, state)
    assert state2[2][("D", "2324", "Strong")] == 2
    assert again[0].bets == forecasts[0].bets


def test_step_reads_the_defaults() -> None:
    r = fed.Ratings()
    r.rating[("D", "Strong")], r.rating[("D", "Weak")] = 1800.0, 1400.0
    r.played[("D", "Strong")] = r.played[("D", "Weak")] = 20
    counts = {("D", "2324", "Strong"): 10, ("D", "2324", "Weak"): 10}
    forecasts, _ = fis.step([], [_match()], {}, (0, r, counts))
    assert forecasts[0].bets == (betting.Bet(fed.HOME, 1.0, "B365", 2.8),)
    counts[("D", "2324", "Weak")] = 9
    fewer, _ = fis.step([], [_match()], {}, (0, r, counts))
    assert fewer[0].bets == ()
    r.played[("D", "Weak")] = 19
    counts[("D", "2324", "Weak")] = 10
    unrated, _ = fis.step([], [_match()], {}, (0, r, counts))
    assert unrated[0].bets == ()
    # A threshold above the gap bets nothing.
    r.played[("D", "Weak")] = 20
    strict, _ = fis.step([], [_match()], {"threshold": 0.5}, (0, r, counts))
    assert strict[0].bets == ()


def test_a_team_with_no_match_of_the_season_is_never_in_season() -> None:
    assert not fis.in_season({("D", "2324", "Strong"): 5}, _match(), 1)


def test_step_reads_k0() -> None:
    history = [_match(goals=(1, 0), played=date(2023, 9, 1))]
    _, state = fis.step(history, [], {"k0": 5})
    # E is 0.5 with equal ratings and no home advantage; k is 5 * (1 + 1) = 10.
    assert state[1].rating[("D", "Strong")] == 1505.0
