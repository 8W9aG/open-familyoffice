"""Tests for the football_flb_calibration_pinnacle_second_best betting rule."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.calibration import football_flb_calibration as flb
from open_familyoffice.strategies.football.calibration import (
    football_flb_calibration_margin_free as mf,
)
from open_familyoffice.strategies.football.calibration import (
    football_flb_calibration_pinnacle_second_best as sb,
)
from open_familyoffice.strategies.football.pricing.football_favourites_pinnacle_value import (
    PINNACLE_STALE_FROM,
)
from open_familyoffice.units import Strategy

DAY = date(2024, 1, 6)
PIN = {"PS.pre.H": 2.0, "PS.pre.D": 4.0, "PS.pre.A": 4.0}  # booksum 1, so q equals p


def _three(book: str, home: float, draw: float, away: float) -> dict[str, float]:
    """One bookmaker's three pre-match prices."""
    return {f"{book}.pre.H": home, f"{book}.pre.D": draw, f"{book}.pre.A": away}


def _match(
    odds: dict[str, float],
    division: str = "E0",
    day: date = DAY,
    goals: tuple[int, int] | None = None,
) -> betting.Match:
    """A match with the given pre-match prices."""
    hg, ag = goals if goals is not None else (None, None)
    return betting.Match(division, "2324", day, "A", "B", hg, ag, odds)


def test_the_unit_id_loads_the_second_best_step() -> None:
    unit = Strategy(
        "football-flb-calibration-pinnacle-second-best",
        "Calibration fitted at Pinnacle, bet at the second-best price",
        "The Pinnacle curve, bet at the second-best price in E0, E1, E2 and E3.",
        "quarterly",
        "prelive",
        ("E0", "E1", "E2", "E3"),
        (),
        {},
        benchmark="cash",
    )
    assert betting.step_for(unit) is sb.step


def test_second_best_takes_the_second_highest_full_quote() -> None:
    odds = {
        **PIN,
        **_three("B365", 2.2, 3.5, 3.6),
        **_three("WH", 2.1, 3.5, 3.8),
        "IW.pre.H": 9.0,  # no full quote: left out
        **_three("Max", 5.0, 5.0, 5.0),  # a summary: left out
    }
    m = _match(odds)
    assert sb.second_best(m, 0) == ("WH", 2.1)
    assert sb.second_best(m, 2) == ("WH", 3.8)
    tie = _match({**PIN, **_three("B365", 2.0, 3.5, 3.6)})
    assert sb.second_best(tie, 0)[1] == 2.0  # type: ignore[index]
    assert sb.second_best(_match(PIN), 0) is None
    assert sb.second_best(_match({}), 2) is None


def test_forecast_bets_at_the_second_best_price_when_the_lower_edge_clears_it() -> None:
    # Pinnacle's booksum is 1, so q is 0.5 at home and 0.25 away.
    odds = {**PIN, **_three("B365", 2.3, 3.5, 3.0), **_three("WH", 2.1, 3.5, 4.4)}
    fixture = _match(odds)
    up = flb.Curve(0.03, 0.0, 0.0, 0.0, 0.0)
    fc = sb.forecast(fixture, up, 1.96)
    assert fc is not None
    assert fc.match_key == fixture.key
    # Home: second-best 2.1 (WH), 1 / 2.1 = 0.476 < 0.53. Away: second-best 4.0 (PS),
    # 0.25 < 0.28.
    assert fc.bets == (betting.Bet(0, 1.0, "WH", 2.1), betting.Bet(2, 1.0, "PS", 4.0))
    assert fc.probs == pytest.approx((0.53, 1 - 0.53 - 0.28, 0.28))
    # A curve at zero bets only where the second-best price beats Pinnacle's fair price.
    flat = sb.forecast(fixture, flb.Curve(0.0, 0.0, 0.0, 0.0, 0.0), 1.96)
    assert flat is not None
    assert flat.bets == (betting.Bet(0, 1.0, "WH", 2.1),)
    # The band's width counts, through every term of the variance.
    wide = sb.forecast(fixture, flb.Curve(0.0, 0.0, 0.03**2, 0.0, 0.0), 1.96)
    assert wide is not None
    assert wide.bets == ()
    tilt = sb.forecast(fixture, flb.Curve(0.0, 0.0, 0.0, 0.01, 0.01), 1.0)
    assert tilt is not None
    assert tilt.bets == ()


def test_forecast_needs_pinnacle_and_two_bookmakers() -> None:
    up = flb.Curve(0.05, 0.0, 0.0, 0.0, 0.0)
    soft = _match({**_three("B365", 2.3, 3.5, 3.0), **_three("WH", 2.1, 3.5, 4.4)})
    assert sb.forecast(soft, up, 1.96) is None
    lone = sb.forecast(_match(PIN), up, 1.96)
    assert lone is not None
    assert lone.bets == ()


def test_forecast_places_no_bet_once_pinnacles_odds_are_stale() -> None:
    odds = {**PIN, **_three("B365", 2.3, 3.5, 4.4)}
    up = flb.Curve(0.03, 0.0, 0.0, 0.0, 0.0)
    last = sb.forecast(_match(odds, day=PINNACLE_STALE_FROM - timedelta(days=1)), up, 1.96)
    assert last is not None
    assert last.bets != ()
    stale = sb.forecast(_match(odds, day=PINNACLE_STALE_FROM), up, 1.96)
    assert stale is not None
    assert stale.bets == ()
    assert stale.probs == pytest.approx(last.probs)


def test_forecast_clips_extreme_probabilities() -> None:
    floor = flb.PROB_FLOOR
    fixture = _match({"PS.pre.H": 1.05, "PS.pre.D": 15.0, "PS.pre.A": 30.0})
    qh, qa = mf.margin_free((("PS", 1.05), ("PS", 15.0), ("PS", 30.0)))
    top = sb.forecast(fixture, flb.Curve(0.5, 0.0, 0.0, 0.0, 0.0), 1.96)
    assert top is not None
    total = (1 - floor) + floor + qa + 0.5
    assert top.probs == pytest.approx(((1 - floor) / total, floor / total, (qa + 0.5) / total))
    low = sb.forecast(fixture, flb.Curve(-0.9, 0.0, 0.0, 0.0, 0.0), 1.96)
    assert low is not None
    ch = qh - 0.9
    assert low.probs == pytest.approx((ch, 1.0 - ch - floor, floor))


def _history(n: int, home_wins: bool) -> list[betting.Match]:
    """``n`` matches with Pinnacle's home favourites, all won or all lost at home."""
    start = DAY - timedelta(days=200)
    out = []
    for i in range(n):
        p = 0.4 + 0.01 * (i % 20)
        goals = (1, 0) if home_wins else (0, 1)
        odds = {"PS.pre.H": 1.0 / p, "PS.pre.D": 4.0, "PS.pre.A": 1.0 / (0.9 - p)}
        out.append(_match(odds, day=start + timedelta(days=i), goals=goals))
    return out


def test_step_bets_the_favourite_that_history_says_wins() -> None:
    odds = {**PIN, **_three("B365", 2.0, 3.5, 3.0), **_three("WH", 1.9, 3.5, 3.0)}
    upcoming = [_match(odds), _match(odds, division="E2")]
    params = {"min_matches": 40, "refit_days": 90, "z_score": 1.96}
    forecasts, state = sb.step(_history(40, True), upcoming, params)
    assert len(forecasts) == 1  # E2 has no fit
    assert forecasts[0].bets == (betting.Bet(0, 1.0, "PS", 2.0),)  # PS ties B365 at 2.0
    assert state.seen == 40
    lost, _ = sb.step(_history(40, False), upcoming, params)
    assert all(bet.outcome != 0 for bet in lost[0].bets)
    cautious, _ = sb.step(_history(40, True), upcoming, {**params, "z_score": 1e6})
    assert cautious[0].bets == ()


def test_step_defaults_wait_for_a_thousand_matches() -> None:
    one = _match(PIN, day=DAY - timedelta(days=1), goals=(1, 0))
    assert sb.step([one] * 999, [_match(PIN)], {})[0] == []
    assert len(sb.step([one] * 1000, [_match(PIN)], {})[0]) == 1
    assert sb.step([], [], {})[0] == []


def test_step_reads_refit_days_from_params() -> None:
    params = {"min_matches": 40, "refit_days": 1, "z_score": 1.96}
    _, state = sb.step(_history(40, True), [_match(PIN)], params)
    later = DAY + timedelta(days=1)
    _, again = sb.step(_history(40, True), [_match(PIN, day=later)], params, state)
    assert again is state
    assert state.divisions["E0"].last_fit == later


def test_forecast_applies_the_slope_and_clips_the_away_side() -> None:
    fixture = _match(PIN)
    tilted = sb.forecast(fixture, flb.Curve(-0.1, 0.3, 0.0, 0.0, 0.0), 1.96)
    assert tilted is not None
    th, ta = 0.5 - 0.1 + 0.3 * 0.5, 0.25 - 0.1 + 0.3 * 0.25
    assert tilted.probs == pytest.approx((th, 1 - th - ta, ta))
    floor = flb.PROB_FLOOR
    away = _match({"PS.pre.H": 30.0, "PS.pre.D": 15.0, "PS.pre.A": 1.05})
    qh = mf.margin_free((("PS", 30.0), ("PS", 15.0), ("PS", 1.05)))[0]
    top = sb.forecast(away, flb.Curve(0.5, 0.0, 0.0, 0.0, 0.0), 1.96)
    assert top is not None
    total = qh + 0.5 + floor + (1 - floor)
    assert top.probs == pytest.approx(((qh + 0.5) / total, floor / total, (1 - floor) / total))
