"""A shared pool's sizes, gates and budget in the evaluation (#3485)."""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest

from open_familyoffice import mixed_portfolios
from open_familyoffice.betting import betting_portfolios
from open_familyoffice.evaluation.harness import Settings
from open_familyoffice.pooling import climb_pool, regimes
from open_familyoffice.pooling.pool_run import applied, labelled
from open_familyoffice.pooling.pool_spec import PoolSpec
from open_familyoffice.pooling.sleeve_pool import spans, weighed
from open_familyoffice.pooling.sleeves import Sleeve, calendar
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import SHARED_POOL, Source
from tests.test_betting_portfolios import NOW, _portfolio, _registry, _rep, _strategy

T = [f"2026-01-0{k}T00:00:00+00:00" for k in range(1, 7)]
VIX = Source("fred", "VIXCLS")
UP = {"series": {"dataset": "fred", "symbol": "VIXCLS"}, "test": "change-above",
      "window": 2, "level": 0.0}  # fmt: skip
GATED = PoolSpec(1.0, {}, {"a": "up"}, {"up": UP})


def _store(tmp_path, values):
    store = Store(tmp_path)
    first = datetime(2025, 12, 20, tzinfo=UTC)
    bars = [Bar((first + timedelta(days=k)).isoformat(), {"value": float(v)})
            for k, v in enumerate(values)]  # fmt: skip
    store.record(VIX, bars, NOW)
    return store


def _run(times=T, exposure=1.0):
    return SimpleNamespace(times=tuple(times), exposures=(exposure,) * len(times))


def test_a_size_scales_a_sleeve_and_the_budget_is_what_the_pool_shares():
    runs = {"a": _run(), "b": _run()}
    excess = {"a": [0.01] * 6, "b": [0.02] * 6}
    spec = PoolSpec(3.0, {"a": 2.0})
    returns, used, path, report = weighed(runs, excess, T, [0.001] * 6, None, None, spec)
    assert returns == pytest.approx([0.001 + 2 * 0.01 + 0.02] * 6)
    assert used == pytest.approx([3.0] * 6)
    assert path == {"a": pytest.approx([2.0] * 6), "b": pytest.approx([1.0] * 6)}
    assert report["capital used a"].value == pytest.approx(2.0)
    tight, *_ = weighed(runs, excess, T, [0.0] * 6, None, None, replace(spec, budget=1.5))
    # a's request of 2 is cut to the budget, 1.5. Then 2.5 is asked of 1.5: a gets 0.9, b 0.6.
    assert tight == pytest.approx([0.9 * 0.01 + 0.6 * 0.02] * 6)


def test_a_shut_gate_frees_its_capital_for_the_other_sleeve():
    inside = {"a": (True, True, False, False, True, True)}
    spec = replace(GATED, inside=inside)
    excess = {"a": [0.01] * 6, "b": [0.02] * 6}
    returns, used, path, _ = weighed({"a": _run(), "b": _run()}, excess, T, [0.0] * 6, None, None,
                                     spec)  # fmt: skip
    assert path["a"] == pytest.approx([0.5, 0.5, 0, 0, 0.5, 0.5])
    assert path["b"] == pytest.approx([0.5, 0.5, 1, 1, 0.5, 0.5])
    assert returns == pytest.approx([0.015, 0.015, 0.02, 0.02, 0.015, 0.015])
    assert used == pytest.approx([1.0] * 6)


def test_each_switch_of_a_gate_pays_to_move_the_whole_sleeve():
    calls = []

    def charge(sid, j, moved):
        calls.append((sid, j, moved))
        return 0.001 * moved

    spec = replace(GATED, sizes={"a": 2.0}, inside={"a": (True, False, False, True, True, True)})
    covers = {"a": spans(T, T)}
    run = applied(spec, {"a": T}, covers, {"a": [1.0] * 6}, {"a": [0.01] * 6}, charge)
    assert calls == [("a", 0, 2.0), ("a", 3, 2.0)]  # it leaves period 0's and enters period 3's
    assert run.excess["a"] == pytest.approx([0.02, -0.002, 0.0, 0.018, 0.02, 0.02])
    assert run.exposures["a"] == [2.0, 0.0, 0.0, 2.0, 2.0, 2.0]
    assert run.charge("a", 4, 0.5) == pytest.approx(0.001)
    assert calls[-1] == ("a", 4, 1.0)
    assert applied(replace(spec, sizes={}), {"a": T}, covers, {"a": [1.0] * 6}, {"a": [0.01] * 6},
                   charge).charge("a", 4, 0.5) == pytest.approx(0.0005)  # fmt: skip
    assert applied(spec, {"a": T}, covers, {"a": [1.0] * 6}, {"a": [0.01] * 6}, None).charge is None


def test_a_sleeve_outside_its_dates_has_no_factor_and_pays_no_switch():
    covers = {"a": spans(T[2:4], T)}
    spec = replace(GATED, inside={"a": (True, True)})
    run = applied(spec, {"a": T[2:4]}, covers, {"a": [1.0, 1.0]}, {"a": [0.0] * 6}, lambda *_a: 1.0)
    assert run.factors["a"] == [0.0 if k is None else 1.0 for k in covers["a"]]
    assert run.excess["a"] == [0.0] * 6


def test_the_labels_are_the_climb_s_and_an_hourly_sleeve_keeps_one_a_day(tmp_path):
    rng = random.Random(1)
    store = _store(tmp_path, [rng.random() for _ in range(17)])  # to 2026-01-05
    hours = [t.replace("T00", h) for t in T for h in ("T09", "T15")]
    found = labelled(GATED, {"a": _run(hours)}, store).inside["a"]
    days = Sleeve(tuple(t[:10] for t in T), (0.01,) * 6, (1.0,) * 6, "")
    up = regimes.parse("up", UP)
    assert up.reason == ""  # a portfolio's rule gives none
    points = {VIX: regimes.points(store.bars(VIX))}
    climbed = regimes.variants({"a": days}, [up], points)["a@up"].exposures
    assert found == tuple(x > 0 for x in climbed for _ in range(2))
    assert len(set(found)) == 2


def test_a_gate_with_no_series_or_no_labels_is_refused(tmp_path):
    with pytest.raises(ValueError, match="no fred/VIXCLS, which the gate 'up' of a reads"):
        labelled(GATED, {"a": _run()}, Store(tmp_path))
    two = replace(GATED, gates={"b": "up", "a": "up"})
    with pytest.raises(ValueError, match="^no regime labels for a, b: evaluate the portfolio "
                                         "with mixed_portfolios.evaluate_mixed$"):  # fmt: skip
        weighed({"a": _run()}, {"a": [0.0] * 6}, T, [0.0] * 6, None, None, two)
    bad = replace(GATED, rules={"up": {**UP, "window": 1}})
    with pytest.raises(ValueError, match="^regime 'up': "):
        labelled(bad, {"a": _run()}, Store(tmp_path))


def test_the_evaluation_agrees_with_the_climb_when_moves_are_free():
    rng = random.Random(2)
    days = [t[:10] for t in T]
    sleeves = {"a": Sleeve(tuple(days), tuple(rng.gauss(0, 0.01) for _ in T), (1.0,) * 6, ""),
               "b": Sleeve(tuple(days[1::2]), tuple(rng.gauss(0, 0.02) for _ in T[1::2]),
                           (0.3,) * 3, "")}  # fmt: skip
    cal = climb_pool.calendar_of(sleeves, calendar(sleeves.values()), 0.01)
    excess, use = climb_pool.path(cal, ["a", "b"], 2.0)
    runs = {s: SimpleNamespace(times=v.days, exposures=v.exposures) for s, v in sleeves.items()}
    raw = {"a": list(sleeves["a"].excess),
           "b": [0.0, *(x for e in sleeves["b"].excess for x in (e, 0.0))][:6]}  # fmt: skip
    returns, used, *_ = weighed(runs, raw, days, [0.0] * 6, None, None, PoolSpec(2.0, cal.sizes))
    assert returns == pytest.approx(list(excess)) and used == pytest.approx(list(use))


def test_a_pool_block_runs_one_kind_as_sleeves_with_its_labels(tmp_path, monkeypatch):
    a, b = _strategy("a", ("E0",)), _strategy("b", ("E0",))
    p = replace(_portfolio(SHARED_POOL), pool=GATED)
    reg = _registry(a, b, portfolio=p)
    assert betting_portfolios.held_kind(reg, p) == betting_portfolios.MIXED
    assert betting_portfolios.held_kind(reg, replace(p, pool=None)) != betting_portfolios.MIXED
    rng = random.Random(3)
    runs = {s: _rep(T, [rng.gauss(0, 0.01) for _ in T], exposures=[1.0] * 6) for s in "ab"}
    monkeypatch.setattr(betting_portfolios, "bet_runs", lambda *_a: runs)
    monkeypatch.setattr(betting_portfolios, "kind_of", lambda *_a: betting_portfolios.BETS)
    store = _store(tmp_path, range(11))  # it rises each day, so the gate is always open
    settings = Settings(None, "uk", seed=0)
    open_ = mixed_portfolios.evaluate_mixed(reg, p, store, NOW, settings)
    seeds = []
    real = betting_portfolios.evaluate
    monkeypatch.setattr(betting_portfolios, "evaluate",
                        lambda *a, **k: seeds.append(k["seed"]) or real(*a, **k))  # fmt: skip
    mixed_portfolios.evaluate_mixed(reg, p, store, NOW, replace(settings, seed=7))
    assert seeds == [7]
    falls = _store(tmp_path / "falls", range(11, 0, -1))
    shut = mixed_portfolios.evaluate_mixed(reg, p, falls, NOW, settings)
    assert open_.weights == {"a": pytest.approx(0.5), "b": pytest.approx(0.5)}
    assert shut.weights == {"a": 0.0, "b": pytest.approx(1.0)}


def test_the_pool_caps_each_sleeve_charges_its_moves_and_reports_its_cuts():
    runs, excess = {s: _run() for s in "ab"}, {"a": [0.01] * 6, "b": [0.02] * 6}
    bills = [0.0] * 6
    *_, capped, report = weighed(runs, excess, T, bills, 0.3, None, None)
    assert capped == {s: pytest.approx([0.3] * 6) for s in "ab"}
    *_, cut = weighed(runs, excess, T, bills, None, None, None)
    assert cut["pool scaled down"].value == 1.0  # 2 is asked of 1 in each period
    *_, roomy = weighed(runs, excess, T, bills, None, None, PoolSpec(3.0))
    assert roomy["pool scaled down"].value == 0.0
    runs["b"] = _run(T[2:4])  # a gives b half of the pool for two periods, then takes it back
    excess["b"] = [0.0, 0.0, 0.02, 0.02, 0.0, 0.0]
    free, *_ = weighed(runs, excess, T, bills, None, None, None)
    paid, *_ = weighed(runs, excess, T, bills, None, lambda _s, _j, moved: 0.01 * moved, None)
    assert sum(paid) < sum(free) - 0.005
