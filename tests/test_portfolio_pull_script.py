"""``scripts/portfolio_pull.py``: the series that ``--pull`` fetches for portfolios (#3527)."""

# Reads data: units

import sys
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import backtest_portfolios as bp  # noqa: E402
import portfolio_pull  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.costs.cash import RISK_FREE  # noqa: E402
from open_familyoffice.schedule import DAILY, HOURLY  # noqa: E402
from open_familyoffice.units import Source  # noqa: E402
from tests.test_contract_portfolios import _folio, _registry, _strategy  # noqa: E402


def _names(plan):
    assert all(bars == at for (_source, bars), at in plan.items())
    return {(f"{s.dataset}/{s.symbol}", bars) for s, bars in plan}


def _world():
    price = replace(_strategy("s", ("SPY",), "hourly"), benchmark=None,
                    datasets=(Source("fred", "FEDFUNDS"),
                              Source("wikipedia-pageviews", "SPY")))  # fmt: skip
    contract = replace(_strategy("c", ("KXFED",)), datasets=(Source("fred", "SIGNAL"),))
    reg = _registry(price, contract, _strategy("b", ("E0",)), _strategy("x", ("SPY",)))
    reg.tickers["FOMC"] = replace(reg.tickers["SPY"], id="FOMC",
                                  sources=(Source("macro-calendar", "fomc"),))  # fmt: skip
    reg.tickers["KXFED"].events = "FOMC"
    return reg


def test_a_mixed_portfolio_s_plan_holds_each_member_s_series_at_its_bars():
    got = _names(portfolio_pull.plan(_world(), [_folio("s", "c", "b")]))
    assert {("prices/SPY", HOURLY), ("fred/FEDFUNDS", HOURLY), ("fred/SIGNAL", DAILY),
            ("macro-calendar/fomc", DAILY), ("fred/DTB3", DAILY),
            ("wikipedia-pageviews/SPY", DAILY)} <= got  # fmt: skip
    # The contracts and the match tables aren't pulled here: a run without them names them.
    assert not {n for n, _bars in got if n.startswith(("kalshi/", "football-data/"))}


def test_a_plan_holds_only_the_named_portfolios_members_and_the_extra_strategies():
    reg = _world()
    assert portfolio_pull.plan(reg, [_folio("b")]) == {(RISK_FREE, DAILY): DAILY}
    assert ("prices/SPY", DAILY) in _names(portfolio_pull.plan(reg, [_folio("b")], ["x"]))


def test_a_plan_holds_the_series_of_a_pool_s_gates():
    pool = SimpleNamespace(gates={"b": "calm"}, rules={
        "calm": {"series": {"dataset": "fred", "symbol": "VIXCLS"}},
        "unused": {"series": {"dataset": "fred", "symbol": "DGS10"}}})  # fmt: skip
    got = portfolio_pull.plan(_world(), [replace(_folio("b"), pool=pool)])
    assert _names(got) == {("fred/DTB3", DAILY), ("fred/VIXCLS", DAILY)}


def test_the_portfolio_of_the_fault_pulls_the_series_that_it_lacked():
    reg = units.load()
    folio = reg.portfolios["commodities-daily-four-drawn-rules-minvar"]
    assert ("fred/FEDFUNDS", DAILY) in _names(portfolio_pull.plan(reg, [folio]))


@pytest.mark.parametrize("pull", [True, False])
def test_betting_pulls_its_portfolio_s_members_before_the_run(monkeypatch, tmp_path, pull):
    calls = []
    monkeypatch.setattr(bp, "pull_held", lambda root, only: calls.append(("pull", root, only)))

    def run(root, pid, as_of):
        calls.append(("run", root, pid))
        return SimpleNamespace(verdict="rejected", checks=(), metrics={})

    monkeypatch.setattr(bp, "run_betting", run)
    argv = ["backtest_portfolios.py", "--betting", "p", "--store", str(tmp_path)]
    monkeypatch.setattr(sys, "argv", [*argv, *(["--pull"] if pull else [])])
    bp.main()
    assert calls == [("pull", tmp_path, ["p"])] * pull + [("run", tmp_path, "p")]
