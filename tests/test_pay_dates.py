"""Dividends credited on their pay date, and taxed in the year they are paid (#432)."""

from dataclasses import replace
from datetime import UTC, date, datetime, timedelta

import pytest

from open_familyoffice import units
from open_familyoffice.costs import dividend_tax
from open_familyoffice.costs.dividend_tax import Dividend
from open_familyoffice.costs.tax import Profile
from open_familyoffice.data.markets import paydates
from open_familyoffice.evaluation.harness import Market, Settings, evaluate, simulate
from open_familyoffice.strategies import reads
from tests.test_harness import AT, FREE, _hold, _line, _registry, _walk
from tests.test_harness import T0 as T0_HARNESS

T0 = datetime(2024, 2, 1, 21, tzinfo=UTC)
DAYS = [T0 + timedelta(days=i) for i in range(5)]
EX = DAYS[1]  # the dividend goes ex at the end of the first period


# The pay dates


def test_lags_are_read_by_ex_date_as_stored_by_the_end():
    lines = [{"time": "2024-02-02T00:00:00+00:00", "seen_at": "2024-01-20T00:00:00+00:00",
              "values": {"Dividend": 1.0, "Pay lag": 30.0}},
             {"time": "2024-02-02T00:00:00+00:00", "seen_at": "2024-01-25T00:00:00+00:00",
              "values": {"Dividend": 1.0, "Pay lag": 28.0}},  # a revision wins
             {"time": "2019-02-02T00:00:00+00:00", "seen_at": "2019-01-25T00:00:00+00:00",
              "values": {"Dividend": 1.0}},  # no pay date before about 2020
             {"time": "2024-05-02T00:00:00+00:00", "seen_at": "2024-06-01T00:00:00+00:00",
              "values": {"Pay lag": 9.0}}]  # seen after the end  # fmt: skip
    end = datetime(2024, 3, 1, tzinfo=UTC)
    assert paydates.lags(lines, end) == {date(2024, 2, 2): 28.0}
    assert paydates.lags(lines, datetime(2024, 1, 21, tzinfo=UTC)) == {date(2024, 2, 2): 30.0}


def test_only_dividends_with_a_pay_date_wait_for_it():
    dividends = {EX: 1.0, DAYS[3]: 2.0}
    known = {EX.date(): 3.0}
    assert paydates.deferred(dividends, known, DAYS[0], DAYS[1]) == [(EX + timedelta(days=3), 1.0)]
    assert paydates.deferred(dividends, known, DAYS[1], DAYS[3]) == []  # no pay date for it
    assert paydates.deferred(dividends, known, EX, DAYS[2]) == []  # went ex at the start
    assert paydates.on_ex_date({"A": dividends}, {"A": known}) == {"A": {DAYS[3]: 2.0}}
    assert paydates.on_ex_date({"A": dividends}, {}) == {"A": dividends}


def test_a_receivable_shrinks_with_wealth_and_is_gone_once_paid():
    owed = [(DAYS[3], 0.02), (DAYS[2], 0.01)]
    assert paydates.settle(owed, 2.0, DAYS[2]) == [(DAYS[3], 0.01)]
    assert paydates.settle(owed, 1.0, DAYS[3]) == []


def test_the_dividends_received_are_long_and_at_their_pay_day():
    dividends = {"A": {EX: 1.0}, "B": {EX: 2.0}, "C": {DAYS[3]: 5.0}}
    closes = {"A": {DAYS[0]: 50.0}, "B": {DAYS[0]: 20.0}, "C": {DAYS[0]: 10.0}}
    got = paydates.received(dividends, closes, {"A": {EX.date(): 10.0}}, {"A": "US"},
                            {"A": 0.5, "B": 0.5, "C": 0.2, "D": -0.1} | {"D": -0.1},
                            1000.0, DAYS[0], DAYS[1])  # fmt: skip
    assert got == [Dividend("A", (EX + timedelta(days=10)).date(), 10.0, "US"),
                   Dividend("B", EX.date(), 50.0, "")]  # fmt: skip


def _market(lags=None):
    closes = {"A": dict(zip(DAYS, [100.0, 99.0, 99.0, 99.0, 99.0], strict=True))}
    m = Market(DAYS, closes, {"A": {EX: 1.0}}, {"A": {}}, cash=dict.fromkeys(DAYS[1:], 0.01))
    return replace(m, pay_lags={"A": lags} if lags else {}, dividend_sources={"A": "US"})


def test_a_dividend_with_a_pay_date_is_a_receivable_that_earns_nothing_until_paid():
    paid_later = simulate(_market({EX.date(): 2.0}), lambda _n, _w: {"A": 1.0}, FREE, 1000.0)
    at_once = simulate(_market(), lambda _n, _w: {"A": 1.0}, FREE, 1000.0)
    assert paid_later.returns[0] == pytest.approx(at_once.returns[0])  # wealth on the ex-date
    # Next period: the receivable (1% of wealth) earns no bill, so the full investment
    # borrows that 1% at the bill rate. The dividend at once was reinvested in the stock.
    assert paid_later.returns[1] == pytest.approx(-0.01 / 1.0 * 0.01, abs=1e-6)
    assert at_once.returns[1] == pytest.approx(0.0)
    assert paid_later.returns[2] == pytest.approx(paid_later.returns[1], rel=1e-3)  # owed still
    assert paid_later.returns[3] == pytest.approx(0.0, abs=1e-9)  # paid on day 3: cash again
    once = lambda n, w: {"A": 1.0} if n == DAYS[0] else w  # noqa: E731 (buy, then hold)
    reinvesting = simulate(_market(), once, FREE, 1000.0)
    waiting = simulate(_market({EX.date(): 2.0}), once, FREE, 1000.0)
    assert [t.day for t in reinvesting.trades] == [DAYS[0].date(), EX.date()]  # reinvested
    assert [t.day for t in waiting.trades] == [DAYS[0].date()]  # its cash waits for the pay day
    assert waiting.returns[1] == pytest.approx(0.0, abs=1e-9)  # held: 0.99 stock, 0.01 owed
    assert paid_later.dividends == (Dividend("A", (EX + timedelta(days=2)).date(),
                                             pytest.approx(10.0), "US"),)  # fmt: skip
    assert at_once.dividends[0].day == EX.date()


# The tax on dividends


def test_gross_and_withheld_undo_the_us_withholding_for_a_us_ticker_only():
    assert dividend_tax.gross_and_withheld(Dividend("A", EX.date(), 85.0, "US"), "uk") == (
        pytest.approx(100.0), pytest.approx(15.0))  # fmt: skip
    assert dividend_tax.gross_and_withheld(Dividend("A", EX.date(), 85.0, ""), "uk") == (
        85.0, 0.0)  # fmt: skip


@pytest.mark.parametrize(("regime", "profile", "gross", "tax"), [
    ("uk", Profile(0.40, 0.24), 1500.0, 1000 * 0.3575),  # over the GBP 500 allowance
    ("uk", Profile(0.20, 0.18), 400.0, 0.0),  # under it
    ("uk", Profile(0.45, 0.24), 600.0, 100 * 0.3935),
    ("us", Profile(0.32, 0.15), 1000.0, 150.0),  # qualified, at the gains rate
    ("us", Profile(0.32), 1000.0, 320.0),
    ("au", Profile(0.39), 1000.0, 390.0),
    ("nz", Profile(0.33), 1000.0, 330.0),
    ("ae", Profile(0.0), 1000.0, 0.0),
])  # fmt: skip
def test_each_regime_s_rule_for_dividends(regime, profile, gross, tax):
    assert dividend_tax.due(regime, profile, gross) == pytest.approx(tax)


def test_the_credit_for_us_tax_withheld_is_capped_at_the_tax_due():
    paid = [Dividend("A", date(2026, 5, 1), 850.0, "US")]  # 1,000 gross, 150 withheld
    assert dividend_tax.year_tax("uk", paid) == pytest.approx(500 * 0.3575 - 150)
    assert dividend_tax.year_tax("uk", paid, Profile(0.20, 0.18)) == pytest.approx(0.0)
    assert dividend_tax.year_tax("au", paid) == pytest.approx(1000 * 0.39 - 150)
    assert dividend_tax.year_tax("ae", paid) == 0.0


def test_dividends_are_taxed_in_the_tax_year_of_their_pay_day():
    # The UK's year starts on 6 April. Two dividends of GBP 450 either side of it are each
    # under one year's allowance. In one year together, they are over it.
    split = [Dividend("A", date(2026, 4, 5), 450.0, ""),
             Dividend("A", date(2026, 4, 6), 450.0, "")]  # fmt: skip
    assert dividend_tax.total("uk", [], split) == 0.0
    together = [replace(d, day=date(2026, 4, 7)) for d in split]
    assert dividend_tax.total("uk", [], together) == pytest.approx(400 * 0.3575)


# The evaluation


def test_a_strategy_reads_its_tickers_alpha_vantage_dividends(monkeypatch):
    reg, s = _registry(["AAA"])
    alpha = units.Source(paydates.DATASET, "AAA")
    ticker = replace(reg.tickers["AAA"], sources=(*reg.tickers["AAA"].sources, alpha))
    data = units.Dataset(paydates.DATASET, "AV", "D", "p", "https://example.org/", "free",
                         ("daily",), "free", "none")  # fmt: skip
    reg = replace(reg, tickers={"AAA": ticker}, datasets=reg.datasets | {paydates.DATASET: data})
    assert reads(reg, s)[-1] == alpha
    records = {
        units.Source("prices", "AAA"): _walk(60, seed=1),
        alpha: [_line(10, {"Dividend": 0.5, "Pay lag": 20.0})],
    }
    import open_familyoffice.evaluation.harness as harness

    seen = []
    real = harness.simulate

    def watch(m, *args, **kwargs):
        seen.append(m.pay_lags)
        return real(m, *args, **kwargs)

    monkeypatch.setattr(harness, "simulate", watch)
    e = evaluate(reg, records, s, _hold, AT, Settings(FREE))
    plain = evaluate(reg, {units.Source("prices", "AAA"): _walk(60, seed=1)}, s, _hold, AT,
                     Settings(FREE))  # fmt: skip
    assert plain.verdict and seen[-1] == {"AAA": {}}  # no dividends stored yet: no lags
    assert e.verdict and seen[0] == {"AAA": {(T0_HARNESS + timedelta(days=10)).date(): 20.0}}


def test_a_receivable_shrinks_as_wealth_grows_while_it_waits():
    closes = {"A": dict(zip(DAYS, [100.0, 99.0, 108.9, 108.9, 108.9], strict=True))}
    m = replace(_market({EX.date(): 2.0}), closes=closes)
    run = simulate(m, lambda _n, _w: {"A": 1.0}, FREE, 1000.0)
    # Owed 1% of wealth at the ex-date, then a share of wealth grown 10% in the next period.
    owed = 0.01 / (1 + run.returns[0]) / (1 + run.returns[1])
    assert run.returns[1] > 0.09
    assert run.returns[2] == pytest.approx(-owed * 0.01, rel=1e-6)


def test_by_bar_buckets_dividends_into_their_enclosing_bar_and_drops_outside():
    times = [DAYS[0], DAYS[1], DAYS[2]]
    divs = {
        "A": {
            DAYS[0]: 0.5,  # at start: excluded (not > times[0])
            DAYS[0] - timedelta(days=1): 0.25,  # before start: excluded
            DAYS[0] + timedelta(hours=12): 1.0,  # inside (times[0], times[1]]
            DAYS[1]: 2.0,  # at bar 1 end: inside (times[0], times[1]]
            DAYS[2] + timedelta(days=1): 3.0,  # after last bar: excluded
        }
    }
    grouped = paydates.by_bar(divs, times)
    assert grouped == {DAYS[1]: {"A": {DAYS[0] + timedelta(hours=12): 1.0, DAYS[1]: 2.0}}}


def test_deferred_dividend_scales_by_amount_and_received_uses_post_cost_capital():
    fee = replace(FREE, fee=lambda _p, q, _s: 10.0 * q)
    m = replace(_market({EX.date(): 2.0}), dividends={"A": {EX: 2.0}})
    run = simulate(m, lambda _n, _w: {"A": 1.0}, fee, 1000.0)
    # 10 shares cost 100 in fees, leaving 900 wealth; 2/100 of 900 is 18.0 received.
    assert run.dividends[0].net == pytest.approx(18.0)
    # Deferred share is 2/100 = 0.02 (not 1/2/100), shrinking by 1 + 0.01 on bar 0.
    plain = simulate(m, lambda _n, _w: {"A": 1.0}, FREE, 1000.0)
    assert plain.returns[1] == pytest.approx(-0.02 / 1.01 * 0.01, rel=1e-6)
