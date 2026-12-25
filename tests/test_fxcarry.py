"""The carry of a currency pair: a held pair earns its base rate less its quote rate (#1081)."""

# Reads data: units

import re
from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import tick, units
from open_familyoffice.autoeval import missing
from open_familyoffice.costs import fxcarry
from open_familyoffice.costs.cash import RISK_FREE
from open_familyoffice.costs.costs import FX_VENUE, VENUES
from open_familyoffice.costs.pairs import FX, Rates
from open_familyoffice.evaluation.harness import (
    Market,
    Settings,
    evaluate,
    simulate,
    strategy_policy,
)
from open_familyoffice.store.store import KNOWN, Store
from open_familyoffice.store.vintages import MIN_LAGS
from open_familyoffice.strategies import harness_series, records
from open_familyoffice.units import Dataset, Registry, RegistryError, Source, Strategy, Ticker
from tests.test_financing import PRICED
from tests.test_harness import AT, FREE, T0
from tests.test_units import TICKER, _write

DAY = 1 / 100 / fxcarry.BASIS  # the carry of one day at a gap of 1% a year
BASE, QUOTE = Source("fred", "BASE"), Source("fred", "QUOTE")
SPOT = Source("prices", "PAIR")


PAIR_RATES = Rates("RB", "RQ")


@pytest.fixture(autouse=True)
def _free_fx_fills(monkeypatch):
    """A pair's fills cost nothing here, so each test sees the carry only.

    The harness charges a pair's fills with ``VENUES[FX_VENUE]``, not the run's venue (#1189).
    """
    monkeypatch.setitem(VENUES, FX_VENUE, replace(FREE, venue=FX_VENUE))


def _registry(rates=PAIR_RATES, market="fx"):
    datasets = {d: Dataset(d, d, "D", "p", "https://example.org/", "free", ("daily",), "free",
                           "derived") for d in ("prices", "fred")}  # fmt: skip
    tickers = {
        "PAIR": Ticker("PAIR", "A pair", market, "X", False, "JPY", (SPOT,), rates=rates),
        "AAA": Ticker("AAA", "A fund", "equities", "X", True, "USD", (Source("prices", "AAA"),)),
        "RB": Ticker("RB", "Base rate", "bonds", "FRED", False, "USD", (BASE,), tradable=False),
        "RQ": Ticker("RQ", "Quote rate", "bonds", "FRED", False, "JPY", (QUOTE,), tradable=False),
    }
    s = Strategy("s", "S", "D", "daily", "prelive", ("PAIR",), ())
    return Registry(datasets, tickers, {"s": s}, {})


def _rate(value, known, day=-1):
    """A rate line dated T0 + ``day``, public at ``known``."""
    return {"time": (T0 + timedelta(days=day)).isoformat(), "seen_at": AT.isoformat(),
            "values": {"value": value, KNOWN: known.timestamp()}}  # fmt: skip


def _market(n=3):
    times = [T0 + timedelta(days=i) for i in range(n)]
    closes = {"PAIR": dict.fromkeys(times, 100.0), "AAA": dict.fromkeys(times, 50.0)}
    return Market(times, closes, {"PAIR": {}, "AAA": {}}, {"PAIR": {}, "AAA": {}}), times


EARLY = datetime(2019, 1, 1, tzinfo=UTC)  # before T0
GAP = {BASE: [_rate(5.0, EARLY)], QUOTE: [_rate(1.0, EARLY)]}  # a constant gap of 4% a year


# The carry of each period


@pytest.mark.parametrize("weight", [1.0, 0.5, -1.0])
def test_a_constant_rate_gap_credits_a_long_and_charges_a_short(weight):
    m, times = _market()
    m = fxcarry.carried(m, _registry(), GAP)
    assert m.carry == {"PAIR": pytest.approx({times[1]: 4 * DAY, times[2]: 4 * DAY})}
    run = simulate(m, lambda _n, _w: {"PAIR": weight}, FREE, 100_000.0)
    assert run.returns == pytest.approx((weight * 4 * DAY, weight * 4 * DAY), rel=1e-6)


def test_a_period_of_two_days_earns_two_days_of_carry():
    m, times = _market()
    m = replace(m, times=[times[0], times[2]])
    assert fxcarry.carried(m, _registry(), GAP).carry["PAIR"] == {times[2]: pytest.approx(8 * DAY)}


def test_a_rate_counts_from_when_it_was_public():
    _, times = _market()
    late = {BASE: [_rate(5.0, EARLY)], QUOTE: [_rate(1.0, times[1])]}  # public at the 2nd start
    assert fxcarry.returns(_registry(), late, "PAIR", times) == {times[2]: pytest.approx(4 * DAY)}


def test_a_pair_earns_carry_before_its_rates_first_vintage():
    vintage = T0 + timedelta(days=400)  # long after the run: the history is back-filled
    lagged = [T0 + timedelta(days=400 + d) for d in range(MIN_LAGS)]  # each known 2 days late
    rates = {src: [_rate(value, vintage), *(_rate(value, t + timedelta(days=2), (t - T0).days)
                                           for t in lagged)]
             for src, value in ((BASE, 5.0), (QUOTE, 1.0))}  # fmt: skip
    m, times = _market(4)
    # The rates dated the day before T0 are known 2 days after their date: from T0 + 1 day.
    assert fxcarry.returns(_registry(), rates, "PAIR", times) == {
        times[2]: pytest.approx(4 * DAY),
        times[3]: pytest.approx(4 * DAY),
    }
    assert fxcarry.returns(_registry(), {s: r[:1] for s, r in rates.items()}, "PAIR", times) == {}
    # A rate from a dataset with no estimate keeps the strict reading: no carry before then.
    reg = _registry()
    other = {t: replace(reg.tickers[t], sources=(Source("other", t),)) for t in ("RB", "RQ")}
    reg = replace(reg, tickers={**reg.tickers, **other})
    strict = {Source("other", t): rates[src] for t, src in (("RB", BASE), ("RQ", QUOTE))}
    assert fxcarry.returns(reg, strict, "PAIR", times) == {}


def test_a_missing_rate_gives_no_carry_and_a_warning():
    m, times = _market()
    m = fxcarry.carried(m, _registry(), {BASE: GAP[BASE]})  # no quote rate stored
    assert m.carry == {"PAIR": {}}  # still a pair: it takes no capital
    run = simulate(m, lambda _n, _w: {"PAIR": 1.0}, FREE, 100_000.0)
    assert run.returns == (0.0, 0.0)
    (check,) = fxcarry.check(m, run)
    assert check.name == "FX carry" and not check.passed
    assert check.reason == (
        "a warning that doesn't change the verdict (#1081): no carry, because a rate wasn't "
        "known yet, for PAIR in 2 of its 2 held periods"
    )


def test_the_check_passes_when_every_held_period_had_its_carry():
    m, _ = _market()
    m = fxcarry.carried(m, _registry(), GAP)
    run = simulate(m, lambda _n, _w: {"PAIR": 1.0}, FREE, 100_000.0)
    (check,) = fxcarry.check(m, run)
    assert check.passed and check.reason.endswith(
        "(#1081): each pair held earns its base rate less its quote rate"
    )
    idle = simulate(m, lambda _n, _w: {}, FREE, 100_000.0)  # a pair not held misses nothing
    assert fxcarry.check(replace(m, carry={"PAIR": {}}), idle)[0].passed


def test_a_market_with_no_pair_has_no_carry_and_no_check():
    m, _ = _market()
    reg = _registry()
    m = replace(m, closes={"AAA": m.closes["AAA"]})
    m = fxcarry.carried(m, reg, GAP)
    assert m.carry == {}
    assert fxcarry.check(m, simulate(m, lambda _n, _w: {"AAA": 1.0}, FREE, 1.0)) == ()


def test_a_pair_that_names_no_rates_earns_nothing_but_is_still_a_forward():
    m, times = _market()
    m = fxcarry.carried(m, _registry(rates=None), GAP)
    assert m.carry == {"PAIR": {}}


# A pair takes no capital


def test_the_book_s_cash_earns_the_bill_on_the_pair_s_notional():
    m, times = _market()
    m = replace(fxcarry.carried(m, _registry(), GAP), cash={times[1]: 0.001, times[2]: 0.001})
    long = simulate(m, lambda _n, _w: {"PAIR": 1.0}, FREE, 100_000.0)
    assert long.returns[0] == pytest.approx(0.001 + 4 * DAY)
    short = simulate(m, lambda _n, _w: {"PAIR": -1.0}, FREE, 100_000.0)
    assert short.returns[0] == pytest.approx(0.001 - 4 * DAY)  # no proceeds earn the bill
    both = simulate(m, lambda _n, _w: {"PAIR": 1.0, "AAA": 1.0}, FREE, 100_000.0)
    assert both.returns[0] == pytest.approx(4 * DAY)  # the fund takes all the cash


def test_a_pair_pays_no_margin_and_no_borrow_fee():
    m, _ = _market()
    m = fxcarry.carried(m, _registry(), {})
    for target in ({"PAIR": -1.0}, {"PAIR": 1.0, "AAA": 1.0}):
        run = simulate(m, lambda _n, _w, t=target: t, PRICED, 100_000.0)
        assert run.financing == 0.0, target
    levered = simulate(m, lambda _n, _w: {"AAA": 1.5}, PRICED, 100_000.0)
    assert levered.financing > 0.0  # a fund still pays them


# The registry and the series that the harness reads


def test_each_pair_s_rate_series_are_listed_once():
    reg = _registry()
    reg.tickers["OTHER"] = replace(reg.tickers["PAIR"], id="OTHER", rates=Rates("RQ", "RB"))
    assert fxcarry.sources(reg, ["AAA", "PAIR", "OTHER"]) == [BASE, QUOTE]
    assert fxcarry.sources(reg, ["AAA"]) == []


def test_the_harness_reads_the_bill_and_the_pair_s_rates_and_the_strategy_sees_them_not():
    reg = _registry()
    from open_familyoffice.evaluation import factors
    from open_familyoffice.evaluation.betas import MARKET

    assert harness_series(reg, reg.strategies["s"]) == list(dict.fromkeys(
        [RISK_FREE, BASE, QUOTE, MARKET, *factors.SOURCES]))  # #1842, each once  # fmt: skip
    seen = []

    def targets(data, _now):
        seen.append(set(data.series))
        return {}

    recs = {SPOT: [], **GAP}
    strategy_policy(reg, reg.strategies["s"], recs, targets)(T0, {})
    assert seen == [{SPOT}]
    named = replace(reg.strategies["s"], datasets=(BASE,))
    strategy_policy(reg, named, recs, targets)(T0, {})
    assert seen[-1] == {SPOT, BASE}


def test_the_rates_are_pulled_daily_and_are_optional(tmp_path):
    reg = _registry()
    store = Store(tmp_path)
    found = records(reg, store, [reg.strategies["s"]])
    from open_familyoffice.evaluation import factors
    from open_familyoffice.evaluation.betas import MARKET

    assert found.keys() == {RISK_FREE, BASE, QUOTE, SPOT, MARKET, *factors.SOURCES}
    assert missing(reg, store, reg.strategies["s"]) == ["prices/PAIR"]
    needed = tick.needs(reg, [])
    assert needed[BASE, "daily"] == needed[QUOTE, "daily"] == "daily"


def test_an_evaluation_of_a_pair_reports_the_carry_check():
    reg = _registry()
    reg.tickers["PAIR"].tradable = True
    times = [T0 + timedelta(days=i) for i in range(30)]
    spot = [{"time": t.isoformat(), "seen_at": (t + timedelta(hours=1)).isoformat(),
             "values": {"Close": 100.0 + i % 3}} for i, t in enumerate(times)]  # fmt: skip
    e = evaluate(reg, {SPOT: spot, **GAP}, reg.strategies["s"], lambda _d, _n: {"PAIR": 1.0},
                 AT, Settings(FREE))  # fmt: skip
    (check,) = [c for c in e.checks if c.name == "FX carry"]
    assert check.passed


def test_the_project_s_pairs_name_their_rates():
    tickers = units.load().tickers
    assert tickers["USDJPY"].rates == Rates("IR3TIB01USM156N", "IR3TIB01JPM156N")
    assert tickers["EURUSD"].rates == Rates("IR3TIB01EZM156N", "IR3TIB01USM156N")
    for t in tickers.values():
        assert (t.rates is not None) == (t.market == FX and t.tradable), t.id


PAIR = TICKER.format(symbol="P").replace("equities", "fx")
RATES = "rates:\n  base: AAA\n  quote: BBB\n"


@pytest.mark.parametrize(
    ("text", "message"),
    [
        (PAIR, "a tradable ticker in fx needs a rates block, and no other ticker has one"),
        (TICKER.format(symbol="P") + RATES, "a tradable ticker in fx needs a rates block"),
        (PAIR + "tradable: false\n" + RATES, "a tradable ticker in fx needs a rates block"),
        (PAIR + "rates:\n  base: AAA\n", "missing quote"),
    ],
)
def test_only_a_tradable_pair_has_rates_and_it_must(tmp_path, text, message):
    _write(tmp_path, "datasets", "prices", "name: P\ndescription: D\nprovider: p\n"
           "url: https://example.org/\naccess: free\nfrequencies: [daily]\nsurvivorship: free\n"
           "publish: raw\n")  # fmt: skip
    _write(tmp_path, "tickers", "PAIR", text)
    with pytest.raises(RegistryError, match=re.escape(message)):
        units.load(tmp_path)


def test_a_pair_s_rates_must_be_tickers(tmp_path):
    _write(tmp_path, "datasets", "prices", "name: P\ndescription: D\nprovider: p\n"
           "url: https://example.org/\naccess: free\nfrequencies: [daily]\nsurvivorship: free\n"
           "publish: raw\n")  # fmt: skip
    _write(tmp_path, "tickers", "AAA", TICKER.format(symbol="A"))
    _write(tmp_path, "tickers", "PAIR", PAIR + RATES)
    with pytest.raises(RegistryError, match="^tickers/PAIR: rate 'BBB' is not in the registry"):
        units.load(tmp_path)
    _write(tmp_path, "tickers", "BBB", TICKER.format(symbol="B"))
    assert units.load(tmp_path).tickers["PAIR"].rates == Rates("AAA", "BBB")
