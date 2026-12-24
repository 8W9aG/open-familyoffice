"""Unit tests for the time-series momentum paper scripts (#652)."""

from __future__ import annotations

import math
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import tsmom_diagnostics as td  # noqa: E402
import tsmom_model as tm  # noqa: E402

from open_familyoffice.evaluation.harness import Run  # noqa: E402
from open_familyoffice.store.store import Bar  # noqa: E402


def _bars(prices: list[float], divs: list[float] | None = None) -> list[Bar]:
    t0 = datetime(2020, 1, 2, tzinfo=UTC)
    out = []
    for i, p in enumerate(prices):
        vals = {"Close": p}
        if divs and divs[i]:
            vals["Dividends"] = divs[i]
        out.append(Bar((t0 + timedelta(days=i)).isoformat(), vals))
    return out


def test_ewma_vol_matches_mop_formula_and_handles_short_series():
    assert math.isnan(tm.ewma_vol(np.zeros(10)))
    # Constant zero returns floor at VOL_FLOOR (0.01).
    assert tm.ewma_vol(np.zeros(100)) == pytest.approx(tm.VOL_FLOOR)
    # Alternating +-1% daily returns have daily std = 0.01 -> annualised = 0.01 * sqrt(261).
    alt = np.array([0.01 if i % 2 == 0 else -0.01 for i in range(400)], dtype=float)
    assert tm.ewma_vol(alt) == pytest.approx(0.01 * math.sqrt(tm.ANN_VOL_DAYS), rel=1e-2)


def test_incremental_returns_matches_full_recomputation_and_invalidates_on_split():
    bars = _bars([100.0, 102.0, 101.0, 105.0, 106.0], [0.0, 1.0, 0.0, 0.5, 0.0])
    cache: dict = {}
    d1_raw, _r1 = tm._incremental_returns(cache, "SPY", bars[:3])
    d1 = list(d1_raw)
    d2, r2 = tm._incremental_returns(cache, "SPY", bars)
    df, rf = tm.daily_total_returns(bars)
    assert d1 == df[:2]
    assert d2 == df
    assert np.allclose(r2, rf)
    # Simulate a retrospective split changing bar[0] close -> cache must rebuild cleanly.
    split_bars = _bars([50.0, 51.0, 50.5, 52.5, 53.0], [0.0, 0.5, 0.0, 0.25, 0.0])
    ds, rs = tm._incremental_returns(cache, "SPY", split_bars)
    assert ds == df
    assert np.allclose(rs, rf)


def test_signals_and_scaling_respect_rules_and_caps():
    up = np.full(300, 0.001)
    down = np.full(300, -0.001)
    assert math.isnan(tm._signal("tsmom12", up[:100]))
    assert tm._signal("tsmom12", up) == 1.0
    assert tm._signal("tsmom12", down) == -1.0
    assert tm._signal("longonly", down) == 0.0
    assert tm._signal("shortonly", up) == 0.0
    assert tm._signal("shortonly", down) == -1.0
    assert tm._signal("tsh", up) == 1.0
    assert tm._signal("tsh", down) == -1.0
    # 1/3/12 blend: positive 12m, negative 3m and 1m -> (1 - 1 - 1) / 3 = -1/3.
    mixed = np.concatenate([np.full(200, 0.005), np.full(63, -0.002)])
    assert tm._signal("blend1312", mixed) == pytest.approx(-1.0 / 3.0)
    scaled = tm._scale_weights({"SPY": 2.0, "TLT": -2.0}, cap=2.0)
    assert sum(abs(w) for w in scaled.values()) <= 2.0


def test_segregated_short_collateral_charges_extra_margin_and_short_haircut():
    # Long 1.5, Short -1.0 -> net = 0.5 (net_borr = 0), seg_borr = 0.5 -> extra margin on 0.5.
    run = Run(
        times=("2024-01-02T00:00:00+00:00",),
        returns=(0.01,),
        turnover=0.0,
        costs=0.0,
        trades=(),
        short=True,
        held=({"SPY": 1.5, "TLT": -1.0},),
        bills=(0.05 / 360.0,),
    )
    adj = td._segregated_returns(run, margin_spread=0.015, short_haircut=0.015)
    expected_drag = 0.5 * (0.015 / 360.0) + 1.0 * (0.015 / 360.0)
    assert adj[0] == pytest.approx(0.01 - expected_drag)


def test_top_drawdowns_finds_non_overlapping_worst_episodes():
    times = [f"2024-01-{i + 1:02d}T00:00:00+00:00" for i in range(8)]
    rets = [0.0, -0.10, -0.10, 0.30, 0.0, -0.20, 0.30, 0.0]
    dds = td._top_drawdowns(times, rets, count=2)
    assert len(dds) == 2
    assert dds[0][2] == pytest.approx(-0.20)
    assert dds[1][2] == pytest.approx(-0.19)
