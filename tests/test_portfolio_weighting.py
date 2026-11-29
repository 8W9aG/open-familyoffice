"""A portfolio's weighting rule: fixed, equal or by inverse volatility (#612)."""

import statistics
from dataclasses import replace
from pathlib import Path

import pytest

from open_familyoffice import tick
from open_familyoffice.fields import RegistryError
from open_familyoffice.portfolios import close_values, combined, weights
from open_familyoffice.store import Bar, Store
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
    p = _read(weighting="inverse_volatility", window=60)
    assert (p.weighting, p.window) == ("inverse_volatility", 60)
    assert (_read().weighting, _read().window) == (None, None)


@pytest.mark.parametrize(
    ("fields", "match"),
    [
        ({"weighting": "hrp"}, "weighting"),
        ({"weighting": "equal", "strategies": [{"strategy": "a", "weight": 0.5},
                                               {"strategy": "b", "weight": 0.5}]},
         "^p.yaml: give fixed weights or a weighting, not both$"),
        ({"weighting": "inverse_volatility"}, "a window goes with inverse_volatility"),
        ({"weighting": "equal", "window": 5}, "a window goes with inverse_volatility"),
        ({"window": 5}, "a window goes with inverse_volatility, and only with it$"),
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

    from open_familyoffice.store import LEDGERS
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
