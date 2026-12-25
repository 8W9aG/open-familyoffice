"""Tests for the football strategy that backs the odds' side of a gap with an Elo rating."""

from __future__ import annotations

from datetime import date

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.pricing import football_elo_disagreement as fed
from open_familyoffice.strategies.football.pricing import football_elo_fade as fef

Prices = tuple[float, float, float]
EVEN = {"B365": (2.8, 3.0, 2.6), "WH": (2.7, 3.1, 2.9)}  # the market's E_m is about 0.5


def _match(
    home: str = "Strong",
    away: str = "Weak",
    goals: tuple[int, int] | None = None,
    played: date = date(2024, 1, 6),
    books: dict[str, Prices] = EVEN,
) -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    hg, ag = goals if goals is not None else (None, None)
    return betting.Match("D1", "2324", played, home, away, hg, ag, odds)


def test_fade_leaves_a_forecast_with_no_bet_unchanged() -> None:
    fc = betting.Forecast(_match().key, (0.4, 0.3, 0.3))
    assert fef.fade(fc, _match()) is fc


def test_fade_moves_a_home_bet_to_the_away_teams_best_price() -> None:
    m = _match()
    bet = betting.Bet(fed.HOME, 1.0, "B365", 2.8)
    got = fef.fade(betting.Forecast(m.key, (0.4, 0.3, 0.3), (bet,)), m)
    assert got.match_key == m.key
    assert got.probs == (0.4, 0.3, 0.3)
    assert got.bets == (betting.Bet(fed.AWAY, 1.0, "WH", 2.9),)


def test_fade_moves_an_away_bet_to_the_home_teams_best_price() -> None:
    m = _match()
    bet = betting.Bet(fed.AWAY, 1.0, "WH", 2.9)
    got = fef.fade(betting.Forecast(m.key, (0.4, 0.3, 0.3), (bet,)), m)
    assert got.bets == (betting.Bet(fed.HOME, 1.0, "B365", 2.8),)


def test_step_bets_against_the_team_that_elo_rates_above_the_odds() -> None:
    history = [_match(goals=(4, 0), played=date(2023, 9, d)) for d in range(1, 6)]
    params = {"k0": 10, "threshold": 0.05, "min_matches": 3}
    fixture = _match()
    forecasts, state = fef.step(history, [fixture], params)
    # Elo rates Strong at home far above the even odds, so the rule backs Weak, away.
    assert [fc.bets for fc in forecasts] == [(betting.Bet(fed.AWAY, 1.0, "WH", 2.9),)]
    assert state[0] == len(history)
    # The revised unit bets the other side of the same match, with the same forecast.
    theirs, _ = fed.step(history, [fixture], params)
    assert theirs[0].bets[0].outcome == fed.HOME
    assert theirs[0].probs == forecasts[0].probs


def test_step_bets_against_the_away_team_that_elo_rates_above_the_odds() -> None:
    history = [_match(goals=(0, 4), played=date(2023, 9, d)) for d in range(1, 6)]
    params = {"k0": 10, "threshold": 0.05, "min_matches": 3}
    forecasts, _ = fef.step(history, [_match()], params)
    assert [fc.bets for fc in forecasts] == [(betting.Bet(fed.HOME, 1.0, "B365", 2.8),)]


def test_step_places_no_bet_before_the_burn_in() -> None:
    history = [_match(goals=(4, 0), played=date(2023, 9, d)) for d in range(1, 3)]
    params = {"k0": 10, "threshold": 0.05, "min_matches": 3}
    forecasts, _ = fef.step(history, [_match()], params)
    assert len(forecasts) == 1
    assert forecasts[0].bets == ()


def test_step_reads_only_the_matches_after_the_state() -> None:
    history = [_match(goals=(4, 0), played=date(2023, 9, d)) for d in range(1, 6)]
    params = {"k0": 10, "threshold": 0.05, "min_matches": 3}
    # A state that says each match is read already, with no ratings, rates nobody: no bet.
    forecasts, state = fef.step(history, [_match()], params, (len(history), fed.Ratings()))
    assert [fc.bets for fc in forecasts] == [()]
    assert state[1].played == {}
