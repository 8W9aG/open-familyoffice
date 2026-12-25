"""The faster tax step gives exactly what the old one gave (#859).

``total_tax`` once matched every trade again on every trade day, and ``uk_matching`` scanned
every trade for each sale. The references below are the old code, kept to check the new.
"""

import random
from datetime import date, timedelta

import pytest

from open_familyoffice.costs import matching, tax
from open_familyoffice.costs.matching import FUTURE, WASH_DAYS, Gain, Payoff, Trade, uk_matching
from open_familyoffice.costs.tax import REGIMES, after_tax, yearly_tax


def old_uk_matching(trades):
    """``uk_matching`` before #859: each sale scans every trade for its 30-day window."""
    ordered = matching._check(trades)
    free = {id(t): t.quantity for t in ordered if t.quantity > 0}
    for t in ordered:
        if t.quantity < 0:
            free[id(t)] = -t.quantity
    matched = {}
    for t in ordered:
        if t.quantity > 0:
            continue
        cost = 0.0
        window = [b for b in ordered if b.quantity > 0 and b.asset == t.asset
                  and timedelta(0) <= b.day - t.day <= timedelta(days=WASH_DAYS)]  # fmt: skip
        for b in window:
            take = min(free[id(b)], free[id(t)])
            cost += (b.price + b.costs / b.quantity) * take
            free[id(b)] -= take
            free[id(t)] -= take
        matched[id(t)] = cost
    pool, gains = {}, []
    for t in ordered:
        units, cost = pool.setdefault(t.asset, [0.0, 0.0])
        if t.quantity > 0:
            pool[t.asset] = [units + free[id(t)],
                             cost + free[id(t)] * (t.price + t.costs / t.quantity)]  # fmt: skip
            continue
        rest = free[id(t)]
        share = cost * rest / units if rest > 1e-12 else 0.0
        pool[t.asset] = [units - rest, cost - share]
        amount = -t.quantity * t.price - t.costs - matched[id(t)] - share
        gains.append(Gain(t.asset, t.day, amount, None, None, t.kind))
    return gains


def old_total_tax(regime, trades):
    """``total_tax`` before #859: ``after_tax`` on every trade day, keeping each year's first."""
    total, carried, done = 0.0, 0.0, set()
    for day in sorted({t.day for t in trades}):
        result = after_tax(regime, trades, [], day, carried=carried)
        if result.year in done:
            continue
        done.add(result.year)
        total, carried = total + result.tax, result.carried
    return total


def random_trades(seed, n=300, assets=("A", "B", "C")):
    """Random buys and sells over a few years, with same-day and 30-day repurchases.

    No sale exceeds the units held.
    """
    rng = random.Random(seed)
    held = dict.fromkeys(assets, 0.0)
    out, day = [], date(2019, 1, 2)
    for _ in range(n):
        day += timedelta(days=rng.choice([0, 0, 1, 3, 7, 20]))
        asset = rng.choice(assets)
        price = round(rng.uniform(20, 200), 2)
        if held[asset] > 1 and rng.random() < 0.45:
            quantity = -round(rng.uniform(0.1, 1.0) * held[asset], 3)
        else:
            quantity = round(rng.uniform(1, 50), 3)
        held[asset] += quantity
        out.append(Trade(asset, day, quantity, price, round(rng.uniform(0, 5), 2)))
    return out


@pytest.mark.parametrize("seed", range(8))
def test_uk_matching_is_unchanged(seed):
    trades = random_trades(seed)
    assert uk_matching(trades) == pytest.approx(old_uk_matching(trades))


@pytest.mark.parametrize("seed", range(4))
@pytest.mark.parametrize("regime", sorted(REGIMES))
def test_total_tax_is_unchanged_in_every_regime(seed, regime):
    trades = random_trades(seed, n=150)
    assert sum(yearly_tax(regime, trades).values()) == pytest.approx(old_total_tax(regime, trades))


def test_total_tax_matches_the_trades_once(monkeypatch):
    calls = []
    real = REGIMES["uk"]
    counted = tax.replace(real, matching=lambda ts: calls.append(1) or real.matching(ts))
    monkeypatch.setitem(REGIMES, "uk", counted)
    trades = random_trades(1, n=200)
    assert len({t.day for t in trades}) > 50  # many trade days, over several tax years
    sum(yearly_tax("uk", trades).values())
    assert len(calls) == 1


def test_no_trades_owe_no_tax_and_an_unknown_regime_is_refused():
    assert sum(yearly_tax("uk", []).values()) == 0.0
    assert sum(yearly_tax("nowhere", []).values()) == 0.0  # as before: no trade, no lookup
    with pytest.raises(ValueError, match="no tax regime 'nowhere'"):
        sum(yearly_tax("nowhere", random_trades(0, n=5)).values())


def test_selling_an_asset_never_bought_is_refused():
    day = date(2024, 5, 1)
    with pytest.raises(ValueError, match="exceeds the units held"):
        uk_matching([Trade("A", day, 10.0, 10.0), Trade("B", day, -1.0, 10.0)])


def test_a_gain_on_the_first_day_of_a_tax_year_counts_in_that_year_only():
    trades = [Trade("A", date(2023, 5, 1), 10.0, 10.0), Trade("A", date(2024, 4, 6), -10.0, 20.0)]
    before = after_tax("uk", trades, [], date(2024, 4, 5))  # the 2023/24 year ends on 5 April
    after = after_tax("uk", trades, [], date(2024, 4, 6))
    assert before.pretax == 0.0 and after.pretax == pytest.approx(100.0)


def test_a_year_keeps_its_regime_s_notes():
    trades = [
        Trade("A", date(2024, 2, 1), 10.0, 100.0),
        Trade("A", date(2024, 3, 1), -10.0, 80.0),
        Trade("A", date(2024, 3, 10), 10.0, 80.0),
    ]  # a loss, rebought within 30 days
    notes = after_tax("us", trades, [], date(2024, 6, 1)).notes
    assert "A wash sale deferred a loss into a later buy's cost." in notes


def test_a_uk_gain_keeps_its_trade_s_kind():
    trades = [Trade("F", date(2024, 5, 1), 1.0, 10.0, kind=FUTURE),
              Trade("F", date(2024, 9, 1), -1.0, 12.0, kind=FUTURE)]  # fmt: skip
    assert [g.kind for g in uk_matching(trades)] == [FUTURE]


def test_a_payoff_counts_in_the_tax_year_of_its_day():
    first, next_first = date(2024, 4, 6), date(2025, 4, 6)  # the UK's 2024/25 year
    payoffs = [Payoff(first, 10.0), Payoff(next_first, 1000.0)]
    assert after_tax("uk", [], payoffs, first).pretax == pytest.approx(10.0)
