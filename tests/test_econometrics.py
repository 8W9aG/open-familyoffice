"""The guarded statsmodels wrappers (#315)."""

# Reads data: open_familyoffice

import ast
import math
import warnings
from pathlib import Path

import numpy as np
import pytest
from statsmodels.stats.diagnostic import acorr_ljungbox, het_arch
from statsmodels.stats.stattools import jarque_bera

from open_familyoffice.graph import econometrics as em

PACKAGE = Path(__file__).resolve().parents[1] / "open_familyoffice"


def _two_sided(source: str) -> list[str]:
    """The two-sided smoothers that a module's source imports or reads as attributes.

    Args:
        source: The module's source.

    Returns:
        The names it uses, in the order found.
    """
    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.ImportFrom):
            found += [a.name for a in node.names if a.name in em.TWO_SIDED]
        elif isinstance(node, ast.Attribute) and node.attr in em.TWO_SIDED:
            found.append(node.attr)
    return found


def test_no_module_uses_a_two_sided_smoother():
    """No module of the package imports or reads a smoother that looks ahead."""
    used = {p.name: _two_sided(p.read_text(encoding="utf-8")) for p in PACKAGE.rglob("*.py")}
    assert {name: names for name, names in used.items() if names} == {}


def test_the_guard_finds_a_planted_smoother():
    """The scan catches both an import and an attribute read."""
    planted = "from statsmodels.tsa.filters.hp_filter import hpfilter\nx = sm.nonparametric.lowess"
    assert _two_sided(planted) == ["hpfilter", "lowess"]
    assert em.TWO_SIDED == ("hpfilter", "STL", "lowess", "bkfilter", "cffilter")


def test_expanding_fits_each_prefix_only():
    """The output at i sees the values up to and including i, and no later one."""
    values = [1.0, 2.0, 3.0, 4.0, 5.0]
    assert em.expanding(list, values, 2) == [(2, [1.0, 2.0, 3.0]), (3, [1.0, 2.0, 3.0, 4.0]),
                                             (4, values)]  # fmt: skip
    assert em.expanding(len, values, 0, step=2) == [(0, 1), (2, 3), (4, 5)]
    assert em.expanding(len, values, 4) == [(4, 5)]


@pytest.mark.parametrize(("start", "step", "message"), [
    (-1, 1, "start -1 is outside a series of 3 values"),
    (3, 1, "start 3 is outside a series of 3 values"),
    (0, 0, "step 0: need at least 1"),
])  # fmt: skip
def test_expanding_refuses_a_bad_window(start, step, message):
    """A start outside the series, or a step below 1, is refused."""
    with pytest.raises(ValueError, match=message):
        em.expanding(len, [1.0, 2.0, 3.0], start, step)


def _led(seed: int, n: int = 400) -> tuple[np.ndarray, np.ndarray]:
    """A series x and a series y that copies x with a lag of one, plus noise.

    Args:
        seed: The random seed.
        n: The length.

    Returns:
        x and y.
    """
    rng = np.random.default_rng(seed)
    x = rng.standard_normal(n)
    y = np.r_[0.0, 0.8 * x[:-1]] + 0.2 * rng.standard_normal(n)
    return x, y


def test_granger_names_the_cause_and_the_effect():
    """The series x leads y, so x Granger-causes y. The reverse rejects about as often as its size.

    One seed alone can reject the reverse by chance, so the reverse is judged over 20 seeds.
    """
    x, y = _led(0)
    forward = em.granger(cause=x, effect=y, maxlag=2)
    assert list(forward) == [1, 2]
    assert forward[1] < 1e-10 and forward[2] < 1e-10
    assert all(isinstance(p, float) for p in forward.values())
    rejected = 0
    for seed in range(20):
        x, y = _led(seed)
        rejected += em.granger(cause=y, effect=x, maxlag=1)[1] < 0.05
    assert rejected <= 3  # a 5% test rejects 1 of 20 on average


def test_granger_refuses_bad_input():
    """Series of different lengths, or a maxlag below 1, are refused."""
    with pytest.raises(ValueError, match="cause has 3 values and effect 2"):
        em.granger([1.0, 2.0, 3.0], [1.0, 2.0], 1)
    with pytest.raises(ValueError, match="maxlag 0: need at least 1"):
        em.granger([1.0, 2.0, 3.0], [1.0, 2.0, 3.0], 0)


def test_regimes_are_filtered_probabilities():
    """Each row sums to 1, and a calm then wild series ends in the wild regime."""
    rng = np.random.default_rng(2)
    values = np.r_[rng.normal(0, 0.5, 150), rng.normal(0, 3.0, 150)]
    rows = em.regimes(values, 2)
    assert len(rows) == 300 and all(len(r) == 2 for r in rows)
    assert all(math.isclose(sum(r), 1.0) for r in rows)
    last, first = rows[-1], rows[10]
    wild = max(range(2), key=lambda j: last[j])
    assert last[wild] > 0.9 and first[wild] < 0.1


def test_regimes_need_two():
    """One regime isn't a switching model."""
    with pytest.raises(ValueError, match="k 1: need at least 2 regimes"):
        em.regimes([0.1, 0.2, 0.3], 1)


def test_diagnostics_pass_on_iid_normal_returns():
    """Independent normal returns pass all three tests at 1%."""
    d = em.diagnostics(np.random.default_rng(3).standard_normal(1000), 5)
    assert min(d.autocorrelation, d.clustering, d.normality) > 0.01


def test_diagnostics_catch_each_fault():
    """Autocorrelation, clustered volatility and fat tails each fail their own test."""
    rng = np.random.default_rng(4)
    e = rng.standard_normal(2000)
    ar = np.empty(2000)
    ar[0] = e[0]
    for t in range(1, 2000):
        ar[t] = 0.5 * ar[t - 1] + e[t]
    vol = np.where(np.arange(2000) // 250 % 2 == 0, 0.5, 3.0) * e  # calm and wild spells
    fat = rng.standard_t(2, 2000)
    assert em.diagnostics(ar, 5).autocorrelation < 1e-6
    assert em.diagnostics(vol, 5).clustering < 1e-6
    assert em.diagnostics(fat, 5).normality < 1e-6


def test_diagnostics_need_a_lag():
    """Ljung–Box and ARCH-LM need at least one lag."""
    with pytest.raises(ValueError, match="lags 0: need at least 1"):
        em.diagnostics([0.1, -0.2, 0.3, -0.1], 0)


def test_diagnostics_pass_their_lags_to_each_test():
    """Each p-value is the one statsmodels gives at the lags asked for, with no warning."""
    rng = np.random.default_rng(5)
    e = rng.standard_normal(600)
    x = e + 0.9 * np.r_[np.zeros(3), e[:-3]]  # correlated at lag 3 only
    with warnings.catch_warnings():
        warnings.simplefilter("error", FutureWarning)
        d = em.diagnostics(x, 3)
    assert d.autocorrelation == float(acorr_ljungbox(x, lags=[3])["lb_pvalue"].iloc[0])
    assert d.clustering == float(het_arch(x, nlags=3, result_object=False)[1])
    assert d.normality == float(jarque_bera(x)[1])
    assert d.autocorrelation < 1e-6 < em.diagnostics(x, 1).autocorrelation


def test_serial_gives_the_lag_one_autocorrelation_and_the_ljung_box_p_value():
    """M1's ρ̂₁ and Ljung–Box test beside every Sharpe ratio (#2745)."""
    from open_familyoffice.evaluation.stats.metrics import lag1

    rng = np.random.default_rng(4)
    noise = rng.normal(size=500)
    ar = [0.0]
    for e in noise:
        ar.append(0.5 * ar[-1] + e)
    found = em.serial(ar)
    assert found["autocorrelation"].value == pytest.approx(lag1(ar))
    want = acorr_ljungbox(np.asarray(ar), lags=[em.BOX_LAGS])["lb_pvalue"].iloc[0]
    assert found["ljung-box p"].value == pytest.approx(want) and want < 0.05
    assert em.serial(list(noise))["ljung-box p"].value > 0.05
    # Too few returns, or none that vary, give no test: 2 × lags is the least.
    assert set(em.serial(ar[: 2 * em.BOX_LAGS])) == {"autocorrelation"}
    assert set(em.serial(ar[: 2 * em.BOX_LAGS + 1])) == {"autocorrelation", "ljung-box p"}
    assert set(em.serial([0.01] * 50)) == {"autocorrelation"}
    assert set(em.serial(ar[:7], lags=3)) == {"autocorrelation", "ljung-box p"}
