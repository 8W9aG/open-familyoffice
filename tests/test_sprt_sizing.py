"""Unit tests for strictly causal SPRT sequential position sizing (#3039)."""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from typing import Any

import pytest

from open_familyoffice.rules.interpreter import interpret
from open_familyoffice.rules.spec import SpecError
from open_familyoffice.sizing.rules import check_sizing
from open_familyoffice.sizing.sprt import (
    LOWER,
    MIN_OBS,
    PRIOR_SCALE,
    UPPER,
    SPRTTracker,
    llr_from_stats,
    llr_series,
    scale_from_llr,
    scale_series,
)


def test_llr_series_is_strictly_causal() -> None:
    """Mutating period t's return must never change any scale or LLR at or before period t."""
    base = [0.002 if i % 2 == 0 else -0.0005 for i in range(60)]
    mutated = list(base)
    mutated[35] = -0.95  # huge shock at period 35

    llr_a = llr_series(base, annual_sharpe=0.5, per_year=252.0, min_obs=20)
    llr_b = llr_series(mutated, annual_sharpe=0.5, per_year=252.0, min_obs=20)
    assert llr_a[:36] == llr_b[:36]
    assert llr_a[36] != llr_b[36]

    for mode in ("smooth", "ramp", "stepped"):
        s_a = scale_series(base, annual_sharpe=0.5, per_year=252.0, mode=mode, min_obs=20)
        s_b = scale_series(mutated, annual_sharpe=0.5, per_year=252.0, mode=mode, min_obs=20)
        assert s_a[:36] == s_b[:36]


def test_llr_respects_min_obs_and_validation() -> None:
    """Before MIN_OBS, LLR is None; afterwards matches Wald's formula; invalid inputs raise."""
    rets = [0.01, -0.005, 0.008, -0.002, 0.006] * 6  # 30 obs
    llrs = llr_series(rets, annual_sharpe=1.0, per_year=252.0, min_obs=MIN_OBS)
    assert all(v is None for v in llrs[:MIN_OBS])
    assert llrs[MIN_OBS] is not None

    head = rets[:MIN_OBS]
    expected = llr_from_stats(
        MIN_OBS, sum(head), sum(x * x for x in head), annual_sharpe=1.0, per_year=252.0
    )
    assert math.isclose(llrs[MIN_OBS], expected, rel_tol=1e-12)

    # Non-zero variance where mean = total / n differs from total * n
    val_nonzero = llr_from_stats(10, 0.10, 0.002, annual_sharpe=0.5, per_year=252.0)
    expected_var = (0.002 - 10 * 0.01 * 0.01) / 9
    expected_val = (0.5 / math.sqrt(252.0)) * (
        0.10 / math.sqrt(expected_var) - 5.0 * (0.5 / math.sqrt(252.0))
    )
    assert math.isclose(val_nonzero, expected_val, rel_tol=1e-12)

    # Zero-variance series uses MIN_VAR floor cleanly
    flat_llr = llr_from_stats(10, 0.0, 0.0, annual_sharpe=0.5, per_year=252.0)
    assert math.isfinite(flat_llr) and flat_llr < 0.0

    # Non-finite returns in llr_series are ignored cleanly
    nan_llrs = llr_series([0.01, float("nan"), -0.005, 0.02], 0.5, 252.0, min_obs=2)
    assert nan_llrs[:3] == [None, None, None] and nan_llrs[3] is not None

    with pytest.raises(ValueError, match="at least 2"):
        llr_from_stats(1, 0.01, 0.0001, annual_sharpe=0.5, per_year=252.0)
    with pytest.raises(ValueError, match="annual_sharpe"):
        llr_from_stats(5, 0.01, 0.001, annual_sharpe=0.0, per_year=252.0)
    with pytest.raises(ValueError, match="per_year"):
        llr_from_stats(5, 0.01, 0.001, annual_sharpe=0.5, per_year=0.0)


def test_scale_mappings_bounds_and_absorbing_stepped() -> None:
    """All three mappings stay in [0, 1] and stepped holds its decision after boundary crossing."""
    assert math.isclose(scale_from_llr(0.0, "smooth"), 0.5)
    assert scale_from_llr(1000.0, "smooth") == pytest.approx(1.0)
    assert scale_from_llr(-1000.0, "smooth") == pytest.approx(0.0)
    assert scale_from_llr(LOWER, "ramp") == pytest.approx(0.0)
    assert scale_from_llr(UPPER, "ramp") == pytest.approx(1.0)
    mid = (LOWER + UPPER) / 2.0
    assert scale_from_llr(mid, "ramp") == pytest.approx(0.5)
    assert scale_from_llr(None, "smooth") == PRIOR_SCALE
    assert scale_from_llr(float("nan"), "smooth") == PRIOR_SCALE
    assert scale_from_llr(None, "stepped") == PRIOR_SCALE
    assert scale_from_llr(UPPER, "stepped") == 1.0
    assert scale_from_llr(LOWER, "stepped") == 0.0
    assert scale_from_llr(0.0, "stepped", crossed=1) == 1.0
    assert scale_from_llr(0.0, "stepped", crossed=-1) == 0.0

    with pytest.raises(ValueError, match="mode"):
        scale_from_llr(0.0, "invalid")
    with pytest.raises(ValueError, match="lower"):
        scale_from_llr(0.0, "ramp", lower=1.0, upper=1.0)

    # Stepped shuts off permanently once LOWER is crossed
    decayed = [-0.02 + (0.001 if i % 2 == 0 else -0.001) for i in range(40)] + [0.05] * 40
    scales_down = scale_series(
        decayed, annual_sharpe=1.0, per_year=252.0, mode="stepped", min_obs=20
    )
    assert scales_down[0] == PRIOR_SCALE
    assert scales_down[-1] == 0.0

    # Stepped latches to 1.0 permanently once UPPER is crossed
    winning = [0.03 + (0.001 if i % 2 == 0 else -0.001) for i in range(40)] + [-0.05] * 40
    scales_up = scale_series(winning, annual_sharpe=1.0, per_year=252.0, mode="stepped", min_obs=20)
    assert scales_up[-1] == 1.0
    # Non-default prior is respected by scale_series
    scales_prior = scale_series(
        winning, annual_sharpe=1.0, per_year=252.0, mode="smooth", min_obs=20, prior=0.25
    )
    assert scales_prior[0] == pytest.approx(0.25)


def test_tracker_start_date_crossings_and_reset() -> None:
    """SPRTTracker ignores pre-start returns, latches stepped crossings, and resets cleanly."""
    tracker = SPRTTracker(annual_sharpe=1.0, mode="stepped", min_obs=5, start=date(2020, 1, 1))
    t0 = datetime(2019, 12, 20, tzinfo=UTC)
    for i in range(10):
        out = tracker.step({"A": 1.0}, {"A": 100.0 + i}, t0 + timedelta(days=i), per_year=252.0)
        assert out["A"] == pytest.approx(PRIOR_SCALE)
    assert tracker.n == 0 and tracker.last_llr is None

    # Strongly positive post-start returns cross UPPER and latch to 1.0
    t1 = datetime(2020, 1, 2, tzinfo=UTC)
    price = 110.0
    for i in range(30):
        price *= 1.03 if i % 2 == 0 else 1.02
        out = tracker.step({"A": 1.0}, {"A": price}, t1 + timedelta(days=i), per_year=252.0)
    assert tracker.crossed == 1
    assert out["A"] == pytest.approx(1.0)
    assert tracker.last_llr is not None and tracker.last_llr >= UPPER

    # Reset clears all state including crossed, total, sum_sq, last_llr
    out_reset = tracker.step({"A": 1.0}, {"A": 100.0}, t0, per_year=252.0)
    assert tracker.n == 0 and tracker.crossed == 0 and tracker.last_llr is None
    assert tracker.total == 0.0 and tracker.sum_sq == 0.0
    assert out_reset["A"] == pytest.approx(PRIOR_SCALE)

    # Strongly negative post-start returns cross LOWER and shut off to {}
    t2 = datetime(2020, 1, 2, tzinfo=UTC)
    price = 100.0
    for i in range(30):
        price *= 0.96 if i % 2 == 0 else 0.97
        out_dn = tracker.step({"A": 1.0}, {"A": price}, t2 + timedelta(days=i), per_year=252.0)
    assert tracker.crossed == -1
    assert out_dn == {}
    # Smooth tracker moves above PRIOR_SCALE after positive returns and reset clears last_llr
    smooth_t = SPRTTracker(annual_sharpe=1.0, mode="smooth", min_obs=5, start=date(2020, 1, 1))
    price = 100.0
    for i in range(15):
        price *= 1.02 if i % 2 == 0 else 1.01
        out_sm = smooth_t.step({"A": 1.0}, {"A": price}, t1 + timedelta(days=i), per_year=252.0)
    assert out_sm["A"] > PRIOR_SCALE
    smooth_t.reset()
    assert smooth_t.last_llr is None

    # Exact HELD boundary keeps the position open
    held_t = SPRTTracker(annual_sharpe=1.0, mode="smooth", min_obs=5, prior=1e-6)
    assert held_t.step({"A": 1.0}, {"A": 100.0}, t1, per_year=252.0)["A"] == pytest.approx(1e-6)

    # Validation and zero-price guard plus custom upper/prior propagation
    with pytest.raises(ValueError, match="^annual_sharpe must be positive$"):
        SPRTTracker(annual_sharpe=0.0)
    with pytest.raises(ValueError, match="mode"):
        SPRTTracker(annual_sharpe=0.5, mode="invalid")
    with pytest.raises(ValueError, match="min_obs"):
        SPRTTracker(annual_sharpe=0.5, min_obs=1)
    zero_p = SPRTTracker(annual_sharpe=1.0, mode="ramp", min_obs=2, upper=0.5, prior=0.25)
    zero_p.step({"A": 0.0}, {"A": 100.0}, t1, per_year=252.0)
    zero_p.step({"A": 1.0}, {"A": 100.0}, t1 + timedelta(days=1), per_year=252.0)
    zero_p.step({"A": 1.0}, {"A": 0.0}, t1 + timedelta(days=2), per_year=252.0)
    assert zero_p.n == 0
    assert zero_p.current_scale(252.0) == pytest.approx(0.25)
    zero_p.n, zero_p.total, zero_p.sum_sq = 10, 0.05, 0.0005
    assert zero_p.current_scale(252.0) == pytest.approx(1.0)
    step_prior = SPRTTracker(annual_sharpe=1.0, mode="stepped", min_obs=2, prior=0.25)
    step_prior.n, step_prior.total, step_prior.sum_sq = 5, 0.001, 0.001
    assert step_prior.current_scale(252.0) == pytest.approx(0.25)


def test_sizing_rules_validate_sprt_fields() -> None:
    """check_sizing accepts valid SPRT parameters and rejects invalid combinations."""
    params = {"sprt_sr": 0.5, "min_obs": 20}
    sizing = {
        "weights": "equal",
        "side": "sign",
        "sprt_sharpe": "sprt_sr",
        "sprt_mode": "smooth",
        "sprt_min_obs": "min_obs",
        "sprt_start": "2020-01-01",
    }
    check_sizing(sizing, params, SpecError)

    with pytest.raises(SpecError, match="require sprt_sharpe"):
        check_sizing({"weights": "equal", "side": "sign", "sprt_mode": "smooth"}, params, SpecError)
    with pytest.raises(SpecError, match="require sprt_sharpe"):
        check_sizing(
            {"weights": "equal", "side": "sign", "sprt_min_obs": "min_obs"}, params, SpecError
        )
    with pytest.raises(SpecError, match="sprt_mode"):
        check_sizing(
            {"weights": "equal", "side": "sign", "sprt_sharpe": "sprt_sr", "sprt_mode": "bad"},
            params,
            SpecError,
        )
    with pytest.raises(SpecError, match="must be positive"):
        check_sizing(
            {"weights": "equal", "side": "sign", "sprt_sharpe": "bad_sr"},
            {"bad_sr": 0.0},
            SpecError,
        )
    with pytest.raises(SpecError, match="integer >= 2"):
        check_sizing(
            {"weights": "equal", "side": "sign", "sprt_sharpe": "sprt_sr", "sprt_min_obs": "bad"},
            {"sprt_sr": 0.5, "bad": 1},
            SpecError,
        )
    with pytest.raises(SpecError, match="invalid ISO date"):
        check_sizing(
            {
                "weights": "equal",
                "side": "sign",
                "sprt_sharpe": "sprt_sr",
                "sprt_start": "not-a-date",
            },
            params,
            SpecError,
        )


@dataclass
class _Bar:
    time: str
    values: dict[str, float]


class _FakeFeed:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars

    def ticker(self, _ticker: str) -> list[_Bar]:
        return self._bars


def test_interpret_applies_causal_sprt_sizing() -> None:
    """interpret() wires SPRTTracker cleanly and scales weights causally over time."""
    rule: dict[str, Any] = {
        "score": {"value": {"name": "one"}},
        "sizing": {
            "weights": "equal",
            "side": "sign",
            "sprt_sharpe": "sr",
            "sprt_mode": "stepped",
            "sprt_min_obs": "min_obs",
            "sprt_start": "2020-01-01",
        },
    }
    fn = interpret(rule, ["A"], {"one": 1.0, "sr": 1.0, "min_obs": 5})
    # Empty feed returns {} safely (hits empty-ticker fallback)
    assert fn(_FakeFeed([]), datetime(2019, 12, 1, tzinfo=UTC)) == {}  # type: ignore[arg-type]

    # Pre-start dropping days must NOT trigger shutoff before sprt_start
    t_pre = datetime(2019, 12, 10, tzinfo=UTC)
    bars: list[_Bar] = []
    price = 100.0
    for i in range(20):
        now = t_pre + timedelta(days=i)
        price *= 0.95 if i % 2 == 0 else 0.96
        bars.append(_Bar(now.isoformat(), {"Close": price}))
        pre_out = fn(_FakeFeed(list(bars)), now)  # type: ignore[arg-type]
        assert pre_out["A"] == pytest.approx(PRIOR_SCALE)

    # A previously held ticker that has no Close bar at the next tick is skipped cleanly
    no_close_t = t_pre + timedelta(days=21)
    assert fn(_FakeFeed([]), no_close_t) == {}  # type: ignore[arg-type]

    t0 = datetime(2020, 1, 2, tzinfo=UTC)
    last_out: dict[str, float] = {}
    for i in range(30):
        now = t0 + timedelta(days=i)
        price *= 0.96 if i % 2 == 0 else 0.97
        bars.append(_Bar(now.isoformat(), {"Close": price}))
        last_out = fn(_FakeFeed(list(bars)), now)  # type: ignore[arg-type]
    assert last_out == {}
