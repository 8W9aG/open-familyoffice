"""Tests for open_familyoffice.strategies.football.football_flb_calibration_pinnacle_england."""

from __future__ import annotations

import math
from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football import football_flb_calibration_pinnacle_england as pin
from open_familyoffice.strategies.football.calibration import football_flb_calibration as flb
from open_familyoffice.strategies.football.calibration import (
    football_flb_calibration_margin_free as mf,
)
from open_familyoffice.strategies.football.pricing.football_favourites_pinnacle_value import (
    PINNACLE_STALE_FROM,
)
from open_familyoffice.units import Strategy

DAY = date(2024, 1, 6)


def _match(
    division: str = "E0",
    day: date = DAY,
    goals: tuple[int, int] | None = (1, 0),
    prices: tuple[float, float, float] = (2.0, 3.5, 4.0),
    home: str = "A",
    other: dict[str, float] | None = None,
) -> betting.Match:
    """A match with Pinnacle's pre-match prices, and any other prices in ``other``."""
    odds = {"PS.pre.H": prices[0], "PS.pre.D": prices[1], "PS.pre.A": prices[2]}
    odds.update(other or {})
    hg, ag = goals if goals is not None else (None, None)
    return betting.Match(division, "2324", day, home, "B", hg, ag, odds)


def test_the_unit_id_loads_the_pinnacle_step() -> None:
    unit = Strategy(
        "football-flb-calibration-pinnacle-england",
        "Calibration at Pinnacle's price in England",
        "The margin-free rule on Pinnacle's prices in E0, E1, E2 and E3.",
        "quarterly",
        "prelive",
        ("E0", "E1", "E2", "E3"),
        (),
        {},
        benchmark="cash",
    )
    assert betting.step_for(unit) is pin.step


def test_pinnacle_three_takes_only_pinnacles_prices() -> None:
    better = {"B365.pre.H": 2.5, "B365.pre.D": 4.0, "B365.pre.A": 5.0}
    assert pin.pinnacle_three(_match(other=better)) == (("PS", 2.0), ("PS", 3.5), ("PS", 4.0))
    other_only = betting.Match("E0", "2324", DAY, "A", "B", 1, 0, better)
    assert pin.pinnacle_three(other_only) is None


def test_state_reads_pinnacle_pairs_once_and_skips_unpriced_or_unplayed() -> None:
    played = _match(prices=(2.0, 4.0, 4.0), other={"B365.pre.H": 3.0})
    away = _match(goals=(0, 2), home="C")
    unplayed = _match(goals=None, home="D")
    soft_only = {"B365.pre.H": 2.0, "B365.pre.D": 4.0, "B365.pre.A": 4.0}
    unpriced = betting.Match("E1", "2324", DAY, "E", "F", 1, 0, soft_only)
    state = pin.State()
    state.read([unplayed, played, away, unpriced])
    pairs = state.divisions["E0"].pairs
    assert len(pairs) == 2
    assert pairs[0] == pytest.approx((0.5, 1.0, 0.25, 0.0))
    assert pairs[1][1] == 0.0
    assert pairs[1][3] == 1.0
    assert "E1" not in state.divisions
    assert state.seen == 4
    state.read([unplayed, played, away, unpriced])
    assert len(pairs) == 2


def test_forecast_bets_at_pinnacles_price_when_the_lower_edge_clears_it() -> None:
    # Booksum 1: q equals p, so a curve above zero at q gives a bet on that side.
    better = {"B365.pre.H": 2.5, "B365.pre.D": 4.0, "B365.pre.A": 5.0}
    fixture = _match(goals=None, prices=(2.0, 4.0, 4.0), other=better)
    up = flb.Curve(0.02, 0.0, 0.0, 0.0, 0.0)
    fc = pin.forecast(fixture, up, 1.96)
    assert fc is not None
    assert fc.match_key == fixture.key
    assert fc.bets == (betting.Bet(0, 1.0, "PS", 2.0), betting.Bet(2, 1.0, "PS", 4.0))
    home, draw, away = 0.52, 1 - 0.52 - 0.27, 0.27
    assert fc.probs == pytest.approx((home, draw, away))
    # The slope moves the edge with q: positive at the favourite, negative at the longshot.
    tilted = pin.forecast(fixture, flb.Curve(-0.1, 0.3, 0.0, 0.0, 0.0), 1.96)
    assert tilted is not None
    assert tilted.bets == (betting.Bet(0, 1.0, "PS", 2.0),)
    th, ta = 0.5 - 0.1 + 0.3 * 0.5, 0.25 - 0.1 + 0.3 * 0.25
    assert tilted.probs == pytest.approx((th, 1 - th - ta, ta))
    # A curve at zero gives no bet: the lower edge must be above the price.
    flat = pin.forecast(fixture, flb.Curve(0.0, 0.0, 0.0, 0.0, 0.0), 1.96)
    assert flat is not None
    assert flat.bets == ()
    # The band's width counts, through every term of the variance.
    wide = pin.forecast(fixture, flb.Curve(0.02, 0.0, 0.011**2, 0.0, 0.0), 1.96)
    assert wide is not None
    assert wide.bets == ()
    edge_var = 0.001 + 2 * 0.5 * 0.0005 + 0.25 * 0.002
    curve = flb.Curve(0.02, 0.0, 0.001, 0.0005, 0.002)
    z = 0.02 / math.sqrt(edge_var)
    assert pin.forecast(fixture, curve, z * 0.99).bets[0].outcome == 0  # type: ignore[union-attr]
    assert pin.forecast(fixture, curve, z * 1.01).bets[0].outcome == 2  # type: ignore[union-attr]
    soft = betting.Match("E0", "2324", DAY, "A", "B", None, None, better)
    assert pin.forecast(soft, up, 1.96) is None


def test_forecast_uses_pinnacles_margin_to_decide_the_bet() -> None:
    # With a margin, q is above p, so a flat curve bets only where q beats the price.
    margin = _match(goals=None, prices=(2.0, 3.0, 4.0))
    fc = pin.forecast(margin, flb.Curve(0.0, 0.0, 0.0, 0.0, 0.0), 1.96)
    assert fc is not None
    assert fc.bets == ()


def test_forecast_places_no_bet_once_pinnacles_odds_are_stale() -> None:
    up = flb.Curve(0.02, 0.0, 0.0, 0.0, 0.0)
    stale_day = PINNACLE_STALE_FROM
    last = pin.forecast(_match(goals=None, day=stale_day - timedelta(days=1)), up, 1.96)
    assert last is not None
    assert last.bets != ()
    stale = pin.forecast(_match(goals=None, day=stale_day), up, 1.96)
    assert stale is not None
    assert stale.bets == ()
    assert stale.probs == pytest.approx(last.probs)


def test_forecast_clips_extreme_probabilities() -> None:
    fixture = _match(goals=None, prices=(30.0, 15.0, 1.05))
    prices = pin.pinnacle_three(fixture)
    assert prices is not None
    qh, qa = mf.margin_free(prices)
    floor = flb.PROB_FLOOR
    high = pin.forecast(fixture, flb.Curve(0.5, 0.0, 0.0, 0.0, 0.0), 1.96)
    assert high is not None
    total = qh + 0.5 + floor + (1.0 - floor)
    assert high.probs == pytest.approx(((qh + 0.5) / total, floor / total, (1 - floor) / total))
    short = _match(goals=None, prices=(1.05, 15.0, 30.0))
    top = pin.forecast(short, flb.Curve(0.5, 0.0, 0.0, 0.0, 0.0), 1.96)
    assert top is not None
    short_prices = pin.pinnacle_three(short)
    assert short_prices is not None
    sq = mf.margin_free(short_prices)[1]
    total = (1 - floor) + floor + sq + 0.5
    assert top.probs == pytest.approx(((1 - floor) / total, floor / total, (sq + 0.5) / total))
    low = pin.forecast(fixture, flb.Curve(-0.5, 0.0, 0.0, 0.0, 0.0), 1.96)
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
    history = _history("E0", 40, True, DAY - timedelta(days=200))
    upcoming = [_match("E0", DAY, None, (2.0, 4.0, 2.5)), _match("E2", DAY, None, home="C")]
    params = {"min_matches": 40, "refit_days": 90, "z_score": 1.96}
    forecasts, state = pin.step(history, upcoming, params)
    assert [fc.match_key[1] for fc in forecasts] == ["A"]
    assert forecasts[0].bets == (betting.Bet(0, 1.0, "PS", 2.0),)
    assert state.divisions["E0"].curve == flb.fit_curve(state.divisions["E0"].pairs)
    assert state.seen == 40
    losing = _history("E0", 40, False, DAY - timedelta(days=200))
    lost, _ = pin.step(losing, upcoming, params)
    assert all(bet.outcome != 0 for bet in lost[0].bets)


def test_step_defaults_wait_for_a_thousand_matches(monkeypatch: pytest.MonkeyPatch) -> None:
    from open_familyoffice.strategies.football.calibration import (
        football_flb_calibration_by_division as div,
    )

    sizes: list[int] = []

    def fake_fit(pairs: list[flb.PairObs]) -> None:
        sizes.append(len(pairs))

    monkeypatch.setattr(div, "fit_curve", fake_fit)
    one = _match("E0", DAY - timedelta(days=1))
    assert pin.step([one] * 999, [_match("E0", DAY, None)], {})[0] == []
    assert sizes == []
    assert pin.step([one] * 1000, [_match("E0", DAY, None)], {})[0] == []
    assert sizes == [1000]
    assert pin.step([], [], {})[0] == []


def test_step_reads_refit_days_and_z_score_from_params() -> None:
    history = _history("E0", 40, True, DAY - timedelta(days=200))
    upcoming = [_match("E0", DAY, None, (2.0, 4.0, 2.5))]
    params = {"min_matches": 40, "refit_days": 1, "z_score": 1.96}
    _, state = pin.step(history, upcoming, params)
    later = DAY + timedelta(days=1)
    _, again = pin.step(history, [_match("E0", later, None)], params, state)
    assert again is state
    assert state.divisions["E0"].last_fit == later
    cautious, _ = pin.step(history, upcoming, {**params, "z_score": 1e6})
    assert cautious[0].bets == ()
