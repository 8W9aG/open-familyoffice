"""The tax of a pool that holds price sleeves beside bets or contracts (#3970)."""

# Reads data: backtests/portfolios, units

from __future__ import annotations

import json
from dataclasses import replace
from datetime import date
from types import SimpleNamespace

import pytest

from open_familyoffice import backtests, mixed_portfolios, units
from open_familyoffice.betting import betting_portfolios, event_replay
from open_familyoffice.costs import dividend_tax
from open_familyoffice.costs.dividend_tax import Dividend
from open_familyoffice.costs.matching import PREDICTION, Payoff, Trade, uk_matching
from open_familyoffice.costs.tax import yearly_tax
from open_familyoffice.evaluation.harness import Settings
from open_familyoffice.pooling import sleeve_tax
from tests.test_betting_portfolios import _rep
from tests.test_harness import FREE
from tests.test_mixed_portfolios import CAPITAL, NOW, _at, _sleeve, _two

REG = units.load()
MIXED = sorted(p.id for p in REG.portfolios.values()
               if betting_portfolios.held_kind(REG, p) == betting_portfolios.MIXED)  # fmt: skip


def _day(k: int) -> date:
    """The date of day ``k`` of the sleeves' calendar."""
    return _at(k).date()


def _run(sleeve, *trades, short=False, dividends=(), marks=None):
    """The sleeve with these fills, given as (day, units, price) or (day, units, price, cost)."""
    fills = tuple(Trade("SPY", _day(d), q, p, *cost) for d, q, p, *cost in trades)
    return replace(sleeve, run=replace(sleeve.run, trades=fills, short=short,
                                       dividends=tuple(dividends), marks=marks or {}))  # fmt: skip


def _contracts(times, *payoffs) -> event_replay.Replay:
    """A contract sleeve with flat returns and these payoffs."""
    n = len(times)
    return event_replay.Replay(tuple(times), (0.0,) * n, (0.0,) * n, (0, 0), (0.0,) * n, 0.0, 1, 1,
                               1.0, (0.0,), True, 0, payoffs)  # fmt: skip


def test_a_sleeve_that_is_the_whole_pool_pays_the_tax_of_its_own_run():
    s = _sleeve([100.0, 110.0, 120.0], [{}, {}], returns=[0.1, 0.05])
    s = _run(s, (0, 1000.0, 100.0, 7.0), (1, -1000.0, 110.0, 7.0),
             dividends=[Dividend("SPY", _day(1), 4000.0)])  # fmt: skip
    got = sleeve_tax.yearly({"s": s}, s.times, s.returns, {"s": [1.0, 1.0]}, "uk", CAPITAL)
    assert got == dividend_tax.yearly("uk", s.run.trades, s.run.dividends)
    # The gain less its costs, over the exemption, as an offshore income gain or at 24%.
    assert sum(got.values()) > 1000


def test_scales_are_the_pools_money_in_the_sleeve_over_its_equity_alone():
    s = _sleeve([100.0] * 4, [{}] * 3, returns=[1.0, -1.0, 0.0])
    early = _at(0).isoformat()  # a time of another sleeve, before this one's first
    times = (early, *s.times)
    pool = [CAPITAL, 2 * CAPITAL, 3 * CAPITAL, 4 * CAPITAL]
    got = sleeve_tax.scales(s, times, pool, [9.0, 0.5, 0.25, 0.1])
    # Ruined after its second period, the sleeve has no scale in its third.
    assert got == {_day(0): (1.0, 0), _day(1): (3 * 0.25 / 2, 1)}


def test_a_day_takes_the_scale_of_its_last_period():
    s = _sleeve([100.0] * 3, [{}] * 2)
    hours = [_at(0, 10), _at(0, 11), _at(0, 12)]
    s = replace(s, times=tuple(t.isoformat() for t in hours[1:]),
                market=replace(s.market, times=hours))  # fmt: skip
    got = sleeve_tax.scales(s, s.times, [CAPITAL] * 2, [0.5, 0.25])
    assert got == {_day(0): (0.25, 1)}


def test_a_change_of_scale_buys_or_sells_the_difference_at_the_periods_start():
    s = _run(_sleeve([10.0, 20.0, 40.0, 50.0], [{}] * 3), (0, 8.0, 10.0, 2.0), (2, -8.0, 40.0, 4.0))
    sizes = {_day(0): (0.5, 0), _day(1): (0.75, 1), _day(2): (0.25, 2)}
    assert sleeve_tax.scaled_trades(s, sizes) == [
        Trade("SPY", _day(0), 4.0, 10.0, 1.0),
        Trade("SPY", _day(1), 2.0, 20.0),  # 8 units at 0.25 more
        Trade("SPY", _day(2), -4.0, 40.0),  # 8 units at 0.5 less
        Trade("SPY", _day(2), -2.0, 40.0, 1.0),
    ]


def test_a_scale_of_0_leaves_no_trade_and_an_empty_sleeve_moves_free():
    s = _run(_sleeve([10.0, 20.0, 40.0, 50.0], [{}] * 3), (0, 8.0, 10.0), (1, -8.0, 20.0),
             (2, 4.0, 40.0))  # fmt: skip
    out = sleeve_tax.scaled_trades(s, {_day(0): (0.0, 0), _day(1): (0.0, 1), _day(2): (0.5, 2)})
    assert out == [Trade("SPY", _day(2), 2.0, 40.0)]


def test_a_fill_on_a_day_with_no_period_keeps_the_last_scale():
    s = _run(_sleeve([10.0, 20.0, 40.0], [{}] * 2), (0, 8.0, 10.0), (2, 2.0, 40.0))
    out = sleeve_tax.scaled_trades(s, {_day(0): (0.5, 0), _day(1): (0.5, 1)})
    assert out[1:] == [Trade("SPY", _day(2), 1.0, 40.0)]  # a dividend reinvested at the end


def test_a_ticker_with_no_price_above_0_keeps_its_scale_until_it_has_one():
    s = _run(_sleeve([10.0, 0.0, 40.0, 50.0], [{}] * 3), (0, 8.0, 10.0), (1, 2.0, 5.0))
    sizes = {_day(0): (0.5, 0), _day(1): (1.0, 1), _day(2): (1.0, 2)}
    assert sleeve_tax.scaled_trades(s, sizes) == [
        Trade("SPY", _day(0), 4.0, 10.0),
        Trade("SPY", _day(1), 1.0, 5.0),  # still at 0.5
        Trade("SPY", _day(2), 5.0, 40.0),
    ]


def test_a_ticker_with_no_close_doesn_t_stop_the_next_one():
    s = _sleeve([10.0, 0.5, 40.0], [{}] * 2)
    closes = {"GONE": {_at(0, 21): 5.0}, **s.market.closes}
    fills = (Trade("GONE", _day(0), 3.0, 5.0), Trade("SPY", _day(0), 0.5, 10.0))
    s = replace(s, market=replace(s.market, closes=closes), run=replace(s.run, trades=fills))
    out = sleeve_tax.scaled_trades(s, {_day(0): (0.5, 0), _day(1): (1.0, 1)})
    # Half a unit at a price of 0.5 still moves. The ticker with no close keeps its scale.
    assert out[2:] == [Trade("SPY", _day(1), 0.25, 0.5)]


def test_a_sleeve_with_little_equity_left_still_has_a_scale():
    s = replace(_sleeve([1.0, 1.0], [{}]), capital=0.5)
    assert sleeve_tax.scales(s, s.times, [1.0], [0.5]) == {_day(0): (1.0, 0)}


def test_the_scaled_trades_never_sell_more_than_the_pool_holds():
    s = _run(_sleeve([10.0, 20.0, 40.0, 50.0], [{}] * 3), (0, 8.0, 10.0), (2, -8.0, 40.0))
    sizes = {_day(0): (0.25, 0), _day(1): (0.5, 1), _day(2): (1.0, 2)}
    trades = sleeve_tax.scaled_trades(s, sizes)
    assert sum(t.quantity for t in trades) == pytest.approx(0.0)
    yearly_tax("uk", trades)  # a sale over the units held would raise


def test_a_roll_in_a_sleeve_realises_the_gain_of_the_old_contract_only():
    s = _sleeve([100.0, 110.0, 120.0, 120.0], [{}] * 3)
    rolled = (Trade("SPY", _day(0), 10.0, 100.0), Trade("SPY", _day(1), -10.0, 110.0),
              Trade("SPY", _day(1), 10.0, 110.0, contract=7),
              Trade("SPY", _day(2), -10.0, 120.0, contract=7))  # fmt: skip
    s = replace(s, run=replace(s.run, trades=rolled[:1] + rolled[3:], resized=rolled[1:3]))
    # The scale doubles on the roll's day and halves on the next. Each move is in the contract
    # that the sleeve held at the start of its day.
    got = sleeve_tax.scaled_trades(s, {_day(0): (1.0, 0), _day(1): (2.0, 1), _day(2): (1.0, 2)})
    assert [(t.day, t.quantity, t.contract) for t in got] == [
        (_day(0), 10.0, 0), (_day(1), 10.0, 0), (_day(1), -20.0, 0), (_day(1), 20.0, 7),
        (_day(2), -10.0, 7), (_day(2), -10.0, 7)]  # fmt: skip
    # Day 0's units gain 10 each and day 1's gain 0. Then 20 units gain 10 each.
    assert [g.amount for g in uk_matching(got)] == pytest.approx([100.0, 100.0, 100.0])


def test_a_dividend_takes_the_scale_of_its_pay_day():
    paid = [Dividend("SPY", _day(k), 100.0) for k in (0, 1, 2, 9)]
    s = _run(_sleeve([10.0] * 4, [{}] * 3), dividends=paid)
    got = sleeve_tax.scaled_dividends(s, {_day(1): (0.5, 0), _day(2): (0.25, 1)})
    assert [d.net for d in got] == [50.0, 50.0, 25.0, 25.0]


def test_two_sleeves_share_one_exemption_and_a_contracts_loss():
    flat = _sleeve([100.0, 104.0, 104.0], [{}, {}], ticker="AAPL")
    trades = tuple(Trade("AAPL", _day(d), q, p) for d, q, p in ((0, 1e3, 100.0), (1, -1e3, 104.0)))
    s = replace(flat, run=replace(flat.run, trades=trades))
    ones = {"a": [1.0, 1.0], "b": [1.0, 1.0], "c": [1.0, 1.0]}
    args = (s.times, (0.0, 0.0), ones, "uk", CAPITAL)
    assert sum(sleeve_tax.yearly({"a": s}, *args).values()) == pytest.approx(1000 * 0.24)
    # 8,000 of gains in one return pay on 5,000, not twice on 1,000.
    assert sum(sleeve_tax.yearly({"a": s, "b": s}, *args).values()) == pytest.approx(5000 * 0.24)
    lost = _contracts(s.times, Payoff(_day(1), -2000.0, PREDICTION))
    both = sleeve_tax.yearly({"a": s, "b": s, "c": lost}, *args)
    assert sum(both.values()) == pytest.approx(3000 * 0.24)
    # A bet adds nothing, and a sleeve that held a short is left out.
    bet = _rep(s.times, [0.5, 0.5], bets=2)
    short = replace(s, run=replace(s.run, short=True))
    assert sum(sleeve_tax.yearly({"a": s, "b": bet}, *args).values()) == pytest.approx(240)
    assert sum(sleeve_tax.yearly({"a": s, "b": short}, *args).values()) == pytest.approx(240)


def test_the_marks_of_a_fund_reach_the_election(monkeypatch):
    seen = []
    monkeypatch.setattr(sleeve_tax, "yearly_tax", lambda *a: seen.append(a) or {})
    marks = {("SPY", _day(0)): 9.0}
    s = _run(_sleeve([10.0, 10.0], [{}]), (0, 1.0, 10.0), marks=marks)
    other = _run(s, marks={("IEF", _day(0)): 8.0})
    ones = {"s": [1.0], "o": [1.0]}
    sleeve_tax.yearly({"s": s, "o": other}, s.times, (0.0,), ones, "nz", CAPITAL)
    assert seen == [("nz", list(s.run.trades), marks | other.run.marks, [])]


def test_the_dividends_of_every_sleeve_are_taxed_in_a_year_with_no_trade():
    s = _run(_sleeve([10.0, 10.0], [{}]), dividends=[Dividend("AAPL", _day(0), 1500.0)])
    ones = {"a": [1.0], "b": [1.0]}
    got = sleeve_tax.yearly({"a": s, "b": s}, s.times, (0.0,), ones, "uk", CAPITAL)
    # 3,000 of dividends share one allowance of 500.
    assert got == {date(2024, 4, 6): pytest.approx(2500 * 0.3575)}


def test_a_dividend_s_tax_adds_to_the_same_year_s_gains():
    flat = _sleeve([100.0, 110.0, 110.0], [{}, {}], ticker="AAPL")
    trades = tuple(Trade("AAPL", _day(d), q, p) for d, q, p in ((0, 1e3, 100.0), (1, -1e3, 110.0)))
    s = replace(flat, run=replace(flat.run, trades=trades,
                                  dividends=(Dividend("AAPL", _day(1), 1500.0),)))  # fmt: skip
    got = sleeve_tax.yearly({"s": s}, s.times, (0.0, 0.0), {"s": [1.0, 1.0]}, "uk", CAPITAL)
    assert got == {date(2024, 4, 6): pytest.approx(7000 * 0.24 + 1000 * 0.3575)}


def test_the_mixed_excess_is_after_tax_and_over_the_bills():
    flat = _sleeve([100.0, 110.0, 110.0], [{}, {}], ticker="AAPL")
    trades = tuple(Trade("AAPL", _day(d), q, p) for d, q, p in ((0, 1e3, 100.0), (1, -1e3, 110.0)))
    s = replace(flat, run=replace(flat.run, trades=trades))
    mean, gap, tested = sleeve_tax.mixed_excess({"s": s}, s.times, (0.1, 0.0), (0.01, 0.02),
                                                {"s": [1.0, 1.0]}, "uk", CAPITAL, 3)  # fmt: skip
    share = 7000 * 0.24 / 110_000
    assert mean == pytest.approx((0.1 - 0.01 - share - 0.02) / 2)
    assert gap == pytest.approx(mean / ((0.09 + 0.02 + share) / 2**0.5))
    assert tested.months == 1


def test_the_seed_reaches_the_monthly_test(monkeypatch):
    seen = []
    monkeypatch.setattr(sleeve_tax, "against", lambda *a: seen.append(a))
    s = _sleeve([100.0, 110.0, 110.0], [{}, {}])
    bills = (0.01, 0.02)
    sleeve_tax.mixed_excess({"s": s}, s.times, (0.1, 0.0), bills, {"s": [1.0] * 2}, "uk", CAPITAL,
                            3)  # fmt: skip
    assert seen == [(s.times, [0.1, 0.0], bills, bills, 3)]


def test_the_check_names_each_sleeve_that_stays_before_tax():
    s = _sleeve([10.0, 10.0], [{}])
    short = _run(s, short=True)
    bet = _rep(s.times, [0.0])
    plain = sleeve_tax.check({"a": s, "b": bet}, "uk")
    assert plain.name == "tax" and plain.passed
    assert plain.reason == "after tax under uk, with open positions not sold at the end"
    said = sleeve_tax.check({"a": s, "x": short, "y": short, "b": bet, "c": bet}, "us")
    assert said.name == "tax" and not said.passed
    assert said.reason == (
        "x, y held short positions, which the tax rules here don't cover; the tax on the bets of "
        "b, c is not computed: before tax for each of these, and the other sleeves after tax under "
        "us, with open positions not sold at the end")  # fmt: skip


def test_a_pool_is_taxed_by_the_kinds_that_it_holds():
    s = _run(_sleeve([100.0, 110.0, 110.0], [{}, {}]), (0, 1000.0, 100.0), (1, -1000.0, 110.0))
    bet = _rep(s.times, [0.1, 0.0])
    contract = _contracts(s.times, Payoff(_day(1), 9000.0, PREDICTION))
    path = {"a": [0.5, 0.5], "b": [0.5, 0.5]}
    args = (s.times, (0.1, 0.0), (0.0, 0.0), path, "uk", CAPITAL, 0)
    assert sleeve_tax.excess({"a": bet, "b": bet}, *args) == (0.05, None, None, ())
    for pool in ({"a": contract, "b": contract}, {"a": contract, "b": bet}, {"a": s, "b": bet}):
        mean, gap, tested, checks = sleeve_tax.excess(pool, *args)
        assert mean < 0.05 and gap is not None and tested is not None
        assert [c.name for c in checks] == ["tax"]


def test_each_kind_of_pool_reads_its_own_test_with_the_seed(monkeypatch):
    times = [_at(k).isoformat() for k in range(3)]
    contract, bet = _contracts(times), _rep(times, [0.0, 0.1, 0.0], bets=1)
    path = {"a": [1.0] * 3}
    for name in ("contract_portfolio_excess", "mixed_excess"):
        monkeypatch.setattr(sleeve_tax, name, lambda *a, _n=name: (_n, a[-2], a[-1]))
    args = (times, (0.0,) * 3, (0.0,) * 3, path, "uk", 5.0, 7)
    assert sleeve_tax.excess({"a": contract}, *args)[:3] == ("contract_portfolio_excess", 5.0, 7)
    assert sleeve_tax.excess({"a": contract, "b": bet}, *args)[:3] == ("mixed_excess", 5.0, 7)
    seen = []
    monkeypatch.setattr(
        sleeve_tax, "excess", lambda *a: seen.append(a[-3:]) or (0.0, None, None, ())
    )
    betting_portfolios.evaluate(_two(), {"a": bet, "b": bet}, "daily", NOW, seed=9, capital=6.0)
    assert seen == [("uk", 6.0, 9)]


def test_the_portfolio_s_verdict_reads_the_gap_after_tax():
    s = _sleeve([100.0, 110.0, 110.0, 110.0], [{"SPY": 1.0}, {}, {}], returns=[0.1, 0.0, 0.0],
                model=FREE)  # fmt: skip
    s = _run(s, (0, 1000.0, 100.0), (1, -1000.0, 110.0))
    bet = _rep(s.times, [0.0, 0.01, 0.0], bets=1)
    ae, uk = (betting_portfolios.evaluate(_two(), {"a": bet, "b": s}, "daily", NOW, regime=r)
              for r in ("ae", "uk"))  # fmt: skip
    assert uk.metrics["excess after tax"].value < ae.metrics["excess after tax"].value
    assert uk.series == ae.series  # the recorded returns stay before tax
    assert [c.reason[:18] for c in uk.checks if c.name == "tax"] == ["after tax under uk"]


def test_evaluate_mixed_gives_the_tax_its_regime_and_its_capital(monkeypatch):
    seen = {}
    monkeypatch.setattr(betting_portfolios, "evaluate", lambda *_a, **k: seen.update(k))
    empty = SimpleNamespace(records=lambda _source: [])
    monkeypatch.setattr(mixed_portfolios, "part", lambda *_a: SimpleNamespace(holdings=()))
    monkeypatch.setattr(mixed_portfolios, "finest", lambda _h: "daily")
    folio = SimpleNamespace(holdings=(), pool=None)
    mixed_portfolios.evaluate_mixed(REG, folio, empty, NOW, Settings(FREE, "nz", 5e4, seed=4))
    assert seen == {"bill_records": [], "seed": 4, "regime": "nz", "capital": 5e4}


@pytest.mark.parametrize("portfolio", MIXED)
def test_every_mixed_record_says_what_its_tax_covers(portfolio):
    record = json.loads((backtests.PORTFOLIO_BACKTESTS / f"{portfolio}.json").read_text())
    (check,) = [c for c in record["checks"] if c["name"] == "tax"]
    assert "after tax under uk" in check["reason"]
