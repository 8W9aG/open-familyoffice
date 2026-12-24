"""Tests for football_flb_calibration_rolling_margin_free."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.calibration import football_flb_calibration as flb
from open_familyoffice.strategies.football.calibration import (
    football_flb_calibration_margin_free as mf,
)
from open_familyoffice.strategies.football.calibration import (
    football_flb_calibration_rolling as roll,
)
from open_familyoffice.strategies.football.calibration import (
    football_flb_calibration_rolling_margin_free as rmf,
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
    """Build a match with one bookmaker's pre-match prices."""
    odds = {"B365.pre.H": home_odds, "B365.pre.D": 3.5, "B365.pre.A": away_odds}
    hg, ag = goals if goals is not None else (None, None)
    return betting.Match(division, "2324", day, home, "B", hg, ag, odds)


def _history(division: str, n: int, home_wins: bool, start: date) -> list[betting.Match]:
    """Build ``n`` matches with favourites at p from 0.40 to 0.59."""
    out = []
    for i in range(n):
        p = 0.4 + 0.01 * (i % 20)
        goals = (1, 0) if home_wins else (0, 1)
        out.append(_match(division, start + timedelta(days=i), goals, 1.0 / p, 1.0 / (0.9 - p)))
    return out


def test_unit_id_loads_rolling_margin_free_step() -> None:
    unit = Strategy(
        "football-flb-calibration-rolling-margin-free",
        "Margin-free calibration on a rolling window",
        "Margin-free FLB curve on the last 2,000 matches.",
        "quarterly",
        "prelive",
        ("I1", "SP1", "G1"),
        (),
        {},
        benchmark="cash",
    )
    assert betting.step_for(unit) is rmf.step


def test_step_uses_margin_free_probabilities_and_forgets_old_matches() -> None:
    old = _history("I1", 40, True, DAY - timedelta(days=200))
    recent = _history("I1", 40, False, DAY - timedelta(days=100))
    no_odds = betting.Match("I1", "2324", DAY, "X", "Y", None, None, {})
    upcoming = [
        _match("I1", DAY, None, 2.0, 2.5),
        no_odds,
        _match("G1", DAY, None, home="C"),
    ]
    params = {"min_matches": 40, "refit_days": 90, "z_score": 1.96, "window_matches": 40}
    forecasts, state = rmf.step(old + recent, upcoming, params)
    assert [fc.match_key[1] for fc in forecasts] == ["A"]
    assert all(bet.outcome != 0 for bet in forecasts[0].bets)
    pairs = state.divisions["I1"].pairs
    # Confirm State stored margin-free q = p / S rather than raw p = 1 / odds.
    first_best = mf.best_three(old[0])
    assert first_best is not None
    expected_qh, expected_qa = mf.margin_free(first_best)
    assert pairs[0] == (expected_qh, 1.0, expected_qa, 0.0)
    assert state.divisions["I1"].curve == flb.fit_curve(pairs[40:])
    _, wide = rmf.step(old + recent, upcoming, {**params, "window_matches": 80})
    assert wide.divisions["I1"].curve == flb.fit_curve(pairs)
    assert wide.divisions["I1"].curve != state.divisions["I1"].curve
    # With only old matches (all home wins), the home favourite triggers a bet.
    back, _ = rmf.step(old, upcoming, params)
    assert back[0].bets == (betting.Bet(0, 1.0, "B365", 2.0),)
    assert state.seen == 80


def test_step_defaults_and_refit_cadence(monkeypatch: pytest.MonkeyPatch) -> None:
    sizes: list[int] = []

    def fake_fit(pairs: list[flb.PairObs]) -> flb.Curve:
        sizes.append(len(pairs))
        return flb.Curve(0.2, 0.0, 0.0, 0.0, 0.0)

    monkeypatch.setattr(roll, "fit_curve", fake_fit)
    one = _match("I1", DAY - timedelta(days=1))
    assert rmf.step([one] * 999, [_match("I1", DAY, None)], {})[0] == []
    assert sizes == []
    fcs, state = rmf.step([one] * 2001, [_match("I1", DAY, None)], {})
    assert sizes == [2000]
    assert len(fcs) == 1
    assert fcs[0].bets != ()
    # 89 days later reuses the cached curve without refitting; 90 days triggers refit.
    _, state_89 = rmf.step([one] * 2001, [_match("I1", DAY + timedelta(days=89), None)], {}, state)
    assert state_89 is state
    assert sizes == [2000]
    _, state_90 = rmf.step([one] * 2001, [_match("I1", DAY + timedelta(days=90), None)], {}, state)
    assert state_90 is state
    assert sizes == [2000, 2000]
    assert rmf.step([], [], {})[0] == []


def test_step_respects_custom_refit_days_and_z_score() -> None:
    history = _history("I1", 40, True, DAY - timedelta(days=200))
    upcoming = [_match("I1", DAY, None, 2.0, 2.5)]
    params = {"min_matches": 40, "refit_days": 1, "z_score": 1.96, "window_matches": 40}
    _, state = rmf.step(history, upcoming, params)
    later = DAY + timedelta(days=1)
    _, again = rmf.step(history, [_match("I1", later, None)], params, state)
    assert again is state
    assert state.divisions["I1"].last_fit == later
    cautious, _ = rmf.step(history, upcoming, {**params, "z_score": 1e6})
    assert cautious[0].bets == ()
