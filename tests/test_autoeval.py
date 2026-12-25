"""Each strategy is evaluated on the Volume once for each version of it (#876)."""

# Reads data: open_familyoffice, units

import importlib.util
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import pytest

from open_familyoffice import autoeval, strategies
from open_familyoffice.backtests import fingerprint
from open_familyoffice.evaluation.evaluation import Check, Estimate, Evaluation
from open_familyoffice.evaluation.verdict import PROTOCOL, PROTOCOL_VERSION
from open_familyoffice.phases import simulated, source_keys
from open_familyoffice.store.store import Bar
from open_familyoffice.units import Registry, Source
from tests.test_harness import _registry, _walk

NOW = datetime(2026, 11, 30, 4, 37, tzinfo=UTC)
AAA = Source("prices", "AAA")


def _world(tmp_path, tickers=("AAA",), status="prelive"):
    """A registry of one strategy "s", and a store with its prices unless none are asked for."""
    registry, s = _registry(list(tickers))
    s = replace(s, status=status)
    registry = Registry(registry.datasets, registry.tickers, {"s": s}, {})
    return registry, s, autoeval.Evaluations(tmp_path)


def _prices(store, ticker="AAA", days=400):
    for line in _walk(days, 1):
        store.record(Source("prices", ticker), [Bar(line["time"], line["values"])], NOW)


def _fake(verdict="candidate"):
    """An evaluator that records a plain evaluation, without the harness, and lists its calls."""
    calls = []

    def run(registry, store, unit, now):
        assert "s" in registry.strategies or unit.id in registry.strategies  # the run's registry
        calls.append(unit.id)
        e = Evaluation("strategies", unit.id, now.isoformat(), now.isoformat(), now.isoformat(),
                       1, {"dsr": Estimate(0.5), PROTOCOL: Estimate(PROTOCOL_VERSION)},
                       (Check("c", True, "r"),), verdict,
                       fingerprint=fingerprint(unit))  # fmt: skip
        store.evaluate(e)
        return e

    run.calls = calls
    return run


def test_a_new_strategy_is_evaluated_once_and_an_unchanged_one_not_again(tmp_path):
    registry, s, store = _world(tmp_path)
    _prices(store)
    fake = _fake()
    assert autoeval.run(registry, store, NOW, evaluate_unit=fake) == {"s": "evaluated: candidate"}
    assert autoeval.run(registry, store, NOW, evaluate_unit=fake) == {}  # its version is done
    assert fake.calls == ["s"]


def test_a_changed_strategy_is_evaluated_again(tmp_path):
    registry, s, store = _world(tmp_path)
    _prices(store)
    fake = _fake()
    autoeval.run(registry, store, NOW, evaluate_unit=fake)
    changed = replace(s, parameters={"lookback": 20})
    registry = Registry(registry.datasets, registry.tickers, {"s": changed}, {})
    assert autoeval.run(registry, store, NOW, evaluate_unit=fake) == {"s": "evaluated: candidate"}
    assert fake.calls == ["s", "s"]


def test_an_old_record_with_no_fingerprint_counts_as_stale(tmp_path):
    registry, s, store = _world(tmp_path)
    _prices(store)
    store.evaluate(
        Evaluation(
            "strategies",
            "s",
            NOW.isoformat(),
            NOW.isoformat(),
            NOW.isoformat(),
            1,
            {},
            (),
            "candidate",
        )
    )  # before #876
    assert store.latest("s", fingerprint(s)) == (None, None)
    assert autoeval.run(registry, store, NOW, evaluate_unit=_fake()) == {
        "s": "evaluated: candidate"
    }


def test_a_strategy_with_no_data_yet_is_skipped_and_is_no_trial(tmp_path):
    registry, s, store = _world(tmp_path, ("AAA", "BBB"))
    _prices(store)  # AAA only
    fake = _fake()
    report = autoeval.run(registry, store, NOW, evaluate_unit=fake)
    assert report == {"s": "skipped: no data yet for prices/BBB"}
    assert fake.calls == [] and store.evaluations("strategies", "s") == []
    assert store.failures("s") == []


def test_a_failed_evaluation_is_recorded_and_not_retried_until_the_strategy_changes(tmp_path):
    registry, s, store = _world(tmp_path)
    _prices(store)

    def broken(registry, store, unit, now):
        raise ValueError("0 shared time(s): " + "x" * 400)

    report = autoeval.run(registry, store, NOW, evaluate_unit=broken)
    assert report["s"].startswith("failed: ValueError: 0 shared time(s)")
    assert len(report["s"]) == 300
    (failure,) = store.failures("s")
    assert failure["fingerprint"] == fingerprint(s) and failure["at"] == NOW.isoformat()
    assert failure["reason"].startswith("ValueError: 0 shared") and len(failure["reason"]) == 300
    assert autoeval.run(registry, store, NOW, evaluate_unit=broken) == {}  # not retried


def test_the_cap_and_the_budget_leave_the_rest_for_the_next_run(tmp_path):
    registry, s, store = _world(tmp_path)
    _prices(store)
    many = {f"s{i}": replace(s, id=f"s{i}") for i in range(3)}
    registry = Registry(registry.datasets, registry.tickers, many, {})
    fake = _fake()
    report = autoeval.run(registry, store, NOW, cap=2, evaluate_unit=fake)
    assert report == {"s0": "evaluated: candidate", "s1": "evaluated: candidate",
                      "s2": "waits: for the next run"}  # fmt: skip
    ticks = iter([0.0, 0.0, 99.0])  # the start, then before each strategy
    report = autoeval.run(registry, store, NOW, budget=10, clock=lambda: next(ticks),
                          evaluate_unit=fake)  # fmt: skip
    assert report == {"s2": "evaluated: candidate"}
    assert autoeval.CAP == 3 and autoeval.BUDGET == 40 * 60


def test_only_prelive_and_live_strategies_are_evaluated(tmp_path):
    registry, s, store = _world(tmp_path, status="retired")
    _prices(store)
    assert autoeval.run(registry, store, NOW, evaluate_unit=_fake()) == {}
    live = Registry(registry.datasets, registry.tickers, {"s": replace(s, status="live")}, {})
    assert autoeval.run(live, store, NOW, evaluate_unit=_fake()) == {"s": "evaluated: candidate"}


def test_evaluate_one_runs_the_harness_and_stamps_the_fingerprint(tmp_path, monkeypatch):
    registry, s, store = _world(tmp_path)
    _prices(store)
    with pytest.raises(ValueError, match="^s has no rule, and no code in strategies/$"):
        autoeval.evaluate_one(registry, store, s, NOW)
    monkeypatch.setattr(strategies, "implementation", lambda sid: lambda data, now: {"AAA": 1.0})
    result = autoeval.evaluate_one(registry, store, s, NOW)
    assert result.fingerprint == fingerprint(s)
    taxed = next(c.reason for c in result.checks if c.name == "tax")
    assert "under uk" in taxed  # the default regime, as evaluate_strategy's
    nz = autoeval.evaluate_one(registry, store, s, NOW, regime="nz")
    assert "under nz" in next(c.reason for c in nz.checks if c.name == "tax")
    assert store.evaluations("strategies", "s")[0] == result
    assert store.latest("s", fingerprint(s)) == (nz, None)
    seen_settings = []
    real_eval = autoeval.evaluated
    monkeypatch.setattr(
        autoeval,
        "evaluated",
        lambda reg, recs, u, code, at, settings, **kw: (
            seen_settings.append(settings) or real_eval(reg, recs, u, code, at, settings, **kw)
        ),
    )
    autoeval.evaluate_one(registry, store, s, NOW)
    assert seen_settings[0].graphs == store.graph
    # The bundle stays under the store's root, the Volume on Modal, without the reader (#3216).
    monkeypatch.setattr(simulated, "default_root", lambda: tmp_path / "this machine's cache")
    autoeval.evaluate_one(registry, store, s, NOW)
    assert not simulated.default_root().exists()
    cached = simulated.load("strategies", "s", NOW, store.root / "simulations")
    assert cached.settings == replace(seen_settings[0], graphs=None)
    assert cached.simulated.unit == "s" and source_keys.stale(cached.sources) == []
    autoeval.evaluate_one(registry, store, replace(s, id="other"), NOW)  # not in the registry
    assert simulated.load("strategies", "other", NOW, store.root / "simulations") is None


def test_the_modal_function_runs_after_the_tick_and_commits(monkeypatch):
    path = Path(__file__).resolve().parents[1] / "scripts" / "modal_app.py"
    spec = importlib.util.spec_from_file_location("modal_app", path)
    modal_app = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modal_app)
    calls = []
    monkeypatch.setattr(autoeval, "run", lambda reg, store, now: calls.append(store.root) or {})
    monkeypatch.setattr(modal_app.volume, "reload", lambda: calls.append("reload"))
    monkeypatch.setattr(modal_app.volume, "commit", lambda: calls.append("commit"))
    modal_app.tick.local("evaluate-new")
    assert calls == ["reload", Path("/data"), "commit"]
