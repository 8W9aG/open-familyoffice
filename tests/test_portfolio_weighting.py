"""A portfolio's weighting rule: fixed, equal or by inverse volatility (#612)."""

import statistics
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
from scipy.optimize import minimize

from open_familyoffice import portfolio_weights, tick
from open_familyoffice.fields import RegistryError
from open_familyoffice.portfolios import _tail_closes, close_values, combined, weights
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Holding, Portfolio, _portfolio, load
from tests.test_harness import AT
from tests.test_portfolios import _world
from tests.test_tick import T0, Fetchers, _status, code, root  # noqa: F401 (root is a fixture)
from tests.test_units import _write

EQUAL = Portfolio("p", "P", "D", "prelive", (Holding("a", None), Holding("b", None)))
INVERSE = replace(EQUAL, weighting="inverse_volatility", window=3)


def _read(**fields):
    held = fields.pop("strategies", [{"strategy": "a"}, {"strategy": "b"}])
    return _portfolio(Path("p.yaml"), {"name": "P", "description": "D", "status": "prelive",
                                       "strategies": held, **fields})  # fmt: skip


# The registry


def test_a_portfolio_reads_its_weighting_and_window():
    assert _read(weighting="equal").weighting == "equal"
    for rule in ("inverse_volatility", "hrp", "shrunk_min_variance"):
        p = _read(weighting=rule, window=60)
        assert (p.weighting, p.window) == (rule, 60)
    assert (_read().weighting, _read().window) == (None, None)


@pytest.mark.parametrize(
    ("fields", "match"),
    [
        ({"weighting": "unknown"}, r"^p\.yaml: weighting 'unknown' is not one of equal, "),
        ({"weighting": "equal", "strategies": [{"strategy": "a", "weight": 0.5},
                                               {"strategy": "b", "weight": 0.5}]},
         "^p.yaml: give fixed weights or a weighting, not both$"),
        ({"weighting": "inverse_volatility"}, "a window goes with a windowed weighting"),
        ({"weighting": "hrp"}, "a window goes with a windowed weighting"),
        ({"weighting": "shrunk_min_variance"}, "a window goes with a windowed weighting"),
        ({"weighting": "equal", "window": 5}, "a window goes with a windowed weighting"),
        ({"window": 5}, "a window goes with a windowed weighting"),
        ({"weighting": "inverse_volatility", "window": 1}, "the window is 1: give 2 bars or more"),
        ({"weighting": "inverse_volatility", "window": True}, "the window is True"),
        ({"weighting": "inverse_volatility", "window": 2.5}, "the window is 2.5"),
    ],
)  # fmt: skip
def test_a_bad_weighting_is_refused(fields, match):
    with pytest.raises(RegistryError, match=match):
        _read(**fields)
    assert _read(weighting="inverse_volatility", window=2).window == 2


# The weights


def test_fixed_and_equal_weights_need_no_prices():
    fixed = Portfolio("p", "P", "D", "prelive", (Holding("a", 0.7), Holding("b", 0.3)))
    assert weights(fixed, {"a": {}, "b": {}}, {}) == {"a": 0.7, "b": 0.3}
    assert weights(replace(EQUAL, weighting="equal"), {}, {}) == {"a": 0.5, "b": 0.5}


def test_inverse_volatility_weighs_each_strategy_by_one_over_its_book_s_volatility():
    closes = {"AAA": [100.0, 101.0, 100.0, 101.0], "BBB": [100.0, 103.0, 100.0, 103.0]}
    shares = {"a": {"AAA": 1.0}, "b": {"BBB": 0.5}}
    got = weights(INVERSE, shares, closes)

    def spread(xs, w):
        return statistics.stdev(w * (xs[-1 - k] / xs[-2 - k] - 1) for k in range(3))

    va, vb = spread(closes["AAA"], 1.0), spread(closes["BBB"], 0.5)
    assert got["a"] / got["b"] == pytest.approx(vb / va)
    assert sum(got.values()) == pytest.approx(1.0)


def test_a_strategy_with_no_readable_volatility_has_no_weight():
    closes = {"AAA": [100.0, 101.0, 100.0, 101.0], "BBB": [100.0, 101.0]}
    assert weights(INVERSE, {"a": {"AAA": 1.0}, "b": {"BBB": 1.0}}, closes) == {"a": 1.0, "b": 0.0}
    assert weights(INVERSE, {"a": {"AAA": 1.0}, "b": {}}, closes) == {"a": 1.0, "b": 0.0}  # cash
    assert weights(INVERSE, {"a": {"AAA": 1.0}, "b": {"CCC": 1.0}}, closes)["b"] == 0.0
    zero = {**closes, "BBB": [100.0, 0.0, 100.0, 101.0]}
    assert weights(INVERSE, {"a": {"AAA": 1.0}, "b": {"BBB": 1.0}}, zero)["b"] == 0.0


def test_an_unreadable_strategy_doesn_t_stop_the_next_one_s_weight():
    closes = {"AAA": [100.0, 101.0, 100.0, 101.0], "BBB": [100.0, 101.0]}
    shares = {"b": {"BBB": 1.0}, "a": {"AAA": 1.0}}  # b, first, can't be read
    assert weights(INVERSE, shares, closes) == {"a": 1.0, "b": 0.0}


def test_with_no_readable_volatility_at_all_the_weights_are_equal():
    assert weights(INVERSE, {"a": {}, "b": {}}, {}) == {"a": 0.5, "b": 0.5}
    assert weights(replace(INVERSE, window=None), {"a": {"AAA": 1.0}}, {}) == {"a": 0.5,
                                                                              "b": 0.5}  # fmt: skip


def test_the_closes_skip_a_bar_with_no_close():
    assert close_values([Bar("1", {"Close": 2.0}), Bar("2", {"value": 3.0})]) == [2.0]


# The harness and the tick


def test_the_harness_weighs_by_inverse_volatility_from_the_bars_up_to_now():
    reg, p, records = _world()
    p = replace(p, holdings=(Holding("a", None), Holding("b", None)),
                weighting="inverse_volatility", window=20)  # fmt: skip
    targets = {"a": lambda _d, _n: {"AAA": 1.0}, "b": lambda _d, _n: {"BBB": 0.25}}
    out = combined(reg, p, records, targets)(AT, {})
    # b holds a quarter of BBB, so its book is far calmer, and it gets the larger weight.
    assert out["BBB"] / 0.25 > out["AAA"] and out["AAA"] + out["BBB"] / 0.25 == pytest.approx(1)
    equal = combined(reg, replace(p, weighting=None, window=None), records, targets)(AT, {})
    assert equal == {"AAA": 0.5, "BBB": 0.125}


def test_the_tick_weighs_a_portfolio_by_its_rule(root, tmp_path):  # noqa: F811
    _status(root, "hold-a", "live")
    _status(root, "pair", "live")
    _write(root, "portfolios", "mix", "name: M\ndescription: D\nstatus: live\n"
           "weighting: inverse_volatility\nwindow: 5\nstrategies:\n"
           "  - strategy: hold-a\n  - strategy: pair\n")  # fmt: skip
    store = Store(tmp_path)
    tick.run(
        load(root), store, T0, Fetchers(), code({"hold-a": {"AAA": 1.0}, "pair": {"BBB": 1.0}})
    )
    # The fake fetchers give one bar, too few for a volatility, so the weights are equal.
    assert store.ledger("portfolios", "mix")[0]["targets"] == {"AAA": 0.5, "BBB": 0.5}


def test_the_tick_reads_the_stored_closes_for_inverse_volatility(root, tmp_path):  # noqa: F811
    from datetime import timedelta

    from open_familyoffice.store.store import LEDGERS
    from open_familyoffice.units import Source

    _status(root, "hold-a", "live")
    _status(root, "pair", "live")
    _write(root, "portfolios", "mix", "name: M\ndescription: D\nstatus: live\n"
           "weighting: inverse_volatility\nwindow: 4\nstrategies:\n"
           "  - strategy: hold-a\n  - strategy: pair\n")  # fmt: skip
    store = Store(tmp_path)
    for ticker, swing in (("AAA", 0.01), ("BBB", 0.03)):
        for day in range(8):
            t = T0 - timedelta(days=10 - day)
            close = 100.0 * (1 + swing if day % 2 else 1.0)
            store.record(Source("prices", ticker), [Bar(t.isoformat(), {"Close": close})], t)
    tick.run(
        load(root), store, T0, Fetchers(), code({"hold-a": {"AAA": 1.0}, "pair": {"BBB": 1.0}})
    )
    targets = store.ledger("portfolios", "mix")[0]["targets"]
    assert targets["AAA"] > targets["BBB"] > 0  # AAA swings less, so hold-a weighs more
    assert sorted(p.name for p in (tmp_path / LEDGERS).iterdir()) == ["portfolios", "strategies"]


def test_hrp_downweights_correlated_cluster_relative_to_inverse_volatility():
    rng = np.random.default_rng(7)
    t = 120
    f1 = rng.normal(0.0, 0.01, t)
    f2 = rng.normal(0.0, 0.01, t)
    # Strategies a and b share factor f1; strategy c is independent with matching volatility.
    mat = np.column_stack([f1, f1 + rng.normal(0.0, 0.001, t), f2])
    w_iv = portfolio_weights.inverse_volatility_weights(mat)
    w_hrp = portfolio_weights.hrp_weights(mat)
    assert w_iv.sum() == pytest.approx(1.0) and w_hrp.sum() == pytest.approx(1.0)
    assert np.all(w_hrp > 0.0)
    # HRP splits risk between the {a, b} cluster and {c}, so c gets far more weight than under IV.
    assert w_hrp[2] > w_iv[2] + 0.1
    assert w_hrp[2] > w_hrp[0] + 0.15
    # Single-column matrix returns [1.0].
    assert portfolio_weights.hrp_weights(mat[:, :1]).tolist() == [1.0]
    # Four-asset tree recurses on both left and right halves.
    mat4 = np.column_stack([f1, f1 + rng.normal(0.0, 0.001, t), f2, f2 + rng.normal(0.0, 0.001, t)])
    w4 = portfolio_weights.hrp_weights(mat4)
    assert w4.sum() == pytest.approx(1.0) and np.all(w4 > 0.0)
    # Zero-variance cluster falls back cleanly to equal 0.5 bisection.
    zero_mat = np.column_stack([f1, -f1])
    w_zero = portfolio_weights.hrp_weights(zero_mat)
    assert w_zero.tolist() == pytest.approx([0.5, 0.5])
    # Exact 5-asset clustering order distinguishes sqrt(0.5*(1 - corr)) from shifted distances.
    mat5 = np.random.default_rng(1).normal(size=(8, 5))
    w5 = portfolio_weights.hrp_weights(mat5)
    assert w5 == pytest.approx(
        [0.06805202, 0.46254931, 0.22277283, 0.18111219, 0.06551365], abs=1e-6
    )


def test_ledoit_wolf_and_long_only_min_variance_match_scipy():
    rng = np.random.default_rng(11)
    # Three strategies with unequal variances and a boundary (zero-weight) solution.
    z = rng.normal(0.0, 1.0, (80, 3))
    mat = np.column_stack([0.005 * z[:, 0], 0.02 * (0.8 * z[:, 0] + 0.6 * z[:, 1]), 0.01 * z[:, 2]])
    shrunk = portfolio_weights.ledoit_wolf_cc(mat)
    sample = np.cov(mat, rowvar=False, ddof=0)
    assert shrunk.shape == (3, 3)
    assert np.allclose(shrunk, shrunk.T)
    assert np.allclose(np.diag(shrunk), np.diag(sample))
    # Single-asset covariance returns the 1x1 sample variance.
    assert portfolio_weights.ledoit_wolf_cc(mat[:, :1]).shape == (1, 1)
    # Exact constant-correlation sample (2 assets -> target == sample -> gamma == 0 -> delta = 1).
    s2 = portfolio_weights.ledoit_wolf_cc(mat[:, :2])
    assert np.allclose(s2, np.cov(mat[:, :2], rowvar=False, ddof=0))
    # Exact Ledoit-Wolf Appendix B shrinkage check (different variances + off-diagonal terms).
    t, k = mat.shape
    xc = mat - mat.mean(axis=0)
    sd = np.sqrt(np.diag(sample))
    r_bar = float((np.sum(sample / np.outer(sd, sd)) - k) / (k * (k - 1)))
    target = r_bar * np.outer(sd, sd)
    np.fill_diagonal(target, np.diag(sample))
    pi_ref = sum(
        float(np.mean((xc[:, i] * xc[:, j] - sample[i, j]) ** 2))
        for i in range(k)
        for j in range(k)
    )
    rho_ref = sum(float(np.mean((xc[:, i] ** 2 - sample[i, i]) ** 2)) for i in range(k)) + sum(
        0.5
        * r_bar
        * (
            (sd[j] / sd[i])
            * float(np.mean((xc[:, i] ** 2 - sample[i, i]) * (xc[:, i] * xc[:, j] - sample[i, j])))
            + (sd[i] / sd[j])
            * float(np.mean((xc[:, j] ** 2 - sample[j, j]) * (xc[:, i] * xc[:, j] - sample[i, j])))
        )
        for i in range(k)
        for j in range(k)
        if i != j
    )
    gamma_ref = float(np.sum((target - sample) ** 2))
    delta_ref = float(np.clip((pi_ref - rho_ref) / (gamma_ref * t), 0.0, 1.0))
    assert 0.0 < delta_ref < 1.0
    assert np.allclose(shrunk, delta_ref * target + (1.0 - delta_ref) * sample, atol=1e-12)
    # Negative raw shrinkage clips to 0.0 (returns unshrunk sample covariance).
    neg_delta_mat = np.array(
        [
            [0.62, 0.62, 0.34, 2.66],
            [2.60, 2.63, 2.59, 7.22],
            [-0.38, -0.29, -0.34, -1.39],
            [0.28, 0.42, 0.37, 0.78],
            [1.48, 1.44, 1.57, 9.23],
            [-0.08, -0.09, -0.17, 1.04],
        ]
    )
    assert np.allclose(
        portfolio_weights.ledoit_wolf_cc(neg_delta_mat),
        np.cov(neg_delta_mat, rowvar=False, ddof=0),
        atol=1e-12,
    )
    # Simplex projection handles both multi-active (4 of 5) and single-active (1 of 3) vectors.
    p5 = portfolio_weights._project_simplex(np.array([0.5, 0.4, 0.3, 0.2, -5.0]))
    assert p5 == pytest.approx([0.4, 0.3, 0.2, 0.1, 0.0])
    assert portfolio_weights._project_simplex(np.array([5.0, 0.0, 0.0])) == pytest.approx(
        [1.0, 0.0, 0.0]
    )

    # Compare FISTA long-only min-var against SciPy SLSQP on interior and boundary solutions.
    w_fista = portfolio_weights.long_only_min_variance(shrunk)
    res = minimize(
        lambda w: 0.5 * float(w @ shrunk @ w),
        np.full(3, 1 / 3),
        jac=lambda w: shrunk @ w,
        bounds=[(0.0, 1.0)] * 3,
        constraints={"type": "eq", "fun": lambda w: np.sum(w) - 1.0},
        tol=1e-13,
    )
    assert res.success
    assert w_fista == pytest.approx(res.x, abs=1e-7)
    assert portfolio_weights.long_only_min_variance(np.array([[0.01]])).tolist() == [1.0]
    assert portfolio_weights.long_only_min_variance(np.zeros((3, 3))).tolist() == pytest.approx(
        [1 / 3, 1 / 3, 1 / 3]
    )


def test_hrp_from_covariance_gives_hrp_weights_and_follows_a_raised_correlation():
    rng = np.random.default_rng(11)
    mat = rng.normal(0.0, 0.01, (200, 3))
    cov = np.cov(mat, rowvar=False, ddof=1)
    assert portfolio_weights.hrp_from_covariance(cov) == pytest.approx(
        portfolio_weights.hrp_weights(mat)
    )
    assert portfolio_weights.hrp_from_covariance(cov[:1, :1]).tolist() == [1.0]
    # Raising the correlation of the first two makes them one cluster, so the third gains.
    sd = np.sqrt(np.diag(cov))
    raised = cov.copy()
    raised[0, 1] = raised[1, 0] = 0.9 * sd[0] * sd[1]
    assert portfolio_weights.hrp_from_covariance(raised)[2] > (
        portfolio_weights.hrp_from_covariance(cov)[2] + 0.05
    )


def test_hrp_and_shrunk_min_variance_work_in_weights_and_combined():
    reg, p, records = _world()
    targets = {"a": lambda _d, _n: {"AAA": 1.0}, "b": lambda _d, _n: {"BBB": 0.25}}
    for rule in ("hrp", "shrunk_min_variance"):
        pw = replace(
            p, holdings=(Holding("a", None), Holding("b", None)), weighting=rule, window=20
        )
        out = combined(reg, pw, records, targets)(AT, {})
        assert out["BBB"] / 0.25 > out["AAA"]
        assert out["AAA"] + out["BBB"] / 0.25 == pytest.approx(1.0)
    # _tail_closes stops at the requested count, skips bars lacking Close, and handles short inputs.
    bars = [Bar(str(i), {"Close": float(i)} if i != 3 else {"value": 9.0}) for i in range(6)]
    assert _tail_closes(bars, 3) == [2.0, 4.0, 5.0]
    assert _tail_closes(bars[:2], 5) == [0.0, 1.0]
    # Zero-spread books are excluded by book_returns, exact returns match, and FISTA stops cleanly.
    active, mat = portfolio_weights.book_returns(
        {"flat": {"AAA": 1.0}, "live": {"BBB": 1.0}},
        {"AAA": [10.0] * 6, "BBB": [10.0, 10.5, 10.1, 10.8, 10.2, 11.0]},
        window=5,
    )
    assert active == ["live"] and mat.shape == (5, 1)
    assert mat[:, 0] == pytest.approx(
        [
            10.5 / 10.0 - 1.0,
            10.1 / 10.5 - 1.0,
            10.8 / 10.1 - 1.0,
            10.2 / 10.8 - 1.0,
            11.0 / 10.2 - 1.0,
        ]
    )
    near_collinear = np.array([[1.0, 1.0 - 1e-4], [1.0 - 1e-4, 1.0 + 1e-4]])
    w_nc = portfolio_weights.long_only_min_variance(near_collinear)
    assert w_nc.sum() == pytest.approx(1.0) and w_nc[0] == pytest.approx(0.65317989, abs=1e-6)
    # Passing an explicit custom feed to combined() uses that feed rather than incremental().
    seen_feeds: list[object] = []

    def custom_feed(bars, now, backfill=None):
        seen_feeds.append(now)
        return []

    pw_custom = replace(
        p, holdings=(Holding("a", None), Holding("b", None)), weighting="hrp", window=20
    )
    combined(reg, pw_custom, records, targets, feed=custom_feed)(AT, {})
    assert seen_feeds and all(t == AT for t in seen_feeds)


def test_hrp_from_covariance_splits_two_equal_blocks_in_half():
    # Two pairs, each correlated 0.9 within and 0 across, with equal variances: each pair
    # gets half, and each member a quarter. A split of 1 and 3 would not give this.
    block = np.array([[1.0, 0.9], [0.9, 1.0]])
    cov = np.block([[block, np.zeros((2, 2))], [np.zeros((2, 2)), block]])
    assert portfolio_weights.hrp_from_covariance(cov).tolist() == pytest.approx([0.25] * 4)
