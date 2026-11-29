"""The purge and embargo study's building blocks (#31)."""

import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))

import purge_experiments as pe  # noqa: E402


def test_the_label_is_the_sum_of_the_next_h_returns():
    r = np.arange(1.0, 8.0)
    y = pe.labels(r, 2)
    assert y[:5].tolist() == [5.0, 7.0, 9.0, 11.0, 13.0]
    assert np.isnan(y[5:]).all()


def test_the_features_use_only_returns_up_to_the_bar():
    r = np.random.default_rng(0).normal(0, 0.01, 600)
    x = pe.features(r, 1)
    t = 400
    assert x[t, 0] == pytest.approx(r[t - 4 : t + 1].mean())
    assert x[t, 3] == pytest.approx(r[t - 251 : t + 1].mean())
    assert x[t, 4] == pytest.approx(r[t - 20 : t + 1].std())
    assert np.isnan(x[250, 3]) and not np.isnan(x[251, 3])
    changed = r.copy()
    changed[t + 1 :] = 0.0
    assert np.array_equal(pe.features(changed, 1)[: t + 1], x[: t + 1], equal_nan=True)


def test_the_drift_has_the_stated_half_life_and_none_means_noise(monkeypatch):
    rng = np.random.default_rng(1)
    noise = pe.path(rng, 5000, 1, 0)
    assert noise.std() == pytest.approx(pe.SD, rel=0.05)
    hourly = pe.path(rng, 70000, 7, 0)
    assert hourly.std() == pytest.approx(pe.SD / math.sqrt(7), rel=0.05)
    # With a drift as large as the noise, a return's autocorrelation at lag k is φᵏ/2.
    monkeypatch.setattr(pe, "DRIFT_SHARE", 1.0)
    r = pe.path(np.random.default_rng(2), 400_000, 1, 21)
    lag = np.corrcoef(r[21:], r[:-21])[0, 1]
    assert lag == pytest.approx(0.25, abs=0.02)


def test_the_learners_fit_a_clear_signal():
    rng = np.random.default_rng(3)
    x = rng.normal(size=(800, 5))
    y = x[:, 0] + 0.1 * rng.normal(size=800)
    new = rng.normal(size=(200, 5))
    for learner in ("ridge", "knn"):  # the time-keyed learner reads only the last columns
        assert pe.rank_ic(pe.predict(learner, x, y, new), new[:, 0]) > 0.8


def test_rank_ic_and_the_embargo_grid():
    assert pe.rank_ic(np.array([1.0, 2, 3]), np.array([10.0, 30, 20])) == pytest.approx(0.5)
    cell = pe.Cell("leak", "monthly", 21, 1, 0)
    assert pe.embargoes(cell, 2500) == [0, 21, 25, 42, 63, 126, 252]


def test_purged_cross_validation_scores_noise_near_zero():
    rng = np.random.default_rng(4)
    x = rng.normal(size=(600, 5))
    y = rng.normal(size=600)
    fold, pooled = pe.cv_score("ridge", x, y, 5, 0, 0)
    assert abs(fold) < 0.15 and abs(pooled) < 0.15


def test_seeds_differ_by_setting_and_the_cells_cover_each_horizon():
    cells = pe.cells()
    assert len({pe.seed(c) for c in cells}) == len(cells)
    assert {c.horizon for c in cells} == {name for name, _, _ in pe.HORIZONS}


def test_the_states_are_slow_unit_series():
    s = pe.states(np.random.default_rng(5), 100_000, 1)
    assert s.shape == (100_000, pe.STATES)
    assert s.std(axis=0) == pytest.approx([1, 1], abs=0.15)
    lag = np.corrcoef(s[pe.STATE_LIFE :, 0], s[: -pe.STATE_LIFE, 0])[0, 1]
    assert lag == pytest.approx(0.5, abs=0.1)


def test_the_time_keyed_learner_reads_only_the_states():
    rng = np.random.default_rng(6)
    x = rng.normal(size=(300, 7))
    y = x[:, -1].copy()
    new = rng.normal(size=(50, 7))
    a = pe.predict("time", x, y, new)
    changed = new.copy()
    changed[:, :5] = 0.0
    assert np.array_equal(a, pe.predict("time", x, y, changed))
    assert pe.rank_ic(a, new[:, -1]) > 0.5


def test_shuffled_folds_leak_where_purged_folds_do_not():
    rng = np.random.default_rng(7)
    t = np.arange(1000, dtype=float)
    x = np.column_stack([t, t])  # a feature that is time itself
    y = np.repeat(rng.normal(size=50), 20)  # labels shared by neighbours in time
    shuffled, _ = pe.shuffled_score("time", x, y, 5, rng)
    purged, _ = pe.cv_score("time", x, y, 5, 20, 20)
    assert shuffled > 0.8
    assert abs(purged) < 0.3
