"""The trades that the tax reads make the profit that the returns make (#4000)."""

import math
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta

import pytest

from open_familyoffice import dividend_tax
from open_familyoffice.costs import VENUES, percent
from open_familyoffice.fees import ledger
from open_familyoffice.fees.rolls import RollFill, roll_fills, total
from open_familyoffice.futures import Roll
from open_familyoffice.harness import Market, Settings, simulate
from open_familyoffice.harness_checks import _tax_shares

IBKR = VENUES["ibkr-us-futures"]
DEAR = replace(IBKR, fee=percent(0.002, 0.002))  # costs large enough to see
CAPITAL = 100_000.0
START = datetime(2020, 1, 1, tzinfo=UTC)
TIMES = [START + timedelta(days=i) for i in range(400)]
PRICES = {"GC": {t: 100 + 20 * math.sin(i / 25) + i / 20 for i, t in enumerate(TIMES)},
          "SI": {t: 20 + 3 * math.cos(i / 40) for i, t in enumerate(TIMES)}}  # fmt: skip
ROLLS = {TIMES[i].date() for i in range(30, 400, 30)}


def _market(tickers=("GC", "SI"), future=True, events=None):
    m = Market(TIMES, {t: PRICES[t] for t in tickers}, {t: {} for t in tickers},
               {t: {} for t in tickers})  # fmt: skip
    if not future:
        return m
    if events:  # contract-level rolls take the place of the estimated days
        return replace(m, multipliers=dict.fromkeys(tickers, 10.0), roll_events=events)
    return replace(m, multipliers=dict.fromkeys(tickers, 10.0),
                   rolls=dict.fromkeys(tickers, ROLLS))  # fmt: skip


def _profit(trades, m):
    """The trades' profit after their costs, with what is still held marked at the last close."""
    held, cash = {}, 0.0
    for t in trades:
        held[t.asset] = held.get(t.asset, 0.0) + t.quantity
        cash -= t.quantity * t.price + t.costs
    return cash + sum(q * m.closes[a][m.times[-1]] for a, q in held.items())


def _made(run):
    """The run's profit in currency, before the financing and with no bill income."""
    return CAPITAL * (math.prod(1 + r for r in run.returns) - 1) + run.financing


def _hold(_now, drifted):
    return drifted or {"GC": 0.6, "SI": 0.4}


def _rebalance(now, _drifted):
    odd = TIMES.index(now) // 20 % 3
    return [{"GC": 0.9, "SI": 0.3}, {"SI": 0.5}, {"GC": 1.2}][odd]


@pytest.mark.parametrize("policy", [_hold, _rebalance])
@pytest.mark.parametrize("future", [True, False])
def test_the_trades_profit_is_the_profit_in_the_returns(policy, future):
    m = _market(future=future)
    run = simulate(m, policy, DEAR, CAPITAL)
    assert _profit(run.taxed, m) == pytest.approx(_made(run), rel=1e-6)
    # The fills alone miss the costs that shrank the units, and the rolls' costs.
    assert abs(_profit(run.trades, m) - _made(run)) > 1.0


def test_a_run_with_realized_rolls_makes_the_profit_of_the_contracts_held():
    days = TIMES[30::30]
    # The entering contract's close is the series' close. The departing one closes 5% under it.
    events = {"GC": {t: Roll(t, "a", "b", PRICES["GC"][t] * 0.95, PRICES["GC"][t]) for t in days}}
    m = _market(("GC",), events=events)
    run = simulate(m, lambda _n, d: d or {"GC": 1.0}, DEAR, CAPITAL)
    assert _profit(run.taxed, m) == pytest.approx(_made(run), rel=1e-6)
    assert len(run.trades) == 1 and sum(t.costs > 0 for t in run.resized) == 2 * len(days)


def test_the_tax_deducts_the_rolls_costs_and_not_the_gain_of_units_given_up():
    m = _market(("GC",))
    run = simulate(m, lambda now, d: {} if now == TIMES[-2] else d or {"GC": 1.0}, DEAR, CAPITAL)
    taxed = _tax_shares(run, Settings(DEAR, capital=CAPITAL))
    before = _tax_shares(replace(run, resized=()), Settings(DEAR, capital=CAPITAL))
    assert 0 < sum(taxed) < sum(before)
    assert run.costs == pytest.approx(sum(t.costs for t in run.taxed))
    years = dividend_tax.yearly("uk", run.taxed, ())
    assert sum(years.values()) < sum(dividend_tax.yearly("uk", run.trades, ()).values())


AT = TIMES[0]


def test_resize_gives_one_trade_for_each_change_and_leaves_rounding_alone():
    closes = {"A": {AT: 10.0}, "B": {AT: 5.0}, "C": {AT: 0.0}, "D": {AT: -2.0}, "E": {AT: 1.0}}
    units = {"A": 100.0, "B": 20.0 * (1 + 1e-10), "C": 7.0, "D": 7.0}
    weights = {"A": 0.9, "B": 0.1, "C": 0.5, "D": 0.5, "E": -0.2}
    found = ledger.resize(units, weights, 1000.0, closes, AT)
    assert [(t.asset, t.day, t.price, t.costs) for t in found] == [
        ("A", date(2020, 1, 1), 10.0, 0.0),
        ("E", date(2020, 1, 1), 1.0, 0.0),
    ]
    assert [t.quantity for t in found] == pytest.approx([-10.0, -200.0])
    assert units == {"A": 90.0, "B": 20.0 * (1 + 1e-10), "C": 7.0, "D": 7.0, "E": -200.0}


@pytest.mark.parametrize("capital", [0.0, -5.0])
def test_resize_does_nothing_with_no_capital_left(capital):
    units = {"A": 1.0}
    assert ledger.resize(units, {"A": 1.0}, capital, {"A": {AT: 1.0}}, AT) == []
    assert units == {"A": 1.0}


def test_resize_keeps_a_small_capital():
    units = {"A": 1.0}
    (trade,) = ledger.resize(units, {"A": 1.0}, 0.5, {"A": {AT: 0.25}}, AT)
    assert trade.quantity == 1.0 and units == {"A": 2.0}


def test_rolled_sells_the_old_contract_and_buys_the_same_value_of_the_new():
    units = {"A": 10.0, "S": -4.0, "Z": 0.0, "N": 3.0}
    fills = [
        RollFill("Z", AT, (5.0, 5.0), (1.0, 1.0)),  # nothing is held
        RollFill("gone", AT, (5.0, 5.0), (1.0, 1.0)),
        RollFill("N", AT, (0.0, 5.0), (1.0, 1.0)),  # no trade can be priced
        RollFill("N", AT, (5.0, 0.0), (1.0, 1.0)),
        RollFill("A", AT, (8.0, 10.0), (1.0, 2.0)),
        RollFill("S", AT, (5.0, 5.0), (0.5, 0.5)),
    ]
    found = ledger.rolled(units, fills)
    day = date(2020, 1, 1)
    assert [(t.asset, t.day, t.quantity, t.price, t.costs) for t in found] == [
        ("A", day, -10.0, 8.0, 1.0), ("A", day, 8.0, 10.0, 2.0),
        ("S", day, 4.0, 5.0, 0.5), ("S", day, -4.0, 5.0, 0.5),
    ]  # fmt: skip
    assert units == {"A": 8.0, "S": -4.0, "Z": 0.0, "N": 3.0}
    (cheap,) = ledger.rolled({"A": 1.0}, [RollFill("A", AT, (0.5, 0.5), (0.0, 0.0))])[:1]
    assert cheap.quantity == -1.0  # a price under 1 is above 0


def test_the_rolls_of_a_period_name_each_fill():
    m = _market(("GC",))
    start, end = TIMES[29], TIMES[30]
    (fill,) = roll_fills(DEAR, {"GC": 50.0}, m, start, end)
    price = PRICES["GC"][start]
    assert (fill.ticker, fill.at, fill.prices) == ("GC", start, (price, price))
    assert fill.costs == pytest.approx((0.002 * 50 * price,) * 2)
    assert total([fill, fill]) == pytest.approx(4 * 0.002 * 50 * price)
    assert total([]) == 0.0
