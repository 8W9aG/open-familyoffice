"""Tests for the Congress factor-model and paired block-bootstrap study (#1765)."""

from __future__ import annotations

import json
import math
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import congress_buys as cb  # noqa: E402
import congress_factors as cf  # noqa: E402
import congress_factors_run as run  # noqa: E402


def _days(n: int, start: date = date(2020, 1, 1)) -> list[str]:
    return [(start + timedelta(days=i)).isoformat() for i in range(n)]


def _event(
    ticker: str = "AAA",
    filed: str = "2020-01-05",
    member: str = "M1",
    owner: str = "self",
    side: str = "buy",
    amount: float = 8000.5,
    chamber: str = "house",
) -> cb.Event:
    return cb.Event(ticker, filed, member, owner, side, amount, chamber)


def test_block_weeks_and_pvalues() -> None:
    assert cf.block_weeks(20) == 4
    assert cf.block_weeks(60) == 12
    assert cf.block_weeks(120) == 24
    assert cf.block_weeks(1) == 1

    assert cf.two_sided(0.0, 1.0) == pytest.approx(1.0)
    assert cf.two_sided(1.96, 1.0) == pytest.approx(0.05, abs=1e-3)
    assert math.isnan(cf.two_sided(1.0, 0.0))
    assert math.isnan(cf.two_sided(1.0, math.nan))

    assert cf.one_sided(0.0, 1.0) == pytest.approx(0.5)
    assert cf.one_sided(1.64485, 1.0) == pytest.approx(0.05, abs=1e-3)
    assert math.isnan(cf.one_sided(1.0, 0.0))


def test_iso_week_grid_contiguous_across_53_week_year() -> None:
    # 2020 has 53 ISO weeks; the grid must include 2020-W53 before 2021-W01.
    grid = cf.iso_week_grid("2020-12-20", "2021-01-10")
    assert grid == ["2020-W51", "2020-W52", "2020-W53", "2021-W01"]


def test_calendar_returns_weights_and_cost_amortisation() -> None:
    days = _days(12)
    # AAA rises 1% per day, BBB rises 3% per day, SPY stays flat.
    series = {
        "SPY": dict.fromkeys(days, 100.0),
        "AAA": {d: 100.0 * (1.01**i) for i, d in enumerate(days)},
        "BBB": {d: 50.0 * (1.03**i) for i, d in enumerate(days)},
    }
    p = cb.panel(series)
    # Filed on day 0 -> enters at close of day 1 -> earns daily returns on days 2, 3, 4 (hold=3).
    evs = [
        _event(ticker="AAA", filed=days[0], member="M1", amount=10_000.0),
        _event(ticker="AAA", filed=days[0], member="M1", amount=10_000.0),
        _event(ticker="BBB", filed=days[0], member="M2", amount=30_000.0),
        _event(ticker="MISSING", filed=days[0], member="M3", amount=10_000.0),
    ]
    eq_days, eq_ret, eq_cnt = cf.calendar_returns(p, evs, hold=3, weight="equal", net=False)
    assert eq_days == [days[2], days[3], days[4]]
    assert list(eq_cnt) == [3, 3, 3]
    assert np.allclose(eq_ret, (0.01 + 0.01 + 0.03) / 3.0)

    # Amount weight: (10k*0.01 + 10k*0.01 + 30k*0.03) / 50k = 0.022.
    _, amt_ret, _ = cf.calendar_returns(p, evs, hold=3, weight="amount", net=False)
    assert np.allclose(amt_ret, (20_000 * 0.01 + 30_000 * 0.03) / 50_000)

    # Member weight: M1 (2 AAA trades -> 0.01) and M2 (1 BBB trade -> 0.03) count equally -> 0.02.
    _, mem_ret, mem_cnt = cf.calendar_returns(p, evs, hold=3, weight="member", net=False)
    assert np.allclose(mem_ret, 0.02)
    assert list(mem_cnt) == [3, 3, 3]

    # Net returns deduct amortised round-trip cost c_i / hold per active day.
    _, eq_net, _ = cf.calendar_returns(p, evs[:1], hold=3, weight="equal", net=True)
    expected_drag = float(cb.cost(series["AAA"][days[1]])) / 3.0
    assert np.allclose(eq_net, 0.01 - expected_drag)

    with pytest.raises(ValueError, match="no weight"):
        cf.calendar_returns(p, evs, hold=3, weight="bad")


def test_spread_series_aligns_only_shared_days() -> None:
    days, diff = cf.spread_series(
        ["2020-01-02", "2020-01-03", "2020-01-06"],
        np.array([0.02, 0.04, -0.01]),
        ["2020-01-03", "2020-01-06", "2020-01-07"],
        np.array([0.01, 0.02, 0.05]),
    )
    assert days == ["2020-01-03", "2020-01-06"]
    assert np.allclose(diff, [0.03, -0.03])


def test_factor_regression_recovers_exact_alpha_and_loadings() -> None:
    rng = np.random.default_rng(42)
    n = 150
    days = _days(n)
    raw = {name: rng.normal(0.0, 0.01, size=n) for name in cf.FACTOR_NAMES}
    rf_arr = np.full(n, 0.0001)
    true_alpha = 0.0004
    true_betas = {
        "Mkt-RF": 1.15,
        "SMB": -0.30,
        "HML": -0.45,
        "RMW": 0.25,
        "CMA": -0.10,
        "Mom": 0.20,
    }
    # Leave the last 5 days out of the factor maps to verify left_out counting.
    factors = {
        name: {days[i]: float(raw[name][i]) for i in range(n - 5)} for name in cf.FACTOR_NAMES
    }
    rf = {days[i]: float(rf_arr[i]) for i in range(n - 5)}
    y = rf_arr + true_alpha + sum(true_betas[name] * raw[name] for name in cf.FACTOR_NAMES)

    res = cf.factor_regression(days, y, factors, rf, hold=60)
    assert res["n_days"] == n - 5
    assert res["left_out"] == 5
    assert res["span"] == [days[0], days[n - 6]]
    assert res["r2"] == pytest.approx(1.0, abs=1e-10)
    assert res["alpha_daily"]["value"] == pytest.approx(true_alpha, abs=1e-10)
    assert res["alpha_annual"]["value"] == pytest.approx(true_alpha * 252, abs=1e-8)
    assert res["alpha_hold"]["value"] == pytest.approx(true_alpha * 60, abs=1e-8)
    for name, beta in true_betas.items():
        assert res["loadings"][name]["value"] == pytest.approx(beta, abs=1e-10)

    # Zero-cost spread mode (rf=None) does not subtract rf.
    spread_res = cf.factor_regression(days, y - rf_arr, factors, None, hold=20)
    assert spread_res["alpha_daily"]["value"] == pytest.approx(true_alpha, abs=1e-10)

    with pytest.raises(ValueError, match="aligned days"):
        cf.factor_regression(days[:5], y[:5], factors, rf, hold=20)


def test_overlap_difference_shared_week_covariance_and_blocks() -> None:
    # Build 60 weekly episodes where buys and sells share a large common weekly shock.
    rng = np.random.default_rng(7)
    n_weeks = 60
    days = _days(n_weeks * 7 + 30, start=date(2020, 1, 6))
    spy = dict.fromkeys(days, 100.0)
    series: dict[str, dict[str, float]] = {"SPY": spy}
    buys: list[cb.Event] = []
    sells: list[cb.Event] = []
    # Give each week its own buy and sell ticker so we can control their 5-day returns exactly.
    for w in range(n_weeks):
        filed_idx = w * 7
        entry_idx = filed_idx + 1
        exit_idx = entry_idx + 5
        common = float(rng.normal(0.0, 0.08))
        b_ret = common + 0.005 + float(rng.normal(0.0, 0.005))
        s_ret = common + float(rng.normal(0.0, 0.005))
        bt, st = f"B{w}", f"S{w}"
        series[bt] = {days[entry_idx]: 100.0, days[exit_idx]: 100.0 * (1.0 + b_ret)}
        series[st] = {days[entry_idx]: 100.0, days[exit_idx]: 100.0 * (1.0 + s_ret)}
        buys.append(_event(ticker=bt, filed=days[filed_idx], side="buy", member=f"M{w % 5}"))
        sells.append(_event(ticker=st, filed=days[filed_idx], side="sell", member=f"M{w % 5}"))

    p = cb.panel(series)
    ret = cb.Returns(p, hold=5, net=False)
    res1 = cf.overlap_difference(ret, buys, sells, "equal", block=1, reps=2000, seed=976)
    res2 = cf.overlap_difference(ret, buys, sells, "equal", block=1, reps=2000, seed=976)
    # Deterministic under fixed seed.
    assert res1 == res2
    # Point estimate matches mean_a - mean_b exactly.
    assert res1["mean"] == pytest.approx(res1["mean_a"] - res1["mean_b"])
    # Strong positive shared-week correlation cuts the paired SE far below independent-samples SE.
    assert res1["corr"] > 0.9
    assert res1["se"] < 0.25 * res1["indep_se"]

    with pytest.raises(ValueError, match="at least one priced event"):
        cf.overlap_difference(ret, [], sells, "equal", block=1, reps=100)


def test_build_rows_and_merge_results_preserve_existing(tmp_path: Path) -> None:
    rng = np.random.default_rng(123)
    n_days = 260
    days = _days(n_days, start=date(2020, 1, 1))
    # Create two priced stocks with modest daily variation.
    aaa = 100.0 * np.cumprod(1.0 + rng.normal(0.0005, 0.01, size=n_days))
    bbb = 50.0 * np.cumprod(1.0 + rng.normal(0.0003, 0.01, size=n_days))
    spy = 100.0 * np.cumprod(1.0 + rng.normal(0.0004, 0.008, size=n_days))
    p = cb.panel(
        {
            "SPY": dict(zip(days, spy, strict=True)),
            "AAA": dict(zip(days, aaa, strict=True)),
            "BBB": dict(zip(days, bbb, strict=True)),
        }
    )
    evs: list[cb.Event] = []
    for i in range(0, 120, 3):
        evs.append(
            _event(
                ticker="AAA",
                filed=days[i],
                member=f"H{i % 3}",
                owner="self" if i % 2 == 0 else "spouse",
                side="buy",
                chamber="house",
            )
        )
        evs.append(
            _event(
                ticker="BBB",
                filed=days[i],
                member=f"S{i % 2}",
                owner="self",
                side="buy",
                chamber="senate",
            )
        )
        evs.append(
            _event(
                ticker="BBB",
                filed=days[i],
                member=f"H{i % 3}",
                owner="self",
                side="sell",
                chamber="house",
            )
        )
    factors = {
        name: {d: float(v) for d, v in zip(days, rng.normal(0.0, 0.005, size=n_days), strict=True)}
        for name in cf.FACTOR_NAMES
    }
    rf = dict.fromkeys(days, 0.0001)

    orig_reps = cf.BOOTSTRAP_REPS
    cf.BOOTSTRAP_REPS = 100
    try:
        rows = run.build_rows(p, evs, factors, rf)
    finally:
        cf.BOOTSTRAP_REPS = orig_reps

    kinds = [r["kind"] for r in rows]
    assert kinds.count("factor-sample") == 1
    assert kinds.count("factor-benchmark") == 1
    assert kinds.count("factor-trial") == 9
    assert kinds.count("factor-chamber") == 6
    assert kinds.count("overlap-trial") == 9
    assert kinds.count("overlap-owner") == 1
    assert kinds.count("overlap-chamber") == 3

    out = tmp_path / "results.jsonl"
    out.write_text(
        json.dumps({"kind": "trial", "hold": 20})
        + "\n"
        + json.dumps({"kind": "factor-sample", "stale": True})
        + "\n",
        encoding="utf-8",
    )
    combined = run.merge_results(out, rows)
    loaded = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]
    assert len(combined) == len(loaded) == 1 + len(rows)
    assert loaded[0] == {"kind": "trial", "hold": 20}
    assert all(not r.get("stale") for r in loaded)
