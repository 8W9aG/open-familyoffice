"""Tests for the strategy module football_flb_calibration_by_division."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.calibration import football_flb_calibration as flb
from open_familyoffice.strategies.football.calibration import (
    football_flb_calibration_by_division as div,
)

DAY = date(2024, 1, 6)


def _match(
    division: str = "E0",
    day: date = DAY,
    goals: tuple[int, int] | None = (1, 0),
    books: dict[str, tuple[float, float, float]] | None = None,
    home: str = "A",
) -> betting.Match:
    """A match with the given pre-match prices for each bookmaker."""
    prices = {"B365": (2.0, 3.5, 4.0)} if books is None else books
    odds = {
        f"{book}.pre.{side}": price
        for book, quote in prices.items()
        for side, price in zip("HDA", quote, strict=True)
    }
    hg, ag = goals if goals is not None else (None, None)
    return betting.Match(division, "2324", day, home, "B", hg, ag, odds)


def _curve(alpha: float, beta: float = 0.0, var: float = 0.0) -> flb.Curve:
    """A curve with a constant variance on the intercept only."""
    return flb.Curve(alpha, beta, var, 0.0, 0.0)


def test_best_prices_takes_each_side_from_the_best_individual_bookmaker() -> None:
    match = _match(
        books={
            "B365": (2.0, 3.5, 4.2),
            "WH": (2.1, 3.4, 4.0),
            "Max": (2.5, 3.6, 4.5),
            "Avg": (2.4, 3.5, 4.4),
            "BFE": (2.6, 3.6, 4.6),
        }
    )
    assert div.best_prices(match) == (("WH", 2.1), ("B365", 4.2))


def test_best_prices_needs_one_individual_bookmaker_with_three_prices() -> None:
    assert div.best_prices(_match(books={"Max": (2.0, 3.5, 4.0)})) is None
    partial = betting.Match(
        "E0", "2324", DAY, "A", "B", 1, 0, {"B365.pre.H": 2.0, "B365.pre.A": 4.0}
    )
    assert div.best_prices(partial) is None


def test_state_reads_completed_priced_matches_into_their_division_once() -> None:
    history = [
        _match("E0", goals=(2, 0)),
        _match("E1", goals=(0, 1), books={"PS": (2.5, 3.2, 3.0)}),
        _match("E0", goals=None),
        _match("E0", books={"Max": (2.0, 3.5, 4.0)}),
        _match("E0", goals=(1, 1)),
    ]
    state = div.State()
    state.read(history[:2])
    assert state.seen == 2
    state.read(history)
    assert state.seen == 5
    assert state.divisions["E0"].pairs == [(0.5, 1.0, 0.25, 0.0), (0.5, 0.0, 0.25, 0.0)]
    assert state.divisions["E1"].pairs == [(0.4, 0.0, 1.0 / 3.0, 1.0)]


def test_division_refit_waits_for_enough_matches_then_refits_on_its_cadence(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fits: list[int] = []

    def fake_fit(pairs: list[flb.PairObs]) -> flb.Curve:
        fits.append(len(pairs))
        return _curve(float(len(pairs)))

    monkeypatch.setattr(div, "fit_curve", fake_fit)
    division = div.Division(pairs=[(0.5, 1.0, 0.25, 0.0)])
    assert division.refit(DAY, min_matches=2, refit_days=90) is None
    assert fits == []
    division.pairs.append((0.5, 0.0, 0.25, 1.0))
    assert division.refit(DAY, 2, 90) == _curve(2.0)
    assert division.last_fit == DAY
    division.pairs.append((0.4, 1.0, 0.3, 0.0))
    assert division.refit(DAY + timedelta(days=89), 2, 90) == _curve(2.0)
    assert division.refit(DAY + timedelta(days=90), 2, 90) == _curve(3.0)
    assert division.last_fit == DAY + timedelta(days=90)
    assert fits == [2, 3]


def test_division_refit_keeps_a_singular_fit_as_none() -> None:
    division = div.Division(pairs=[(0.5, 1.0, 0.5, 0.0)] * 3)
    assert division.refit(DAY, 3, 90) is None
    assert division.last_fit == DAY


def test_forecast_bets_a_side_only_when_the_lower_edge_is_above_zero() -> None:
    match = _match(books={"B365": (2.0, 3.5, 4.0), "WH": (1.9, 3.4, 5.0)})
    # The edge alpha + beta * p is 0.06 - 0.2 * p: 0.02 at p = 0.2 and -0.04 at p = 0.5.
    fc = div.forecast(match, _curve(0.06, -0.2), z_score=1.96)
    assert fc is not None
    assert fc.match_key == match.key
    assert fc.bets == (betting.Bet(2, 1.0, "WH", 5.0),)
    ch, ca = 0.5 + 0.06 - 0.1, 0.2 + 0.06 - 0.04
    cd = 1.0 - ch - ca
    assert fc.probs == pytest.approx((ch, cd, ca))
    assert sum(fc.probs) == pytest.approx(1.0)


def test_forecast_band_uses_the_full_variance_and_the_z_score() -> None:
    match = _match(books={"B365": (2.0, 3.5, 4.0)})
    # At p = 0.5: variance 0.0001 + 2 * 0.5 * 0.0001 + 0.25 * 0.0004 = 0.0003.
    curve = flb.Curve(0.03, 0.0, 0.0001, 0.0001, 0.0004)
    se = 0.0003**0.5
    assert div.forecast(match, curve, z_score=0.03 / se - 0.01).bets[0] == betting.Bet(
        0, 1.0, "B365", 2.0
    )
    no_home = div.forecast(match, curve, z_score=0.03 / se + 0.01)
    assert all(bet.outcome != 0 for bet in no_home.bets)


def test_forecast_clips_probabilities_and_floors_negative_variance() -> None:
    match = _match(books={"B365": (1.05, 15.0, 30.0)})
    fc = div.forecast(match, flb.Curve(0.5, 0.0, -1.0, 0.0, 0.0), z_score=1.96)
    assert fc is not None
    assert [b.outcome for b in fc.bets] == [0, 2]
    ch, ca = 1.0 - flb.PROB_FLOOR, 1.0 / 30.0 + 0.5
    cd = flb.PROB_FLOOR
    total = ch + cd + ca
    assert fc.probs == pytest.approx((ch / total, cd / total, ca / total))
    low = div.forecast(match, _curve(-0.5), z_score=0.0)
    ch, ca = 1.0 / 1.05 - 0.5, flb.PROB_FLOOR
    assert low.probs == pytest.approx((ch, 1.0 - ch - ca, ca))
    assert low.bets == ()


def test_forecast_is_none_without_individual_prices() -> None:
    assert div.forecast(_match(books={"Max": (2.0, 3.5, 4.0)}), _curve(0.1), 1.96) is None


def test_step_fits_each_division_on_its_own_matches() -> None:
    # E0's favourites always win, so its curve is above zero at the home price; E1's never do.
    history = []
    for i in range(40):
        day = DAY - timedelta(days=200 - i)
        p = 0.4 + 0.01 * (i % 20)
        history.append(_match("E0", day, (1, 0), {"B365": (1.0 / p, 4.0, 1.0 / (0.9 - p))}))
        history.append(_match("E1", day, (0, 0), {"B365": (1.0 / p, 4.0, 1.0 / (0.9 - p))}))
    upcoming = [
        _match("E0", DAY, None, {"B365": (2.0, 4.0, 2.5)}),
        _match("E1", DAY, None, {"B365": (2.0, 4.0, 2.5)}, home="C"),
        _match("E2", DAY, None, {"B365": (2.0, 4.0, 2.5)}, home="D"),
        _match("E0", DAY, None, {"Max": (2.0, 4.0, 2.5)}, home="E"),
    ]
    params = {"min_matches": 40, "refit_days": 90, "z_score": 1.96}
    forecasts, state = div.step(history, upcoming, params)
    assert [fc.match_key[1] for fc in forecasts] == ["A", "C"]
    assert forecasts[0].bets == (betting.Bet(0, 1.0, "B365", 2.0),)
    assert forecasts[1].bets == ()
    assert state.seen == 80
    again, same = div.step(history, upcoming, params, state)
    assert same is state
    assert [fc.match_key for fc in again] == [fc.match_key for fc in forecasts]


def test_step_defaults_wait_for_a_thousand_matches() -> None:
    history = [_match("E0", DAY - timedelta(days=1), (1, 0))] * 999
    forecasts, state = div.step(history, [_match("E0", DAY, None)], {})
    assert forecasts == []
    assert state.divisions["E0"].last_fit is None
    assert div.step([], [], {})[0] == []


def test_step_reads_refit_days_and_z_score_from_params() -> None:
    history = []
    for i in range(40):
        p = 0.4 + 0.01 * (i % 20)
        day = DAY - timedelta(days=200 - i)
        history.append(_match("E0", day, (1, 0), {"B365": (1.0 / p, 4.0, 1.0 / (0.9 - p))}))
    upcoming = [_match("E0", DAY, None, {"B365": (2.0, 4.0, 2.5)})]
    params = {"min_matches": 40, "refit_days": 1, "z_score": 1.96}
    _, state = div.step(history, upcoming, params)
    assert state.divisions["E0"].last_fit == DAY
    later = DAY + timedelta(days=1)
    _, state = div.step(history, [_match("E0", later, None)], params, state)
    assert state.divisions["E0"].last_fit == later
    cautious, _ = div.step(history, upcoming, {"min_matches": 40, "z_score": 1e6})
    assert cautious[0].bets == ()


def test_forecast_clips_the_away_probability_below_one() -> None:
    match = _match(books={"B365": (30.0, 15.0, 1.05)})
    fc = div.forecast(match, _curve(0.5), z_score=1.96)
    ch, ca, cd = 1.0 / 30.0 + 0.5, 1.0 - flb.PROB_FLOOR, flb.PROB_FLOOR
    total = ch + cd + ca
    assert fc.probs == pytest.approx((ch / total, cd / total, ca / total), rel=1e-9)
