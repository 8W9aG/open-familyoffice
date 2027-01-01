"""The strategy interface: finding a strategy's code, and checking its targets."""

import sys
import types
from datetime import UTC, datetime

import pytest

from open_familyoffice import strategies
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies import Data, StrategyError, checked, implementation
from open_familyoffice.units import Registry, Source, Strategy, Ticker

S = Strategy("pair", "P", "D", "daily", "live", ("AAA", "BBB"), ())


def test_a_strategy_with_no_module_has_no_code():
    assert implementation("no-such-strategy") is None


def test_a_strategy_module_gives_its_targets_function(monkeypatch):
    module = types.ModuleType("open_familyoffice.strategies.hold_spy")
    module.targets = lambda data, now: {"SPY": 1.0}
    monkeypatch.setitem(sys.modules, "open_familyoffice.strategies.hold_spy", module)
    assert implementation("hold-spy") is module.targets


def test_a_missing_dependency_of_a_strategy_is_an_error(monkeypatch):
    def fail(name):
        raise ModuleNotFoundError("No module named 'nope'", name="nope")

    monkeypatch.setattr(strategies.importlib, "import_module", fail)
    with pytest.raises(ModuleNotFoundError, match="nope"):
        implementation("anything")


def test_targets_within_the_rules_pass():
    assert checked(S, {"AAA": 0.6, "BBB": -0.4}) == {"AAA": 0.6, "BBB": -0.4}
    assert checked(S, {}) == {}


@pytest.mark.parametrize(
    ("targets", "message"),
    [
        ({"CCC": 0.1}, "pair: 'CCC' is not one of its tickers"),
        ({"AAA": float("nan")}, "pair: the share of AAA is not finite"),
        ({"AAA": float("inf")}, "pair: the share of AAA is not finite"),
        ({"AAA": 0.7, "BBB": -0.4}, "pair: the shares sum to more than 1"),
    ],
)
def test_targets_that_break_the_rules_are_an_error(targets, message):
    with pytest.raises(StrategyError, match=message):
        checked(S, targets)


def test_the_data_gives_a_tickers_first_source():
    first, second = Source("prices", "A"), Source("other", "A2")
    reg = Registry(
        {}, {"AAA": Ticker("AAA", "A", "equities", "V", True, "USD", (first, second))}, {}, {}
    )
    bars = [Bar("2026-01-01T00:00:00+00:00", {"Close": 1.0})]
    assert Data(reg, {first: bars, second: []}).ticker("AAA") == bars


def test_each_strategy_reads_its_series_at_its_own_bars_in_one_run(tmp_path):
    from dataclasses import replace

    from open_familyoffice.costs.cash import RISK_FREE
    from open_familyoffice.schedule import bar_horizon
    from open_familyoffice.store.store import Bar, Store
    from tests.test_harness import _registry

    registry, daily = _registry(["AAA"])
    hourly = replace(daily, id="h", horizon="hourly")
    aaa = Source("prices", "AAA")
    store = Store(tmp_path)
    store.record(aaa, [Bar("2026-01-02T05:00:00+00:00", {"Close": 1.0})], datetime.now(UTC))
    store.record(aaa, [Bar("2026-01-02T15:30:00+00:00", {"Close": 2.0})], datetime.now(UTC),
                 "hourly")  # fmt: skip
    assert [r["values"] for r in strategies.records(registry, store, [daily])[aaa]] == [
        {"Close": 1.0}
    ]
    found = strategies.records(registry, store, [hourly])
    assert [r["values"] for r in found[aaa]] == [{"Close": 2.0}]
    assert found[RISK_FREE] == []  # the bill rate is daily, and none is stored here
    # Read at both bars, the source keeps the hourly ones, and DailyBars the daily (#2614).
    both = strategies.records(registry, store, [daily, hourly])
    assert [r["values"] for r in both[aaa]] == [{"Close": 2.0}]
    assert [r["values"] for r in both[strategies.DailyBars("prices", "AAA")]] == [{"Close": 1.0}]
    assert strategies.DailyBars("prices", "AAA") != aaa
    assert strategies.at_bars(registry, both, [hourly, daily]) == both
    own = strategies.at_bars(registry, both, [daily])
    assert [r["values"] for r in own[aaa]] == [{"Close": 1.0}]
    assert not any(isinstance(k, strategies.DailyBars) for k in own)
    assert set(own) == set(found)  # the other series are as given
    assert strategies.records(registry, store, [hourly, hourly]) == found  # no DailyBars
    assert [bar_horizon(h) for h in ("hourly", "daily", "weekly", "monthly", "quarterly")] == [
        "hourly", "daily", "daily", "daily", "daily"]  # fmt: skip


def test_strategies_filed_and_records_read_sec_insiders_as_daily(tmp_path):
    from dataclasses import replace

    from open_familyoffice.store.store import Bar, Store
    from open_familyoffice.units import Dataset, Registry, Strategy, Ticker

    px_a, px_b = Source("prices", "AAA"), Source("prices", "BBB")
    ins = Source("sec-insiders", "320193")
    reg = Registry(
        datasets={
            "prices": Dataset(
                "prices", "P", "d", "p", "u", "free", ("daily", "hourly"), "biased", "raw"
            ),
            "sec-insiders": Dataset(
                "sec-insiders", "I", "d", "p", "u", "free", ("daily",), "free", "raw"
            ),
        },
        tickers={
            "AAA": Ticker("AAA", "A", "equities", "NYSE", True, "USD", (px_a, ins)),
            "BBB": Ticker("BBB", "B", "equities", "NYSE", True, "USD", (px_b,)),
        },
        strategies={},
        portfolios={},
    )
    rule = {
        "score": {"sum": {"of": {"insider": {"field": "buys"}}, "window": "w"}},
        "sizing": {"weights": "equal", "side": "long"},
    }
    daily = Strategy("d", "D", "d", "prelive", "daily", ("AAA", "BBB"), (), {"w": 1}, rule=rule)
    hourly = replace(daily, id="h", horizon="hourly", tickers=("BBB",))
    hourly_a = replace(daily, id="ha", horizon="hourly", tickers=("AAA",))
    assert strategies.filed(reg, daily) == [ins]
    assert strategies.filed(reg, replace(daily, rule=None)) == []

    store = Store(tmp_path)
    store.record(ins, [Bar("2026-01-02T00:00:00+00:00", {"buys": 10.0})], datetime.now(UTC))
    # Hourly and daily strategies can share sec-insiders because it is always daily (#908).
    found = strategies.records(reg, store, [hourly_a])
    assert [r["values"] for r in found[ins]] == [{"buys": 10.0}]
    assert (
        strategies.records(reg, store, [replace(daily, tickers=("AAA",)), hourly])[ins]
        == (found[ins])
    )


def test_a_text_rule_reads_each_ticker_s_sec_text_daily_by_its_cik(tmp_path):
    from dataclasses import replace

    from open_familyoffice.store.store import Bar
    from open_familyoffice.units import Dataset, Registry, Strategy, Ticker

    px = Source("prices", "AAA")
    own, xbrl = Source("sec-text", "111"), Source("sec-xbrl", "222")
    datasets = {name: Dataset(name, "N", "d", "p", "u", "free", ("daily",), "free", "raw")
                for name in ("prices", "sec-text", "sec-xbrl")}  # fmt: skip
    reg = Registry(datasets=datasets, tickers={
        "AAA": Ticker("AAA", "A", "equities", "NYSE", True, "USD", (px, own, xbrl)),
        "BBB": Ticker("BBB", "B", "equities", "NYSE", True, "USD", (Source("prices", "B"), xbrl)),
        "CCC": Ticker("CCC", "C", "equities", "NYSE", True, "USD", (Source("prices", "C"),)),
    }, strategies={}, portfolios={})  # fmt: skip
    rule = {"score": {"text": {"field": "jaccard_full"}},
            "sizing": {"weights": "equal", "side": "long"}}  # fmt: skip
    s = Strategy("t", "T", "d", "prelive", "hourly", ("AAA", "BBB", "CCC"), (), {}, rule=rule)
    # Its own sec-text source first, else its sec-xbrl CIK. A ticker with neither has none.
    assert strategies.filed(reg, s) == [own, Source("sec-text", "222")]
    assert strategies.filed(reg, replace(s, rule={**rule, "score": {"price": {}}})) == []
    assert strategies.bars_of(own, "hourly") == "daily"  # filings: daily bars only
    filings = [Bar("2024-02-01T21:00:00+00:00", {"jaccard_full": 0.9, "cosine_full": 0.95}),
               Bar("2024-05-01T21:00:00+00:00", {"cosine_full": 0.8})]  # fmt: skip
    data = strategies.Data(reg, {own: filings})
    assert data.text("AAA", "jaccard_full") == [Bar(filings[0].time, {"value": 0.9})]
    assert data.text("AAA", "cosine_full") == [Bar(f.time, {"value": f.values["cosine_full"]})
                                               for f in filings]  # fmt: skip
    assert data.text("BBB", "cosine_full") == []  # its series isn't read here
    assert data.text("CCC", "cosine_full") == []  # no CIK


def test_own_sources_add_up_and_a_shared_cik_s_eps_is_read_once(monkeypatch):
    from open_familyoffice.costs import fxcarry
    from open_familyoffice.units import Dataset, Registry, Strategy, Ticker

    xbrl, edgar = Source("sec-xbrl", "320193"), Source("sec-edgar", "320193")
    datasets = {n: Dataset(n, "N", "d", "p", "u", "free", ("daily",), "free", "raw")
                for n in ("prices", "sec-xbrl", "sec-edgar", "sec-text")}  # fmt: skip

    def ticker(i):
        return Ticker(i, i, "equities", "NYSE", True, "USD", (Source("prices", i), xbrl, edgar))

    reg = Registry(datasets=datasets, tickers={"AAA": ticker("AAA"), "AAB": ticker("AAB")},
                   strategies={}, portfolios={})  # fmt: skip
    rates = [Source("fred", "BASE"), Source("fred", "QUOTE")]
    monkeypatch.setattr(fxcarry, "sources", lambda registry, tickers: list(rates))
    rule = {"score": {"ratio": {"a": {"text": {"field": "jaccard_full"}}, "b": {"carry": {}}}},
            "sizing": {"weights": "equal", "side": "long"}}  # fmt: skip
    s = Strategy("s", "S", "d", "prelive", "daily", ("AAA", "AAB"), (), {}, rule=rule)
    # carry adds its rates to the text series, and doesn't replace them.
    assert strategies.filed(reg, s) == [Source("sec-text", "320193"), Source("sec-text", "320193"),
                                        *rates]  # fmt: skip
    eps = {"score": {"earnings": {"field": "sue"}}, "sizing": {"weights": "equal", "side": "long"}}
    found = strategies.filed(reg, Strategy("e", "E", "d", "prelive", "daily", ("AAA", "AAB"), (),
                                           {}, rule=eps))  # fmt: skip
    # Two tickers of one CIK read its 8-Ks twice, as listed, but its EPS series once.
    assert found == [edgar, edgar, Source("sec-xbrl", "320193.eps_diluted_q")]


def test_an_hourly_strategy_reads_a_tickers_hourly_source_and_a_daily_one_its_first(tmp_path):
    from dataclasses import replace

    from open_familyoffice.data.markets import alpha_vantage_intraday as intraday
    from open_familyoffice.data.markets.fetchers import HOUR
    from open_familyoffice.store.store import Store
    from tests.test_harness import _registry

    registry, daily = _registry(["AAA"])
    long = Source(intraday.DATASET, "AAA")
    registry.tickers["AAA"] = replace(registry.tickers["AAA"], hourly=long)
    hourly = replace(daily, id="h", horizon="hourly")
    aaa = Source("prices", "AAA")
    assert strategies.reads(registry, hourly)[0] == long
    assert strategies.reads(registry, daily)[0] == aaa
    assert strategies._ticker_delays(registry, [hourly]) == {"AAA": HOUR}
    assert strategies._ticker_delays(registry, [daily]) == {"AAA": None}
    store = Store(tmp_path)
    store.record(long, [Bar("2026-01-02T14:30:00+00:00", {"Close": 3.0})], datetime.now(UTC),
                 "hourly")  # fmt: skip
    found = strategies.records(registry, store, [hourly])
    assert aaa not in found and [r["values"] for r in found[long]] == [{"Close": 3.0}]
    assert aaa in strategies.records(registry, store, [daily])
    store.record(aaa, [Bar("2026-01-02T05:00:00+00:00", {"Close": 1.0})], datetime.now(UTC))
    both = strategies.records(registry, store, [daily, hourly])  # two sources, one run (#2614)
    assert both[long] and both[aaa] and not any(isinstance(k, strategies.DailyBars) for k in both)
    assert strategies.at_bars(registry, both, [hourly])[long] == both[long]
    own = strategies.at_bars(registry, both, [daily])  # the daily member can't see AAA hourly
    assert long not in own and registry.tickers["AAA"].price_in(own) == aaa
    bars = [Bar("2026-01-01T00:00:00+00:00", {"Close": 1.0})]
    assert Data(registry, {long: bars, aaa: []}).ticker("AAA") == bars
    assert Data(registry, {aaa: bars}).ticker("AAA") == bars


def test_a_ticker_with_a_cik_for_each_window_reads_both_as_one_series():
    from open_familyoffice.data.filings.earnings import EPS_FIELD, RELEASE_CLOSE, RELEASE_ITEM
    from open_familyoffice.store.store import KNOWN
    from open_familyoffice.units import Dataset

    old, new = "34088@..2026-06-30", "2115436@2026-07-01.."  # XOM's two companies (#2531)
    kinds = ("sec-edgar", "sec-xbrl", "sec-insiders")
    datasets = {n: Dataset(n, "N", "d", "p", "u", "free", ("daily",), "free", "raw")
                for n in ("prices", *kinds)}  # fmt: skip
    split = (Source("prices", "X"), *(Source(k, c) for k in kinds for c in (new, old)))
    whole = (Source("prices", "X"), *(Source(k, "1") for k in kinds))
    reg = Registry(datasets=datasets, tickers={
        "XOM": Ticker("XOM", "X", "equities", "NYSE", True, "USD", split),
        "ONE": Ticker("ONE", "O", "equities", "NYSE", True, "USD", whole),
    }, strategies={}, portfolios={})  # fmt: skip
    rule = {"score": {"ratio": {"a": {"filed": {"field": "revenue"}},
                                "b": {"earnings": {"field": "change"}}}},
            "sizing": {"weights": "equal", "side": "long"}}  # fmt: skip
    s = Strategy("s", "S", "d", "prelive", "daily", ("XOM",), (), {}, rule=rule)
    # Each part is its own series, the earlier window first, whatever the registry's order.
    assert strategies.filed(reg, s) == [
        Source("sec-xbrl", f"{old}.assets"),  # it dates the revenue (#5136)
        Source("sec-xbrl", f"{old}.revenue"),
        Source("sec-xbrl", f"{new}.assets"),
        Source("sec-xbrl", f"{new}.revenue"),
        Source("sec-edgar", old),
        Source("sec-edgar", new),
        Source("sec-xbrl", f"{old}.{EPS_FIELD}"),
        Source("sec-xbrl", f"{new}.{EPS_FIELD}"),
    ]

    def day(d, **values):
        return Bar(f"{d}T00:00:00+00:00", values)

    def eps(d, value, filed):
        return day(d, value=value, **{KNOWN: datetime.fromisoformat(filed).timestamp()})

    closes = [day(f"2025-{m:02d}-01", Close=1.0) for m in range(1, 13)]
    close_at = datetime(2026, 10, 31, 20, tzinfo=UTC).timestamp()
    parts = {
        "sec-xbrl": (
            [eps("2025-09-30", 1.0, "2025-11-01T00:00:00+00:00")],
            [eps("2026-09-30", 1.5, "2026-11-01T00:00:00+00:00")],
        ),
        "sec-edgar": (
            [day("2025-10-31", **{RELEASE_ITEM: 1.0, RELEASE_CLOSE: close_at - 3e7})],
            [day("2026-10-31", **{RELEASE_ITEM: 1.0, RELEASE_CLOSE: close_at})],
        ),
        "sec-insiders": ([day("2025-03-03", buys=2.0)], [day("2025-08-01", buys=3.0)]),
    }
    series = {Source("prices", "X"): closes}
    for kind, (early, late) in parts.items():
        suffix = f".{EPS_FIELD}" if kind == "sec-xbrl" else ""
        series[Source(kind, f"{old}{suffix}")] = early
        series[Source(kind, f"{new}{suffix}")] = late
        series[Source(kind, f"1{suffix}")] = early + late
    data = Data(reg, series)
    assert data.filed("XOM", EPS_FIELD) == data.filed("ONE", EPS_FIELD) != []
    assert data.earnings("XOM", "change") == data.earnings("ONE", "change") != []
    assert data.insider("XOM", "buys") == data.insider("ONE", "buys") != []
    assert data.filed("XOM", "revenue") == []  # neither part has a series
    assert data.text("XOM", "jaccard_full") == []


def test_two_tickers_of_one_company_read_its_earnings_once():
    from open_familyoffice.data.filings.earnings import EPS_FIELD
    from open_familyoffice.strategies import own
    from open_familyoffice.units import Dataset

    datasets = {n: Dataset(n, "N", "d", "p", "u", "free", ("daily",), "free", "raw")
                for n in ("prices", "sec-edgar", "sec-xbrl")}  # fmt: skip
    parts = (Source("sec-edgar", "1"), Source("sec-xbrl", "1"))
    reg = Registry(datasets=datasets, tickers={
        t: Ticker(t, t, "equities", "NASDAQ", True, "USD", (Source("prices", t), *parts))
        for t in ("GOOG", "GOOGL")}, strategies={}, portfolios={})  # fmt: skip
    rule = {"score": {"earnings": {"field": "change"}},
            "sizing": {"weights": "equal", "side": "long"}}  # fmt: skip
    s = Strategy("s", "S", "d", "prelive", "daily", ("GOOG", "GOOGL"), (), {}, rule=rule)
    assert own.filed(reg, s).count(Source("sec-xbrl", f"1.{EPS_FIELD}")) == 1
