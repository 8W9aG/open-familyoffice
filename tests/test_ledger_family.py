"""Each evaluation is a trial in the ledger, and deflates for the family's earlier trials (#956)."""

# Reads data: open_familyoffice

import statistics
from dataclasses import replace
from datetime import UTC, datetime

import pytest

from open_familyoffice import autoeval, strategies
from open_familyoffice.evaluation.stats.metrics import sharpe_ratio
from open_familyoffice.evaluation.trials import Ledger
from tests.test_autoeval import NOW, _prices, _world

T = ["2026-01-01T00:00:00+00:00", "2026-01-02T00:00:00+00:00", "2026-01-03T00:00:00+00:00"]


def test_on_times_aligns_each_counted_trial_and_gives_its_ratio(tmp_path):
    ledger = Ledger(tmp_path)
    ledger.add("s", [(T[0], 0.01), (T[1], -0.02), (T[2], 0.03)], NOW)
    ledger.add("s", [(T[1], 0.05)], NOW)  # one return: no ratio
    ledger.add("s", [(T[0], 9.0), (T[1], 9.0)], NOW, planted=True)  # not counted
    rows, ratios = ledger.on_times("s", [*T[1:], "2026-01-04T00:00:00+00:00"])
    assert rows == [[-0.02, 0.03, 0.0], [0.05, 0.0, 0.0]]  # 0 where a trial has no return
    assert ratios == [pytest.approx(sharpe_ratio([0.01, -0.02, 0.03]))]
    assert ledger.on_times("none", T) == ([], [])


def test_trials_before_gives_none_then_the_earlier_trials_with_the_run_s_ratio(tmp_path):
    ledger = Ledger(tmp_path)
    family = autoeval.trials_before(ledger, "s")
    assert family(tuple(T), (0.01, 0.02, 0.03)) is None  # no earlier trial
    ledger.add("s", [(T[0], 0.01), (T[1], -0.02), (T[2], 0.03)], NOW)
    rows, variance = family(tuple(T), (0.02, 0.01, 0.03))
    assert rows == [[0.01, -0.02, 0.03]]
    assert variance == pytest.approx(statistics.variance(
        [sharpe_ratio([0.01, -0.02, 0.03]), sharpe_ratio([0.02, 0.01, 0.03])]))  # fmt: skip
    flat = family(tuple(T), (0.01, 0.01, 0.01))  # a run with no ratio: one ratio, no spread
    assert flat == ([[0.01, -0.02, 0.03]], 0.0)


def test_trials_before_takes_every_ratio_over_the_run_s_bills(tmp_path):
    ledger = Ledger(tmp_path)
    family = autoeval.trials_before(ledger, "s")
    ledger.add("s", [(T[0], 0.01), (T[1], -0.02), (T[2], 0.03)], NOW)
    bills = (0.005, 0.001, 0.002)
    rows, variance = family(tuple(T), (0.02, 0.01, 0.03), bills)
    assert rows == [[0.01, -0.02, 0.03]]
    over = [[r - b for r, b in zip(row, bills, strict=True)]
            for row in ([0.01, -0.02, 0.03], [0.02, 0.01, 0.03])]  # fmt: skip
    assert variance == pytest.approx(statistics.variance([sharpe_ratio(o) for o in over]))
    assert variance != pytest.approx(family(tuple(T), (0.02, 0.01, 0.03))[1])


def test_excess_sharpes_take_each_trial_s_own_series_over_the_bills(tmp_path):
    ledger = Ledger(tmp_path)
    ledger.add("s", [(T[0], 0.01), (T[1], -0.02), (T[2], 0.03)], NOW)
    ledger.add("s", [(T[1], 0.05)], NOW)  # one return: no ratio
    ledger.add("s", [(T[0], 0.02), (T[1], 0.03)], NOW)  # it earned the bills and nothing else
    ledger.add("s", [(T[0], 9.0), (T[1], 1.0)], NOW, planted=True)  # not counted
    bills = {T[0]: 0.02, T[1]: 0.03}  # T[2] has none: it earns 0
    assert ledger.excess_sharpes("s", bills) == [pytest.approx(sharpe_ratio([-0.01, -0.05, 0.03]))]
    assert ledger.excess_sharpes("none", bills) == []


def test_each_evaluation_is_a_trial_and_the_second_deflates_more(tmp_path, monkeypatch):
    registry, s, store = _world(tmp_path)
    s = replace(s, parameters={"lookback": 20})
    _prices(store)
    monkeypatch.setattr(strategies, "implementation", lambda sid: lambda data, now: {"AAA": 1.0})
    first = autoeval.evaluate_one(registry, store, s, NOW)
    assert Ledger(store.root).trials("s")[0].parameters == {"lookback": 20}
    ledger = Ledger(store.root)
    (trial,) = ledger.trials("s")
    assert trial.choices == {"fingerprint": first.fingerprint} and trial.returns == len(
        first.series
    )

    # A second version: it holds only on even days.
    def every_other(data, now):
        return {"AAA": 1.0} if now.day % 2 == 0 else {}

    monkeypatch.setattr(strategies, "implementation", lambda sid: every_other)
    later = datetime(2026, 12, 1, tzinfo=UTC)
    s = replace(s, parameters={"lookback": 21})
    second = autoeval.evaluate_one(registry, store, s, later)
    assert ledger.count("s") == 2
    _, _, fresh = _world(tmp_path / "fresh")
    _prices(fresh)
    alone = autoeval.evaluate_one(registry, fresh, s, later)  # the same run, as the only trial
    assert second.metrics["dsr"].value < alone.metrics["dsr"].value  # two trials deflate more


def test_a_revision_is_a_trial_in_its_root_s_ledger_family(tmp_path, monkeypatch):
    registry, s, store = _world(tmp_path)
    _prices(store)
    monkeypatch.setattr(strategies, "implementation", lambda sid: lambda data, now: {"AAA": 1.0})
    first = autoeval.evaluate_one(registry, store, s, NOW)
    revision = replace(s, id="s-rev", family="s")
    second = autoeval.evaluate_one(registry, store, revision, datetime(2026, 12, 1, tzinfo=UTC))
    ledger = Ledger(store.root)
    assert [t.strategy for t in ledger.trials("s")] == ["s", "s-rev"]
    assert ledger.trials("s-rev") == []
    assert (first.trials, second.trials) == (1, 2)  # the revision counts its root's trial
