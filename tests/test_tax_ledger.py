"""The trades that the tax reads make the profit that the returns make (#4000)."""

import math
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from itertools import pairwise

import pytest

from open_familyoffice.costs import dividend_tax
from open_familyoffice.costs.costs import VENUES, percent
from open_familyoffice.costs.futures import Roll
from open_familyoffice.costs.matching import Trade, first_in, uk_matching
from open_familyoffice.evaluation.harness import Market, Settings, simulate
from open_familyoffice.evaluation.harness_checks import _tax_shares
from open_familyoffice.fees import ledger
from open_familyoffice.fees.rolls import RollFill, roll_fills, total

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


def _contracts(market=None):
    return ledger.Contracts(market or _market())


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
    # The fills alone, as one contract: without the rolls' trades, no trade changes contract.
    fills = tuple(replace(t, contract=0) for t in run.trades)
    before = _tax_shares(replace(run, trades=fills, resized=()), Settings(DEAR, capital=CAPITAL))
    assert 0 < sum(taxed) < sum(before)
    assert run.costs == pytest.approx(sum(t.costs for t in run.taxed))
    years = dividend_tax.yearly("uk", run.taxed, ())
    assert sum(years.values()) < sum(dividend_tax.yearly("uk", fills, ()).values())


AT = TIMES[0]


def test_resize_gives_one_trade_for_each_change_and_leaves_rounding_alone():
    closes = {"A": {AT: 10.0}, "B": {AT: 5.0}, "C": {AT: 0.0}, "D": {AT: -2.0}, "E": {AT: 1.0}}
    units = {"A": 100.0, "B": 20.0 * (1 + 1e-10), "C": 7.0, "D": 7.0}
    weights = {"A": 0.9, "B": 0.1, "C": 0.5, "D": 0.5, "E": -0.2}
    found = ledger.resize(units, weights, 1000.0, closes, AT, _contracts())
    assert [(t.asset, t.day, t.price, t.costs) for t in found] == [
        ("A", date(2020, 1, 1), 10.0, 0.0),
        ("E", date(2020, 1, 1), 1.0, 0.0),
    ]
    assert [t.quantity for t in found] == pytest.approx([-10.0, -200.0])
    assert units == {"A": 90.0, "B": 20.0 * (1 + 1e-10), "C": 7.0, "D": 7.0, "E": -200.0}


@pytest.mark.parametrize("capital", [0.0, -5.0])
def test_resize_does_nothing_with_no_capital_left(capital):
    units = {"A": 1.0}
    assert ledger.resize(units, {"A": 1.0}, capital, {"A": {AT: 1.0}}, AT, _contracts()) == []
    assert units == {"A": 1.0}


def test_resize_keeps_a_small_capital():
    units = {"A": 1.0}
    (trade,) = ledger.resize(units, {"A": 1.0}, 0.5, {"A": {AT: 0.25}}, AT, _contracts())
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
    found = ledger.rolled(units, fills, AT, _contracts())
    day = date(2020, 1, 1)
    assert [(t.asset, t.day, t.quantity, t.price, t.costs) for t in found] == [
        ("A", day, -10.0, 8.0, 1.0), ("A", day, 8.0, 10.0, 2.0),
        ("S", day, 4.0, 5.0, 0.5), ("S", day, -4.0, 5.0, 0.5),
    ]  # fmt: skip
    assert units == {"A": 8.0, "S": -4.0, "Z": 0.0, "N": 3.0}
    (cheap,) = ledger.rolled(
        {"A": 1.0}, [RollFill("A", AT, (0.5, 0.5), (0.0, 0.0))], AT, _contracts()
    )[:1]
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


CUT = TIMES[45]  # between two rolls
FIRST, SECOND = (TIMES[i].date().toordinal() for i in (30, 60))  # the contracts of two rolls


@pytest.mark.parametrize("schedule", ["days", "bars", "events"])
def test_a_contract_is_named_by_its_roll_in_each_kind_of_roll_schedule(schedule):
    rolls = [TIMES[30], TIMES[60]]
    m = _market(future=False)
    m = {"days": replace(m, rolls={"GC": {t.date() for t in rolls}}),
         "bars": replace(m, roll_bars={"GC": rolls}),
         "events": replace(m, roll_events={"GC": {t: Roll(t, "a", "b", 1.0, 1.0)
                                                  for t in rolls}})}[schedule]  # fmt: skip
    book = _contracts(m)
    assert [book.current("GC", TIMES[i]) for i in (29, 30, 59, 60)] == [0, FIRST, FIRST, SECOND]
    assert book.current("SI", TIMES[399]) == 0  # it never rolls
    # A position stays in its contract until a roll trades it. A flat ticker takes the new one.
    assert book.of("GC", 5.0, TIMES[29]) == 0 and book.of("GC", 5.0, TIMES[61]) == 0
    assert book.of("GC", 0.0, TIMES[61]) == SECOND
    assert book.of("GC", 5.0, TIMES[62]) == SECOND


def test_a_roll_moves_the_position_to_the_new_contract_and_a_skipped_one_does_not():
    book = _contracts(replace(_market(), rolls={}, roll_bars={"GC": [TIMES[30], TIMES[60]]}))
    units = {"GC": 10.0}
    assert book.of("GC", 0.0, TIMES[0]) == 0
    bad = RollFill("GC", TIMES[29], (-1.0, -1.0), (1.0, 1.0))
    assert ledger.rolled(units, [bad], TIMES[30], book) == [] and book.held == {"GC": 0}
    # A resize after the skipped roll still trades the old contract.
    (kept,) = ledger.resize(dict(units), {"GC": 1.0}, 45.0, {"GC": {CUT: 5.0}}, CUT, book)
    assert (kept.quantity, kept.contract) == (-1.0, 0)
    good = RollFill("GC", TIMES[59], (5.0, 5.0), (1.0, 1.0))
    found = ledger.rolled(units, [good], TIMES[60], book)
    assert [(t.quantity, t.contract) for t in found] == [(-10.0, 0), (10.0, SECOND)]
    (trade,) = ledger.resize(units, {"GC": 1.0}, 45.0, {"GC": {TIMES[61]: 5.0}}, TIMES[61], book)
    assert (trade.quantity, trade.contract) == (-1.0, SECOND)


@pytest.mark.parametrize("events", [False, True])
@pytest.mark.parametrize("regime", ["uk", "au"])
def test_a_roll_realises_the_gain_since_the_last_roll(regime, events):
    days = TIMES[30::30]
    found = {"GC": {t: Roll(t, "a", "b", PRICES["GC"][t], PRICES["GC"][t]) for t in days}}
    m = _market(("GC",), events=found if events else None)
    run = simulate(m, lambda _n, d: d or {"GC": 1.0}, replace(IBKR, fee=percent(0.0, 0.0)), CAPITAL)
    match = uk_matching if regime == "uk" else first_in
    gains = [g for g in match(run.taxed) if abs(g.amount) > 1e-6]
    # An estimated roll fills at the start of the period that holds its day.
    at = days if events else [t - timedelta(days=1) for t in days]
    assert [g.day for g in gains] == [t.date() for t in at]
    units = CAPITAL / 100
    paid = [PRICES["GC"][TIMES[0]], *(PRICES["GC"][t] for t in at)]
    assert [g.amount for g in gains] == pytest.approx(
        [units * (b - a) for a, b in pairwise(paid)], rel=1e-6)  # fmt: skip


def test_a_purchase_after_a_roll_is_not_matched_with_a_sale_before_it():
    def policy(now, _drifted):  # flat over the roll of day 30
        return {} if TIMES[28] <= now < TIMES[33] else {"GC": 1.0}

    m = _market(("GC",))
    run = simulate(m, policy, DEAR, CAPITAL)
    assert [t.contract for t in run.trades[:3]] == [0, 0, FIRST]
    bought, sold = run.trades[0], run.trades[1]
    assert sold.day == TIMES[28].date()
    first = next(g for g in uk_matching(run.taxed) if g.day == sold.day)
    kept = [t for t in run.taxed if t.day <= sold.day]  # as if nothing were bought back
    assert first.amount == pytest.approx(next(g for g in uk_matching(kept)
                                              if g.day == sold.day).amount)  # fmt: skip
    assert first.amount == pytest.approx(
        -sold.quantity * (sold.price - bought.price) - sold.costs, abs=250.0)  # fmt: skip


def test_fills_on_the_day_of_a_roll_take_the_contract_held_then():
    # Hourly bars: a purchase before the realized roll, and one after it, on one day.
    times = [START + timedelta(hours=i) for i in range(6)]
    flat = dict.fromkeys(times, 100.0)
    m = Market(times, {"GC": flat}, {"GC": {}}, {"GC": {}}, multipliers={"GC": 10.0},
               roll_events={"GC": {times[3]: Roll(times[3], "a", "b", 100.0, 100.0)}})  # fmt: skip
    new = START.date().toordinal()
    steps = dict(zip(times, (0.2, 0.4, 0.4, 0.6, 0.1, 0.1), strict=True))
    run = simulate(m, lambda now, _d: {"GC": steps[now]}, DEAR, CAPITAL)
    assert [t.contract for t in run.trades] == [0, 0, new, new]
    sums = {k: sum(t.quantity for t in run.taxed if t.contract == k) for k in (0, new)}
    assert sums[0] == pytest.approx(0.0, abs=1e-6) and sums[new] > 0
    assert len(uk_matching(run.taxed)) > 0  # no sell exceeds the units of its own contract


def test_a_loss_at_a_roll_is_not_a_wash_sale():
    def trades(new):
        return [Trade("GC", date(2020, 1, 1), 10.0, 100.0),
                Trade("GC", date(2020, 2, 1), -10.0, 90.0),
                Trade("GC", date(2020, 2, 1), 10.0, 90.0, contract=new)]  # fmt: skip

    (same,), (apart,) = first_in(trades(0), wash=True), first_in(trades(9), wash=True)
    assert (same.amount, same.deferred) == (0.0, 100.0)  # one asset: the purchase defers it
    assert (apart.amount, apart.deferred) == (-100.0, 0.0)  # two contracts: the loss counts


def test_the_uk_matches_a_sale_with_the_buys_of_its_own_contract_and_window():
    def gc(day, units, price, contract=5):
        return Trade("GC", START.date() + timedelta(days=day), units, price, contract=contract)

    book = [gc(0, 10.0, 100.0), gc(50, -10.0, 150.0), gc(60, 4.0, 120.0), gc(81, 6.0, 90.0),
            gc(55, 10.0, 110.0, contract=6)]  # fmt: skip
    (gain,) = uk_matching(book)
    # 4 units match the purchase 10 days later. The rest leave the pool at 100: the purchase 31
    # days later is too late, and the other contract's is no match.
    assert gain.amount == pytest.approx(10 * 150 - 4 * 120 - 6 * 100)
    with pytest.raises(ValueError, match="exceeds the units held"):
        uk_matching([gc(0, 10.0, 100.0, contract=6), gc(50, -10.0, 150.0)])
    with pytest.raises(ValueError, match="exceeds the units held"):
        first_in([gc(0, 10.0, 100.0, contract=6), gc(50, -10.0, 150.0)])


def test_a_wash_sale_needs_a_purchase_of_the_same_contract_in_its_window():
    def loss(day, contract):
        trades = [Trade("GC", date(2020, 1, 1), 10.0, 100.0, contract=5),
                  Trade("GC", date(2020, 6, 1), -10.0, 90.0, contract=5),
                  Trade("GC", day, 10.0, 90.0, contract=contract)]  # fmt: skip
        return first_in(trades, wash=True)[0].amount

    assert loss(date(2020, 6, 20), 5) == 0.0
    assert loss(date(2020, 6, 20), 6) == loss(date(2020, 7, 20), 5) == -100.0
