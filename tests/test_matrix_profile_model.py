"""The causal matrix profile, its gate and the analog forecasts (#3782)."""

import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import matrix_profile_model as mp  # noqa: E402


def _walk(n, d=2, seed=1):
    return np.random.default_rng(seed).normal(size=(n, d)).cumsum(axis=0)


def _direct(x, m, t):
    """The distances at row t, from the definition."""
    var = x[: t + 1].var(axis=0)
    now = x[t - m + 1 : t + 1]
    return np.array([math.sqrt((((x[j - m + 1 : j + 1] - now) ** 2) / var).sum())
                     for j in range(m - 1, t + 1)])  # fmt: skip


def test_distances_match_their_definition():
    x = _walk(60)
    seen = dict(mp.distances(x, 5))
    assert list(seen) == list(range(4, 60))
    for t in (4, 5, 30, 59):
        np.testing.assert_allclose(seen[t], _direct(x, 5, t), atol=1e-6)


def test_distances_of_a_short_series_and_of_a_constant_feature():
    assert list(mp.distances(np.zeros((3, 1)), 5)) == []
    x = np.column_stack([_walk(30, 1)[:, 0], np.full(30, 7.0)])
    both = dict(mp.distances(x, 5))[29]
    np.testing.assert_allclose(both, dict(mp.distances(x[:, :1], 5))[29])


def test_novelty_is_the_nearest_window_that_does_not_overlap():
    x = _walk(80)
    out = mp.novelty(x, 5, first=20)
    assert np.isnan(out[:20]).all() and np.isfinite(out[20:]).all()
    assert out[50] == pytest.approx(_direct(x, 5, 50)[:-5].min(), abs=1e-6)


def test_novelty_does_not_read_later_rows():
    x = _walk(120)
    changed = x.copy()
    changed[90:] = 1e3
    full, cut, other = (mp.novelty(v, 5, 20) for v in (x, x[:90], changed))
    np.testing.assert_array_equal(full[:90], cut)
    np.testing.assert_array_equal(full[:90], other[:90])


def test_past_rank_counts_only_earlier_values():
    out = mp.past_rank(np.array([np.nan, 1.0, 2.0, 3.0, 0.0, 2.0]), first=2)
    assert np.isnan(out[:3]).all()
    assert out[3:].tolist() == [1.0, 0.0, 0.5]


def test_the_gate_closes_above_the_rank_and_is_open_with_none():
    assert [mp.closed(r) for r in (math.nan, 0.9, 0.91)] == [None, 0.0, 1.0]
    assert mp.flags([None, 0.0, 1.0]) == [True, True, False]


def test_volatility_and_own_state():
    r = np.array([0.1, -0.1, 0.0, 0.0])
    np.testing.assert_allclose(mp.volatility(r, 2), [0.1, 0.1, 0.1 / math.sqrt(2), mp.FLOOR])
    state = mp.own_state(np.array([-0.5, 1.0, 0.5]))
    np.testing.assert_allclose(state[:, 1], [-0.5, 0.0, 0.0])


def test_fair_scores():
    s = np.array([0.0, 1.0, 3.0])
    pairs = np.abs(s[:, None] - s[None, :]).sum()
    assert mp.crps(s, 2.0) == pytest.approx(np.abs(s - 2.0).mean() - pairs / 12)
    past = mp.Past(3)
    for v in s:
        past.add(v)
    assert past.crps(2.0) == pytest.approx(mp.crps(s, 2.0))
    assert past.ups == 2
    assert mp.brier(1, 2, True) == pytest.approx(0.25 - 0.25)


def test_analogs_read_only_returns_known_at_the_time():
    closes = np.exp(_walk(200, 1)[:, 0] * 0.01)
    kwargs = {"h": 5, "k": 10, "m": 5, "first": 60}
    full = mp.analogs(closes, **kwargs)
    cut = mp.analogs(closes[:150], **kwargs)
    n = len(cut["days"])
    assert cut["days"] == full["days"][:n] and cut["days"][-1] + 5 == 149
    for score in ("crps", "brier"):
        for name in mp.MODELS:
            assert len(full[score][name]) == len(full["days"])
            np.testing.assert_array_equal(cut[score][name], full[score][name][:n])


def test_analogs_find_a_planted_cycle_and_nothing_in_noise():
    rng = np.random.default_rng(3)
    noise = rng.normal(size=1500)
    cycle = 1.5 * np.sin(2 * np.pi * np.arange(1500) / 21)
    found, none = (
        mp.analogs(np.exp(np.cumsum(0.01 * r)), 1, first=504) for r in (cycle + noise, noise)
    )
    gain = mp.skill(np.array(found["crps"]["analog"]), np.array(found["crps"]["past"]), 200)
    flat = mp.skill(np.array(none["crps"]["analog"]), np.array(none["crps"]["past"]), 200)
    assert gain["low"] > 0.05
    assert abs(flat["skill"]) < 0.02


def test_block_means_and_skill():
    same = np.ones((10, 2))
    np.testing.assert_allclose(mp.block_means(same, 3, 63), 1.0)
    out = mp.skill(np.full(100, 0.5), np.ones(100), 50, 10)
    assert out == pytest.approx({"skill": 0.5, "low": 0.5, "high": 0.5})


def test_a_rescaled_analog_differs_from_the_analog_only_by_volatility():
    rng = np.random.default_rng(4)
    calm = mp.analogs(np.exp(np.cumsum(rng.normal(0, 0.01, 700))), 1, first=504)
    assert calm["brier"]["analog scaled"] == calm["brier"]["analog"]
    assert calm["crps"]["analog scaled"] != calm["crps"]["analog"]
    # Quiet days follow a loud past, so rescaling narrows a forecast that is too wide.
    loud = rng.normal(0, 1, 900) * np.where(np.arange(900) < 700, 0.03, 0.002)
    late = mp.analogs(np.exp(np.cumsum(loud)), 1, first=721)["crps"]
    assert np.mean(late["analog scaled"][:40]) < np.mean(late["random"][:40])
