"""The Sortino study's follow-up experiments (#710): the maximum's null and real returns."""

import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import sortino_followup as followup  # noqa: E402
from sortino_inference import ratios  # noqa: E402


def test_the_null_maxima_come_from_demeaned_trials_drawn_on_the_same_days():
    rng = np.random.default_rng(0)
    y = rng.standard_normal((5, 300)) * 0.01 + 0.01  # every trial has a large edge
    sortino, sharpe = followup.null_maxima(y, np.random.default_rng(1), draws=45)
    assert sortino.shape == sharpe.shape == (45,)  # one maximum per draw, over CHUNKs
    assert abs(float(np.median(sharpe))) < 0.2  # demeaned: the edge is gone
    assert np.all(np.isfinite(sortino))
    one = y[:1].repeat(5, axis=0)  # five copies of one trial: the same days in each draw
    _, copies = followup.null_maxima(one, np.random.default_rng(2), draws=10)
    _, alone = followup.null_maxima(one[:1], np.random.default_rng(2), draws=10)
    assert np.allclose(copies, alone)


def test_the_best_trial_is_promoted_only_past_the_null_maximum():
    rng = np.random.default_rng(3)
    noise = rng.standard_normal((10, 500)) * 0.01
    assert followup.judge_max(noise, np.random.default_rng(4))[:2] == (False, False)
    edge = noise.copy()
    edge[0] += 0.005  # a Sharpe ratio of about 8 a year: clear of any maximum
    assert followup.judge_max(edge, np.random.default_rng(4)) == (True, True, True, True)


def test_the_summary_counts_promotions_and_finds_of_the_edge():
    v = np.array([[True, False, True, True], [True, True, False, True], [False, False, True, True],
                  [False, True, True, False]])  # fmt: skip
    out = followup.summarise_max({"ratio": 2.0, "trials": 10}, v, 4)
    assert out["max_sortino"] == 0.5 and out["max_sharpe"] == 0.5
    assert out["max_sortino_found"] == 0.25 and out["max_sharpe_found"] == 0.25
    assert out["draws"] == followup.DRAWS and out["replicates"] == 4
    assert out["max_sortino_ci"][0] < 0.5 < out["max_sortino_ci"][1]
    assert "max_sortino_found" not in followup.summarise_max({"ratio": 0.0}, v, 4)


def test_months_compound_blocks_of_days_and_drop_a_partial_one():
    daily = np.array([0.1, -0.1, 0.0, 0.2, 0.5])
    assert followup.monthly(daily, per=2) == pytest.approx([1.1 * 0.9 - 1, 1.2 - 1])


def test_real_samples_keep_the_series_ratio_as_their_truth():
    rng = np.random.default_rng(5)
    series = rng.standard_normal(2000) * 0.01 + 0.0005
    truth, samples = followup.real_samples(series, 250, np.random.default_rng(6), 300)
    assert truth == pytest.approx(float(ratios(series[None, :])[0][0]))
    assert samples.shape == (300, 250)
    assert set(np.unique(samples)) <= set(series)  # every value is one of the series'
    assert float(np.median(ratios(samples)[0])) == pytest.approx(truth, abs=0.05)


def test_a_ratio_is_annualised_by_the_root_of_its_periods():
    assert followup.annual(0.1, 252) == round(0.1 * math.sqrt(252), 4)
    assert set(followup.SERIES) == {"SPY", "TLT", "GLD", "EEM", "HYG", "BTC-USD"}
