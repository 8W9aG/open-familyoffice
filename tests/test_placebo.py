"""Empirical placebo maximum Sharpe ratio on synthetic data and searched evaluations (#485)."""

import math
from dataclasses import replace

import numpy as np
import pytest

from open_familyoffice.evaluation import search, searched
from open_familyoffice.evaluation.evaluation import WARNING
from open_familyoffice.evaluation.harness import Settings, evaluate, market
from open_familyoffice.evaluation.stats import metrics, placebo
from open_familyoffice.rules import ready, spec
from open_familyoffice.site import labels
from open_familyoffice.strategies import targets_for
from open_familyoffice.units import Source
from tests.test_harness import AT, FREE, _registry, _walk
from tests.test_search import PARAMETERS, RULE, _setup

# Exact E[max(Z_1, ..., Z_20)] for 20 i.i.d. standard normals (Harter, 1961).
E_MAX_Z20 = 1.8675


def _equicorrelated(k: int, t: int, rho: float, seed: int) -> list[list[float]]:
    """Synthetic Gaussian return series with exact pairwise correlation ``rho``."""
    rng = np.random.default_rng(seed)
    common = rng.standard_normal(t)
    indiv = rng.standard_normal((k, t))
    mat = 0.01 * (math.sqrt(rho) * common[None, :] + math.sqrt(1.0 - rho) * indiv)
    return mat.tolist()


def test_placebo_matches_known_expected_maximum_across_correlations():
    k, t = 20, 500
    # Independent variants (rho = 0): true E[max SR] = E[max Z_20] / sqrt(T) = 0.08352.
    indep = _equicorrelated(k, t, rho=0.0, seed=11)
    true_indep = E_MAX_Z20 / math.sqrt(t)
    res_indep = placebo.run(indep, 1.0 / t, reps=400, block=1, seed=7)
    assert res_indep.mean == pytest.approx(true_indep, abs=0.008)
    assert res_indep.spread > 0.0
    assert res_indep.expected_max == pytest.approx(metrics.expected_max(k, 1.0 / t))
    assert res_indep.trials == k and res_indep.reps == 400

    # Equicorrelated variants (rho = 0.9): true E[max SR] = sqrt(1 - rho) * E[max Z_20] / sqrt(T).
    corr = _equicorrelated(k, t, rho=0.9, seed=13)
    true_corr = math.sqrt(1.0 - 0.9) * true_indep
    res_corr = placebo.run(corr, 1.0 / t, reps=400, block=1, seed=7)
    assert res_corr.mean == pytest.approx(true_corr, abs=0.008)
    assert res_corr.mean < res_indep.mean * 0.5

    # Perfectly correlated variants (rho = 1): max of identical zero-mean series has E[max] = 0.
    same = _equicorrelated(k, t, rho=1.0, seed=17)
    res_same = placebo.run(same, 1.0 / t, reps=400, block=1, seed=7)
    assert abs(res_same.mean) < 0.008


def test_placebo_matches_direct_3d_sample_sharpe_and_removes_planted_signal():
    runs = _equicorrelated(4, 30, rho=0.2, seed=3)
    # Plant a large positive drift on one variant and negative drift on another.
    drifted = [
        [r + 0.05 for r in runs[0]],
        [r - 0.03 for r in runs[1]],
        list(runs[2]),
        list(runs[3]),
    ]
    plain = placebo.run(runs, 0.01, reps=50, block=5, seed=9)
    with_drift = placebo.run(drifted, 0.01, reps=50, block=5, seed=9)
    assert with_drift.mean == pytest.approx(plain.mean, abs=1e-12)
    assert with_drift.spread == pytest.approx(plain.spread, abs=1e-12)

    # Cross-check vectorized BLAS formula against explicit loop using search._sharpe.
    mat = np.asarray(runs, dtype=float)
    centered = mat - mat.mean(axis=1, keepdims=True)
    rng = np.random.default_rng(9)
    block_signs = rng.choice((-1.0, 1.0), size=(50, math.ceil(30 / 5)))
    signs = np.repeat(block_signs, 5, axis=1)[:, :30]
    expected_bests = [
        max(search._sharpe((signs[b] * centered[k]).tolist()) for k in range(4)) for b in range(50)
    ]
    assert plain.mean == pytest.approx(float(np.mean(expected_bests)), abs=1e-12)
    assert plain.spread == pytest.approx(float(np.std(expected_bests, ddof=1)), abs=1e-12)


def test_placebo_subtracts_bill_returns_and_handles_constant_variants():
    bills = [0.0002 + 0.00005 * (i % 4) for i in range(40)]
    # Two all-cash variants earn exactly the bill rate -> zero excess return -> placebo max = 0.
    cash_only = [list(bills), list(bills)]
    res = placebo.run(cash_only, 0.0, bills=bills, reps=20, block=5, seed=0)
    assert res.mean == 0.0 and res.spread == 0.0 and res.expected_max == 0.0

    # Two-period series and reps=2 boundary work cleanly without NaN.
    tiny = placebo.run([[0.01, -0.01], [0.02, -0.02]], 0.0, reps=2, block=1, seed=0)
    assert tiny.reps == 2 and math.isfinite(tiny.mean) and math.isfinite(tiny.spread)


@pytest.mark.parametrize(
    ("runs", "kwargs", "message"),
    [
        ([[0.01, 0.02]], {}, "needs at least 2"),
        (
            [[0.01, 0.02], [0.01]],
            {},
            "^placebo search needs equal-length return series of at least 2 periods$",
        ),
        (
            [[0.01], [0.02]],
            {},
            "^placebo search needs equal-length return series of at least 2 periods$",
        ),
        ([[0.01, 0.02], [0.02, 0.01]], {"reps": 1}, "at least 2 draws"),
        ([[0.01, 0.02], [0.02, 0.01]], {"block": 0}, "block length must be at least 1"),
        ([[0.01, 0.02], [0.02, 0.01]], {"bills": [0.0]}, "does not match 2 periods"),
    ],
)
def test_placebo_rejects_invalid_inputs(runs, kwargs, message):
    with pytest.raises(ValueError, match=message):
        placebo.run(runs, 0.01, **kwargs)


def test_report_passes_when_agreeing_and_warns_when_disagreeing():
    # Independent variants with matching variance: placebo and DSR expected max agree.
    indep = _equicorrelated(20, 400, rho=0.0, seed=21)
    good_m, good_c = placebo.report(indep, 1.0 / 400, reps=200, block=1, seed=4)
    assert set(good_m) == {"placebo max sharpe", "dsr expected max"}
    assert good_m["placebo max sharpe"].se is not None
    assert good_m["dsr expected max"].se is None
    assert len(good_c) == 1 and good_c[0].name == "placebo search" and good_c[0].passed
    assert "disagree" not in good_c[0].reason

    # Identical variants with a huge inflated variance: DSR expected max far exceeds placebo max.
    same = _equicorrelated(20, 400, rho=1.0, seed=22)
    bad_m, bad_c = placebo.report(same, 0.5, reps=100, block=1, seed=4)
    assert bad_m["dsr expected max"].value > bad_m["placebo max sharpe"].value + 0.5
    assert not bad_c[0].passed and "disagree" in bad_c[0].reason


def test_harness_reports_placebo_for_searched_strategy_only_and_keeps_verdict():
    registry, s, records = _setup()
    plain = evaluate(registry, records, s, targets_for(s), AT, Settings(FREE))
    assert "placebo max sharpe" not in plain.metrics
    assert "dsr expected max" not in plain.metrics
    assert all(c.name != "placebo search" for c in plain.checks)

    grid = replace(s, search={"lookback": (5, 10, 20, 40)})
    got = evaluate(registry, records, grid, targets_for(s), AT, Settings(FREE))
    assert "placebo max sharpe" in got.metrics
    assert got.metrics["placebo max sharpe"].se is not None
    assert "dsr expected max" in got.metrics
    checks = [c for c in got.checks if c.name == "placebo search"]
    assert len(checks) == 1 and WARNING in checks[0].reason

    # Re-evaluate with an explicit family on the trimmed market: verdict and DSR stay untouched.
    points = search.points(grid)
    m = market({t: records[registry.tickers[t].sources[0]] for t in s.tickers}, AT)
    if start := ready.first_ready(m.times, m.closes, registry, s, records):
        m = replace(m, times=m.times[start:])
    runs = [list(searched.point(registry, records, p, m, Settings(FREE)).returns) for p in points]
    others, variance = search.family(runs)
    manual = evaluate(
        registry, records, s, targets_for(s), AT, Settings(FREE), family=(others, variance)
    )
    assert got.verdict == manual.verdict
    assert got.metrics["dsr"].value == pytest.approx(manual.metrics["dsr"].value)
    assert got.metrics["dsr expected max"].value == pytest.approx(
        metrics.expected_max(len(runs), variance)
    )

    # Labels module knows both new metric names.
    assert labels.label("placebo max sharpe") == "Placebo max Sharpe ratio, a period"
    assert labels.label("dsr expected max") == "DSR expected max Sharpe ratio, a period"
    assert "±" in labels.text(
        "placebo max sharpe",
        got.metrics["placebo max sharpe"].value,
        got.metrics["placebo max sharpe"].se,
    )


def test_searched_skips_placebo_when_market_has_only_one_period():
    registry, s = _registry(["AAA"])
    s = replace(
        s,
        rule=spec.check(RULE, PARAMETERS),
        parameters=PARAMETERS,
        search={"lookback": (5, 10)},
    )
    records = {Source("prices", "AAA"): _walk(2, 1)}
    m = market({"AAA": records[Source("prices", "AAA")]}, AT)
    found = searched.searched(registry, records, s, m, Settings(FREE))
    assert found is not None
    others, variance, pm, pc = found
    assert len(others) == 1 and variance == 0.0 and pm == {} and pc == ()
    # With 3 bars (2 return periods), the placebo baseline runs and reports both metrics.
    records_two = {Source("prices", "AAA"): _walk(3, 1)}
    m_two = market({"AAA": records_two[Source("prices", "AAA")]}, AT)
    found_two = searched.searched(registry, records_two, s, m_two, Settings(FREE))
    assert found_two is not None
    assert "placebo max sharpe" in found_two[2] and len(found_two[3]) == 1


def test_searched_gives_the_bills_to_the_family_and_the_placebo(monkeypatch):
    registry, s = _registry(["AAA"])
    s = replace(s, rule=spec.check(RULE, PARAMETERS), parameters=PARAMETERS,
                search={"lookback": (5, 10)})  # fmt: skip
    records = {Source("prices", "AAA"): _walk(3, 1)}
    m = market({"AAA": records[Source("prices", "AAA")]}, AT)
    seen = {}
    real = placebo.report
    monkeypatch.setattr(placebo, "report", lambda *a, **k: seen.update(k) or real(*a, **k))
    found = searched.searched(registry, records, s, m, Settings(FREE), [0.01, 0.0])
    assert found is not None and seen["bills"] == [0.01, 0.0]
