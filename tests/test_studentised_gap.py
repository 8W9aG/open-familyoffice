"""The fast studentised test gives the package's p-value (#4022)."""

from __future__ import annotations

import random
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import bonds_events_credit_study as bonds  # noqa: E402
import dbb_danish_rate_easing_helpers as dbb  # noqa: E402
import kalshi_pool_study as kalshi  # noqa: E402
import mayer_multiple_model as mayer  # noqa: E402
import studentised_gap as sg  # noqa: E402

from open_familyoffice.evaluation.stats import sharpe_test  # noqa: E402


def _pair(n: int, lead: float, seed: int = 3) -> tuple[list[float], list[float]]:
    """Two autocorrelated, correlated series, the first with a higher mean by ``lead``."""
    rng, a, b, last = random.Random(seed), [], [], 0.0
    for _ in range(n):
        last = 0.3 * last + rng.gauss(0, 0.01)
        a.append(last + lead + rng.gauss(0, 0.004))
        b.append(last + rng.gauss(0, 0.006))
    return a, b


@pytest.mark.parametrize(("n", "block", "lead"), [(120, 6, 0.002), (125, 6, 0.0), (97, 10, 0.004),
                                                  (60, 1, 0.001), (30, 20, 0.001)])  # fmt: skip
def test_it_gives_the_packages_error_and_p_value(n, block, lead):
    a, b = _pair(n, lead)
    want = sharpe_test.bootstrap_test(a, b, block, reps=199, seed=7)
    assert sg.hac_error(np.array(a), np.array(b)) == pytest.approx(want.se, rel=1e-9)
    assert sg.p_value(a, b, block, reps=199, seed=7) == pytest.approx(want.p_value, abs=1e-12)


def test_a_sample_with_no_spread_counts_against_as_in_the_package():
    # Eight flat periods and four that move: many samples of two blocks hold only flat ones.
    a, b = [0.0] * 8 + [0.01, -0.02, 0.03, 0.01], [0.0] * 8 + [0.02, 0.01, -0.01, 0.02]
    want = sharpe_test.bootstrap_test(a, b, 4, reps=199, seed=1).p_value
    assert sg.p_value(a, b, 4, reps=199, seed=1) == pytest.approx(want, abs=1e-12)


def test_a_clear_lead_has_a_small_p_value_and_a_tiny_one_does_not():
    assert sg.p_value(*_pair(600, 0.01), 6) < 0.01
    assert sg.p_value(*_pair(600, 0.0), 6) > 0.1


@pytest.mark.parametrize(
    ("a", "b", "block", "message"),
    [([0.1, 0.2] * 5, [0.1, 0.2] * 4, 1, "not paired"),
     ([0.1, 0.2] * 5, [0.2, 0.1] * 5, 11, "too few"),
     ([0.1, 0.2, 0.3, 0.1, 0.2], [0.2, 0.1, 0.1, 0.3, 0.1], 1, "too few"),
     ([0.1, 0.2] * 5, [0.0] * 10, 1, "doesn't vary"),
     ([0.0] * 10, [0.1, 0.2] * 5, 1, "doesn't vary")],
)  # fmt: skip
def test_series_that_it_cannot_test_are_refused(a, b, block, message):
    with pytest.raises(ValueError, match=message):
        sg.p_value(a, b, block)


def test_each_shared_interval_helper_gives_the_p_value_of_its_own_blocks():
    a, b = (np.array(x) for x in _pair(200, 0.002))
    bills = np.full(200, 0.0001)
    got = bonds._boot_sr_diff(a + bills, b + bills, bills, 252, 7)
    assert got["p_studentised"] == pytest.approx(sg.p_value(a, b, 7), abs=1e-12)
    got = mayer.sharpe_gap(a, b, block=9, replicates=20, seed=0)
    assert got["p_studentised"] == sg.p_value(a, b, 9)
    assert dbb.block_bootstrap_sr_diff(a, b, block=11, draws=20)["p_studentised"] == sg.p_value(
        a, b, 11
    )
    assert kalshi.gap(a, b)["p_studentised"] == sg.p_value(a, b, kalshi.BLOCK)
