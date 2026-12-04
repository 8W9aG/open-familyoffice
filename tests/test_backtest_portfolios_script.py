"""``scripts/backtest_portfolios.py``'s comparison step on portfolios on other clocks (#1383)."""

import math
import sys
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
    from open_familyoffice.harness import Settings
    from open_familyoffice.portfolios import evaluate_portfolio
    from tests.test_harness import AT, FREE
    from tests.test_portfolios import TARGETS, _world

    reg, p, records = _world()
    e = evaluate_portfolio(reg, records, p, TARGETS, AT, Settings(FREE))
    kept = bp._portfolio_record(reg, p, e, AT)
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
    from open_familyoffice.harness import Settings
    from open_familyoffice.portfolios import evaluate_portfolio
    from tests.test_harness import AT, FREE
    from tests.test_portfolios import TARGETS, _world

    reg, p, records = _world()
    e = evaluate_portfolio(reg, records, p, TARGETS, AT, Settings(FREE))
    bets = replace(e, metrics={k: v for k, v in e.metrics.items() if "contribution" not in k},
                   weights={})  # as betting_portfolios.evaluate gives it (#1529)  # fmt: skip
    kept = bp._portfolio_record(reg, p, bets, AT)
    assert (kept[backtests.WEIGHTS], kept[backtests.CONTRIBUTIONS]) == ({}, {})


def test_a_mixed_portfolio_s_record_keeps_each_sleeve_for_its_page():
    from open_familyoffice import backtests, betting_portfolios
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

    from open_familyoffice.harness import Settings
    from tests.test_harness import AT, FREE
    from tests.test_portfolios import TARGETS, _world

    if quiet:
        monkeypatch.setenv(QUIET_ENV, "1")
    else:
        monkeypatch.delenv(QUIET_ENV, raising=False)
    reg, p, records = _world()
    items, ledger = [p, replace(p, id="second")], _Ledger()
    evals, timings = bp._evaluate_all(reg, records, items, TARGETS, Settings(FREE), ledger, AT)
    assert list(evals) == list(timings) == ledger.ids == [p.id, "second"]
    return p.id, capsys.readouterr().err


def test_each_portfolio_says_when_its_evaluation_starts(monkeypatch, capsys):
    first, err = _evaluate_twice(monkeypatch, capsys, quiet=False)
    assert f"[1/2] evaluating portfolio {first}\n" in err
    assert "[2/2] evaluating portfolio second\n" in err


def test_the_quiet_option_silences_the_portfolio_lines(monkeypatch, capsys):
    _first, err = _evaluate_twice(monkeypatch, capsys, quiet=True)
    assert "evaluating portfolio" not in err


def test_the_baseline_holds_each_strategy_with_equal_weight():
    p = bp.equal_weight(["a", "b"])
    assert (p.id, p.weighting) == ("equal-1-over-n", "equal")
    assert [(h.strategy, h.weight) for h in p.holdings] == [("a", None), ("b", None)]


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
