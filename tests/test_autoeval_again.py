"""An evaluation from before a change to the decision rule is judged again (#3954)."""

# Reads data: open_familyoffice, units

import json
from dataclasses import replace
from datetime import timedelta

import pytest

from open_familyoffice import autoeval, strategies
from open_familyoffice.backtests import fingerprint
from open_familyoffice.costs.costs import VENUES
from open_familyoffice.evaluation import verdict
from open_familyoffice.evaluation.evaluation import Estimate
from open_familyoffice.evaluation.harness import Settings
from open_familyoffice.evaluation.trials import Ledger
from open_familyoffice.evaluation.verdict import PROTOCOL, PROTOCOL_VERSION
from open_familyoffice.phases import out_of_date, simulated, strategy_phases
from open_familyoffice.units import Registry
from tests.test_autoeval import NOW, _fake, _prices, _world

LATER = NOW + timedelta(hours=1)
SETTINGS = Settings(VENUES[autoeval.VENUE], autoeval.REGIME)
OLD_PROTOCOL = verdict.applies(False) - 1


def _old(store, unit, verdict="candidate", protocol=OLD_PROTOCOL, at=NOW):
    """Keep an evaluation of the unit's current version from an older rule, or an unnamed one."""
    e = _fake(verdict)(Registry({}, {}, {unit.id: unit}, {}), store, unit, at)
    path = store.root / "evaluations" / "strategies" / f"{unit.id}.jsonl"
    metrics = {"dsr": Estimate(0.5)} | ({PROTOCOL: Estimate(protocol)} if protocol else {})
    e = replace(e, metrics=metrics)
    path.write_text(json.dumps(e.to_dict()) + "\n")
    return e


def _again(calls, verdict="rejected"):
    """A judge that lists its calls and records under the current rule."""
    fake = _fake(verdict)

    def run(registry, store, unit, now, old):
        calls.append((unit.id, old.verdict))
        return fake(registry, store, unit, now)

    return run


@pytest.fixture
def held(tmp_path, monkeypatch):
    """A registry of one strategy that holds AAA, and a store with its evaluation by the harness."""
    registry, s, store = _world(tmp_path)
    _prices(store)
    monkeypatch.setattr(simulated, "default_root", lambda: tmp_path / "this machine's cache")
    monkeypatch.setattr(strategies, "implementation", lambda sid: lambda data, now: {"AAA": 1.0})
    return registry, s, store, autoeval.evaluate_one(registry, store, s, NOW)


@pytest.mark.parametrize(("protocol", "due"), [(None, True), (OLD_PROTOCOL, True),
                                               (PROTOCOL_VERSION, False)])  # fmt: skip
def test_only_an_out_of_date_evaluation_is_due(tmp_path, protocol, due):
    registry, s, store = _world(tmp_path)
    _prices(store)
    _old(store, s, protocol=protocol)
    calls = []
    report = autoeval.run(registry, store, LATER, again=_again(calls))
    assert report == ({"s": "evaluated: rejected (was candidate)"} if due else {})
    assert calls == ([("s", "candidate")] if due else [])
    assert autoeval.run(registry, store, LATER, again=_again(calls)) == {}  # it is current now


def test_a_bump_that_did_not_change_the_rule_for_a_strategy_makes_nothing_due(
    tmp_path, monkeypatch
):
    registry, s, store = _world(tmp_path)
    before = max(verdict.CHOSEN_ONLY) - 1  # the version after it is for portfolios only
    record = _old(store, s, protocol=before)
    monkeypatch.setattr(out_of_date, "PROTOCOL_VERSION", before + 1)
    assert not out_of_date.out_of_date(registry, s, record, None)
    assert out_of_date.out_of_date(registry, s, _old(store, s, protocol=before - 1), None)


def test_a_rejected_strategy_is_judged_again_only_when_it_is_live(tmp_path):
    registry, s, store = _world(tmp_path)
    record = _old(store, s, verdict="rejected")
    assert not out_of_date.out_of_date(registry, s, record, None)
    assert out_of_date.out_of_date(registry, replace(s, status="live"), record, None)


def test_live_strategies_go_first_then_prelive_new_and_out_of_date_alternate(tmp_path):
    registry, s, store = _world(tmp_path)
    _prices(store)
    statuses = {"a": "prelive", "b": "prelive", "c": "live", "d": "prelive",
                "e": "live", "f": "prelive"}  # fmt: skip
    many = {i: replace(s, id=i, status=statuses[i]) for i in statuses}
    registry = Registry(registry.datasets, registry.tickers, many, {})
    for i in ("a", "b", "c"):
        _old(store, many[i])
    calls, fake = [], _fake()
    report = autoeval.run(registry, store, LATER, cap=4, evaluate_unit=fake, again=_again(calls))
    assert fake.calls == ["e", "d"] and [i for i, _ in calls] == ["c", "a"]
    assert list(report) == ["e", "c", "d", "a", "f", "b"]
    assert report["f"] == report["b"] == "waits: for the next run"


def test_prelive_queues_of_unequal_length_interleave_and_finish_the_longer_one(tmp_path):
    registry, s, store = _world(tmp_path)
    _prices(store)
    many = {i: replace(s, id=i, status="prelive") for i in ("a", "b", "c", "d")}
    registry = Registry(registry.datasets, registry.tickers, many, {})
    _old(store, many["a"])
    calls, fake = [], _fake()
    report = autoeval.run(registry, store, LATER, cap=3, evaluate_unit=fake, again=_again(calls))
    assert fake.calls == ["b", "c"] and [i for i, _ in calls] == ["a"]
    assert list(report) == ["b", "a", "c", "d"] and report["d"] == "waits: for the next run"


def test_a_retired_strategy_hides_none_after_it(tmp_path):
    registry, s, store = _world(tmp_path)
    _prices(store)
    many = {"a": replace(s, id="a", status="retired"), "b": replace(s, id="b")}
    registry = Registry(registry.datasets, registry.tickers, many, {})
    assert autoeval.run(registry, store, NOW, evaluate_unit=_fake()) == {
        "b": "evaluated: candidate"
    }


def test_a_waiting_strategy_s_series_are_not_read(tmp_path, monkeypatch):
    registry, s, store = _world(tmp_path)
    monkeypatch.setattr(autoeval, "missing", lambda *a: pytest.fail("it read the series"))
    assert autoeval.run(registry, store, NOW, cap=0) == {"s": "waits: for the next run"}


def test_a_failed_judgment_is_tried_again_only_under_a_newer_rule(tmp_path, monkeypatch):
    registry, s, store = _world(tmp_path)
    _prices(store)
    record = _old(store, s)

    def broken(registry, store, unit, now, old):
        raise ValueError("boom")

    report = autoeval.run(registry, store, LATER, again=broken)
    assert report == {"s": "failed: ValueError: boom (was candidate)"}
    assert autoeval.run(registry, store, LATER, again=broken) == {}
    (failure,) = store.failures("s")
    assert failure["protocol"] == PROTOCOL_VERSION
    assert store.latest("s", fingerprint(s)) == (record, failure)
    del failure["protocol"]  # one from before #3954 doesn't tell its rule
    assert out_of_date.out_of_date(registry, s, record, failure)
    failure["protocol"] = OLD_PROTOCOL
    assert out_of_date.out_of_date(registry, s, record, failure)


def test_a_second_evaluation_of_a_version_leaves_the_family_s_count(held):
    registry, s, store, first = held
    second = autoeval.evaluate_one(registry, store, s, LATER)
    ledger = Ledger(store.root)
    assert ledger.count("s") == 1 and ledger.trials("s")[0].at == LATER.isoformat()
    assert first.trials == second.trials == 1
    assert second.metrics["dsr"] == first.metrics["dsr"]  # it isn't deflated by itself


def test_a_replaced_trial_leaves_the_others_of_its_family(held):
    registry, s, store, _ = held
    autoeval.evaluate_one(registry, store, replace(s, id="s-rev", family="s"), NOW)
    assert autoeval.evaluate_one(registry, store, s, LATER).trials == 2
    assert [t.strategy for t in Ledger(store.root).trials("s")] == ["s", "s-rev"]


def test_it_judges_from_the_cached_simulation_and_simulates_nothing(held, monkeypatch):
    registry, s, store, first = held
    monkeypatch.setattr(autoeval, "evaluate_one", lambda *a, **k: pytest.fail("a full run"))
    again = autoeval.judge_again(registry, store, s, LATER, first)
    assert json.dumps(again.to_dict()) == json.dumps(first.to_dict())
    assert len(store.evaluations("strategies", "s")) == 2
    (trial,) = Ledger(store.root).trials("s")
    assert trial.at == LATER.isoformat()


def test_a_cached_judgment_is_deflated_by_the_other_trials_of_the_family(held):
    registry, s, store, first = held
    autoeval.evaluate_one(registry, store, replace(s, id="s-rev", family="s"), NOW)
    again = autoeval.judge_again(registry, store, s, LATER, first)
    assert again.trials == 2 and Ledger(store.root).count("s") == 2


def test_the_replaced_trial_is_in_neither_the_rows_nor_the_variance(tmp_path):
    ledger, times = Ledger(tmp_path), [(NOW + timedelta(days=i)).isoformat() for i in range(3)]
    for row in ([0.01, -0.02, 0.03], [0.05, 0.01, 0.02]):
        ledger.add("s", list(zip(times, row, strict=True)), NOW)
    run, bills = (0.02, 0.01, 0.03), (0.001, 0.002, 0.003)
    rows, variance = autoeval.trials_before(ledger, "s", 2)(tuple(times), run, bills)
    alone = Ledger(tmp_path / "alone")
    alone.add("s", ledger.series("s", 1), NOW)
    assert (rows, variance) == autoeval.trials_before(alone, "s")(tuple(times), run, bills)
    assert rows == [[0.01, -0.02, 0.03]]
    with pytest.raises(ValueError, match="shorter"):  # a bill return for each period
        autoeval.trials_before(ledger, "s")(tuple(times), run, bills[:2])


def test_the_time_budget_ends_exactly_at_its_last_second(tmp_path):
    registry, s, store = _world(tmp_path)
    _prices(store)
    clock = iter([0.0, 10.0])
    report = autoeval.run(registry, store, NOW, budget=10, clock=lambda: next(clock))
    assert report == {"s": "waits: for the next run"}


def test_each_missing_series_is_named(tmp_path):
    registry, s, store = _world(tmp_path, ("AAA", "BBB"))
    report = autoeval.run(registry, store, NOW)
    assert report == {"s": "skipped: no data yet for prices/AAA, prices/BBB"}


def test_a_paper_trade_that_needs_reruns_gets_a_full_run(held, monkeypatch):
    registry, s, store, first = held

    def unsimulated(*a, **k):
        raise simulated.Unsimulated("no reruns")

    monkeypatch.setattr(strategy_phases, "judged_strategy", unsimulated)
    monkeypatch.setattr(autoeval, "evaluate_one", lambda *args: args)
    assert autoeval.judge_again(registry, store, s, LATER, first) == (registry, store, s, LATER)


def test_with_no_simulation_that_fits_it_runs_in_full(held, monkeypatch):
    registry, s, store, first = held
    newer = replace(first, at=LATER.isoformat())  # the simulation's data is older
    monkeypatch.setattr(autoeval, "evaluate_one", lambda *args: args)
    assert autoeval.judge_again(registry, store, s, LATER, newer) == (registry, store, s, LATER)


def test_the_newest_simulation_that_fits_is_used(held, monkeypatch):
    registry, s, store, _ = held
    root = store.root / simulated.SIMULATIONS

    def fit(unit=s, settings=SETTINGS, since=NOW):
        found = out_of_date.newest_fit(registry, unit, root, settings, since)
        return found and found.simulated.at

    assert fit() == NOW
    autoeval.evaluate_one(registry, store, s, LATER)
    assert fit() == LATER
    newest = simulated.path("strategies", "s", LATER, root)
    newest.write_bytes(newest.read_bytes()[:500])  # cut off, so it can't be read
    assert fit() == NOW and fit(since=LATER) is None
    assert fit(settings=replace(SETTINGS, regime="nz")) is None
    assert fit(unit=replace(s, edges=("an edge",))) is None
    assert fit(unit=replace(s, id="other")) is None  # no folder
    monkeypatch.setattr(simulated, "refusal", lambda *a: "its spec changed")
    assert fit() is None
