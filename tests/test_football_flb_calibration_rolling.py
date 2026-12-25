"""Tests for open_familyoffice.strategies.football.calibration.football_flb_calibration_rolling."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.calibration import football_flb_calibration as flb
from open_familyoffice.strategies.football.calibration import (
    football_flb_calibration_by_division as div,
)
from open_familyoffice.strategies.football.calibration import (
    football_flb_calibration_rolling as roll,
)
from open_familyoffice.units import Strategy

DAY = date(2024, 1, 6)


def _match(
    division: str = "I1",
    day: date = DAY,
    goals: tuple[int, int] | None = (1, 0),
    home_odds: float = 2.0,
    away_odds: float = 4.0,
    home: str = "A",
) -> betting.Match:
    """A match with one bookmaker's pre-match prices."""
    odds = {"B365.pre.H": home_odds, "B365.pre.D": 3.5, "B365.pre.A": away_odds}
    hg, ag = goals if goals is not None else (None, None)
    return betting.Match(division, "2324", day, home, "B", hg, ag, odds)


def test_the_unit_id_loads_the_rolling_step() -> None:
    unit = Strategy(
        "football-flb-calibration-rolling",
        "Calibration on a rolling window",
        "The by-division rule on the last 2,000 matches.",
        "quarterly",
        "prelive",
        ("I1", "SP1", "G1"),
        (),
        {},
        benchmark="cash",
    )
    assert betting.step_for(unit) is roll.step


def test_refit_uses_only_the_last_window_matches_on_its_cadence(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fits: list[list[flb.PairObs]] = []

    def fake_fit(pairs: list[flb.PairObs]) -> flb.Curve:
        fits.append(list(pairs))
        return flb.Curve(float(len(fits)), 0.0, 0.0, 0.0, 0.0)

    monkeypatch.setattr(roll, "fit_curve", fake_fit)
    obs = [(0.1 * i, 1.0, 0.05, 0.0) for i in range(1, 5)]
    division = div.Division(pairs=obs[:1])
    assert roll.refit(division, DAY, min_matches=2, refit_days=90, window=2) is None
    assert division.last_fit is None
    division.pairs.extend(obs[1:])
    first = roll.refit(division, DAY, 2, 90, 2)
    assert first == flb.Curve(1.0, 0.0, 0.0, 0.0, 0.0)
    assert fits == [obs[2:]]
    assert division.curve == first
    assert division.last_fit == DAY
    assert roll.refit(division, DAY + timedelta(days=89), 2, 90, 2) is first
    second = roll.refit(division, DAY + timedelta(days=90), 2, 90, 3)
    assert second == flb.Curve(2.0, 0.0, 0.0, 0.0, 0.0)
    assert fits[1] == obs[1:]
    assert division.last_fit == DAY + timedelta(days=90)


def _history(division: str, n: int, home_wins: bool, start: date) -> list[betting.Match]:
    """``n`` matches with favourites at p from 0.4 to 0.59, all won or all lost at home."""
    out = []
    for i in range(n):
        p = 0.4 + 0.01 * (i % 20)
        goals = (1, 0) if home_wins else (0, 1)
        out.append(_match(division, start + timedelta(days=i), goals, 1.0 / p, 1.0 / (0.9 - p)))
    return out


def test_step_forgets_matches_older_than_the_window() -> None:
    # Old matches: the favourite at home always wins. Recent ones: it always loses.
    old = _history("I1", 40, True, DAY - timedelta(days=200))
    recent = _history("I1", 40, False, DAY - timedelta(days=100))
    upcoming = [_match("I1", DAY, None, 2.0, 2.5), _match("G1", DAY, None, home="C")]
    params = {"min_matches": 40, "refit_days": 90, "z_score": 1.96, "window_matches": 40}
    forecasts, state = roll.step(old + recent, upcoming, params)
    assert [fc.match_key[1] for fc in forecasts] == ["A"]
    assert all(bet.outcome != 0 for bet in forecasts[0].bets)
    pairs = state.divisions["I1"].pairs
    assert state.divisions["I1"].curve == flb.fit_curve(pairs[40:])
    _, wide = roll.step(old + recent, upcoming, {**params, "window_matches": 80})
    assert wide.divisions["I1"].curve == flb.fit_curve(pairs)
    assert wide.divisions["I1"].curve != state.divisions["I1"].curve
    # Only the old matches: the home favourite is bet.
    back, _ = roll.step(old, upcoming, params)
    assert back[0].bets == (betting.Bet(0, 1.0, "B365", 2.0),)
    assert state.seen == 80


def test_step_defaults_wait_for_a_thousand_matches_and_window_two_thousand(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sizes: list[int] = []

    def fake_fit(pairs: list[flb.PairObs]) -> None:
        sizes.append(len(pairs))

    monkeypatch.setattr(roll, "fit_curve", fake_fit)
    one = _match("I1", DAY - timedelta(days=1))
    assert roll.step([one] * 999, [_match("I1", DAY, None)], {})[0] == []
    assert sizes == []
    assert roll.step([one] * 2001, [_match("I1", DAY, None)], {})[0] == []
    assert sizes == [2000]
    assert roll.DEFAULT_WINDOW_MATCHES == 2000
    assert roll.step([], [], {})[0] == []


def test_step_reads_refit_days_and_z_score_from_params() -> None:
    history = _history("I1", 40, True, DAY - timedelta(days=200))
    upcoming = [_match("I1", DAY, None, 2.0, 2.5)]
    params = {"min_matches": 40, "refit_days": 1, "z_score": 1.96, "window_matches": 40}
    _, state = roll.step(history, upcoming, params)
    later = DAY + timedelta(days=1)
    _, again = roll.step(history, [_match("I1", later, None)], params, state)
    assert again is state
    assert state.divisions["I1"].last_fit == later
    cautious, _ = roll.step(history, upcoming, {**params, "z_score": 1e6})
    assert cautious[0].bets == ()
