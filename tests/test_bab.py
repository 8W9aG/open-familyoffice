"""Unit tests for the Betting Against Beta model core (scripts/bab_model.py, #588)."""

from __future__ import annotations

import importlib
import math
import random
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
bm = importlib.import_module("bab_model")

from open_familyoffice.evaluation.harness import Run, market  # noqa: E402


def _series(prices: list[float]) -> list[dict]:
    out = []
    for i, p in enumerate(prices):
        t = (datetime(2024, 1, 1, tzinfo=UTC) + timedelta(days=i)).isoformat()
        out.append({"time": t, "seen_at": t, "values": {"Close": p, "High": p, "Low": p}})
    return out


def test_dimson_betas_recovers_lagged_slopes_and_applies_shrinkage():
    rng = random.Random(42)
    n = 300
    mkt = np.array([rng.gauss(0.0, 0.01) for _ in range(n)], dtype=float)
    # Asset A has contemporaneous beta 0.4 + lag-1 beta 0.2 = 0.6; Asset B has beta 1.6.
    a = np.zeros(n)
    b = np.zeros(n)
    for i in range(1, n):
        a[i] = 0.4 * mkt[i] + 0.2 * mkt[i - 1]
        b[i] = 1.6 * mkt[i]
    spec = bm.BabSpec("test", window=252, min_days=200, lags=2, shrink=0.5)
    got = bm.dimson_betas({"A": a, "B": b}, mkt, n, spec)
    assert got["A"] == pytest.approx(0.5 * 0.6 + 0.5, abs=1e-6)
    assert got["B"] == pytest.approx(0.5 * 1.6 + 0.5, abs=1e-6)
    # Too few observations returns empty dict.
    assert bm.dimson_betas({"A": a}, mkt, 100, spec) == {}


def test_bab_weights_enforces_beta_neutrality_and_supports_all_modes():
    betas = {"L1": 0.5, "L2": 0.7, "H1": 1.3, "H2": 1.5}
    w_rank = bm.bab_weights(betas, "rank")
    # Ex-ante portfolio beta is 1 - 1 = 0.
    ex_ante_beta = sum(w * betas[t] for t, w in w_rank.items())
    assert ex_ante_beta == pytest.approx(0.0, abs=1e-12)
    assert w_rank["L1"] > w_rank["L2"] > 0
    assert w_rank["H2"] < w_rank["H1"] < 0
    # Unlevered mode scales gross exposure to 1 while keeping beta = 0.
    w_un = bm.bab_weights(betas, "unlevered")
    assert sum(abs(v) for v in w_un.values()) == pytest.approx(1.0)
    assert sum(v * betas[t] for t, v in w_un.items()) == pytest.approx(0.0, abs=1e-12)
    # Plain Novy-Marx & Velikov mode is 1:1 dollar-neutral with equal-weighted halves.
    w_plain = bm.bab_weights(betas, "plain")
    assert w_plain == {"L1": 0.25, "L2": 0.25, "H1": -0.25, "H2": -0.25}
    # Tied betas and single-asset universes handled cleanly.
    assert bm.bab_weights({"ONLY": 1.0}) == {}
    assert bm.bab_weights({"A": 1.0, "B": 1.0}) == {}


def test_segregated_returns_deducts_extra_margin_and_rebate_drag():
    t0 = datetime(2024, 1, 1, tzinfo=UTC)
    times = [t0 + timedelta(days=i) for i in range(4)]
    run = Run(
        times=tuple(t.isoformat() for t in times[1:]),
        returns=(0.01, 0.01, 0.01),
        turnover=0.0,
        costs=0.0,
        trades=(),
        short=True,
        held=({"L": 1.5, "H": -0.7},) * 3,
        bills=(0.0001, 0.0001, 0.0001),
    )
    # Netted borrowed = max(1.5 - 0.7 - 1, 0) = 0; segregated borrowed = 0.5.
    seg_50 = bm.segregated_returns(run, times, margin_spread=0.015, rebate_haircut=0.005)
    expected_drag = (0.5 * 0.015 + 0.7 * 0.005) / 360.0
    assert seg_50[0] == pytest.approx(0.01 - expected_drag)
    seg_zero = bm.segregated_returns(
        run, times, margin_spread=0.015, rebate_haircut=0.0, zero_rebate=True
    )
    expected_zero = 0.5 * 0.015 / 360.0 + 0.7 * 0.0001
    assert seg_zero[0] == pytest.approx(0.01 - expected_zero)


def test_compound_monthly_annual_stats_and_lookup_series():
    times = [
        "2024-01-02T00:00:00+00:00",
        "2024-01-03T00:00:00+00:00",
        "2024-02-01T00:00:00+00:00",
    ]
    comp = bm.compound_monthly(times, [0.1, 0.1, -0.05])
    assert comp == [("2024-01", pytest.approx(0.21)), ("2024-02", pytest.approx(-0.05))]
    st = bm.annual_stats([0.01, -0.005, 0.02, 0.005], [0.0] * 4, 1.0)
    assert st["cagr"] > 0 and st["max_drawdown"] < 0 and math.isfinite(st["t_stat_nw"])
    arr = bm.lookup_series(
        [date(2024, 1, 1), date(2024, 1, 3), date(2024, 1, 5)],
        [(date(2024, 1, 2), 15.0), (date(2024, 1, 4), 20.0)],
    )
    assert math.isnan(arr[0]) and arr[1] == 15.0 and arr[2] == 20.0
    m = market({"A": _series([100.0, 102.0, 101.0])}, datetime(2026, 1, 1, tzinfo=UTC))
    dates, rets = bm.daily_returns(m, ["A"])
    assert len(dates) == 2 and rets["A"][0] == pytest.approx(0.02)
