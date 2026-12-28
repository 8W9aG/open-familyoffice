"""London's property shares: pence, stamp duty, property income and the cut history (#4569)."""

# Reads data: units

from dataclasses import replace
from datetime import UTC, date, datetime, timedelta

import pytest

from open_familyoffice import units
from open_familyoffice.backtests import context_fingerprint
from open_familyoffice.costs import currency, fills, uk_reits
from open_familyoffice.costs.costs import VENUES
from open_familyoffice.costs.dividend_tax import Dividend, net_dividends, year_tax
from open_familyoffice.costs.tax import Profile
from open_familyoffice.evaluation.harness import Market, Settings, simulate, strategy_market
from open_familyoffice.evaluation.survivorship import stock
from open_familyoffice.fields import RegistryError
from open_familyoffice.offshore_funds import FUNDS
from open_familyoffice.storage import false_bars
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source
from open_familyoffice.withholding import UK_PROPERTY, WITHHOLDING, source_of, withheld

LAND, FUND = "LAND.L", "IUKP.L"
REITS = {"LAND.L", "BLND.L", "SGRO.L", "BBOX.L"}
POUND = Source("fred", "DEXUSUK")
AT = datetime(2024, 12, 31, tzinfo=UTC)
FREE = replace(VENUES["ibkr-us-stocks"], fee=lambda _p, _q, _m: 0.0)


@pytest.fixture(scope="module")
def registry():
    return units.load()


def _rates(*rates):
    """DEXUSUK's lines: the dollars to one pound from each date."""
    return [{"time": f"{d}T00:00:00+00:00", "seen_at": "2026-12-27T00:00:00+00:00",
             "values": {"value": v, "known": datetime(d.year, d.month, d.day, tzinfo=UTC)
                        .timestamp()}} for d, v in rates]  # fmt: skip


def _london(n, first=date(2024, 7, 1)):
    """London's midnight on each day of a summer, which is 23:00 UTC on the day before."""
    start = datetime(first.year, first.month, first.day, tzinfo=UTC) - timedelta(hours=1)
    return [start + timedelta(days=k) for k in range(n)]


def _market(ticker, prices, times=None):
    times = times or _london(len(prices))
    return Market(times, {ticker: dict(zip(times, prices, strict=True))}, {ticker: {}},
                  {ticker: {}})  # fmt: skip


# Currency


@pytest.mark.parametrize(("base", "first", "last"), [("USD", 7.5, 6.0), ("GBP", 6.0, 6.0)])
def test_pence_become_dollars_or_pounds_at_each_date_s_rate(registry, base, first, last):
    m = _market(LAND, [600.0, 600.0])
    m = replace(m, dividends={LAND: {m.times[1]: 10.0}}, highs={LAND: {m.times[1]: 700.0}},
                lows={LAND: {m.times[1]: 500.0}})  # fmt: skip
    records = {POUND: _rates((date(2024, 7, 1), 1.25), (date(2024, 7, 2), 1.0))}
    out = currency.converted(m, registry, records, AT, base)
    assert list(out.closes[LAND].values()) == pytest.approx([first, last])
    assert out.dividends[LAND][m.times[1]] == pytest.approx(0.1)
    assert (out.highs[LAND][m.times[1]], out.lows[LAND][m.times[1]]) == pytest.approx((7.0, 5.0))


def test_a_run_s_capital_is_not_in_pence():
    assert currency.CAPITAL == ("CNY", "EUR", "GBP") and set(currency.CAPITAL) < set(currency.RATES)


@pytest.mark.parametrize(("base", "first", "last"), [("USD", 125.0, 100.0), ("EUR", 100.0, 100.0)])
def test_euros_become_dollars_or_stay_euros_at_each_date_s_rate(registry, base, first, last):
    euro = Source("fred", "DEXUSEU")
    m = _market("IHYG.L", [100.0, 100.0])
    m = replace(m, dividends={"IHYG.L": {m.times[1]: 2.0}})
    records = {euro: _rates((date(2024, 7, 1), 1.25), (date(2024, 7, 2), 1.0))}
    out = currency.converted(m, registry, records, AT, base)
    assert list(out.closes["IHYG.L"].values()) == pytest.approx([first, last])
    assert out.dividends["IHYG.L"][m.times[1]] == pytest.approx(2.0)


@pytest.mark.parametrize(("base", "first", "last"), [("USD", 150.0, 120.0), ("GBP", 120.0, 120.0)])
def test_pounds_become_dollars_or_stay_pounds_at_each_date_s_rate(registry, base, first, last):
    m = _market("SLXX.L", [120.0, 120.0])
    records = {POUND: _rates((date(2024, 7, 1), 1.25), (date(2024, 7, 2), 1.0))}
    out = currency.converted(m, registry, records, AT, base)
    assert list(out.closes["SLXX.L"].values()) == pytest.approx([first, last])


def test_the_volume_moves_to_the_run_s_time_so_that_it_caps_a_fill(registry):
    own = _london(3)
    york = [t + timedelta(hours=5) for t in own]  # beside a US ticker
    m = _market(LAND, [500.0] * 3, york)
    m = replace(m, volumes={LAND: dict(zip(own, (100.0, 200.0, 300.0), strict=True)),
                            "SPY": {own[0]: 7.0}})  # fmt: skip
    assert fills.capped(m, LAND, york[1], 1e6, 1.0) == (1e6, None)  # not found
    out = currency.converted(m, registry, {POUND: _rates((date(2024, 7, 1), 1.25))}, AT)
    assert out.volumes == {LAND: dict(zip(york, (100.0, 200.0, 300.0), strict=True)),
                           "SPY": {own[0]: 7.0}}  # fmt: skip
    assert fills.capped(out, LAND, york[1], 1e6, 1.0)[0] < 200.0


def test_a_volume_on_the_run_s_time_or_on_another_date_keeps_its_time(registry):
    times = [datetime(2024, 7, 1, h, tzinfo=UTC) for h in (9, 10)]  # hourly bars of one date
    early = datetime(2024, 6, 3, 9, tzinfo=UTC)
    m = _market(LAND, [500.0] * 2, times)
    m = replace(m, volumes={LAND: {early: 1.0, times[0]: 2.0, times[1]: 3.0}})
    out = currency.converted(m, registry, {POUND: _rates((date(2024, 7, 1), 1.25))}, AT)
    assert out.volumes == m.volumes


# Stamp duty


@pytest.mark.parametrize(("ticker", "duty"), [(LAND, 0.005), (FUND, 0.0)])
def test_a_purchase_of_a_company_pays_the_duty_and_a_sale_or_a_fund_does_not(
        registry, ticker, duty):  # fmt: skip
    m = _market(ticker, [5.0] * 4)
    m = replace(m, fees={ticker: registry.tickers[ticker].fees})
    run = simulate(m, lambda now, _w: {ticker: 0.5} if now == m.times[0] else {}, FREE, 1e6)
    bought, sold = run.trades
    assert bought.costs == pytest.approx(500_000 * (0.0005 + duty))
    assert sold.costs == pytest.approx(-sold.quantity * 5.0 * 0.0005)


def test_a_small_order_in_london_pays_the_minimum():
    assert VENUES["ibkr-lse"].fee(5.0, 100.0, False) == pytest.approx(6.33)
    assert VENUES["ibkr-lse-funds"].fee(5.0, 100.0, False) == pytest.approx(6.33)


# Property income


def test_a_reit_s_payout_bears_the_basic_rate_or_the_treaty_s():
    rates = {r: withheld(UK_PROPERTY, r) for r in WITHHOLDING[UK_PROPERTY].borne}
    assert rates == {"uk": 0.20, "us": 0.15, "au": 0.15, "nz": 0.15, "ae": 0.15}
    w = WITHHOLDING[UK_PROPERTY]
    assert (w.statutory, w.refund) == (0.20, True)
    assert "ifm28005" in w.treaties["uk"] and "DT_Digest" in w.treaties["us"]


def _paid(net, source, ticker=LAND):
    return Dividend(ticker, date(2026, 6, 18), net, source)


def test_a_uk_holder_pays_the_income_rate_on_a_payout_with_no_allowance():
    rent = _paid(800.0, UK_PROPERTY)  # 1,000 gross
    assert year_tax("uk", [rent]) == pytest.approx(1000 * 0.40 - 200)
    assert year_tax("uk", [rent], Profile(0.20, 0.18)) == pytest.approx(0.0)
    # A dividend of the same year keeps the whole allowance, and its own rate and credit.
    dividend = _paid(850.0, "US", "KO")  # 1,000 gross
    both = year_tax("uk", [rent, dividend])
    assert both == pytest.approx(200 + (1000 - 500) * 0.3575 - 150)


def test_each_other_regime_taxes_the_payout_as_it_taxes_a_dividend():
    rent = _paid(850.0, UK_PROPERTY)  # 1,000 gross
    assert year_tax("us", [rent]) == pytest.approx(0.0)  # 15% due, 15% borne
    assert year_tax("au", [rent]) == pytest.approx(390 - 150)
    assert year_tax("nz", [rent]) == pytest.approx(330 - 150)
    assert year_tax("ae", [rent]) == 0.0


def test_a_fund_s_distribution_is_a_dividend_with_nothing_withheld(registry):
    assert source_of(registry.tickers[FUND]) == ""
    assert source_of(registry.tickers[LAND]) == UK_PROPERTY
    paid = net_dividends({FUND: {AT: 1.0}, LAND: {AT: 1.0}},
                         {FUND: "", LAND: UK_PROPERTY}, "uk")  # fmt: skip
    assert (paid[FUND][AT], paid[LAND][AT]) == pytest.approx((1.0, 0.8))
    assert year_tax("uk", [_paid(1500.0, "", FUND)]) == pytest.approx(1000 * 0.3575)


# History


@pytest.mark.parametrize(("ticker", "first"), [
    (FUND, date(2013, 1, 1)), ("SLXX.L", date(2013, 1, 1)), ("IHYG.L", date(2013, 1, 1)),
    (LAND, date(1993, 1, 1)), ("BLND.L", date(1993, 1, 1)), ("SGRO.L", date(1993, 1, 1)),
])  # fmt: skip
def test_a_read_starts_when_the_dividends_do(tmp_path, ticker, first):
    source, store = Source("yahoo-finance", ticker), Store(tmp_path)
    days = [first + timedelta(days=k) for k in (-1, 0, 1)]
    bars = [Bar(f"{d}T00:00:00+00:00", {"Close": 1.0, "High": 1.0, "Low": 1.0}) for d in days]
    store.record(source, bars, datetime(2026, 12, 28, tzinfo=UTC))
    assert store.bars(source) == bars[1:]


def test_the_false_close_of_bbox_is_left_out():
    (bar,) = false_bars.FALSE_BARS["BBOX.L"]
    assert bar.day == date(2026, 12, 21) and bar.rate is None


# The registry


def test_the_registered_shares(registry):
    london = {t: i for t, i in registry.tickers.items() if i.currency == "GBX"}
    assert set(london) == {*REITS, FUND}
    assert {t for t, i in london.items() if i.uk_reit} == REITS
    assert all(i.tradable and i.market == "real estate" for i in london.values())
    assert {t: i.fees for t, i in london.items()} == {
        **dict.fromkeys(REITS, "ibkr-lse"), FUND: "ibkr-lse-funds"}  # fmt: skip
    assert not registry.tickers["SPY"].uk_reit
    assert FUNDS[FUND].reporting == ((date(2010, 7, 10), None),)
    assert stock(registry, LAND) and not stock(registry, FUND)


FIELDS = {"market": "real estate", "currency": "GBX", "uk_reit": True}


@pytest.mark.parametrize(("change", "why"), [
    ({"uk_reit": "yes"}, "X.yaml: uk_reit "),
    ({"market": "equities"}, "a uk_reit is in real estate, in GBX"),
    ({"currency": "GBP"}, "a uk_reit is in real estate, in GBX"),
    ({"fees": "kalshi"}, "uk_reit sets fees: remove it"),
    ({"fees": "kalshi", "dividend_source": "GB"}, "uk_reit sets dividend_source and fees: remove"),
])  # fmt: skip
def test_a_wrong_uk_reit_field_is_refused(tmp_path, change, why):
    with pytest.raises(RegistryError, match=why):
        uk_reits.parse(tmp_path / "X.yaml", FIELDS | change)


@pytest.mark.parametrize("change", [{"uk_reit": True}, {"a_share": "main"}])
def test_the_registry_names_the_file_of_a_wrong_field(tmp_path, change):
    data = {"name": "X", "market": "bonds", "venue": "V", "regulated": True, "currency": "USD",
            "sources": [{"dataset": "yahoo-finance", "symbol": "X"}], **change}  # fmt: skip
    with pytest.raises(RegistryError, match="X.yaml: an? (uk_reit|a_share) is in"):
        units._ticker(tmp_path / "X.yaml", data)


def test_a_right_uk_reit_field_gives_its_venue(tmp_path):
    path = tmp_path / "X.yaml"
    assert uk_reits.parse(path, FIELDS) is True and uk_reits.fees(FIELDS) == "ibkr-lse"
    for other in ({"uk_reit": False}, {}):
        fields = {"market": "equities", "currency": "USD", **other}
        assert uk_reits.parse(path, fields) is False and uk_reits.fees(fields) is None


def test_a_passive_strategy_holds_a_reit_in_dollars_net_of_the_tax_withheld(registry):
    held = registry.strategies["passive-land-securities"]
    times = _london(4)
    seen = "2026-12-27T00:00:00+00:00"
    values = {"Open": 500.0, "High": 500.0, "Low": 500.0, "Close": 500.0, "Volume": 1e6}
    lines = [{"time": t.isoformat(), "seen_at": seen,
              "values": values | ({"Dividends": 20.0} if k == 2 else {})}
             for k, t in enumerate(times)]  # fmt: skip
    records = {Source("yahoo-finance", LAND): lines, POUND: _rates((date(2024, 7, 1), 1.25))}
    m = strategy_market(registry, records, held, AT, Settings(FREE))
    assert m.closes[LAND][times[0]] == pytest.approx(6.25)
    assert m.dividends[LAND] == {times[2]: pytest.approx(0.2)}  # 25 cents less 20%
    assert (m.fees, m.dividend_sources) == ({LAND: "ibkr-lse"}, {LAND: UK_PROPERTY})


def test_a_changed_tax_status_makes_the_record_stale(registry):
    held = registry.strategies["passive-land-securities"]
    other = replace(registry.tickers[LAND], uk_reit=False)
    moved = replace(registry, tickers={**registry.tickers, LAND: other})
    assert context_fingerprint(registry, held) != context_fingerprint(moved, held)


def test_the_registered_london_bond_funds_have_currency_fees_and_hmrc_status(registry):
    slxx, ihyg = registry.tickers["SLXX.L"], registry.tickers["IHYG.L"]
    assert (slxx.market, slxx.currency, slxx.fees) == ("bonds", "GBP", "ibkr-lse-funds")
    assert (ihyg.market, ihyg.currency, ihyg.fees) == ("bonds", "EUR", "ibkr-lse-funds")
    assert source_of(slxx) == "" and source_of(ihyg) == ""
    assert FUNDS["SLXX.L"].reporting == ((date(2010, 6, 12), None),)
    assert FUNDS["SLXX.L"].isin == "IE00B00FV011"
    assert FUNDS["IHYG.L"].reporting == ((date(2010, 9, 6), None),)
    assert FUNDS["IHYG.L"].isin == "IE00B66F4759"


def test_a_changed_foreign_fund_fee_or_currency_makes_the_record_stale(registry):
    from open_familyoffice.backtests import _own_terms

    held = registry.strategies["passive-slxx"]
    slxx = registry.tickers["SLXX.L"]
    assert _own_terms(slxx) == {"foreign": ["ibkr-lse-funds", "GBP"]}
    assert "foreign" not in _own_terms(registry.tickers["SPY"])
    assert "foreign" not in _own_terms(registry.tickers["600519.SS"])
    assert "foreign" not in _own_terms(registry.tickers[LAND])
    other_fee = replace(
        registry, tickers={**registry.tickers, "SLXX.L": replace(slxx, fees="ibkr-lse")}
    )
    other_ccy = replace(
        registry, tickers={**registry.tickers, "SLXX.L": replace(slxx, currency="EUR")}
    )
    assert context_fingerprint(registry, held) != context_fingerprint(other_fee, held)
    assert context_fingerprint(registry, held) != context_fingerprint(other_ccy, held)
