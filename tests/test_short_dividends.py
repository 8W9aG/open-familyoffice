"""A short pays the lender the whole dividend, and a holder gets it net of tax (#5170)."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import units
from open_familyoffice.costs import dividend_tax
from open_familyoffice.data.markets import paydates
from open_familyoffice.evaluation import harness, market_setup
from open_familyoffice.evaluation.harness import Market, Settings, evaluate, simulate
from open_familyoffice.evaluation.market_setup import withheld
from tests.test_harness import AT, FREE, T0, _hold, _line, _registry, _walk

DAYS = [datetime(2024, 2, 1, 21, tzinfo=UTC) + timedelta(days=i) for i in range(4)]
SOURCES = {"A": "US", "B": ""}


def _market(regime: str = "uk") -> Market:
    """Two flat prices of 100. Each ticker pays 10 in the first and in the third period."""
    flat = dict.fromkeys(DAYS, 100.0)
    paid = {DAYS[1]: 10.0, DAYS[3]: 10.0}
    m = Market(DAYS, {"A": flat, "B": flat}, {"A": paid, "B": paid}, {"A": {}, "B": {}})
    return withheld(m, SOURCES, regime)


def test_only_a_ticker_with_tax_withheld_has_a_kept_share():
    assert dividend_tax.kept_shares(SOURCES, "uk") == {"A": pytest.approx(0.85)}
    assert dividend_tax.kept_shares({}, "uk") == {}


def test_the_market_keeps_net_dividends_and_the_share_kept():
    m = _market()
    assert m.dividends["A"] == {DAYS[1]: pytest.approx(8.5), DAYS[3]: pytest.approx(8.5)}
    assert m.dividends["B"] == {DAYS[1]: 10.0, DAYS[3]: 10.0}
    assert m.kept == {"A": pytest.approx(0.85)}


def test_only_a_short_has_the_gross_dividend():
    net = {t: {DAYS[1]: 8.5} for t in ("held", "short", "untaxed", "flat", "absent")}
    weights = {"held": 0.5, "short": -0.5, "untaxed": -0.5, "flat": 0.0}
    kept = {"held": 0.85, "short": 0.85, "flat": 0.85, "absent": 0.85}
    found = dividend_tax.for_side(net, weights, kept)
    assert found["short"] == {DAYS[1]: pytest.approx(10.0)}
    assert all(found[t] == {DAYS[1]: 8.5} for t in ("held", "untaxed", "flat", "absent"))


@pytest.mark.parametrize(("ticker", "weight", "expected"), [
    ("A", 1.0, 0.085), ("A", -1.0, -0.10), ("B", 1.0, 0.10), ("B", -1.0, -0.10),
])  # fmt: skip
def test_a_short_loses_the_whole_dividend(ticker, weight, expected):
    run = simulate(_market(), lambda _n, _w: {ticker: weight}, FREE, 1000.0)
    assert run.returns[0] == pytest.approx(expected)
    assert run.returns[1] == pytest.approx(0.0)


def test_a_run_that_changes_side_pays_each_dividend_by_its_side_then():
    sides = {DAYS[0]: 1.0, DAYS[1]: -1.0, DAYS[2]: -1.0}
    run = simulate(_market(), lambda n, _w: {"A": sides[n]}, FREE, 1000.0)
    assert run.returns == (pytest.approx(0.085), pytest.approx(0.0), pytest.approx(-0.10))


def test_a_short_owes_the_whole_of_a_dividend_that_is_paid_later():
    m = replace(_market(), pay_lags={"A": {DAYS[1].date(): 1.0}})
    run = simulate(m, lambda _n, _w: {"A": -1.0}, FREE, 1000.0)
    assert run.returns[0] == pytest.approx(-0.10)
    assert run.returns[1] == pytest.approx(0.0)


def test_an_evaluation_s_market_has_the_kept_shares_and_the_pay_lags(monkeypatch):
    reg, s = _registry(["AAA"])
    alpha = units.Source(paydates.DATASET, "AAA")
    ticker = replace(reg.tickers["AAA"], sources=(*reg.tickers["AAA"].sources, alpha))
    data = units.Dataset(paydates.DATASET, "AV", "D", "p", "https://example.org/", "free",
                         ("daily",), "free", "none")  # fmt: skip
    reg = replace(reg, tickers={"AAA": ticker}, datasets=reg.datasets | {paydates.DATASET: data})
    records = {units.Source("prices", "AAA"): _walk(60, seed=1),
               alpha: [_line(10, {"Dividend": 0.5, "Pay lag": 20.0})]}  # fmt: skip
    monkeypatch.setattr(market_setup, "source_of", lambda _t: "US")
    seen = []
    real = harness.simulate
    monkeypatch.setattr(harness, "simulate",
                        lambda m, *a, **k: seen.append(m) or real(m, *a, **k))  # fmt: skip
    evaluate(reg, records, s, _hold, AT, Settings(FREE))
    assert seen[0].kept == {"AAA": pytest.approx(0.85)}
    assert seen[0].pay_lags == {"AAA": {(T0 + timedelta(days=10)).date(): 20.0}}
