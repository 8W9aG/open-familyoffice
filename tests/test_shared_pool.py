"""The shared-pool weighting: each strategy takes the capital it uses now (#1427)."""

import sys
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from open_familyoffice import backtests, betting_portfolios, capital, portfolio_weights, tick
from open_familyoffice.fields import RegistryError
from open_familyoffice.harness import Settings
from open_familyoffice.portfolio_weights import compute_weights, scaled_down, shared_pool
from open_familyoffice.portfolios import combined, evaluate_portfolio
from open_familyoffice.store import Store
from open_familyoffice.units import SHARED_POOL, WEIGHTINGS, Holding, load
from tests.test_harness import AT, FREE
from tests.test_portfolio_weighting import _read
from tests.test_portfolios import _world
from tests.test_tick import T0, Fetchers, _status, code, root  # noqa: F401 (root is a fixture)
from tests.test_units import _write

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import backtest_portfolios as bp  # noqa: E402

ON = {"SPY": 1.0}


def _even(now):
    """True on an even day: the day on which strategy a is in the market."""
    return now.toordinal() % 2 == 0


# Each strategy is in the market on alternate days, at its full size.
ALTERNATE = {"a": lambda _d, now: {"AAA": 1.0} if _even(now) else {},
             "b": lambda _d, now: {} if _even(now) else {"BBB": 1.0}}  # fmt: skip


def _pooled(cap=None):
    """The test world's portfolio, with equal holdings, under the shared pool."""
    reg, p, records = _world(weights=(None, None))
    p = replace(p, holdings=(Holding("a", None), Holding("b", None)), weighting=SHARED_POOL,
                cap=cap)  # fmt: skip
    return replace(reg, portfolios={"p": p}), p, records


# The rule


def test_two_strategies_that_alternate_each_get_all_the_capital_when_active():
    assert shared_pool({"a": ON, "b": {}}, None) == {"a": 1.0, "b": 0.0}
    assert shared_pool({"a": {}, "b": ON}, None) == {"a": 0.0, "b": 1.0}


def test_two_strategies_active_at_once_are_scaled_so_the_total_is_at_most_1():
    w = shared_pool({"a": {"SPY": 0.75}, "b": {"TLT": -0.75}}, None)
    assert w == {"a": pytest.approx(2 / 3), "b": pytest.approx(2 / 3)}
    assert 0.75 * w["a"] + 0.75 * w["b"] == pytest.approx(1.0)
    # Requests that fit in the pool are given in full.
    assert shared_pool({"a": {"SPY": 0.5}, "b": {"TLT": 0.25}}, None) == {"a": 1.0, "b": 1.0}


def test_the_cap_holds_whatever_the_other_strategies_ask_for():
    w = shared_pool({"a": {"SPY": 1.0, "TLT": 1.0}, "b": {}}, 0.5)
    assert w == {"a": 0.25, "b": 0.0}  # a demand of 2, cut to 0.5 of capital
    w = shared_pool({"a": ON, "b": {"TLT": 0.2}}, 0.5)
    assert (w["a"], w["b"]) == (0.5, 1.0)  # 0.5 + 0.2 fits, so nothing is scaled


def test_a_bar_with_every_strategy_idle_is_all_cash():
    assert shared_pool({"a": {}, "b": {}}, None) == {"a": 0.0, "b": 0.0}
    assert shared_pool({"a": {"SPY": 0.0}}, 0.5) == {"a": 0.0}


def test_a_levered_strategy_alone_is_cut_to_the_pool():
    assert shared_pool({"a": {"SPY": 2.0, "TLT": 1.0}}, None) == {"a": pytest.approx(1 / 3)}


def test_the_pool_scales_down_only_when_the_requests_exceed_it():
    assert scaled_down({"a": 0.75, "b": 0.75}, None)
    assert not scaled_down({"a": 0.5, "b": 0.5}, None)  # exactly the pool
    assert not scaled_down({"a": 0.75, "b": 0.75}, 0.5)


def test_the_dispatch_reads_the_shared_pool_and_gives_a_strategy_with_no_targets_0():
    fixed = {"a": 0.5, "b": 0.5}
    assert compute_weights(SHARED_POOL, fixed, {"a": ON}, {}, None, 0.25) == {"a": 0.25, "b": 0.0}
    assert compute_weights(SHARED_POOL, fixed, {"a": ON}, {}, None) == {"a": 1.0, "b": 0.0}
    assert SHARED_POOL in WEIGHTINGS


def test_the_weights_read_only_the_targets_at_now():
    reg, p, records = _pooled()
    policy = combined(reg, p, records, ALTERNATE)
    out = policy(AT, {})
    assert out == ({"AAA": 1.0} if _even(AT) else {"BBB": 1.0})
    # The rule reads no prices, past or future: only the targets set at now.
    fixed, shares = {"a": 0.5, "b": 0.5}, {"a": ON, "b": {}}
    closes = {"SPY": [100.0, 200.0, 50.0, 400.0]}
    assert compute_weights(SHARED_POOL, fixed, shares, closes, 3) == shared_pool(shares, None)


def test_the_policy_keeps_each_strategys_demand_when_asked():
    reg, p, records = _pooled()
    seen, asked = {}, {}
    combined(reg, p, records, ALTERNATE, seen=seen, asked=asked)(AT, {})
    assert asked[AT] == ({"a": 1.0, "b": 0.0} if _even(AT) else {"a": 0.0, "b": 1.0})
    assert seen[AT] == asked[AT]


# The registry


def test_a_shared_pool_reads_its_cap():
    p = _read(weighting=SHARED_POOL, cap=0.5)
    assert (p.weighting, p.window, p.cap) == (SHARED_POOL, None, 0.5)
    assert _read(weighting=SHARED_POOL).cap is None
    assert _read(weighting=SHARED_POOL, cap=1).cap == 1.0


@pytest.mark.parametrize(
    ("fields", "match"),
    [
        ({"cap": 0.5}, "a cap goes with the shared_pool weighting"),
        ({"weighting": "equal", "cap": 0.5}, "a cap goes with the shared_pool weighting"),
        ({"weighting": SHARED_POOL, "cap": 0}, "the cap is 0: give a share above 0"),
        ({"weighting": SHARED_POOL, "cap": 1.5}, "the cap is 1.5"),
        ({"weighting": SHARED_POOL, "cap": True}, "the cap is True"),
        ({"weighting": SHARED_POOL, "cap": "half"}, "the cap is 'half'"),
        ({"weighting": SHARED_POOL, "window": 5}, "a window goes with a windowed weighting"),
    ],
)  # fmt: skip
def test_a_bad_cap_is_refused(fields, match):
    with pytest.raises(RegistryError, match=match):
        _read(**fields)


def test_the_fingerprint_reads_the_cap_and_keeps_the_others():
    reg, p, _records = _pooled()
    none = backtests.portfolio_fingerprint(reg, p)
    assert backtests.portfolio_fingerprint(reg, replace(p, cap=0.5)) != none


# Betting and contract portfolios


def test_a_betting_portfolio_refuses_the_shared_pool():
    p = betting_portfolios.Portfolio("p", "P", "D", "prelive", (Holding("a", None),),
                                     weighting=SHARED_POOL)  # fmt: skip
    with pytest.raises(ValueError, match="can't weigh its sleeves by shared_pool"):
        betting_portfolios.rebalance(p, {"a": [0.1]})


# The report


def test_the_evaluation_reports_each_strategys_capital_and_the_scaled_share():
    reg, p, records = _pooled()
    e = evaluate_portfolio(reg, records, p, ALTERNATE, AT, Settings(FREE))
    used = e.metrics["capital used a"].value + e.metrics["capital used b"].value
    assert e.metrics["capital used a"].value == pytest.approx(0.5, abs=0.02)
    assert used == pytest.approx(1.0, abs=0.02)  # one strategy at a time, at full size
    assert e.metrics[capital.SCALED_DOWN].value == 0.0
    both = {"a": lambda _d, _n: {"AAA": 1.0}, "b": lambda _d, _n: {"BBB": 1.0}}
    e = evaluate_portfolio(reg, records, replace(p, cap=0.75), both, AT, Settings(FREE))
    assert e.metrics[capital.SCALED_DOWN].value == pytest.approx(1.0, abs=0.02)
    assert e.metrics["capital used a"].value == pytest.approx(0.5, abs=0.02)
    kept = bp._portfolio_record(reg, p, e, AT)
    assert kept["metrics"]["capital used a"] == e.metrics["capital used a"].value
    assert kept["metrics"][capital.SCALED_DOWN] == e.metrics[capital.SCALED_DOWN].value


def test_an_equal_portfolio_reports_no_pool():
    reg, p, records = _world()
    e = evaluate_portfolio(reg, records, p, ALTERNATE, AT, Settings(FREE))
    assert capital.SCALED_DOWN not in e.metrics and "capital used a" not in e.metrics


def test_the_pool_report_of_no_periods_is_0():
    r = capital.pool_report({"a": []}, {"a": []}, None)
    assert (r["capital used a"].value, r[capital.SCALED_DOWN].value) == (0.0, 0.0)
    assert capital.pool_report({}, {}, None) == {capital.SCALED_DOWN: capital.Estimate(0.0)}


def test_the_site_shows_a_shared_pools_capital_used():
    p = _pooled()[1]
    kept = {"capital used a": 0.4, "sharpe": 1.0}
    assert capital.used_by(p, kept) == {"a": 0.4}
    assert capital.used_by(p, {}) == {}
    assert capital.used_by(replace(p, weighting=None), kept) is None
    assert capital.used_by(SimpleNamespace(), kept) is None  # a strategy has no weighting


# Paper trading


def test_the_tick_weighs_a_live_shared_pool_as_the_backtest_does(root, tmp_path):  # noqa: F811
    _status(root, "hold-a", "live")
    _status(root, "pair", "live")
    _write(root, "portfolios", "mix", "name: M\ndescription: D\nstatus: live\n"
           "weighting: shared_pool\ncap: 0.75\nstrategies:\n"
           "  - strategy: hold-a\n  - strategy: pair\n")  # fmt: skip
    store = Store(tmp_path)
    shares = {"hold-a": {"AAA": 1.0}, "pair": {"BBB": 0.5}}
    tick.run(load(root), store, T0, Fetchers(), code(shares))
    want = portfolio_weights.shared_pool(shares, 0.75)  # a asks 0.75, b 0.5: scaled by 0.8
    assert store.ledger("portfolios", "mix")[0]["targets"] == {
        "AAA": pytest.approx(want["hold-a"]),
        "BBB": pytest.approx(0.5 * want["pair"]),
    }
    assert want == {"hold-a": pytest.approx(0.6), "pair": pytest.approx(0.8)}


# The study


import shared_pool_study as study  # noqa: E402


def test_the_study_runs_each_portfolio_equal_pooled_and_capped():
    p = replace(_pooled()[1], holdings=(Holding("a", 0.7), Holding("b", 0.3)), weighting=None)
    runs = study.variants(p)
    assert [n for n, _ in runs] == ["equal", SHARED_POOL, "shared_pool cap 0.5"]
    assert [(u.weighting, u.cap) for _, u in runs] == [("equal", None), (SHARED_POOL, None),
                                                      (SHARED_POOL, 0.5)]  # fmt: skip
    assert all(h.weight is None for _, u in runs for h in u.holdings)
    assert [h.strategy for h in study.event_portfolio().holdings] == list(study.EVENTS)


def test_the_study_counts_the_active_strategies_over_the_bills():
    assert study.active({"a": [0.01, 0.001], "b": [0.001, 0.001]}, [0.001, 0.001]) == [1, 0]
    assert study.vol_by_active([0.1, 0.1, 0.2], [1, 1, 2], 4.0) == {1: 0.0}


def test_the_study_page_has_a_row_for_each_run():
    reg, p, records = _pooled()
    e = evaluate_portfolio(reg, records, p, ALTERNATE, AT, Settings(FREE))
    r = study.row(e)
    assert set(study.COLUMNS) <= set(r) and set(r["capital used"]) == {"a", "b"}
    assert r[capital.SCALED_DOWN] == 0.0
    flat = {**r, "sharpe": float("nan")}
    text = study.page({"p": {"equal": flat, SHARED_POOL: r}}, AT)
    assert "| p | equal |" in text and "| p | shared_pool |" in text
    assert "| – |" in text  # a NaN Sharpe ratio
    assert "- p, shared_pool: 1:" in text and "Not run" not in text
    assert "Not run to the end yet: q, r." in study.page({}, AT, ["q", "r"])
