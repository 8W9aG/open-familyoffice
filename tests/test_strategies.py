"""The strategy interface: finding a strategy's code, and checking its targets."""

import sys
import types
from datetime import UTC, datetime

import pytest

from open_familyoffice import strategies
from open_familyoffice.store import Bar
from open_familyoffice.strategies import Data, StrategyError, checked, implementation
from open_familyoffice.units import Registry, Source, Strategy, Ticker

S = Strategy("pair", "P", "D", "daily", "live", ("AAA", "BBB"), ())


def test_a_strategy_with_no_module_has_no_code():
    assert implementation("no-such-strategy") is None


def test_a_strategy_module_gives_its_targets_function(monkeypatch):
    module = types.ModuleType("open_familyoffice.strategies.hold_spy")
    module.targets = lambda data, now: {"SPY": 1.0}
    monkeypatch.setitem(sys.modules, "open_familyoffice.strategies.hold_spy", module)
    assert implementation("hold-spy") is module.targets


def test_a_missing_dependency_of_a_strategy_is_an_error(monkeypatch):
    def fail(name):
        raise ModuleNotFoundError("No module named 'nope'", name="nope")

    monkeypatch.setattr(strategies.importlib, "import_module", fail)
    with pytest.raises(ModuleNotFoundError, match="nope"):
        implementation("anything")


def test_targets_within_the_rules_pass():
    assert checked(S, {"AAA": 0.6, "BBB": -0.4}) == {"AAA": 0.6, "BBB": -0.4}
    assert checked(S, {}) == {}


@pytest.mark.parametrize(
    ("targets", "message"),
    [
        ({"CCC": 0.1}, "pair: 'CCC' is not one of its tickers"),
        ({"AAA": float("nan")}, "pair: the share of AAA is not finite"),
        ({"AAA": float("inf")}, "pair: the share of AAA is not finite"),
        ({"AAA": 0.7, "BBB": -0.4}, "pair: the shares sum to more than 1"),
    ],
)
def test_targets_that_break_the_rules_are_an_error(targets, message):
    with pytest.raises(StrategyError, match=message):
        checked(S, targets)


def test_the_data_gives_a_tickers_first_source():
    first, second = Source("prices", "A"), Source("other", "A2")
    reg = Registry(
        {}, {"AAA": Ticker("AAA", "A", "equities", "V", True, "USD", (first, second))}, {}, {}
    )
    bars = [Bar("2026-01-01T00:00:00+00:00", {"Close": 1.0})]
    assert Data(reg, {first: bars, second: []}).ticker("AAA") == bars


def test_each_strategy_reads_its_series_at_its_own_bars_and_one_run_cant_mix_them(tmp_path):
    from dataclasses import replace

    from open_familyoffice.cash import RISK_FREE
    from open_familyoffice.schedule import bar_horizon
    from open_familyoffice.store import Bar, Store
    from tests.test_harness import _registry

    registry, daily = _registry(["AAA"])
    hourly = replace(daily, id="h", horizon="hourly")
    aaa = Source("prices", "AAA")
    store = Store(tmp_path)
    store.record(aaa, [Bar("2026-01-02T05:00:00+00:00", {"Close": 1.0})], datetime.now(UTC))
    store.record(aaa, [Bar("2026-01-02T15:30:00+00:00", {"Close": 2.0})], datetime.now(UTC),
                 "hourly")  # fmt: skip
    assert [r["values"] for r in strategies.records(registry, store, [daily])[aaa]] == [
        {"Close": 1.0}
    ]
    found = strategies.records(registry, store, [hourly])
    assert [r["values"] for r in found[aaa]] == [{"Close": 2.0}]
    assert found[RISK_FREE] == []  # the bill rate is daily, and none is stored here
    with pytest.raises(ValueError, match=r"^prices/AAA is read as hourly and as daily bars"):
        strategies.records(registry, store, [daily, hourly])
    assert [bar_horizon(h) for h in ("hourly", "daily", "weekly", "monthly", "quarterly")] == [
        "hourly", "daily", "daily", "daily", "daily"]  # fmt: skip
