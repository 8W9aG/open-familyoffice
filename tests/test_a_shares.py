"""Shanghai's A shares: price limits, suspensions, refusals, stamp duty and currency (#1547)."""

# Reads data: units

import random
import re
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta

import pytest

from open_familyoffice import draw, strategies, unit_links, units
from open_familyoffice.backtests import context_fingerprint
from open_familyoffice.costs import a_shares, currency, fills, fxcarry
from open_familyoffice.costs.a_shares import BOTH, BUY, CONNECT, SELL, VENUE
from open_familyoffice.costs.costs import VENUES
from open_familyoffice.evaluation.harness import (
    Market,
    Settings,
    buy_and_hold,
    simulate,
    strategy_market,
)
from open_familyoffice.evaluation.survivorship import picked, stock
from open_familyoffice.fees import duty
from open_familyoffice.fees.rules import with_levies
from open_familyoffice.fields import RegistryError
from open_familyoffice.portfolios import portfolio_market, simulated_portfolio
from open_familyoffice.store.store import Bar
from open_familyoffice.units import Holding, Portfolio, Source
from open_familyoffice.withholding import CHINA, WITHHOLDING, source_of, withheld

CONNECT_VENUE, STOCKS = VENUES[VENUE], VENUES["ibkr-us-stocks"]
MOUTAI = "600519.SS"
FREE = replace(STOCKS, fee=lambda _p, _q, _m: 0.0)
RATE = Source("fred", "DEXCHUS")
AT = datetime(2024, 12, 31, tzinfo=UTC)


@pytest.fixture(scope="module")
def registry():
    return units.load()


def _bar(day, close, high=None, low=None, volume=1e9, dividend=None):
    """A bar of a Shanghai date, stamped at that date's midnight there."""
    values = {"Open": close, "High": high or close, "Low": low or close, "Close": close,
              "Volume": volume, **({"Dividends": dividend} if dividend else {})}  # fmt: skip
    stamp = datetime(day.year, day.month, day.day, tzinfo=UTC) - timedelta(hours=8)
    return Bar(stamp.isoformat(), values)


def _days(n, first=date(2024, 3, 4)):
    return [first + timedelta(days=k) for k in range(n)]


def _records(bars, rates=((date(2024, 1, 1), 7.0),)):
    seen = "2026-12-27T00:00:00+00:00"
    price = Source("yahoo-finance", MOUTAI)
    return {price: [{"time": b.time, "values": b.values, "seen_at": seen} for b in bars],
            RATE: [{"time": f"{d}T00:00:00+00:00", "seen_at": seen,
                    "values": {"value": v, "known": datetime(d.year, d.month, d.day, tzinfo=UTC)
                               .timestamp()}} for d, v in rates]}  # fmt: skip


def _market(bars, stamps=None):
    times = stamps or [datetime.fromisoformat(b.time) for b in bars]
    closes = {MOUTAI: dict(zip(times, (b.values["Close"] for b in bars), strict=False))}
    return Market(times, closes, {MOUTAI: {}}, {MOUTAI: {}})


# Price limits


def test_a_close_at_the_upper_limit_stops_buyers_and_one_at_the_lower_stops_sellers():
    d = _days(6)
    bars = [_bar(d[0], 100.0), _bar(d[1], 110.0, low=101.0), _bar(d[2], 99.0, high=109.0),
            _bar(d[3], 108.9, high=109.5), _bar(d[4], 98.01, low=97.0), _bar(d[5], 98)]  # fmt: skip
    # On the last two limit moves, the price left the limit in the day, so both sides traded.
    assert a_shares.halted(bars, 0.10) == {d[1]: {BUY}, d[2]: {SELL}}


def test_the_limit_counts_from_the_close_less_the_dividend():
    d = _days(2)
    bars = [_bar(d[0], 100.0), _bar(d[1], 104.5, dividend=5.0)]
    assert a_shares.halted(bars, 0.10) == {d[1]: {BUY}}  # 95 × 1.1
    plain = [bars[0], _bar(d[1], 104.5)]
    assert a_shares.halted(plain, 0.10) == {}


def test_a_move_past_the_limit_is_a_day_with_no_limit_and_a_bad_close_is_skipped():
    d = _days(3)
    assert a_shares.halted([_bar(d[0], 100.0), _bar(d[1], 120.0)], 0.10) == {}
    assert a_shares.halted([_bar(d[0], 100.0), _bar(d[1], 120.0)], 0.20) == {d[1]: {BUY}}
    skipped = [_bar(d[0], 100.0), _bar(d[1], 0.0), _bar(d[2], 110.0)]
    assert a_shares.halted(skipped, 0.10) == {d[2]: {BUY}}


@pytest.mark.parametrize(("close", "halt"), [(110.19, True), (110.21, False), (109.81, True),
                                             (109.79, False)])  # fmt: skip
def test_a_move_counts_as_the_limit_within_the_rounding_of_a_price(close, halt):
    d = _days(2)
    assert bool(a_shares.halted([_bar(d[0], 100.0), _bar(d[1], close)], 0.10)) is halt


def _ruled(registry, bars, stamps=None):
    return a_shares.ruled(_market(bars, stamps), registry, _records(bars), AT)


def test_a_buy_at_the_upper_limit_waits_for_the_next_bar(registry):
    bars = [_bar(d, c) for d, c in zip(_days(5), (100, 110, 112, 113, 114), strict=True)]
    m = _ruled(registry, bars)
    assert m.halts == {MOUTAI: {m.times[1]: {BUY}}}
    run = simulate(m, lambda now, _w: {MOUTAI: 1.0} if now >= m.times[1] else {}, FREE, 1000.0)
    assert run.trades[0].day == m.times[2].date()
    assert run.held[0] == run.held[1] == {} and run.held[2] == {MOUTAI: 1.0}
    assert run.returns[1] == 0.0 and run.capped == 1


def _two(blocked):
    """Moutai and ICBC at a flat price, where nobody can buy ICBC at the first time."""
    times = [datetime(2024, 3, k, 16, tzinfo=UTC) for k in (4, 5, 6, 7)]
    names = (MOUTAI, "601398.SS")
    flat = {t: dict.fromkeys(times, 10.0) for t in names}
    halts = {MOUTAI: {}, "601398.SS": {times[0]: {BUY}}} if blocked else {}
    return Market(times, flat, {t: {} for t in names}, {t: {} for t in names}, halts=halts)


def test_buy_and_hold_buys_a_share_at_the_next_bar_when_its_limit_stopped_the_first_try():
    names = [MOUTAI, "601398.SS"]
    m = _two(blocked=True)
    run = simulate(m, buy_and_hold(names, m), FREE, 1000.0)
    assert run.held == ({MOUTAI: 0.5}, *[{MOUTAI: 0.5, "601398.SS": 0.5}] * 2)
    assert [(t.asset, t.day.day) for t in run.trades] == [(MOUTAI, 4), ("601398.SS", 5)]
    m = _two(blocked=False)
    assert simulate(m, buy_and_hold(names, m), FREE, 1000.0).held[0] == dict.fromkeys(names, 0.5)


def test_a_rule_that_drops_a_stopped_purchase_cancels_it():
    m = _two(blocked=True)
    asked = {m.times[0]: {"601398.SS": 1.0}}
    run = simulate(m, lambda now, _w: asked.get(now, {}), FREE, 1000.0)
    assert run.trades == () and run.held == ({}, {}, {})


def test_a_sale_at_the_lower_limit_waits_and_a_purchase_there_fills(registry):
    bars = [_bar(d, c) for d, c in zip(_days(5), (100, 90, 88, 87, 86), strict=True)]
    m = _ruled(registry, bars)
    start, limit = m.times[0], m.times[1]
    targets = {start: {MOUTAI: 1.0}, limit: {}}
    run = simulate(m, lambda now, w: targets.get(now, w), FREE, 1000.0)
    assert [(t.day, t.quantity > 0) for t in run.trades] == [
        (start.date(), True), (m.times[2].date(), False)]  # fmt: skip
    assert run.returns[1] == pytest.approx(88 / 90 - 1)  # it stayed in for the next fall
    assert run.held[2] == {}
    bought = simulate(m, lambda now, w: {MOUTAI: 1.0} if now == limit else w, FREE, 1000.0)
    assert [t.day for t in bought.trades] == [limit.date()]


def test_nothing_fills_while_a_stock_is_suspended(registry):
    d = _days(6)
    flat = [_bar(x, 100.0, volume=0.0) for x in d[2:4]]
    bars = [_bar(d[0], 100.0), _bar(d[1], 100.0), *flat, _bar(d[4], 97.0), _bar(d[5], 96.0)]
    m = _ruled(registry, bars)
    assert m.halts[MOUTAI] == {m.times[2]: BOTH, m.times[3]: BOTH}
    out = {m.times[0]: {MOUTAI: 1.0}, m.times[2]: {}}
    run = simulate(m, lambda now, w: out.get(now, w), FREE, 1000.0)
    assert [t.day for t in run.trades] == [m.times[0].date(), m.times[4].date()]
    assert run.returns[3] == pytest.approx(-0.03)


def test_a_date_with_no_bar_halts_both_sides_and_volumes_move_to_the_run_s_times(registry):
    d = _days(4)
    bars = [_bar(x, 100.0, volume=v) for x, v in ((d[0], 5e6), (d[1], 6e6), (d[3], 7e6))]
    york = [datetime(x.year, x.month, x.day, 5, tzinfo=UTC) for x in d]  # beside a US ticker
    m = _ruled(registry, bars, york)
    assert m.halts == {MOUTAI: {york[2]: BOTH}}
    assert m.volumes == {MOUTAI: {york[0]: 5e6, york[1]: 6e6, york[3]: 7e6}}


def test_a_bar_with_no_volume_field_halts_both_sides(registry):
    bars = [_bar(d, 100.0) for d in _days(3)]
    del bars[1].values["Volume"]
    m = _ruled(registry, bars)
    assert m.halts == {MOUTAI: {m.times[1]: BOTH}}
    assert m.volumes[MOUTAI][m.times[1]] == 0.0


def test_a_market_with_no_a_share_is_unchanged(registry):
    times = [datetime(2024, 1, k, 5, tzinfo=UTC) for k in (2, 3)]
    m = Market(times, {"SPY": dict.fromkeys(times, 1.0)}, {"SPY": {}}, {"SPY": {}})
    assert a_shares.abroad(m, registry, {}, AT) is m
    assert a_shares.access(m) == ()
    assert fills.capped(m, "SPY", times[0], 5.0, 1.0) == (5.0, None)


# Refusals


def test_a_short_stops_the_run(registry):
    m = _ruled(registry, [_bar(d, 100.0) for d in _days(3)])
    with pytest.raises(ValueError, match=f"^{re.escape(MOUTAI)}: an A share can't be sold short"):
        simulate(m, lambda _n, _w: {MOUTAI: -0.5}, FREE, 1000.0)
    halts = {MOUTAI: {}, "601398.SS": {}}
    a_shares.refuse_short(halts, {MOUTAI: 0.0, "SPY": -1.0})  # neither is a short A share
    both = "^600519.SS, 601398.SS: an A share can't be sold short here .#1547.$"
    with pytest.raises(ValueError, match=both):
        a_shares.refuse_short(halts, {"601398.SS": -0.1, MOUTAI: -0.1})


@pytest.mark.parametrize(("change", "why"), [
    ({"horizon": "hourly"}, "can't be hourly: 600519.SS bought today can't be sold today .T.1.$"),
    ({"status": "live"}, "can't be live: the paper ledger doesn't convert the currency of 600519"),
])  # fmt: skip
def test_the_registry_refuses_an_hourly_or_a_live_strategy(registry, change, why):
    held = registry.strategies["passive-moutai"]
    unit_links.abroad(registry, held)
    with pytest.raises(RegistryError, match=why):
        unit_links.abroad(registry, replace(held, **change))
    unit_links.abroad(registry, replace(held, tickers=("SPY",), **change))


@pytest.mark.parametrize(("horizon", "offered"), [("daily", True), ("hourly", False)])
def test_a_draw_offers_an_a_share_to_a_daily_strategy_only(registry, horizon, offered):
    drawn = draw.Draw("draw-1", "", 0, "strategies", market="equities", horizon=horizon)
    few = {t: registry.tickers[t] for t in (MOUTAI, "688981.SS", "SPY")}
    out = draw._ingredients(random.Random(0), replace(registry, tickers=few), drawn)
    assert set(out["tickers"]) == ({MOUTAI, "SPY"} if offered else {"SPY"})


def test_a_currency_with_no_rate_is_refused(registry):
    yen = replace(registry.tickers["SPY"], currency="JPY")
    broken = replace(registry, tickers={**registry.tickers, "SPY": yen})
    held = replace(registry.strategies["passive-spy"], tickers=("SPY",))
    with pytest.raises(RegistryError, match="no rate converts the currency of SPY: add it"):
        currency.check(broken, held)


FIELDS = {"market": "equities", "currency": "CNY", "a_share": "main"}


@pytest.mark.parametrize(("change", "why"), [
    ({"a_share": "chinext"}, ": a_share 'chinext'"),
    ({"market": "bonds"}, "an a_share is in equities, in CNY"),
    ({"currency": "USD"}, "an a_share is in equities, in CNY"),
    ({"fees": "kalshi"}, "pays the fees of ibkr-stock-connect: remove fees"),
    ({"a_share": "star"}, "only institutions can buy the STAR Market.*set tradable: false"),
])  # fmt: skip
def test_a_wrong_a_share_field_is_refused(tmp_path, change, why):
    with pytest.raises(RegistryError, match=why):
        a_shares.parse(tmp_path / "X.yaml", FIELDS | change)


def test_the_a_share_field_gives_the_board_and_its_fees(tmp_path):
    path = tmp_path / "X.yaml"
    assert a_shares.parse(path, FIELDS) == "main" and a_shares.fees(FIELDS) == VENUE
    assert a_shares.parse(path, FIELDS | {"a_share": "star", "tradable": False}) == "star"
    assert a_shares.parse(path, {}) is None and a_shares.fees({}) is None
    assert a_shares.fees({"fees": "kalshi"}) == "kalshi"


def test_a_run_from_before_stock_connect_warns(registry):
    early = _ruled(registry, [_bar(d, 100.0) for d in _days(3, CONNECT - timedelta(days=1))])
    (c,) = a_shares.access(early)
    assert not c.passed and "starts on 2014-11-16" in c.reason and MOUTAI in c.reason
    late = replace(early, halts={MOUTAI: {early.times[1]: BOTH}}, times=early.times[1:])
    (c,) = a_shares.access(late)
    assert c.passed and "starts on 2014-11-17" in c.reason


# Costs


@pytest.mark.parametrize(("day", "buy", "sell"), [
    (date(2001, 8, 27), 4, 4), (date(2001, 11, 15), 4, 4), (date(2001, 11, 16), 2, 2),
    (date(2005, 1, 23), 2, 2), (date(2005, 1, 24), 1, 1), (date(2007, 5, 29), 1, 1),
    (date(2007, 5, 30), 3, 3), (date(2008, 4, 23), 3, 3), (date(2008, 4, 24), 1, 1),
    (date(2008, 9, 18), 1, 1), (date(2008, 9, 19), 0, 1), (date(2023, 8, 27), 0, 1),
    (date(2023, 8, 28), 0, 0.5)])  # fmt: skip
def test_the_stamp_duty_goes_by_the_day_and_the_side(day, buy, sell):
    paid = [duty.charge(CONNECT_VENUE.duties, day, v) for v in (1000.0, -1000.0)]
    assert paid == pytest.approx([buy, sell])


def test_the_stamp_duty_of_a_fill_below_one_dollar_keeps_its_side():
    assert duty.charge(CONNECT_VENUE.duties, date(2024, 1, 2), 0.5) == 0.0
    assert duty.charge(CONNECT_VENUE.duties, date(2024, 1, 2), -0.5) == pytest.approx(0.00025)


def test_the_levies_come_on_top_of_the_broker_s_own_maker_or_taker_fee():
    fee = with_levies(lambda p, q, maker: p * q * (0.1 if maker else 0.2), 0.01)
    assert (fee(10.0, 5.0, True), fee(10.0, 5.0, False)) == pytest.approx((5.5, 10.5))


def test_stock_connect_charges_a_commission_with_a_minimum_and_the_levies():
    levies = 0.0000641
    assert CONNECT_VENUE.fee(100.0, 1000.0, False) == pytest.approx(80.0 + 100_000 * levies)
    assert CONNECT_VENUE.fee(10.0, 100.0, True) == pytest.approx(2.5 + 1000 * levies)


@pytest.mark.parametrize(("first", "sale"), [(date(2023, 8, 21), 0.001), (date(2023, 8, 28), 5e-4)])
def test_a_run_pays_the_duty_of_the_shanghai_date_on_its_sale_only(registry, first, sale):
    m = _ruled(registry, [_bar(d, 100.0) for d in _days(4, first)])
    m = replace(m, fees={MOUTAI: VENUE})
    run = simulate(m, lambda now, _w: {MOUTAI: 0.5} if now == m.times[0] else {}, STOCKS, 1e6)
    bought, sold = run.trades
    # The stamp of the first bar is on the UTC day before. The duty reads Shanghai's date.
    assert m.times[0].date() == first - timedelta(days=1)
    assert bought.costs == pytest.approx(500_000 * (0.0008 + 0.0000641))
    value = -sold.quantity * 100.0
    assert sold.costs == pytest.approx(value * (0.0008 + 0.0000641 + sale))


def test_china_withholds_ten_percent_from_each_regime_s_holder(registry):
    assert source_of(registry.tickers[MOUTAI]) == CHINA == "CN"
    assert {withheld(CHINA, r) for r in WITHHOLDING[CHINA].borne} == {0.10}


# Currency


def test_prices_and_dividends_are_converted_at_each_date_s_rate(registry):
    d = _days(4)
    bars = [_bar(x, 70.0, high=77.0, low=63.0) for x in d]
    m = _market(bars)
    m = replace(m, dividends={MOUTAI: {m.times[2]: 7.0}}, highs={MOUTAI: {m.times[0]: 77.0}},
                lows={MOUTAI: {m.times[0]: 63.0}})  # fmt: skip
    records = _records(bars, [(d[0], 7.0), (d[2], 5.0)])
    out = currency.converted(m, registry, records, AT)
    assert list(out.closes[MOUTAI].values()) == pytest.approx([10.0, 10.0, 14.0, 14.0])
    assert out.dividends[MOUTAI] == pytest.approx({m.times[2]: 1.4})
    assert (out.highs[MOUTAI][m.times[0]], out.lows[MOUTAI][m.times[0]]) == pytest.approx((11, 9))
    assert currency.converted(m, registry, records, AT, "CNY") is m


def test_a_run_in_yuan_converts_its_us_benchmark(registry):
    times = [datetime(2024, 3, 4, 5, tzinfo=UTC), datetime(2024, 3, 5, 4, tzinfo=UTC)]
    m = Market(times, {"ASHR": dict.fromkeys(times, 20.0)}, {"ASHR": {}}, {"ASHR": {}})
    out = currency.converted(m, registry, _records([], [(date(2024, 3, 4), 7.0)]), AT, "CNY")
    assert list(out.closes["ASHR"].values()) == pytest.approx([140.0, 140.0])


def test_a_missing_rate_stops_the_run(registry):
    bars = [_bar(d, 100.0) for d in _days(2)]
    with pytest.raises(ValueError, match="^no CNY rate: fred/DEXCHUS has no bars"):
        currency.converted(_market(bars), registry, {}, AT)
    late = _records(bars, [(date(2024, 3, 5), 7.0)])
    with pytest.raises(ValueError, match="^no CNY rate on 2024-03-04: the first is on 2024-03-05"):
        currency.converted(_market(bars), registry, late, AT)


def test_a_run_s_return_holds_the_stock_s_move_and_the_rate_s(registry):
    d = _days(3)
    bars = [_bar(x, c) for x, c in zip(d, (100.0, 105.0, 105.0), strict=True)]
    records = _records(bars, [(d[0], 7.0), (d[2], 7.7)])
    m = a_shares.abroad(_market(bars), registry, records, AT)
    run = simulate(m, buy_and_hold([MOUTAI], m), FREE, 1000.0)
    assert run.returns == pytest.approx((0.05, 7.0 / 7.7 - 1))


def _world(registry, currency_of_run):
    """A portfolio of half SPY and half Moutai, whose price at the third bar is a limit up."""
    d = _days(30, date(2024, 1, 2))
    moutai = [_bar(x, 100.0 if k < 2 else 110.0) for k, x in enumerate(d)]
    records = _records(moutai, [(d[0], 8.0)])
    # A second vintage of the rate that nobody knows at ``AT``.
    later = {"value": 4.0, "known": datetime(2025, 6, 1, tzinfo=UTC).timestamp()}
    records[RATE].append({**records[RATE][0], "values": later})
    spy = Source("yahoo-finance", "SPY")
    records[spy] = [{"time": f"{x}T05:00:00+00:00", "seen_at": f"{x}T21:00:00+00:00",
                     "values": {"Open": 50.0, "High": 50.0, "Low": 50.0, "Close": 50.0,
                                "Volume": 1e9}} for x in d]  # fmt: skip
    ids = ("passive-moutai", "passive-spy")
    both = Portfolio("both", "B", "D", "prelive", tuple(Holding(i, 0.5) for i in ids), ["SPY"])
    return records, both, Settings(FREE, currency=currency_of_run)


@pytest.mark.parametrize(("base", "moutai", "spy"), [("USD", 12.5, 50.0), ("CNY", 100.0, 400.0)])
def test_a_portfolio_s_market_is_in_the_run_s_currency_with_the_limits(registry, base, moutai, spy):
    records, both, settings = _world(registry, base)
    m, _, _ = portfolio_market(registry, records, both, AT, settings)
    assert m.closes[MOUTAI][m.times[0]] == pytest.approx(moutai)
    assert m.closes["SPY"][m.times[0]] == pytest.approx(spy)
    assert list(m.halts[MOUTAI].values()) == [{BUY}]


@pytest.mark.parametrize(("base", "first"), [("USD", 12.5), ("CNY", 100.0)])
def test_a_strategy_s_market_is_in_the_run_s_currency_with_the_limits(registry, base, first):
    records, _, settings = _world(registry, base)
    held = registry.strategies["passive-moutai"]
    m = strategy_market(registry, records, held, AT, settings)
    assert m.closes[MOUTAI][m.times[0]] == pytest.approx(first)
    assert list(m.halts[MOUTAI].values()) == [{BUY}]


def test_a_portfolio_s_simulation_names_itself_and_warns_of_stock_connect(registry, monkeypatch):
    seen = []
    monkeypatch.setattr(fxcarry, "check", lambda m, run: seen.append((m, run)) or ())
    records, both, settings = _world(registry, "USD")
    targets = {h.strategy: lambda _d, _n: {} for h in both.holdings}
    sim = simulated_portfolio(registry, records, both, targets, AT, settings)
    assert seen[-1][0].closes.keys() == {MOUTAI, "SPY"} and seen[-1][1] is sim.run
    assert (sim.kind, sim.unit, sim.at) == ("portfolios", "both", AT)
    assert sim.exposure.keys() == targets.keys()
    assert "excess over exposure-matched buy and hold" in sim.excess_over
    assert [c.passed for c in sim.checks if c.name == "stock connect"] == [True]


def test_the_harness_reads_the_rate_only_for_a_foreign_ticker(registry):
    held = registry.strategies["passive-moutai"]
    assert RATE in strategies.harness_series(registry, held)
    assert RATE not in strategies.harness_series(registry, registry.strategies["passive-spy"])
    assert not currency.foreign(registry.tickers["688981.SS"])  # untradable
    assert not currency.foreign(registry.tickers["USDJPY"])  # a pair


# The registry's tickers


def test_the_registered_a_shares_and_their_index(registry):
    shares = {t.id: t for t in registry.tickers.values() if t.a_share}
    assert {t for t, i in shares.items() if i.tradable} == {
        "600519.SS", "601398.SS", "600036.SS", "601318.SS", "600900.SS", "601857.SS",
        "600030.SS"}  # fmt: skip
    assert (shares["688981.SS"].a_share, shares["688981.SS"].tradable) == ("star", False)
    assert all(i.fees == VENUE and i.currency == "CNY" for i in shares.values())
    index = registry.tickers["000001.SS"]
    assert not index.tradable and index.a_share is None


def test_an_a_share_is_a_single_stock_for_the_survivorship_warning(registry):
    assert stock(registry, MOUTAI) and not stock(registry, "ASHR")
    assert picked(registry, [registry.strategies["passive-moutai"]]) == [MOUTAI]


def test_a_changed_board_makes_the_record_stale(registry):
    held = registry.strategies["passive-moutai"]
    other = replace(registry.tickers[MOUTAI], a_share="star")
    moved = replace(registry, tickers={**registry.tickers, MOUTAI: other})
    assert context_fingerprint(registry, held) != context_fingerprint(moved, held)
