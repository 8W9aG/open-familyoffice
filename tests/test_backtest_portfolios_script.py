"""``scripts/backtest_portfolios.py``'s comparison step on portfolios on other clocks (#1383)."""

# Reads data: open_familyoffice, units

import json
import math
import sys
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import backtest_portfolios as bp  # noqa: E402


def test_by_day_lines_up_a_crypto_pool_with_a_stock_pool():
    crypto = [("2026-12-01T00:00:00+00:00", 0.01, 0.0), ("2026-12-02T00:00:00+00:00", 0.02, 0.0)]
    stocks = [("2026-12-01T05:00:00+00:00", 0.03, 0.0), ("2026-12-02T05:00:00+00:00", -0.01, 0.0)]
    a, b = bp.by_day(crypto), bp.by_day(stocks)
    assert {t for t, _r, _b in crypto}.isdisjoint(t for t, _r, _b in stocks)  # no time shared
    assert a == {"2026-12-01": 0.01, "2026-12-02": 0.02}
    assert sorted(a.keys() & b.keys()) == ["2026-12-01", "2026-12-02"]  # but every day is


def _result(returns):
    """A portfolio's evaluation with these daily returns and no metrics."""
    series = [(f"2026-01-{d + 1:02d}T05:00:00+00:00", r, 0.0) for d, r in enumerate(returns)]
    return SimpleNamespace(series=series, metrics={})


def test_a_portfolio_that_held_nothing_has_no_sortino_ratio_and_does_not_stop_the_run():
    stats = bp._extra_stats(_result([0.0] * 20), [0.0] * 20)
    assert math.isnan(stats["sortino"]) and math.isnan(stats["sortino_se"])
    assert stats["ann_ret"] == 0.0


def test_a_portfolio_with_losses_has_a_sortino_ratio():
    returns = [0.01, -0.02, 0.03, -0.01, 0.02] * 4
    stats = bp._extra_stats(_result(returns), [0.0] * 20)
    assert stats["sortino"] > 0 and stats["sortino_se"] > 0


def test_a_portfolio_record_keeps_each_mean_weight_and_contribution():
    from open_familyoffice import backtests
    from open_familyoffice.evaluation.harness import Settings
    from open_familyoffice.portfolios import evaluate_portfolio
    from tests.test_harness import AT, FREE
    from tests.test_portfolios import TARGETS, _world

    reg, p, records = _world()
    e = evaluate_portfolio(reg, records, p, TARGETS, AT, Settings(FREE))
    kept = bp._portfolio_record(reg, p, e, AT)
    # The record keeps its members' cost context, so a new cost makes it stale (#3747).
    from open_familyoffice.phases.portfolio_backtests import portfolio_context

    assert kept["context"] == portfolio_context(reg, p)
    assert kept[backtests.WEIGHTS] == {"a": 0.6, "b": 0.4}
    shares = {s: round(e.metrics[f"contribution {s} return"].value, backtests.DIGITS) for s in "ab"}
    assert kept[backtests.CONTRIBUTIONS] == shares
    # The world has no factor series, so the record keeps no fit (#1842).
    assert "factors" not in kept
    fitted = SimpleNamespace(to_dict=lambda: e.to_dict() | {"metrics": {
        **e.to_dict()["metrics"], "Carhart: R²": {"value": 0.3, "se": None},
        "Carhart: periods": {"value": 9, "se": None}, "Carhart: left out": {"value": 1, "se": None},
        "Carhart alpha: a year": {"value": 0.0, "se": None},
        **{f"Carhart {c}: loading": {"value": 0.0, "se": None}
           for c in ("Mkt-RF", "SMB", "HML", "Mom")}}})  # fmt: skip
    assert bp._portfolio_record(reg, p, fitted, AT)["factors"]["Carhart"]["left out"] == 1


def test_a_portfolio_record_without_contributions_keeps_none():
    from dataclasses import replace

    from open_familyoffice import backtests
    from open_familyoffice.evaluation.harness import Settings
    from open_familyoffice.evaluation.verdict import PROTOCOL, PROTOCOL_VERSION
    from open_familyoffice.portfolios import evaluate_portfolio
    from tests.test_harness import AT, FREE
    from tests.test_portfolios import TARGETS, _world

    reg, p, records = _world()
    e = evaluate_portfolio(reg, records, p, TARGETS, AT, Settings(FREE))
    bets = replace(e, metrics={k: v for k, v in e.metrics.items() if "contribution" not in k},
                   weights={})  # as betting_portfolios.evaluate gives it (#1529)  # fmt: skip
    kept = bp._portfolio_record(reg, p, bets, AT)
    assert kept[PROTOCOL] == PROTOCOL_VERSION and type(kept[PROTOCOL]) is int  # (#3942)
    old = replace(e, metrics={k: x for k, x in e.metrics.items() if k != PROTOCOL})
    assert PROTOCOL not in bp._portfolio_record(reg, p, old, AT)  # an evaluation before #3942
    assert (kept[backtests.WEIGHTS], kept[backtests.CONTRIBUTIONS]) == ({}, {})


def test_a_mixed_portfolio_s_record_keeps_each_sleeve_for_its_page():
    from open_familyoffice import backtests
    from open_familyoffice.betting import betting_portfolios
    from tests.test_mixed_portfolios import NOW, _at, _mixed_registry, _rep, _sleeve, _strategies

    reg = _mixed_registry(*_strategies())
    football = _rep([_at(0).isoformat(), _at(2).isoformat()], [0.1, -0.05], bets=2)
    spy = _sleeve([100.0, 102.0, 103.02, 99.9294], [{}, {}, {}], returns=[0.02, 0.01, -0.03],
                  start=-1)  # fmt: skip
    e = betting_portfolios.evaluate(reg.portfolios["p"], {"f": football, "s": spy}, "daily", NOW)
    kept = bp._portfolio_record(reg, reg.portfolios["p"], e, NOW)
    assert set(kept[backtests.MEMBERS]) == set(kept[backtests.CONTRIBUTIONS]) == {"f", "s"}
    assert sum(kept[backtests.WEIGHTS].values()) == pytest.approx(1.0)
    assert kept["periods"] == 5 and kept["start"] == _at(0).isoformat()


class _Ledger:
    """A ledger that keeps the ids of the trials it records."""

    def __init__(self):
        self.ids = []

    def add(self, unit, *_args, **_kwargs):
        self.ids.append(unit)


def _evaluate_twice(monkeypatch, capsys, quiet):
    """Evaluate the test world's portfolio under two ids, and give the stderr text."""
    from dataclasses import replace

    from labinacan.progress import QUIET_ENV

    from open_familyoffice.evaluation.harness import Settings
    from tests.test_harness import AT, FREE
    from tests.test_portfolios import TARGETS, _world

    if quiet:
        monkeypatch.setenv(QUIET_ENV, "1")
    else:
        monkeypatch.delenv(QUIET_ENV, raising=False)
    reg, p, records = _world()
    items, ledger = [p, replace(p, id="second")], _Ledger()
    evals, timings, _ = bp._evaluate_all(reg, records, items, TARGETS, Settings(FREE), ledger, AT)
    assert list(evals) == list(timings) == ledger.ids == [p.id, "second"]
    return p.id, capsys.readouterr().err


def test_each_portfolio_says_when_its_evaluation_starts(monkeypatch, capsys):
    first, err = _evaluate_twice(monkeypatch, capsys, quiet=False)
    assert f"[1/2] evaluating portfolio {first}\n" in err
    assert "[2/2] evaluating portfolio second\n" in err


def test_the_quiet_option_silences_the_portfolio_lines(monkeypatch, capsys):
    _first, err = _evaluate_twice(monkeypatch, capsys, quiet=True)
    assert "evaluating portfolio" not in err


def test_only_the_named_portfolios_are_chosen_and_a_bad_name_is_refused():
    from open_familyoffice import units

    reg = units.load()
    every = bp.chosen(reg)
    assert every == sorted(every) and "equities-quarterly-invvol" in every
    assert all(bp.held_kind(reg, reg.portfolios[p]) == bp.PRICES for p in every)
    named = ["equities-quarterly-invvol", "equities-daily-four-rules-hrp"]
    assert bp.chosen(reg, named) == sorted(named)
    betting = [p for p in reg.portfolios if bp.held_kind(reg, reg.portfolios[p]) != bp.PRICES]
    with pytest.raises(ValueError, match="^not portfolios that hold no bets: nope$"):
        bp.chosen(reg, ["nope", *named])
    if betting:
        with pytest.raises(ValueError, match=betting[0]):
            bp.chosen(reg, [betting[0]])


def _pool_world(monkeypatch):
    """The test world, with ``--jobs 2`` run here and its results given in reverse (#3198)."""
    from dataclasses import replace

    from open_familyoffice.evaluation.harness import Settings
    from tests.test_harness import AT, FREE
    from tests.test_portfolios import TARGETS, _world

    reg, p, records = _world()
    items, settings = [p, replace(p, id="second")], Settings(FREE)
    real, seen = bp.backtest_jobs.run_tasks, []

    def here(tasks, work, count, what, **kwargs):
        seen.append((count, what, kwargs["initargs"]))
        return reversed(list(real(tasks, work, 1, what, **kwargs)))  # out of order

    def load(*args):
        bp._WORKER.update(reg=reg, recs=records, targets=TARGETS, settings=args[-1])

    monkeypatch.setattr(bp.backtest_jobs, "run_tasks", here)
    monkeypatch.setattr(bp, "_load_worker", load)
    return reg, records, items, settings, AT, TARGETS, seen


def test_a_pool_gives_the_serial_evaluations_and_ledger_order(monkeypatch, tmp_path):
    reg, records, items, settings, at, targets, seen = _pool_world(monkeypatch)
    serial_ledger, pool_ledger = _Ledger(), _Ledger()
    serial, _, _ = bp._evaluate_all(reg, records, items, targets, settings, serial_ledger, at)
    load = (tmp_path, ["a", "b"])
    pooled, timings, _ = bp._evaluate_all(reg, {}, items, targets, settings, pool_ledger, at,
                                          None, 2, load)  # fmt: skip
    assert seen == [(2, "portfolios evaluated", (tmp_path, ["a", "b"], settings))]
    assert list(pooled) == list(timings) == pool_ledger.ids == serial_ledger.ids
    assert [e.series for e in pooled.values()] == [e.series for e in serial.values()]
    assert [e.verdict for e in pooled.values()] == [e.verdict for e in serial.values()]
    assert all(t >= 0 for t in timings.values())


def test_a_pool_needs_the_store_and_raises_a_worker_s_error(monkeypatch, tmp_path):
    reg, records, items, settings, at, targets, _ = _pool_world(monkeypatch)
    with pytest.raises(ValueError, match="needs the store's root"):
        bp._evaluate_all(reg, records, items, targets, settings, _Ledger(), at, None, 2)
    monkeypatch.setattr(
        bp.backtest_jobs,
        "run_tasks",
        lambda tasks, *_a, **_k: [(tasks[0], None, RuntimeError("worker died"))],
    )
    ledger = _Ledger()
    with pytest.raises(RuntimeError, match="worker died"):
        bp._evaluate_all(reg, records, items, targets, settings, ledger, at, None, 2,
                         (tmp_path, []))  # fmt: skip
    assert ledger.ids == []  # no trial of a run that failed


def test_a_worker_reads_the_registry_and_the_store_once(tmp_path):
    from open_familyoffice import units
    from open_familyoffice.evaluation.harness import Settings
    from tests.test_harness import FREE

    held = sorted(units.load().strategies)[:1]
    bp._load_worker(tmp_path, held, Settings(FREE))
    assert set(bp._WORKER) == {"reg", "recs", "targets", "settings"}
    assert list(bp._WORKER["targets"]) == held and bp._WORKER["settings"] == Settings(FREE)
    assert bp._WORKER["reg"].strategies.keys() == units.load().strategies.keys()


def test_the_baseline_s_run_gives_the_climb_each_strategy_alone(monkeypatch):
    from open_familyoffice import climb
    from open_familyoffice.evaluation.harness import Settings
    from tests.test_harness import AT, FREE
    from tests.test_portfolios import TARGETS, _world

    reg, p, records = _world()
    items = [p, climb.one_over_n(["a", "b"])]
    _evals, _times, alone = bp._evaluate_all(reg, records, items, TARGETS, Settings(FREE),
                                             _Ledger(), AT)  # fmt: skip
    assert list(alone) == ["equal-1-over-n"]  # a registered portfolio gives none
    runs = climb.alone_runs(reg, records, ["a", "b"], TARGETS, AT, Settings(FREE))
    assert alone["equal-1-over-n"] == (climb.members(runs), runs["a"].times)


def test_the_climb_runs_no_strategy_again(monkeypatch, tmp_path):
    from open_familyoffice import climb
    from open_familyoffice.evaluation.harness import Settings
    from open_familyoffice.evaluation.trials import Ledger
    from tests.test_harness import AT, FREE
    from tests.test_portfolios import TARGETS, _world

    reg, p, records = _world()
    items = [p, climb.one_over_n(["a", "b"])]
    evals, _times, alone = bp._evaluate_all(reg, records, items, TARGETS, Settings(FREE),
                                            _Ledger(), AT)  # fmt: skip
    for s in ("a", "b"):
        (tmp_path / f"{s}.json").write_text('{"verdict": "candidate"}')
    monkeypatch.setattr(bp.backtests, "BACKTESTS", tmp_path)

    def refused(*_a, **_k):
        raise AssertionError("the climb ran a strategy again")

    monkeypatch.setattr(climb, "alone_runs", refused)
    monkeypatch.setattr(climb, "simulate", refused)
    ids = [p.id, "equal-1-over-n"]
    got = bp._compare_and_climb(records, evals, ids, ["a", "b"], alone["equal-1-over-n"],
                                Ledger(tmp_path), AT)  # fmt: skip
    members, times = alone["equal-1-over-n"]
    want, _ = climb.run(members, "pool-score-climb", AT, bp.CLIMB_RISK_ANN / math.sqrt(bp.ANN_DAYS),
                        bp.CLIMB_CAP, {"a": "candidate", "b": "candidate"}, reps=500, seed=0,
                        factor=climb.factor_returns(records, AT, times))  # fmt: skip
    assert got["climb"] == want.to_dict()
    assert {e["label"] for e in got["climb"]["entries"]} == {"candidate"}


def test_a_written_portfolio_record_is_bound_and_refreshes_its_writeup(tmp_path, monkeypatch):
    folder = tmp_path / "backtests" / "portfolios"
    folder.mkdir(parents=True)
    note = tmp_path / "registry" / "portfolios" / "p.md"
    note.parent.mkdir(parents=True)
    note.write_text("## In brief\n\n- **Claim:** a.\n- **Rule:** b.\n"
                    "- **Result:** Sharpe +0.73; x.\n")  # fmt: skip
    bound = []
    monkeypatch.setattr(bp.backtests, "PORTFOLIO_BACKTESTS", folder)
    monkeypatch.setattr(bp.simulated, "bind", lambda *args: bound.append(args))
    at, record = datetime(2026, 12, 25, tzinfo=UTC), {"strategy, net": {"sharpe": -0.114}}
    bp._write("p", record, at)
    text = (folder / "p.json").read_text()
    assert json.loads(text) == record and bound == [("portfolios", "p", at, text)]
    assert "- **Result:** Sharpe -0.11; x." in note.read_text()
