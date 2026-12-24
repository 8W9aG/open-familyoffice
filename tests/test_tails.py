"""Tests for the Hill tail-exponent estimator and fat-tail warning (#455)."""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta

import numpy as np
import pytest

from open_familyoffice.evaluation.evaluation import WARNING
from open_familyoffice.evaluation.harness import Settings, evaluate
from open_familyoffice.evaluation.stats import metrics, tails
from open_familyoffice.site import labels
from open_familyoffice.units import Source
from tests.test_harness import FREE, _hold, _registry


def test_student_t3_gives_exponent_near_3_and_raises_warning():
    rng = np.random.default_rng(7)
    vals = (rng.standard_t(3, 3000) * 0.01).tolist()
    ti = metrics.tail_index(vals)
    assert ti.lower is not None and ti.upper is not None
    assert 2.2 < ti.lower.value < 3.4
    assert 2.2 < ti.upper.value < 3.4
    assert ti.lower.se == pytest.approx(ti.lower.value / math.sqrt(round(0.05 * len(vals))))

    rep_metrics, checks = tails.report(vals)
    assert rep_metrics["tail exponent, lower"] == ti.lower
    assert rep_metrics["tail exponent, upper"] == ti.upper
    assert len(checks) == 1
    assert checks[0].name == "tail exponent" and checks[0].passed is False
    assert checks[0].reason.startswith(f"{WARNING} (#455):")
    assert f"{ti.lower.value:.2f} ± {ti.lower.se:.2f}" in checks[0].reason


def test_normal_returns_give_large_exponent_and_no_warning():
    rng = np.random.default_rng(11)
    vals = rng.normal(0.0, 0.01, 3000).tolist()
    ti = metrics.tail_index(vals)
    assert ti.lower is not None and ti.upper is not None
    assert ti.lower.value > 4.2 and ti.upper.value > 4.2
    rep_metrics, checks = tails.report(vals)
    assert "tail exponent, lower" in rep_metrics and "tail exponent, upper" in rep_metrics
    assert checks == ()


def test_hill_formula_matches_exact_power_law_and_refuses_invalid_k():
    # Exact Pareto order statistics y_i = (k / i)^(1/alpha) with alpha = 2.0 -> known Hill value.
    alpha_true = 2.0
    k = 4
    pos = [((k + 1) / i) ** (1.0 / alpha_true) for i in range(1, k + 2)]
    neg = [-x for x in pos]
    vals = neg + pos
    ti = metrics.tail_index(vals, k=k)
    expected_g = sum(math.log(x / pos[k]) for x in pos[:k]) / k
    expected_alpha = 1.0 / expected_g
    assert ti.lower is not None and ti.upper is not None
    assert ti.lower.value == pytest.approx(expected_alpha)
    assert ti.lower.se == pytest.approx(expected_alpha / math.sqrt(k))
    assert ti.upper.value == pytest.approx(expected_alpha)

    # Refuses k < 2 and k >= n.
    with pytest.raises(ValueError, match="2 <= k < n"):
        metrics.tail_index(vals, k=1)
    with pytest.raises(ValueError, match="2 <= k < n"):
        metrics.tail_index(vals, k=len(vals))
    with pytest.raises(ValueError, match="2 <= k < n"):
        metrics.tail_index([0.01, -0.02, 0.03])  # default k=10 >= n=3


def test_one_sided_degenerate_short_and_boundary_cases(monkeypatch):
    # All-positive returns have no lower tail, only an upper tail.
    gains = [0.01 * i for i in range(1, 25)]
    ti = metrics.tail_index(gains, k=5)
    assert ti.lower is None and ti.upper is not None
    m_gain, c_gain = tails.report(gains)
    assert "tail exponent, lower" not in m_gain and "tail exponent, upper" in m_gain
    assert c_gain == ()

    # Zero returns must not enter the strictly positive tail (only 4 losses + 10 zeros -> None).
    assert metrics.tail_index([-0.05, -0.04, -0.03, -0.02] + [0.0] * 10, k=4) == (None, None)

    # All-equal magnitudes give mean log ratio 0 -> None.
    flat_tail = [-0.01] * 12 + [0.01] * 12
    assert metrics.tail_index(flat_tail, k=5) == (None, None)

    # Short series (n <= TAIL_MIN_K, including exact n == TAIL_MIN_K) returns empty metrics.
    assert tails.report([0.01, -0.02] * 5) == ({}, ())

    # Tight boundary around alpha + 2 * se == 4.0 (including exact IEEE-754 equality 3.0 + 2*0.5).
    k = 16
    target_alpha = 4.0 / (1.0 + 2.0 / math.sqrt(k))
    above = [-math.exp(1.0 / (target_alpha * (1.0 + 1e-9)))] * k + [-1.0] + [0.001] * (320 - k - 1)
    below = [-math.exp(1.0 / (target_alpha * (1.0 - 1e-9)))] * k + [-1.0] + [0.001] * (320 - k - 1)
    assert tails.report(above)[1] == ()
    assert len(tails.report(below)[1]) == 1
    monkeypatch.setattr(
        tails, "tail_index", lambda _v: tails.TailIndex(tails.Estimate(3.0, 0.5), None)
    )
    assert tails.report([0.01] * 20)[1] == ()


def test_harness_evaluation_reports_tail_exponents_and_warning_without_changing_verdict():
    rng = np.random.default_rng(19)
    # Build 600 days of Student-t(3) returns clipped above -50% so prices stay positive.
    rets = np.clip(rng.standard_t(3, 600) * 0.012, -0.45, 0.50)
    prices = [100.0]
    for r in rets:
        prices.append(prices[-1] * (1.0 + float(r)))
    start = datetime(2022, 1, 1, 21, tzinfo=UTC)
    lines = [
        {
            "time": (start + timedelta(days=i)).isoformat(),
            "seen_at": (start + timedelta(days=i)).isoformat(),
            "values": {"Close": c},
        }
        for i, c in enumerate(prices)
    ]
    reg, s = _registry(["AAA"])
    ev = evaluate(
        reg,
        {Source("prices", "AAA"): lines},
        s,
        _hold,
        start + timedelta(days=len(prices) + 1),
        Settings(FREE),
    )
    assert "tail exponent, lower" in ev.metrics and "tail exponent, upper" in ev.metrics
    assert labels.label("tail exponent, lower") == "Tail exponent, lower (Hill α)"
    assert labels.label("tail exponent, upper") == "Tail exponent, upper (Hill α)"
    warn = [c for c in ev.checks if c.name == "tail exponent"]
    assert len(warn) == 1 and warn[0].passed is False and WARNING in warn[0].reason
