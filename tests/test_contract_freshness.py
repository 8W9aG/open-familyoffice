"""Tests for the guard on contracts that end before a backtest's run does (#4034)."""

from __future__ import annotations

import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import backtest_contracts  # noqa: E402

from open_familyoffice.betting.event_contracts import Contract, Trade  # noqa: E402
from open_familyoffice.betting.prediction_series import PAYOUT  # noqa: E402
from open_familyoffice.contract_replay import freshness  # noqa: E402
from open_familyoffice.data.markets import kalshi  # noqa: E402
from open_familyoffice.store.store import Bar, Store  # noqa: E402
from open_familyoffice.units import (  # noqa: E402
    Holding,
    Portfolio,
    Registry,
    Source,
    Strategy,
    Ticker,
)

END = datetime(2026, 12, 16, tzinfo=UTC)
CPI, FED = Source("kalshi", "KXCPI"), Source("kalshi", "KXFED")
SECOND = timedelta(seconds=1)


def _contract(
    market: str = "M",
    *,
    closes: datetime = END,
    traded: datetime | None = None,
    settled: datetime | None = None,
    series: str = "KXCPI",
) -> Contract:
    trades = (Trade(END - timedelta(days=90), 0.5, 1.0, True),) if traded else ()
    trades += (Trade(traded, 0.5, 1.0, True),) if traded else ()
    return Contract(market, series, END - timedelta(days=99), closes, trades,
                    None if settled is None else 0.0, settled)  # fmt: skip


def test_the_newest_bar_is_a_trade_or_a_payout():
    early, late = END - timedelta(days=9), END - timedelta(days=2)
    assert freshness.newest([_contract(traded=early), _contract(settled=late)]) == late
    assert freshness.newest([_contract(traded=late), _contract(settled=early)]) == late
    assert freshness.newest([_contract()]) is None
    assert freshness.newest([]) is None


def test_a_market_is_unpaid_only_once_it_closed_long_enough_ago():
    edge = END - freshness.MAX_LAG
    paid = _contract("paid", closes=edge - SECOND, settled=edge)
    on, b, a = (_contract(m, closes=c) for m, c in
                (("on", edge), ("b", edge - SECOND), ("a", edge - 2 * SECOND)))  # fmt: skip
    assert [c.market for c in freshness.unpaid([paid, on, b, a], END)] == ["a", "b"]


def test_a_store_that_ends_before_the_run_is_refused_with_the_command_that_refreshes_it():
    edge = END - freshness.MAX_LAG
    assert freshness.require({CPI: [_contract(traded=edge)]}, END, Path("/s")) == []
    with pytest.raises(ValueError) as e:
        freshness.require({CPI: [_contract(traded=END)], FED: [_contract(traded=edge - SECOND)]},
                          END, Path("/s"))  # fmt: skip
    assert str(e.value) == (
        "kalshi/KXFED in /s ends at 2026-12-12T23:59:59+00:00, but the run ends at "
        "2026-12-16T00:00:00+00:00. Payouts since then are missing. Refresh the store: modal "
        "volume get --force open-familyoffice-data observations/kalshi /s/observations"
    )
    with pytest.raises(ValueError, match="kalshi/KXCPI in /s has no bars, but the run ends at"):
        freshness.require({CPI: []}, END, Path("/s"))


def test_a_closed_market_with_no_payout_gives_a_warning_and_not_an_error():
    late = [_contract("A", closes=END - timedelta(days=8), traded=END),
            _contract("B", closes=END - timedelta(days=5), traded=END)]  # fmt: skip
    assert freshness.require({CPI: late, FED: [_contract(traded=END)]}, END, Path("/s")) == [
        "kalshi/KXCPI: 2 closed market(s) with no payout, such as B, closed 2026-12-11"
    ]


def test_the_backtest_s_guard_reads_each_series_apart(capsys):
    fresh = _contract("C", closes=END - timedelta(days=5), traded=END)
    old = _contract("F", traded=END - timedelta(days=13), series="KXFED")
    backtest_contracts.guard([fresh, old], [CPI], END, Path("/s"))
    assert capsys.readouterr().err == (
        "warning: kalshi/KXCPI: 1 closed market(s) with no payout, such as C, closed 2026-12-11\n"
    )
    with pytest.raises(SystemExit, match="kalshi/KXFED in /s ends at 2026-12-03"):
        backtest_contracts.guard([fresh, old], [CPI, FED], END, Path("/s"))


def test_a_portfolio_s_guard_reads_only_its_contract_strategies(tmp_path):
    def strategy(sid: str, ticker: str) -> Strategy:
        return Strategy(sid, "T", "D", "daily", "prelive", (ticker,), (), {})

    tickers = {
        "FED": Ticker("FED", "F", "prediction markets", "Kalshi", True, "USD", (FED,)),
        "SPY": Ticker("SPY", "S", "equities", "y", True, "USD", (Source("prices", "SPY"),)),
    }
    units = {"c": strategy("c", "FED"), "s": strategy("s", "SPY")}
    reg = Registry({}, tickers, units, {})
    store = Store(tmp_path)
    opened = Bar((END - timedelta(days=40)).isoformat(), {"F": END.timestamp()})
    store.record(FED, [opened], END)
    paid = Bar((END - timedelta(days=13)).isoformat(), {PAYOUT: 1.0})
    trade = Bar((END - timedelta(days=14)).isoformat(),
                {kalshi.PRICE: 0.5, kalshi.SIZE: 1.0, kalshi.YES_TAKER: 1.0})  # fmt: skip
    store.record(Source("kalshi", "F"), [trade, paid], END)

    def folio(*ids: str) -> Portfolio:
        return Portfolio("p", "P", "D", "prelive", tuple(Holding(i, None) for i in ids))

    backtest_contracts.guard_portfolio(reg, folio("s"), store, END)  # it holds no contracts
    backtest_contracts.guard_portfolio(reg, folio("c", "s"), store, END - timedelta(days=11))
    with pytest.raises(SystemExit, match="kalshi/KXFED in .* ends at 2026-12-03"):
        backtest_contracts.guard_portfolio(reg, folio("s", "c"), store, END)


def test_a_portfolio_s_backtest_stops_at_the_guard_before_it_evaluates(monkeypatch, tmp_path):
    import backtest_portfolios

    asked = []

    def stop(reg, unit, store, at):
        asked.append((unit, store.root, at))
        raise SystemExit("too old")

    monkeypatch.setattr(backtest_portfolios.units, "load",
                        lambda: SimpleNamespace(portfolios={"p": "the unit"}))  # fmt: skip
    monkeypatch.setattr(backtest_portfolios.backtest_as_of, "at", lambda *_a: END)
    monkeypatch.setattr(backtest_contracts, "guard_portfolio", stop)
    monkeypatch.setattr(backtest_portfolios, "evaluate_sleeves", None)  # a call would fail
    with pytest.raises(SystemExit, match="too old"):
        backtest_portfolios.run_betting(tmp_path, "p")
    assert asked == [("the unit", tmp_path, END)]
