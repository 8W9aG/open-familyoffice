"""Unit tests for strictly causal SPRT sequential position sizing (#3039)."""

from __future__ import annotations

import math
from datetime import UTC, date, datetime, timedelta

import pytest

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
from open_familyoffice.spec import SpecError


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


def test_llr_respects_min_obs_and_formula() -> None:
    """Before MIN_OBS, LLR is None and scale is PRIOR_SCALE; afterwards matches Wald's formula."""
    rets = [0.01, -0.005, 0.008, -0.002, 0.006] * 6  # 30 obs
    llrs = llr_series(rets, annual_sharpe=1.0, per_year=252.0, min_obs=MIN_OBS)
    assert all(v is None for v in llrs[:MIN_OBS])
    assert llrs[MIN_OBS] is not None

    # Check exact formula at index MIN_OBS using only rets[:MIN_OBS]
    head = rets[:MIN_OBS]
    total = sum(head)
    sum_sq = sum(x * x for x in head)
    expected = llr_from_stats(MIN_OBS, total, sum_sq, annual_sharpe=1.0, per_year=252.0)
    assert math.isclose(llrs[MIN_OBS], expected, rel_tol=1e-12)


def test_scale_mappings_bounds_and_absorbing_stepped() -> None:
    """All three mappings stay in [0, 1] and stepped holds its decision after boundary crossing."""
    assert math.isclose(scale_from_llr(0.0, "smooth"), 0.5)
    assert scale_from_llr(1000.0, "smooth") == pytest.approx(1.0)
    assert scale_from_llr(-1000.0, "smooth") == pytest.approx(0.0)
    assert scale_from_llr(LOWER, "ramp") == pytest.approx(0.0)
    assert scale_from_llr(UPPER, "ramp") == pytest.approx(1.0)
    assert scale_from_llr(None, "smooth") == PRIOR_SCALE

    # Stepped shuts off permanently once LOWER is crossed even if later returns are positive.
    decayed = [-0.02 + (0.001 if i % 2 == 0 else -0.001) for i in range(40)] + [0.05] * 40
    scales = scale_series(decayed, annual_sharpe=1.0, per_year=252.0, mode="stepped", min_obs=20)
    assert scales[0] == PRIOR_SCALE
    assert scales[-1] == 0.0


def test_tracker_start_date_and_reset() -> None:
    """SPRTTracker ignores pre-start returns and resets cleanly when re-run from an earlier time."""
    tracker = SPRTTracker(
        annual_sharpe=1.0,
        mode="smooth",
        min_obs=5,
        start=date(2020, 1, 1),
    )
    t0 = datetime(2019, 12, 20, tzinfo=UTC)
    # 10 pre-start days should NOT increment n
    for i in range(10):
        out = tracker.step({"A": 1.0}, {"A": 100.0 + i}, t0 + timedelta(days=i), per_year=252.0)
        assert out["A"] == pytest.approx(PRIOR_SCALE)
    assert tracker.n == 0

    # Post-start days accumulate strictly after 2020-01-01
    t1 = datetime(2020, 1, 2, tzinfo=UTC)
    for i in range(10):
        price = 110.0 * (1.01**i)
        out = tracker.step({"A": 1.0}, {"A": price}, t1 + timedelta(days=i), per_year=252.0)
        assert 0.0 <= out["A"] <= 1.0
    assert tracker.n >= 5
    assert tracker.last_llr is not None and tracker.last_llr > 0.0

    # Calling with an earlier timestamp resets state cleanly
    out_reset = tracker.step({"A": 1.0}, {"A": 100.0}, t0, per_year=252.0)
    assert tracker.n == 0
    assert out_reset["A"] == pytest.approx(PRIOR_SCALE)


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
