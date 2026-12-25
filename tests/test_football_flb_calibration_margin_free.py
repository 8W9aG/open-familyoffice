"""Tests for the strategy module football_flb_calibration_margin_free."""

from __future__ import annotations

import math
from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.calibration import football_flb_calibration as flb
from open_familyoffice.strategies.football.calibration import (
    football_flb_calibration_margin_free as mf,
)
from open_familyoffice.units import Strategy

DAY = date(2024, 1, 6)


def _match(
    division: str = "I1",
    day: date = DAY,
    goals: tuple[int, int] | None = (1, 0),
    prices: tuple[float, float, float] = (2.0, 3.5, 4.0),
    home: str = "A",
    other: dict[str, float] | None = None,
) -> betting.Match:
    """A match with B365's pre-match prices, and any other prices in ``other``."""
    odds = {"B365.pre.H": prices[0], "B365.pre.D": prices[1], "B365.pre.A": prices[2]}
    odds.update(other or {})
    hg, ag = goals if goals is not None else (None, None)
    return betting.Match(division, "2324", day, home, "B", hg, ag, odds)


def test_the_unit_id_loads_the_margin_free_step() -> None:
    unit = Strategy(
        "football-flb-calibration-margin-free",
        "Calibration with the margin removed",
        "The by-division rule on margin-free probabilities.",
        "quarterly",
        "prelive",
        ("I1", "SP1", "G1"),
        (),
        {},
        benchmark="cash",
    )
    assert betting.step_for(unit) is mf.step


def test_best_three_takes_each_outcomes_best_book() -> None:
    other = {"WH.pre.H": 2.1, "WH.pre.D": 3.4, "WH.pre.A": 3.9, "PS.pre.H": 1.9}
    best = mf.best_three(_match(other=other))
    assert best == (("WH", 2.1), ("B365", 3.5), ("B365", 4.0))
    assert mf.best_three(betting.Match("I1", "2324", DAY, "A", "B", 1, 0, {})) is None


def test_margin_free_divides_by_the_booksum() -> None:
    qh, qa = mf.margin_free((("B365", 2.0), ("B365", 4.0), ("B365", 4.0)))
    assert qh == pytest.approx(0.5)
    assert qa == pytest.approx(0.25)
    qh, qa = mf.margin_free((("B365", 1.6), ("B365", 4.0), ("B365", 5.0)))
    booksum = 1 / 1.6 + 1 / 4.0 + 1 / 5.0
    assert qh == pytest.approx(1 / 1.6 / booksum)
    assert qa == pytest.approx(1 / 5.0 / booksum)


def test_state_reads_margin_free_pairs_once_and_skips_unpriced_or_unplayed() -> None:
    played = _match(prices=(2.0, 4.0, 4.0))
    away = _match(goals=(0, 2), home="C")
    unplayed = _match(goals=None, home="D")
    unpriced = betting.Match("G1", "2324", DAY, "E", "F", 1, 0, {})
    state = mf.State()
    state.read([unplayed, played, away, unpriced])
    pairs = state.divisions["I1"].pairs
    assert len(pairs) == 2
    assert pairs[0] == pytest.approx((0.5, 1.0, 0.25, 0.0))
    assert pairs[1][1] == 0.0
    assert pairs[1][3] == 1.0
    assert "G1" not in state.divisions
    assert state.seen == 4
    state.read([unplayed, played, away, unpriced])
    assert len(pairs) == 2


def test_forecast_bets_when_the_lower_edge_clears_the_price() -> None:
    # Booksum 1: q equals p, so a curve above zero at q gives a bet on that side.
    fixture = _match(goals=None, prices=(2.0, 4.0, 4.0))
    up = flb.Curve(0.02, 0.0, 0.0, 0.0, 0.0)
    fc = mf.forecast(fixture, up, 1.96)
    assert fc is not None
    assert fc.match_key == fixture.key
    assert fc.bets == (betting.Bet(0, 1.0, "B365", 2.0), betting.Bet(2, 1.0, "B365", 4.0))
    home, draw, away = 0.52, 1 - 0.52 - 0.27, 0.27
    assert fc.probs == pytest.approx((home, draw, away))
    # The slope moves the edge with q: positive at the favourite, negative at the longshot.
    tilt = flb.Curve(-0.1, 0.3, 0.0, 0.0, 0.0)
    tilted = mf.forecast(fixture, tilt, 1.96)
    assert tilted is not None
    assert tilted.bets == (betting.Bet(0, 1.0, "B365", 2.0),)
    th, ta = 0.5 - 0.1 + 0.3 * 0.5, 0.25 - 0.1 + 0.3 * 0.25
    assert tilted.probs == pytest.approx((th, 1 - th - ta, ta))
    # A curve at zero gives no bet: the lower edge must be above the price.
    flat = mf.forecast(fixture, flb.Curve(0.0, 0.0, 0.0, 0.0, 0.0), 1.96)
    assert flat is not None
    assert flat.bets == ()
    # The band's width counts, through every term of the variance.
    wide = mf.forecast(fixture, flb.Curve(0.02, 0.0, 0.011**2, 0.0, 0.0), 1.96)
    assert wide is not None
    assert wide.bets == ()
    edge_var = 0.001 + 2 * 0.5 * 0.0005 + 0.25 * 0.002
    curve = flb.Curve(0.02, 0.0, 0.001, 0.0005, 0.002)
    z = 0.02 / math.sqrt(edge_var)
    assert mf.forecast(fixture, curve, z * 0.99).bets[0].outcome == 0  # type: ignore[union-attr]
    assert mf.forecast(fixture, curve, z * 1.01).bets[0].outcome == 2  # type: ignore[union-attr]
    assert mf.forecast(betting.Match("I1", "2324", DAY, "A", "B", None, None, {}), up, 1.96) is None


def test_forecast_uses_the_margin_to_decide_the_bet() -> None:
    # With a margin, q is above p, so a flat curve bets only where q beats the price.
    margin = _match(goals=None, prices=(2.0, 3.0, 4.0))
    curve = flb.Curve(0.0, 0.0, 0.0, 0.0, 0.0)
    fc = mf.forecast(margin, curve, 1.96)
    assert fc is not None
    assert fc.bets == ()
    # A booksum below 1 makes q above p, so a flat curve bets both sides.
    stale = _match(goals=None, prices=(2.2, 4.0, 4.4))
    fc = mf.forecast(stale, curve, 1.96)
    assert fc is not None
    assert [b.outcome for b in fc.bets] == [0, 2]


def test_forecast_clips_extreme_probabilities() -> None:
    fixture = _match(goals=None, prices=(30.0, 15.0, 1.05))
    qh, qa = mf.margin_free(mf.best_three(fixture))  # type: ignore[arg-type]
    floor = flb.PROB_FLOOR
    high = mf.forecast(fixture, flb.Curve(0.5, 0.0, 0.0, 0.0, 0.0), 1.96)
    assert high is not None
    total = qh + 0.5 + floor + (1.0 - floor)
    assert high.probs == pytest.approx(((qh + 0.5) / total, floor / total, (1 - floor) / total))
    short = _match(goals=None, prices=(1.05, 15.0, 30.0))
    top = mf.forecast(short, flb.Curve(0.5, 0.0, 0.0, 0.0, 0.0), 1.96)
    assert top is not None
    sq = mf.margin_free(mf.best_three(short))[1]  # type: ignore[arg-type]
    total = (1 - floor) + floor + sq + 0.5
    assert top.probs == pytest.approx(((1 - floor) / total, floor / total, (sq + 0.5) / total))
    low = mf.forecast(fixture, flb.Curve(-0.5, 0.0, 0.0, 0.0, 0.0), 1.96)
    assert low is not None
    assert low.probs == pytest.approx((floor, 1.0 - floor - (qa - 0.5), qa - 0.5))


def _history(division: str, n: int, home_wins: bool, start: date) -> list[betting.Match]:
    """``n`` matches with home favourites at p from 0.4 to 0.59, all won or all lost at home."""
    out = []
    for i in range(n):
        p = 0.4 + 0.01 * (i % 20)
        goals = (1, 0) if home_wins else (0, 1)
        prices = (1.0 / p, 4.0, 1.0 / (0.9 - p))
        out.append(_match(division, start + timedelta(days=i), goals, prices))
    return out


def test_step_bets_the_favourite_that_history_says_wins() -> None:
    history = _history("I1", 40, True, DAY - timedelta(days=200))
    upcoming = [_match("I1", DAY, None, (2.0, 4.0, 2.5)), _match("G1", DAY, None, home="C")]
    params = {"min_matches": 40, "refit_days": 90, "z_score": 1.96}
    forecasts, state = mf.step(history, upcoming, params)
    assert [fc.match_key[1] for fc in forecasts] == ["A"]
    assert forecasts[0].bets == (betting.Bet(0, 1.0, "B365", 2.0),)
    assert state.divisions["I1"].curve == flb.fit_curve(state.divisions["I1"].pairs)
    assert state.seen == 40
    losing = _history("I1", 40, False, DAY - timedelta(days=200))
    lost, _ = mf.step(losing, upcoming, params)
    assert all(bet.outcome != 0 for bet in lost[0].bets)


def test_step_defaults_wait_for_a_thousand_matches(monkeypatch: pytest.MonkeyPatch) -> None:
    from open_familyoffice.strategies.football.calibration import (
        football_flb_calibration_by_division as div,
    )

    sizes: list[int] = []

    def fake_fit(pairs: list[flb.PairObs]) -> None:
        sizes.append(len(pairs))

    monkeypatch.setattr(div, "fit_curve", fake_fit)
    one = _match("I1", DAY - timedelta(days=1))
    assert mf.step([one] * 999, [_match("I1", DAY, None)], {})[0] == []
    assert sizes == []
    assert mf.step([one] * 1000, [_match("I1", DAY, None)], {})[0] == []
    assert sizes == [1000]
    assert mf.step([], [], {})[0] == []


def test_step_reads_refit_days_and_z_score_from_params() -> None:
    history = _history("I1", 40, True, DAY - timedelta(days=200))
    upcoming = [_match("I1", DAY, None, (2.0, 4.0, 2.5))]
    params = {"min_matches": 40, "refit_days": 1, "z_score": 1.96}
    _, state = mf.step(history, upcoming, params)
    later = DAY + timedelta(days=1)
    _, again = mf.step(history, [_match("I1", later, None)], params, state)
    assert again is state
    assert state.divisions["I1"].last_fit == later
    cautious, _ = mf.step(history, upcoming, {**params, "z_score": 1e6})
    assert cautious[0].bets == ()
