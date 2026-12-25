"""Tests for the football_flb_calibration_second_best_portugal betting rule."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.calibration import football_flb_calibration as flb
from open_familyoffice.strategies.football.calibration import (
    football_flb_calibration_second_best_portugal as mod,
)
from open_familyoffice.units import Strategy

DAY = date(2024, 1, 6)
FLOOR = flb.PROB_FLOOR


def _three(book: str, home: float, draw: float, away: float) -> dict[str, float]:
    """One bookmaker's three pre-match prices."""
    return {f"{book}.pre.H": home, f"{book}.pre.D": draw, f"{book}.pre.A": away}


# The second-best prices are 2.0 (WH), 4.0 (B365) and 4.0 (WH). Their booksum is 1.
QUOTES = {
    **_three("B365", 2.2, 4.0, 3.6),
    **_three("WH", 2.0, 3.5, 4.0),
    **_three("IW", 1.8, 5.0, 4.4),
}


def _match(
    odds: dict[str, float],
    division: str = "P1",
    day: date = DAY,
    goals: tuple[int, int] | None = None,
) -> betting.Match:
    """A match with the given pre-match prices."""
    hg, ag = goals if goals is not None else (None, None)
    return betting.Match(division, "2324", day, "A", "B", hg, ag, odds)


def _pair(home: float, draw: float, away: float) -> dict[str, float]:
    """The same three prices at two bookmakers, so that they are the second-best prices."""
    return {**_three("B365", home, draw, away), **_three("WH", home, draw, away)}


def _flat(alpha: float, beta: float = 0.0) -> flb.Curve:
    """A curve with no standard error."""
    return flb.Curve(alpha, beta, 0.0, 0.0, 0.0)


def test_the_unit_id_loads_the_step() -> None:
    unit = Strategy(
        "football-flb-calibration-second-best-portugal",
        "Portugal at the second-best price",
        "The margin-free curve, fitted and bet at the second-best price in P1.",
        "quarterly",
        "prelive",
        ("P1",),
        (),
        {},
        benchmark="cash",
    )
    assert betting.step_for(unit) is mod.step


def test_second_three_takes_the_second_highest_price_of_each_outcome() -> None:
    assert mod.second_three(_match(QUOTES)) == (("WH", 2.0), ("B365", 4.0), ("WH", 4.0))
    assert mod.second_three(_match(_three("B365", 2.0, 4.0, 4.0))) is None
    assert mod.second_three(_match({})) is None


def test_read_keeps_completed_matches_with_two_bookmakers() -> None:
    state = mod.State()
    history = [
        _match(QUOTES, goals=(1, 0)),
        _match(QUOTES),
        _match(_three("B365", 2.0, 4.0, 4.0), goals=(1, 0)),
        _match(_pair(2.5, 4.0, 2.0), goals=(0, 1)),
        _match(QUOTES, division="G1", goals=(1, 1)),
    ]
    state.read(history)
    assert set(state.divisions) == {"P1", "G1"}
    booksum = 0.4 + 0.25 + 0.5
    assert state.divisions["P1"].pairs == [
        pytest.approx((0.5, 1.0, 0.25, 0.0)),
        pytest.approx((0.4 / booksum, 0.0, 0.5 / booksum, 1.0)),
    ]
    assert state.divisions["G1"].pairs == [pytest.approx((0.5, 0.0, 0.25, 0.0))]
    assert state.seen == 5
    # A longer history adds only its new match.
    state.read([*history, _match(QUOTES, goals=(0, 2))])
    assert len(state.divisions["P1"].pairs) == 3
    assert state.seen == 6


def test_forecast_bets_at_the_second_best_price_when_the_lower_edge_clears_it() -> None:
    fixture = _match(QUOTES)
    fc = mod.forecast(fixture, _flat(-0.1, 0.3), 1.96)
    assert fc is not None
    home, away = 0.5 - 0.1 + 0.15, 0.25 - 0.1 + 0.075
    assert fc.match_key == fixture.key
    assert fc.probs == pytest.approx((home, 1.0 - home - away, away))
    assert fc.bets == (betting.Bet(0, 1.0, "WH", 2.0),)
    both = mod.forecast(fixture, _flat(0.03), 1.96)
    assert both is not None
    assert both.bets == (betting.Bet(0, 1.0, "WH", 2.0), betting.Bet(2, 1.0, "WH", 4.0))
    # An edge of exactly zero is not a bet.
    zero = mod.forecast(fixture, _flat(0.0), 1.96)
    assert zero is not None
    assert zero.bets == ()


@pytest.mark.parametrize(
    ("curve", "bets"),
    [
        # At home q is 0.5, so each curve below has a variance of 0.02**2 there.
        (flb.Curve(0.03, 0.0, 0.02**2, 0.0, 0.0), (0, 2)),
        (flb.Curve(0.03, 0.0, 0.0, 0.02**2, 0.0), (0, 2)),
        (flb.Curve(0.03, 0.0, 0.0, 0.0, 4 * 0.02**2), (0, 2)),
        (flb.Curve(0.019, 0.0, 0.02**2, 0.0, 0.0), ()),
        (flb.Curve(0.019, 0.0, 0.0, 0.02**2, 0.0), (2,)),
        (flb.Curve(0.019, 0.0, 0.0, 0.0, 4 * 0.02**2), (2,)),
        (flb.Curve(0.019, 0.0, -1.0, 0.0, 0.0), (0, 2)),
    ],
)
def test_forecast_counts_every_term_of_the_variance(curve: flb.Curve, bets: tuple) -> None:
    fc = mod.forecast(_match(QUOTES), curve, 1.0)
    assert fc is not None
    assert tuple(b.outcome for b in fc.bets) == bets


def test_forecast_needs_two_bookmakers() -> None:
    assert mod.forecast(_match(_three("B365", 2.0, 4.0, 4.0)), _flat(0.1), 1.96) is None


def test_forecast_clips_extreme_probabilities() -> None:
    fixture = _match(_pair(2.0, 4.0, 4.0))
    top = mod.forecast(fixture, _flat(0.6), 1.96)
    assert top is not None
    total = (1.0 - FLOOR) + FLOOR + 0.85
    assert top.probs == pytest.approx(((1.0 - FLOOR) / total, FLOOR / total, 0.85 / total))
    low = mod.forecast(fixture, _flat(-0.3), 1.96)
    assert low is not None
    assert low.probs == pytest.approx((0.2, 1.0 - 0.2 - FLOOR, FLOOR))


def _history(n: int, home_wins: bool) -> list[betting.Match]:
    """``n`` matches with home favourites, all won or all lost at home."""
    out = []
    for i in range(n):
        p = 0.4 + 0.01 * (i % 20)
        odds = _pair(1.0 / p, 4.0, 1.0 / (0.9 - p))
        day = DAY - timedelta(days=n - i)
        out.append(_match(odds, day=day, goals=(1, 0) if home_wins else (0, 1)))
    return out


def test_step_bets_the_side_that_history_says_wins() -> None:
    params = {"min_matches": 40, "refit_days": 90, "z_score": 1.96}
    single = _match(_three("B365", 2.0, 4.0, 4.0))
    upcoming = [_match(QUOTES, division="E2"), single, _match(QUOTES)]
    forecasts, state = mod.step(_history(40, True), upcoming, params)
    assert len(forecasts) == 1  # E2 has no fit, and one bookmaker is not enough
    assert forecasts[0].bets == (betting.Bet(0, 1.0, "WH", 2.0),)
    assert state.seen == 40
    lost, _ = mod.step(_history(40, False), upcoming, params)
    assert [b.outcome for b in lost[0].bets] == [2]
    cautious, _ = mod.step(_history(40, True), upcoming, {**params, "z_score": 1e6})
    assert cautious[0].bets == ()


def test_step_defaults_wait_for_a_thousand_matches() -> None:
    history = _history(1000, True)
    fixture = _match(QUOTES)
    assert mod.step(history[:999], [fixture], {})[0] == []
    ready, _ = mod.step(history, [fixture], {})
    assert len(ready) == 1
    assert mod.step([], [], {})[0] == []


def test_step_keeps_its_state_and_reads_refit_days() -> None:
    params = {"min_matches": 40, "refit_days": 2, "z_score": 1.96}
    history = _history(40, True)
    _, state = mod.step(history, [_match(QUOTES)], params)
    for days, fitted in ((1, 0), (2, 2)):
        day = DAY + timedelta(days=days)
        _, again = mod.step(history, [_match(QUOTES, day=day)], params, state)
        assert again is state
        assert state.divisions["P1"].last_fit == DAY + timedelta(days=fitted)
