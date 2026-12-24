"""The Sortino study's vectorised estimators agree with the package's (#29)."""

import math
import random
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))

import sortino_inference as si  # noqa: E402

from open_familyoffice.evaluation.stats.metrics import sortino  # noqa: E402


def test_the_vectorised_ratio_and_error_match_metrics_sortino():
    rng = random.Random(1)
    rows = [[rng.gauss(0.001, 0.01) for _ in range(300)] for _ in range(3)]
    ratio, se = si.ratios(np.array(rows))
    for i, row in enumerate(rows):
        e = sortino(row)
        assert ratio[i] == pytest.approx(e.value, rel=1e-9)
        assert se[i] == pytest.approx(e.se, rel=1e-9)


def test_the_influence_function_has_the_iid_variance():
    y = np.random.default_rng(2).normal(0.001, 0.01, (2, 500))
    _, se = si.ratios(y)
    f = si.influence(y)
    assert np.allclose(np.sqrt((f**2).mean(axis=1) / 500), se)
    assert np.allclose(f.mean(axis=1), 0, atol=1e-9)


def test_a_row_with_no_downside_has_no_ratio():
    ratio, _ = si.ratios(np.array([[0.01, 0.02, 0.03]]))
    assert math.isnan(ratio[0])


def test_the_normal_closed_form_matches_a_large_sample():
    draws = np.random.default_rng(3).normal(0, 0.01, 2_000_000)
    assert si.normal_ratio(0.002, 0.01) == pytest.approx(si._sample_ratio(0.002, draws), rel=5e-3)


@pytest.mark.parametrize("process", ["normal", "garch"])
def test_mean_for_gives_the_asked_ratio(process, monkeypatch):
    monkeypatch.setattr(si, "TRUTH_DRAWS", 400_000)
    mean = si.mean_for(process, 0.1, 0.01)
    draws = si.shocks(process, np.random.default_rng(9), 200, 2000, 0.01).ravel()
    assert si._sample_ratio(mean, draws) == pytest.approx(0.1, abs=0.005)


def test_the_processes_have_the_stated_deviation_and_ar1_its_autocorrelation():
    rng = np.random.default_rng(4)
    for process in si.PROCESSES:
        x = si.shocks(process, rng, 50, 4000, 0.01)
        assert x.std() == pytest.approx(0.01, rel=0.05), process
    x = si.shocks("ar1", rng, 50, 4000, 0.01)
    assert np.mean(x[:, 1:] * x[:, :-1]) / x.var() == pytest.approx(si.RHO, abs=0.02)
    with pytest.raises(ValueError, match="unknown process"):
        si.shocks("cauchy", rng, 1, 1, 0.01)


def test_the_stationary_bootstrap_draws_runs_of_consecutive_periods():
    idx = si.stationary(np.random.default_rng(5), 100, 50)
    assert idx.shape == (50, 100) and idx.min() >= 0 and idx.max() < 100
    steps = (np.diff(idx, axis=1) % 100) == 1
    assert steps.mean() == pytest.approx(1 - 1 / si.block(100), abs=0.05)


def test_the_wilson_interval_and_the_lags():
    assert si.wilson(50, 1000) == [0.0381, 0.0653]
    assert si.lags(2520) == 8 and si.lags(10) == 2
