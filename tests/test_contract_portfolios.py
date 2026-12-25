"""Tests for portfolios of event-contract strategies, which ``betting_portfolios`` evaluates."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner

from open_familyoffice import cli, units
from open_familyoffice.betting import betting_portfolios, event_replay
from open_familyoffice.betting.betting_portfolios import BETS, CONTRACTS, PRICES
from open_familyoffice.betting.event_replay import YES, Contract, Order
from open_familyoffice.betting.prediction_series import PAYOUT
from open_familyoffice.bootstrap_blocks import harness_gap
from open_familyoffice.bootstrap_blocks.gap_test import GapTest
from open_familyoffice.costs.cash import RISK_FREE
from open_familyoffice.data.markets import kalshi
from open_familyoffice.evaluation.harness_checks import contract_payoffs
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Dataset, Holding, Portfolio, Registry, Source, Strategy, Ticker

T0 = datetime(2024, 1, 1, tzinfo=UTC)
NOW = datetime(2024, 3, 1, tzinfo=UTC)
SEEN = datetime(2024, 6, 1, tzinfo=UTC)


def _at(days: float) -> datetime:
    return T0 + timedelta(days=days)


def _strategy(sid: str, tickers: tuple[str, ...], horizon: str = "monthly",
              params: Mapping[str, Any] | None = None) -> Strategy:  # fmt: skip
    return Strategy(sid, sid, "D.", horizon, "prelive", tickers, (), dict(params or {}),
                    benchmark="cash")  # fmt: skip


def _registry(*strategies: Strategy, portfolio: Portfolio | None = None) -> Registry:
    sets = {
        name: Dataset(
            name, name, "d", "p", "https://example.com", "free", ("daily",), "free", "derived"
        )  # fmt: skip
        for name in ("kalshi", "football-data", "prices")
    }
    tickers = {
        "KXCPI": Ticker("KXCPI", "CPI", "prediction markets", "Kalshi", True, "USD",
                        (Source("kalshi", "KXCPI"),)),
        "KXFED": Ticker("KXFED", "Fed", "prediction markets", "Kalshi", True, "USD",
                        (Source("kalshi", "KXFED"),)),
        "E0": Ticker("E0", "E0", "sports betting", "f", True, "GBP",
                     (Source("football-data", "E0"),)),
        "SPY": Ticker("SPY", "SPY", "equities", "y", True, "USD", (Source("prices", "SPY"),)),
    }  # fmt: skip
    folios = {portfolio.id: portfolio} if portfolio else {}
    return Registry(sets, tickers, {s.id: s for s in strategies}, folios)


def _folio(*ids: str, weighting: str | None = None) -> Portfolio:
    return Portfolio("p", "P", "D", "prelive", tuple(Holding(i, None) for i in ids),
                     weighting=weighting)  # fmt: skip


def _buy_yes(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
    return [Order(c.market, YES, float(params.get("stake", 0.1))) for c in open_], state


def _fill(store: Store) -> None:
    """Two series with one market each. Both sides trade each day, and each market pays 1."""
    for series, market, closes in (("KXCPI", "A", 20), ("KXFED", "F", 30)):
        opened = Bar(_at(0).isoformat(), {market: _at(closes).timestamp()})
        store.record(Source("kalshi", series), [opened], SEEN)
        bars = []
        for day in range(closes):
            t = _at(day) + timedelta(hours=1)
            for k, taker in enumerate((1.0, 0.0)):
                trade = {kalshi.PRICE: 0.5, kalshi.SIZE: 1e6, kalshi.YES_TAKER: taker}
                bars.append(Bar((t + timedelta(minutes=k)).isoformat(), trade))
        bars.append(Bar(_at(closes + 1).isoformat(), {PAYOUT: 1.0}))
        store.record(Source("kalshi", market), bars, SEEN)
    for k in range(60):  # each day's bill rate, known that day
        store.record(RISK_FREE, [Bar(_at(k).isoformat(), {"value": 4.0})], _at(k))


def test_held_kind_tells_bets_contracts_and_prices_apart_and_calls_any_mix_mixed():
    cpi, bet, price = (_strategy("c", ("KXCPI",)), _strategy("b", ("E0",)),
                       _strategy("s", ("SPY",)))  # fmt: skip
    reg = _registry(cpi, bet, price)
    assert betting_portfolios.held_kind(reg, _folio("c")) == CONTRACTS
    assert betting_portfolios.held_kind(reg, _folio("b")) == BETS
    assert betting_portfolios.held_kind(reg, _folio("s")) == PRICES
    for mix in (("c", "s"), ("b", "c"), ("b", "c", "s")):  # sleeves of each kind (#1709)
        assert betting_portfolios.held_kind(reg, _folio(*mix)) == betting_portfolios.MIXED


def test_contract_replays_runs_each_strategy_on_its_own_series_at_its_step(monkeypatch):
    a = _strategy("a", ("KXCPI",), params={"stake": 0.2})
    b = _strategy("b", ("KXFED", "KXCPI"), horizon="hourly")
    reg = _registry(a, b)
    own = {Source("kalshi", "KXCPI"): ["cpi1", "cpi2"], Source("kalshi", "KXFED"): ["fed"]}
    asked = []

    def spy(contracts, step, params, at, bills, *, every, signals):
        asked.append((list(contracts), step, params, at, bills, every, signals))
        return len(asked)

    monkeypatch.setattr(event_replay, "replay", spy)
    bills = [{"time": "t"}]
    runs = betting_portfolios.contract_replays(reg, _folio("a", "b"), own.__getitem__,
                                               {"a": "step a", "b": "step b"}, NOW, bills,  # type: ignore[arg-type]
                                               {"b": {Source("fred", "S"): []}})  # fmt: skip
    assert runs == {"a": 1, "b": 2}
    day = event_replay.DAY
    assert asked[0] == (["cpi1", "cpi2"], "step a", {"stake": 0.2}, NOW, bills, day, None)
    # b reads its series in its tickers' order, and an hourly strategy decides each hour.
    assert asked[1] == (["fed", "cpi1", "cpi2"], "step b", {}, NOW, bills, timedelta(hours=1),
                        {Source("fred", "S"): []})  # fmt: skip
    asked.clear()
    betting_portfolios.contract_replays(reg, _folio("a"), own.__getitem__, {"a": "step a"},  # type: ignore[arg-type]
                                        NOW, bills)  # fmt: skip
    assert asked[0][-1] is None  # no signals given: none read


def test_evaluate_contracts_gives_each_sleeve_its_own_signals(tmp_path: Path, monkeypatch):
    store = Store(tmp_path)
    _fill(store)
    store.record(Source("prices", "NOW"), [Bar(_at(0).isoformat(), {"value": 2.0})], _at(0))
    a = replace(_strategy("a", ("KXCPI",)), datasets=(Source("prices", "NOW"),))
    b = _strategy("b", ("KXFED",))
    seen: dict[str, set[Any]] = {"a": set(), "b": set()}

    def step(sid: str):
        def run(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
            signals = params.get(event_replay.SIGNALS)
            seen[sid].add(None if signals is None else len(signals[Source("prices", "NOW")]))
            return [], state

        return run

    monkeypatch.setattr(event_replay, "step_for", lambda s: step(s.id))
    betting_portfolios.evaluate_contracts(_registry(a, b), _folio("a", "b", weighting="equal"),
                                          store, NOW)  # fmt: skip
    assert seen == {"a": {1}, "b": {None}}


def test_evaluate_contracts_refuses_a_sleeve_whose_signal_has_no_lines(
        tmp_path: Path, monkeypatch):  # fmt: skip
    store = Store(tmp_path)
    _fill(store)
    store.record(Source("prices", "NOW"), [Bar(_at(0).isoformat(), {"value": 2.0})], _at(0))
    now, off = Source("prices", "NOW"), Source("prices", "OFF")
    a = replace(_strategy("a", ("KXCPI",)), datasets=(now, off))
    b = replace(_strategy("b", ("KXFED",)), datasets=(Source("kalshi", "GONE"), off))
    monkeypatch.setattr(event_replay, "step_for", lambda s: _buy_yes)
    with pytest.raises(ValueError, match=f"^no lines in {tmp_path} for kalshi/GONE, prices/OFF$"):
        betting_portfolios.evaluate_contracts(_registry(a, b), _folio("a", "b"), store, NOW)


def test_evaluate_contracts_replays_each_sleeve_and_counts_the_filled_orders(
        tmp_path: Path, monkeypatch):  # fmt: skip
    store = Store(tmp_path)
    _fill(store)
    a, b = _strategy("a", ("KXCPI",)), _strategy("b", ("KXFED",), params={"stake": 0.05})
    reg = _registry(a, b)
    monkeypatch.setattr(event_replay, "step_for", lambda s: _buy_yes)
    ev = betting_portfolios.evaluate_contracts(reg, _folio("a", "b", weighting="equal"), store,
                                               NOW)  # fmt: skip
    assert ev.kind == "portfolios" and ev.unit == "p"
    assert set(ev.members) == {"a", "b"} and len(ev.members["a"]) == len(ev.series)
    alone = event_replay.replay(event_replay.load(store, [Source("kalshi", "KXFED")], NOW),
                                _buy_yes, b.parameters, NOW, store.records(RISK_FREE))  # fmt: skip
    # On each of its own days, the sleeve's return is its replay's return alone.
    mine = dict(zip([t for t, _r, _b in ev.series], ev.members["b"], strict=True))
    assert [mine[t] for t in alone.times] == pytest.approx(list(alone.returns))
    filled = alone.filled + event_replay.replay(
        event_replay.load(store, [Source("kalshi", "KXCPI")], NOW), _buy_yes, a.parameters, NOW,
        store.records(RISK_FREE)).filled  # fmt: skip
    assert filled > 0 and ev.metrics["bets"].value == float(filled)
    assert {c.name: c for c in ev.checks}["risk-free rate"].passed is True


def test_contract_runs_load_each_series_with_its_ticker_s_fee_venue(tmp_path: Path, monkeypatch):
    store = Store(tmp_path)
    _fill(store)
    reg = _registry(_strategy("a", ("KXCPI",)), _strategy("b", ("KXFED",)))
    reg.tickers["KXFED"].fees = "polymarket-geopolitics"  # a venue with no taker fee (#1752)
    monkeypatch.setattr(event_replay, "step_for", lambda s: _buy_yes)
    runs = betting_portfolios.contract_runs(reg, _folio("a", "b"), store, NOW,
                                            store.records(RISK_FREE))  # fmt: skip
    assert runs["b"].filled > 0 and runs["b"].fees == 0.0
    assert runs["a"].fees > 0  # KXCPI names no fees, so it pays Kalshi's


def test_contract_runs_load_each_series_with_its_scheduled_events(tmp_path: Path, monkeypatch):
    store = Store(tmp_path)
    _fill(store)
    event = Source("prices", "FOMC")
    store.record(event, [Bar(_at(5).isoformat(), {"value": 1.0})], _at(0))
    reg = _registry(_strategy("a", ("KXCPI",)), _strategy("b", ("KXFED",)))
    reg.tickers["FOMC"] = replace(reg.tickers["SPY"], id="FOMC", sources=(event,))
    reg.tickers["KXFED"].events = "FOMC"
    monkeypatch.setattr(event_replay, "step_for", lambda s: _buy_yes)
    real, seen = event_replay.load, []

    def spy(store, sources, at, venues=None, events=None):
        seen.append(events)
        return real(store, sources, at, venues, events)

    monkeypatch.setattr(event_replay, "load", spy)
    betting_portfolios.contract_runs(reg, _folio("a", "b"), store, NOW, store.records(RISK_FREE))
    assert seen == [{Source("kalshi", "KXFED"): (_at(5),)}] * 2


def test_evaluate_contracts_refuses_a_strategy_with_no_step_or_a_series_with_no_bars(
        tmp_path: Path, monkeypatch):  # fmt: skip
    store = Store(tmp_path)
    reg = _registry(_strategy("a", ("KXCPI",)), _strategy("b", ("KXFED",)))
    monkeypatch.setattr(event_replay, "step_for", lambda s: None)
    with pytest.raises(ValueError, match="^no contract step\\(\\) in strategies/ for a, b$"):
        betting_portfolios.evaluate_contracts(reg, _folio("a", "b"), store, NOW)
    monkeypatch.setattr(event_replay, "step_for", lambda s: None if s.id == "b" else _buy_yes)
    with pytest.raises(ValueError, match="^no contract step\\(\\) in strategies/ for b$"):
        betting_portfolios.evaluate_contracts(reg, _folio("a", "b"), store, NOW)
    monkeypatch.setattr(event_replay, "step_for", lambda s: _buy_yes)
    with pytest.raises(ValueError, match=f"^no bars in {tmp_path} for KXCPI, KXFED$"):
        betting_portfolios.evaluate_contracts(reg, _folio("a", "b"), store, NOW)


def _command(monkeypatch, tmp_path: Path, reg: Registry) -> Any:
    monkeypatch.setattr(units, "load", lambda *_a: reg)
    monkeypatch.setattr(event_replay, "step_for", lambda s: _buy_yes)
    return CliRunner().invoke(cli.main, ["evaluate-portfolio", "p", "--store", str(tmp_path)])


def test_the_command_evaluates_a_contract_portfolio_and_records_it(tmp_path: Path, monkeypatch):
    _fill(Store(tmp_path))
    folio = _folio("a", "b")
    reg = _registry(_strategy("a", ("KXCPI",)), _strategy("b", ("KXFED",)), portfolio=folio)
    out = _command(monkeypatch, tmp_path, reg)
    assert out.exit_code == 0, out.output
    assert out.output.startswith("p: ") and "pass  risk-free rate" in out.output
    [kept] = Store(tmp_path).evaluations("portfolios", "p")
    assert set(kept.members) == {"a", "b"}


def test_the_command_says_why_it_can_t_evaluate_a_contract_portfolio(tmp_path: Path,
                                                                    monkeypatch):  # fmt: skip
    folio = _folio("a")
    out = _command(monkeypatch, tmp_path, _registry(_strategy("a", ("KXCPI",)), portfolio=folio))
    assert out.exit_code == 1 and f"Error: no bars in {tmp_path} for KXCPI" in out.output


def test_contract_portfolio_scales_payoffs_and_applies_tax(tmp_path: Path, monkeypatch):
    store = Store(tmp_path)
    _fill(store)
    a = _strategy("a", ("KXCPI",), params={"stake": 0.2})
    b = _strategy("b", ("KXFED",), params={"stake": 0.2})
    reg = _registry(a, b, portfolio=_folio("a", "b", weighting="equal"))
    monkeypatch.setattr(event_replay, "step_for", lambda s: _buy_yes)
    # Single-sleeve portfolio matches standalone event_replay.evaluate after tax (with no bills
    # so both share the exact zero benchmark on period 0).
    alone_ev = event_replay.evaluate(
        a, event_replay.load(store, [Source("kalshi", "KXCPI")], NOW), _buy_yes, NOW, regime="us"
    )
    alone_rep = event_replay.replay(
        event_replay.load(store, [Source("kalshi", "KXCPI")], NOW), _buy_yes, a.parameters, NOW
    )
    one_ev = betting_portfolios.evaluate(
        _folio("a", weighting="equal"), {"a": alone_rep}, "monthly", NOW, regime="us"
    )
    assert one_ev.metrics["excess after tax"].value == pytest.approx(
        alone_ev.metrics["excess after tax"].value
    )
    assert one_ev.metrics["sharpe gap after tax"].value == pytest.approx(
        alone_ev.metrics["sharpe gap after tax"].value
    )
    # With no regime, a contract portfolio is taxed as a UK resident's.
    plain = betting_portfolios.evaluate(_folio("a", weighting="equal"), {"a": alone_rep},
                                        "monthly", NOW)  # fmt: skip
    assert next(c for c in plain.checks if c.name == "tax").reason.startswith("after tax under uk")
    # Equal-weight 2-sleeve portfolio taxes combined scaled payoffs under the active regime.
    ae = betting_portfolios.evaluate_contracts(reg, _folio("a", "b", weighting="equal"), store,
                                               NOW, regime="ae")  # fmt: skip
    uk = betting_portfolios.evaluate_contracts(reg, _folio("a", "b", weighting="equal"), store,
                                               NOW, regime="uk")  # fmt: skip
    us = betting_portfolios.evaluate_contracts(reg, _folio("a", "b", weighting="equal"), store,
                                               NOW, regime="us")  # fmt: skip
    assert ae.metrics["excess after tax"].value > uk.metrics["excess after tax"].value
    assert uk.metrics["excess after tax"].value > us.metrics["excess after tax"].value
    assert ae.metrics["sharpe gap after tax"].value > uk.metrics["sharpe gap after tax"].value
    tax = next(c for c in us.checks if c.name == "tax")
    assert tax.passed
    assert tax.reason == "after tax under us, with open positions not sold at the end"
    # The CLI forwards --regime to evaluate_contracts.
    monkeypatch.setattr(units, "load", lambda *_a: reg)
    out = CliRunner().invoke(
        cli.main, ["evaluate-portfolio", "p", "--store", str(tmp_path), "--regime", "au"]
    )
    assert out.exit_code == 0 and "after tax under au" in out.output


def test_contract_portfolio_tax_skips_ruined_sleeve():
    from datetime import date

    from open_familyoffice.costs.matching import PREDICTION, Payoff
    from open_familyoffice.evaluation.harness_checks import contract_portfolio_tax

    times = ("2025-05-01T00:00:00+00:00", "2025-05-02T00:00:00+00:00")
    ruined = event_replay.Replay(
        times,
        (-1.0, 0.0),
        (0.0, 0.0),
        (0, 0),
        (1.0, 0.0),
        0.0,
        1,
        1,
        1000.0,
        (-1.0,),
        True,
        0,
        (Payoff(date(2025, 5, 2), 5000.0, PREDICTION),),
    )
    # Sleeve is ruined at period 0 so its wealth entering period 1 is 0; payoff at period 1 skipped.
    excess, gap = contract_portfolio_tax(
        {"a": ruined}, times, (-1.0, 0.0), (0.0, 0.0), {"a": [1.0, 1.0]}, "us", 1000.0
    )
    assert excess == pytest.approx(-0.5) and gap < 0


def test_a_contract_portfolio_s_tax_reads_the_bills_of_its_calendar(tmp_path: Path, monkeypatch):
    store = Store(tmp_path)
    _fill(store)
    contracts = event_replay.load(store, [Source("kalshi", "KXCPI")], NOW)
    rep = event_replay.replay(contracts, _buy_yes, {"stake": 0.2}, NOW)
    seen = []
    real = harness_gap.contract_portfolio_tax
    monkeypatch.setattr(harness_gap, "contract_portfolio_tax",
                        lambda *a: seen.append(a) or real(*a))  # fmt: skip
    tested = []
    monkeypatch.setattr(harness_gap, "cash_gap_test",
                        lambda *a: tested.append(a) or GapTest(0.7, 0.03, 9, 2))  # fmt: skip
    p = _folio("a", weighting="equal")
    ev = betting_portfolios.evaluate(p, {"a": rep}, "monthly", NOW, regime="us", seed=7)
    assert [list(a[3]) for a in seen] == [[b for _t, _r, b in ev.series]]
    # The monthly test reads the same calendar, bills, seed and scaled payoffs (#3583).
    ((times, returns, bills, payoffs, regime, capital, seen_seed),) = tested
    assert list(bills) == [b for _t, _r, b in ev.series] and regime == "us" and seen_seed == 7
    assert payoffs == contract_payoffs({"a": rep}, times, returns, seen[0][4], capital)
    assert len(contract_payoffs({"a": rep}, times, returns, seen[0][4], 0.5)) == len(payoffs)
    assert ev.metrics["monthly sharpe gap after tax"].value == 0.7
    assert ev.metrics["monthly sharpe gap p-value"].value == 0.03
