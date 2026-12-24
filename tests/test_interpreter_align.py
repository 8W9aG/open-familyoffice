"""A series read beside the ticker's bars is aligned to them, point in time (#1074).

Context is open_familyoffice.rules.interpreter_context.Context, which interpreter re-exports. The
name lets scripts/mutation.py run these tests for that module (#1986).
"""

from dataclasses import replace
from datetime import UTC, datetime, timedelta

import numpy as np
import pytest

from open_familyoffice import tick
from open_familyoffice.data.markets.actions import basis
from open_familyoffice.evaluation import harness
from open_familyoffice.rules import interpreter, spec
from open_familyoffice.rules.interpreter import Context, Short, value
from open_familyoffice.schedule import bar_horizon
from open_familyoffice.store import vintages
from open_familyoffice.store.store import KNOWN, Bar, Store
from open_familyoffice.strategies import Data, targets_for
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker

DAY0 = datetime(2024, 1, 1, 5, tzinfo=UTC)  # the stamp of a New York daily bar
DAYS = 90
CPI = Source("fred", "CPI")
# Monthly observations, each first public on the 15th of the next month at 00:00 UTC.
MONTHS = {
    datetime(2023, 12, 1, tzinfo=UTC): (10.0, datetime(2024, 1, 15, tzinfo=UTC)),
    datetime(2024, 1, 1, tzinfo=UTC): (20.0, datetime(2024, 2, 15, tzinfo=UTC)),
    datetime(2024, 2, 1, tzinfo=UTC): (40.0, datetime(2024, 3, 15, tzinfo=UTC)),
}
P = {"w": 40, "one": 1, "zero": 0, "three": 3}
PRICE = {"price": {}}
SERIES = {"series": {"dataset": "fred", "symbol": "CPI"}}


def stamp(i):
    return DAY0 + timedelta(days=i)


class Reader:
    """A daily ticker A and monthly series, with each series bar's first visibility."""

    def __init__(self, months=MONTHS, closes=None, released=True):
        self.closes = closes or [100.0 + i + (i % 7) for i in range(DAYS)]
        self.series = {CPI: [Bar(t.isoformat(), {"value": v}) for t, (v, _) in months.items()]}
        self.first = {t.timestamp(): r.timestamp() for t, (_, r) in months.items()}
        if not released:
            self.released = None

    def ticker(self, ticker):
        return [Bar(stamp(i).isoformat(), {"Close": c}) for i, c in enumerate(self.closes)]

    def released(self, dataset, symbol):
        return self.first


def ctx(reader=None, now=None, **kw):
    reader = reader or Reader()
    return Context(reader, ("A",), {**P, **kw}, ticker="A", now=now or stamp(DAYS - 1))


def known_at(t, months=MONTHS):
    """The last monthly value first public by ``t``, or None: the rule by hand."""
    seen = [(m, v) for m, (v, r) in months.items() if r <= t]
    return max(seen)[1] if seen else None


def ratios(closes, now, months=MONTHS):
    """Each bar's close over the CPI visible then; the newest bar reads at now."""
    out = []
    for i, c in enumerate(closes):
        t = now if i == len(closes) - 1 else stamp(i)
        cpi = known_at(t, months)
        if cpi is not None:
            out.append(c / cpi)
    return out


def test_a_zscore_of_a_daily_price_over_a_monthly_series_has_a_value():
    # Before #1074 each offset counted CPI's own 3 values, so a window of 40 never had one.
    node = {"zscore": {"of": {"ratio": {"a": PRICE, "b": SERIES}}, "window": "w"}}
    spec.node(node, P, "test")
    reader = Reader()
    xs = np.array(ratios(reader.closes, stamp(DAYS - 1))[-40:])
    want = (xs[-1] - xs.mean()) / xs.std(ddof=1)
    assert value(node, ctx(reader)) == pytest.approx(want)
    assert interpreter.interpret(
        {"score": node, "sizing": {"weights": "equal", "side": "long"}}, ("A",), P
    )(reader, stamp(DAYS - 1)) == {"A": 1.0}


def test_a_monthly_value_is_used_only_from_when_it_was_public():
    node = {"ratio": {"a": PRICE, "b": SERIES}}
    reader, c = Reader(), ctx()
    jan_public = 45  # 2024-02-15 05:00 is the first bar after January's release at 00:00
    assert stamp(jan_public - 1) < MONTHS[datetime(2024, 1, 1, tzinfo=UTC)][1] < stamp(jan_public)
    for i in (jan_public - 1, jan_public):
        back = DAYS - 1 - i
        assert value(node, c, back) == pytest.approx(reader.closes[i] / known_at(stamp(i)))
    assert value(node, c, DAYS - 1 - (jan_public - 1)) == pytest.approx(
        reader.closes[jan_public - 1] / 10.0
    )
    # A value public later can change without changing any bar before its release.
    feb = datetime(2024, 2, 1, tzinfo=UTC)
    later = {**MONTHS, feb: (999.0, MONTHS[feb][1])}
    other = ctx(Reader(later))
    feb_public = 74  # 2024-03-15 05:00, the first bar after February's release
    for back in range(DAYS - feb_public, DAYS - 14):
        assert value(node, other, back) == value(node, c, back)
    assert value(node, other, DAYS - 1 - feb_public) != value(node, c, DAYS - 1 - feb_public)
    # No bar before the first release has a value.
    with pytest.raises(Short):
        value(node, c, DAYS - 14)


def test_offset_0_reads_now_and_an_earlier_bar_reads_its_own_time():
    march = datetime(2024, 3, 1, tzinfo=UTC)
    late = {**MONTHS, march: (80.0, stamp(DAYS - 1) + timedelta(hours=6))}
    reader = Reader(late)
    node = {"ratio": {"a": PRICE, "b": SERIES}}
    now = stamp(DAYS - 1) + timedelta(hours=12)
    c = ctx(reader, now=now)
    assert value(node, c) == pytest.approx(reader.closes[-1] / 80.0)  # public by now
    assert value(node, c, 1) == pytest.approx(reader.closes[-2] / 40.0)
    # Without a now, the newest bar sees all the series.
    assert value(node, replace(c, now=None)) == pytest.approx(reader.closes[-1] / 80.0)


def test_a_series_only_node_under_the_bars_keeps_its_own_index_as_known_then():
    lagged = {"lag": {"of": SERIES, "bars": "one"}}
    growth = {"return": {"of": SERIES, "window": "one"}}
    reader, c = Reader(), ctx()
    for back in (0, 1, 30, 60):
        t = stamp(DAYS - 1 - back)
        seen = [v for m, (v, r) in sorted(MONTHS.items()) if r <= t or back == 0]
        node = {"ratio": {"a": PRICE, "b": lagged}}
        if len(seen) < 2:
            with pytest.raises(Short):
                value(node, c, back)
            continue
        assert value(node, c, back) == pytest.approx(reader.closes[-1 - back] / seen[-2])
        diff = {"difference": {"a": PRICE, "b": growth}}
        assert value(diff, c, back) == pytest.approx(
            reader.closes[-1 - back] - (seen[-1] / seen[-2] - 1)
        )
    # On its own, a series-only rule reads its own index, as before #1074.
    assert value(lagged, c) == 20.0
    assert value(lagged, c, 1) == 10.0


def test_the_fast_paths_agree_with_value_on_the_bars():
    c = replace(ctx(), on_bars=True)
    growth = {"return": {"of": SERIES, "window": "one"}}
    offsets = [0, 1, 20, 40]
    got = interpreter._sample_series(growth, c, offsets)
    assert got.tolist() == [value(growth, c, o) for o in offsets]
    assert got[0] == pytest.approx(1.0)  # 40 over 20, January to February
    raw = interpreter._sample_series(SERIES, c, offsets)
    assert raw.tolist() == [value(SERIES, c, o) for o in offsets]
    assert interpreter._window_slice(SERIES, 3, c, 0) == [value(SERIES, c, o) for o in (2, 1, 0)]
    x = {"lag": {"of": SERIES, "bars": "one"}}
    assert interpreter._window_slice(x, 2, c, 0) == [value(x, c, 1), value(x, c, 0)]


def test_a_forecast_pairs_each_price_sample_with_the_series_known_at_its_bar():
    node = {"forecast": {"y": {"return": {"of": PRICE, "window": "one"}}, "x": [SERIES],
                         "window": "three", "ahead": "one", "step": "one"}}  # fmt: skip
    spec.node(node, P, "test")
    reader, c = Reader(), ctx()
    bar = 75  # its samples straddle February's release on 2024-03-15
    y = [reader.closes[bar - k] / reader.closes[bar - 1 - k] - 1 for k in range(3)]
    x = [known_at(stamp(bar - 1 - k)) for k in range(3)]
    assert x == [40.0, 20.0, 20.0]
    beta = np.linalg.lstsq(np.column_stack([np.ones(3), x]), y, rcond=None)[0]
    assert value(node, c, DAYS - 1 - bar) == pytest.approx(float(beta @ [1.0, 40.0]))


def test_a_reader_with_no_release_times_uses_known_then_the_bar_s_own_time():
    months = {
        datetime(2024, 1, 1, tzinfo=UTC): (20.0, None),
        datetime(2024, 2, 1, tzinfo=UTC): (40.0, None),
    }
    reader = Reader({t: (v, t) for t, (v, _) in months.items()}, released=False)
    reader.series[CPI][1] = Bar(
        reader.series[CPI][1].time,
        {"value": 40.0, KNOWN: datetime(2024, 3, 15, tzinfo=UTC).timestamp()},
    )
    c = ctx(reader)
    node = {"ratio": {"a": PRICE, "b": SERIES}}
    assert value(node, c, DAYS - 1 - 1) == pytest.approx(reader.closes[1] / 20.0)  # own time
    assert value(node, c, DAYS - 1 - 60) == pytest.approx(reader.closes[60] / 20.0)  # not known
    assert value(node, c, DAYS - 1 - 75) == pytest.approx(reader.closes[75] / 40.0)  # KNOWN
    assert value(node, c, DAYS - 1) == pytest.approx(reader.closes[0] / 20.0)


def test_an_empty_series_or_a_bar_beyond_the_start_has_no_value():
    c = ctx(Reader({}))
    with pytest.raises(Short):
        value({"ratio": {"a": PRICE, "b": SERIES}}, c)
    with pytest.raises(Short):
        ctx().cutoff(DAYS)
    assert ctx().cutoff(DAYS - 1) == DAY0.timestamp()
    assert ctx(now=DAY0).cutoff(0) == DAY0.timestamp()
    assert ctx().aligned({"dataset": "fred", "symbol": "NONE"}) == []


def test_series_inputs_at_an_earlier_bar_count_only_what_was_visible():
    c = replace(ctx(), asof=datetime(2024, 2, 20, tzinfo=UTC).timestamp())
    assert c.input("series", SERIES["series"]) == ([10.0, 20.0, 40.0], 2)
    assert c.input("price", {})[1] == DAYS
    assert replace(c, asof=None).input("series", SERIES["series"])[1] == 3


@pytest.mark.parametrize(
    ("node", "clock"),
    [
        (PRICE, "bars"),
        (SERIES, "series"),
        ({"before": {"dataset": "d", "symbol": "s", "hours": "one"}}, "bars"),
        ({"filed": {"field": "revenue"}}, ""),
        ({"month_end": {"days": "weekdays"}}, "bars"),
        ({"le": {"a": {"month_start": {"days": "all"}}, "b": SERIES}}, "bars"),
        ({"and": {"of": [SERIES, {"value": {"name": "one"}}]}}, "series"),
        (
            {"forecast": {"y": SERIES, "x": [PRICE], "window": "w", "ahead": "one", "step": "one"}},
            "bars",
        ),  # fmt: skip
        ({"not": {"of": {"value": {"name": "one"}}}}, ""),
    ],
)
def test_each_node_has_the_clock_of_its_inputs(node, clock):
    assert interpreter.clock_of(node, {}) == clock


def test_a_clock_found_for_a_freed_node_is_not_reused():
    node = {"price": {}}
    seen = {id(node): ({"series": {}}, "series")}  # another node that once had this id
    assert interpreter.clock_of(node, seen) == "bars"
    assert seen[id(node)] == (node, "bars")


def test_released_is_each_time_s_first_visibility_from_its_vintages():
    jan = datetime(2024, 1, 1, tzinfo=UTC)
    first, revised = datetime(2024, 2, 15, tzinfo=UTC), datetime(2025, 2, 15, tzinfo=UTC)

    def line(t, values, seen):
        return {"time": t.isoformat(), "values": values, "seen_at": seen.isoformat()}

    lines = [
        line(jan, {"value": 1.0, KNOWN: revised.timestamp()}, revised),
        line(jan, {"value": 0.9, KNOWN: first.timestamp()}, revised),
        # Seen before its own time, so it is visible only from its time.
        line(datetime(2024, 3, 1, tzinfo=UTC), {"value": 2.0}, datetime(2024, 2, 1, tzinfo=UTC)),
        # A scheduled event known ahead of its time is visible from when it was known.
        line(datetime(2024, 6, 1, tzinfo=UTC), {"value": 1.0, KNOWN: jan.timestamp()}, jan),
    ]
    got = vintages.released(lines, None)
    assert got[jan.timestamp()] == first.timestamp()
    march = datetime(2024, 3, 1, tzinfo=UTC).timestamp()
    assert got[march] == march
    june = datetime(2024, 6, 1, tzinfo=UTC).timestamp()
    assert got[june] == june
    assert vintages.released(lines, None, scheduled=True)[june] == jan.timestamp()
    # A back-fill delay makes a first line without KNOWN public at its time plus the delay.
    late = [line(jan, {"value": 1.0}, revised)]
    assert (
        vintages.released(late, timedelta(days=1))[jan.timestamp()]
        == (jan + timedelta(days=1)).timestamp()
    )


def test_releases_works_out_each_series_once():
    of = vintages.releases({"fred": timedelta(days=1)})
    lines = [{"time": DAY0.isoformat(), "values": {"value": 1.0},
              "seen_at": (DAY0 + timedelta(days=9)).isoformat()}]  # fmt: skip
    got = of(lines, "fred")
    assert got == {DAY0.timestamp(): (DAY0 + timedelta(days=1)).timestamp()}
    assert of(lines, "fred") is got
    assert of(list(lines), "other") == {DAY0.timestamp(): (DAY0 + timedelta(days=9)).timestamp()}
    assert of(list(lines), "macro-calendar") == {DAY0.timestamp(): DAY0.timestamp() + 9 * 86400}


def _setup(tmp_path, horizon="daily", dataset="fred"):
    prices = Dataset("prices", "P", "D", "p", "https://example.org/", "free", ("daily",),
                     "free", "derived")  # fmt: skip
    fred = Dataset(dataset, "F", "D", "p", "https://example.org/", "free", ("daily",), "free",
                   "raw")  # fmt: skip
    tickers = {"A": Ticker("A", "A", "equities", "X", True, "USD", (Source("prices", "A"),))}
    src = Source(dataset, "CPI")
    series = {"series": {"dataset": dataset, "symbol": "CPI"}}
    rule = {"score": PRICE, "when": {"gt": {
        "a": {"mean": {"of": {"ratio": {"a": PRICE, "b": series}}, "window": "three"}},
        "b": {"value": {"name": "zero"}}}},
        "sizing": {"weights": "equal", "side": "long"}}  # fmt: skip
    params = {"three": 3, "zero": 0}
    s = Strategy("aligned", "A", "D", horizon, "live", ("A",), (src,), parameters=params,
                 rule=spec.check(rule, params))  # fmt: skip
    reg = Registry({"prices": prices, dataset: fred}, tickers, {"aligned": s}, {})
    store = Store(tmp_path)
    px = [Bar(stamp(i).isoformat(), {"Close": 100.0 + i}) for i in range(60)]
    store.record(Source("prices", "A"), px, DAY0 - timedelta(days=1), bar_horizon(horizon))
    jan, first = datetime(2024, 1, 1, tzinfo=UTC), datetime(2024, 2, 15, tzinfo=UTC)
    cpi = [Bar(jan.isoformat(), {"value": 2.0, KNOWN: first.timestamp()})]
    if dataset == "fred":
        store.record(src, cpi, first, bar_horizon(horizon))
    return reg, s, store


def test_the_harness_and_the_tick_read_a_series_from_when_it_was_public(tmp_path):
    reg, s, store = _setup(tmp_path)
    records = {src: store.records(src) for src in (Source("prices", "A"), CPI)}
    policy = harness.strategy_policy(reg, s, records, targets_for(s), feed=basis)
    assert policy(stamp(44), {}) == {}  # 2024-02-14: January's CPI isn't public yet
    assert policy(stamp(46), {}) == {}  # the window of 3 reaches back before its release
    assert policy(stamp(47), {}) == {"A": 1.0}
    incremental = harness.strategy_policy(reg, s, records, targets_for(s))
    assert [incremental(stamp(i), {}) for i in (44, 46, 47)] == [{}, {}, {"A": 1.0}]
    assert tick.act_strategy(reg, store, s, stamp(59), lambda _: None) == "acted"
    assert store.ledger("strategies", s.id)[-1]["targets"] == {"A": 1.0}


@pytest.mark.parametrize("horizon", ["daily", "hourly"])
def test_the_tick_reads_a_revised_value_from_its_first_release(tmp_path, horizon):
    reg, s, store = _setup(tmp_path, horizon)
    jan = datetime(2024, 1, 1, tzinfo=UTC).isoformat()
    revised = stamp(58) + timedelta(hours=1)  # after the bar of day 58, before day 59
    line = [Bar(jan, {"value": 3.0, KNOWN: revised.timestamp()})]
    store.record(CPI, line, revised, bar_horizon(horizon))
    # The revision's own KNOWN is after bars 57 and 58, but January was public from day 45.
    assert tick.act_strategy(reg, store, s, stamp(59), lambda _: None) == "acted"
    assert store.ledger("strategies", s.id)[-1]["targets"] == {"A": 1.0}


def test_data_gives_release_times_only_for_a_series_it_holds():
    reg = Registry({}, {}, {}, {})
    data = Data(reg, {CPI: []}, lambda src: {1.0: 2.0})
    assert data.released("fred", "CPI") == {1.0: 2.0}
    assert data.released("fred", "OTHER") == {}
    assert Data(reg, {CPI: []}).released("fred", "CPI") == {}


def test_a_node_on_the_bars_samples_through_value():
    c = replace(ctx(), on_bars=True)
    mixed = {"ratio": {"a": PRICE, "b": SERIES}}
    got = interpreter._sample_series(mixed, c, [0, 5])
    assert got.tolist() == [value(mixed, c, 0), value(mixed, c, 5)]


def test_a_series_bar_without_the_field_has_no_value_and_no_release():
    reader = Reader()
    reader.series[CPI].insert(1, Bar("2023-12-15T00:00:00+00:00", {"other": 1.0}))
    c = replace(ctx(reader), asof=datetime(2024, 2, 20, tzinfo=UTC).timestamp())
    assert c.input("series", SERIES["series"]) == ([10.0, 20.0, 40.0], 2)


def test_two_fields_of_one_series_are_two_inputs_on_the_bars():
    reader = Reader()
    # Core has no February value yet, so its values and releases differ from the headline's.
    bars = reader.series[CPI]
    reader.series[CPI] = [
        Bar(b.time, {**b.values, "core": 2 * b.values["value"]}) for b in bars[:2]
    ]
    reader.series[CPI].append(bars[2])
    core = {"series": {**SERIES["series"], "field": "core"}}
    headline = {"ratio": {"a": PRICE, "b": SERIES}}
    node = {"ratio": {"a": headline, "b": {"ratio": {"a": PRICE, "b": core}}}}
    assert value(node, ctx(reader), 5) == pytest.approx(1.0)  # January's core over February


def test_a_ticker_with_no_bars_has_no_aligned_series():
    reader = Reader()
    reader.closes = []
    assert ctx(reader).aligned(SERIES["series"]) == []


def test_and_or_and_not_read_their_children_at_the_offset():
    above = {"gt": {"a": PRICE, "b": {"value": {"name": "floor"}}}}
    c = ctx(floor=150.0)
    for op in ("and", "or"):
        node = {op: {"of": [above]}}
        assert value(node, c) == 1.0
        assert value(node, c, DAYS - 1) == 0.0
    assert value({"not": {"of": above}}, c, DAYS - 1) == 1.0


def test_a_newest_bar_stamped_after_now_reads_at_its_own_time():
    march = datetime(2024, 3, 1, tzinfo=UTC)
    late = {**MONTHS, march: (80.0, stamp(DAYS - 1) - timedelta(minutes=30))}
    c = ctx(Reader(late), now=stamp(DAYS - 1) - timedelta(hours=1))
    assert c.aligned(SERIES["series"])[-1] == 80.0


@pytest.mark.parametrize("dataset", ["yahoo-finance", "macro-calendar"])
def test_the_tick_counts_a_dataset_s_back_fill_delay(tmp_path, dataset):
    # With its back-fill delay (a day, or 0), January's value was public in January, though
    # the tick saw it only after now. Without the delay, no bar would have a value.
    reg, s, store = _setup(tmp_path, dataset=dataset)
    seen = stamp(59) + timedelta(hours=1)
    jan = datetime(2024, 1, 1, tzinfo=UTC).isoformat()
    store.record(Source(dataset, "CPI"), [Bar(jan, {"value": 2.0})], seen)
    assert tick.act_strategy(reg, store, s, stamp(59), lambda _: None) == "acted"
    assert store.ledger("strategies", s.id)[-1]["targets"] == {"A": 1.0}


def test_the_newest_bar_reads_at_now_not_after_it():
    march = datetime(2024, 3, 1, tzinfo=UTC)
    late = {**MONTHS, march: (80.0, stamp(DAYS - 1) + timedelta(hours=6))}
    c = ctx(Reader(late), now=stamp(DAYS - 1) + timedelta(hours=1))
    assert c.aligned(SERIES["series"])[-1] == 40.0  # March is public only after now
