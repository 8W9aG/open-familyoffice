"""``fill: open``, ``overnight_news``, ``log_range`` and ``panel_forecast`` (#2092)."""

import math
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pytest

from open_familyoffice import backtests, strategies
from open_familyoffice.costs.costs import VENUES
from open_familyoffice.data.macro import gdelt
from open_familyoffice.evaluation import benchmarks, harness
from open_familyoffice.fields import RegistryError
from open_familyoffice.overnight import counts, opens, panel, reads
from open_familyoffice.rules import expr, spec
from open_familyoffice.rules.interpreter import Context, Short, interpret, value
from open_familyoffice.store.store import Bar
from open_familyoffice.units import (
    Dataset,
    Holding,
    Portfolio,
    Registry,
    Source,
    Strategy,
    Ticker,
    load,
)

NY = ZoneInfo("America/New_York")
DAY = timedelta(days=1)
YAHOO = "yahoo-finance"
NAMES = ("A", "B", "SPY")
PX = {t: Source(YAHOO, t) for t in NAMES}
EVERY = Source(gdelt.DATASET, gdelt.ALL)
PATH = Path("strategies/x.yaml")
SIZING = {"weights": "equal", "side": "long"}


def _registry(strategies_=None, portfolios=None, **changes):
    """Two stocks and SPY, with prices and news datasets."""
    datasets = {n: Dataset(n, "N", "d", "p", "u", "free", ("daily", "hourly"), "free", "raw")
                for n in (YAHOO, gdelt.DATASET)}  # fmt: skip
    tickers = {t: Ticker(t, t, "equities", "NYSE", True, "USD", (PX[t],)) for t in NAMES}
    tickers["A"] = replace(tickers["A"], **changes)
    return Registry(datasets, tickers, strategies_ or {}, portfolios or {})


def _strategy(**changes):
    """A strategy that holds A at the open."""
    rule = {"score": {"value": {"name": "one"}}, "sizing": SIZING}
    base = Strategy("s", "S", "d", "daily", "prelive", ("A",), (), {"one": 1}, rule=rule,
                    fill="open")  # fmt: skip
    return replace(base, **changes)


def _midnight(day):
    """Yahoo's stamp of a daily bar: midnight in New York, in UTC."""
    return datetime(day.year, day.month, day.day, tzinfo=NY).astimezone(UTC)


def _weekdays(first, count):
    """``count`` weekdays from ``first``."""
    out = []
    while len(out) < count:
        if first.weekday() < 5:
            out.append(first)
        first += DAY
    return out


def _lines(days, rows, seen="2025-06-01T00:00:00+00:00"):
    """Stored daily lines, back-filled in one pull."""
    return [{"time": _midnight(d).isoformat(), "seen_at": seen, "values": v}
            for d, v in zip(days, rows, strict=True)]  # fmt: skip


# The fill at the open


def test_the_open_is_half_past_nine_in_new_york_on_the_bar_s_date():
    assert opens.opening(datetime(2024, 1, 5, 5, tzinfo=UTC)) == datetime(
        2024, 1, 5, 14, 30, tzinfo=UTC
    )
    assert opens.opening(datetime(2024, 7, 5, 4, tzinfo=UTC)) == datetime(
        2024, 7, 5, 13, 30, tzinfo=UTC
    )


def test_bars_at_the_open_take_their_open_as_their_close():
    stamp = datetime(2024, 1, 5, 5, tzinfo=UTC)
    bars = [(stamp, {"Open": 9.0, "Close": 10.0, "Volume": 5.0}),
            (stamp + DAY, {"Close": 11.0, "Dividends": 1.0})]  # fmt: skip
    assert opens.priced(bars, "close") is bars
    assert opens.priced(bars, "open") == [
        (opens.opening(stamp), {"Open": 9.0, "Close": 9.0, "Volume": 5.0}),
        (opens.opening(stamp + DAY), {"Dividends": 1.0}),  # no open: the market carries the last
    ]


@pytest.mark.parametrize(("fields", "rule", "match"), [
    ({"fill": "noon"}, None, "fill"),
    ({"fill": "open", "horizon": "weekly"}, None, "strategies/x.yaml: fill: open needs horizon"),
    ({"fill": "open", "status": "live"}, None, "x.yaml: fill: open can't be live: the tick"),
    ({}, {"score": {"overnight_news": {}}}, "x.yaml: overnight_news is known at the open, so"),
])  # fmt: skip
def test_a_strategy_s_fill_is_checked(fields, rule, match):
    data = {"horizon": "daily", "status": "prelive", **fields}
    with pytest.raises(RegistryError, match=match):
        opens.parse(PATH, data, rule)


def test_a_strategy_fills_at_the_close_unless_it_says_open():
    data = {"horizon": "daily", "status": "prelive"}
    assert opens.parse(PATH, data, None) == "close"
    assert opens.parse(PATH, {**data, "status": "live", "horizon": "weekly"}, None) == "close"
    assert opens.parse(PATH, {**data, "fill": "open"}, {"score": {"overnight_news": {}}}) == "open"


def test_the_registry_reads_fill_and_checks_it(tmp_path):
    source = "sources:\n  - {dataset: p, symbol: A}\n"
    files = {
        "datasets/p": "name: N\ndescription: D\nprovider: P\nurl: https://example.com\n"
        "access: free\nfrequencies: [daily]\nsurvivorship: free\npublish: raw\n",
        "tickers/A": "name: A\nmarket: equities\nvenue: NYSE\nregulated: true\n"
        "currency: USD\n" + source,
        "strategies/s": "name: S\ndescription: D\nhorizon: daily\nstatus: prelive\n"
        "tickers: [A]\nfill: open\n",
    }
    for name, text in files.items():
        path = tmp_path / f"{name}.yaml"
        path.parent.mkdir(exist_ok=True)
        path.write_text(text)
    assert load(tmp_path).strategies["s"].fill == "open"
    ticker = tmp_path / "tickers/A.yaml"
    ticker.write_text(files["tickers/A"].replace("USD", "GBP"))
    with pytest.raises(RegistryError, match="strategies/s: fill: open needs"):
        load(tmp_path)


def test_fill_open_needs_new_york_tickers_and_no_portfolio():
    opens.check(_registry(), _strategy(benchmark="SPY"))
    opens.check(_registry(), _strategy(benchmark="cash"))
    for changes in ({"currency": "GBP"}, {"market": "crypto"}):
        with pytest.raises(RegistryError, match="strategies/s: fill: open needs .*, not A"):
            opens.check(_registry(**changes), _strategy())
        with pytest.raises(RegistryError, match="not A"):
            opens.check(_registry(**changes), _strategy(tickers=("B",), benchmark="A"))
        opens.check(_registry(**changes), _strategy(fill="close"))
    for name, held in (("s", True), ("other", False)):
        book = Portfolio("p", "P", "d", "prelive", (Holding("z", None), Holding(name, None)))
        registry = _registry(portfolios={"p": book})
        if held:
            with pytest.raises(RegistryError, match="portfolios/p: s fills at the open, and a"):
                opens.check(registry, _strategy())
            opens.check(registry, _strategy(fill="close"))
        else:
            opens.check(registry, _strategy())


def test_only_a_fill_at_the_open_changes_a_fingerprint():
    closed = _strategy(fill="close")
    assert backtests.fingerprint(_strategy()) != backtests.fingerprint(closed)


def test_a_run_at_the_open_earns_open_to_open_and_so_does_its_benchmark():
    days = _weekdays(date(2024, 3, 6), 5)  # over a weekend and the change to summer time
    rows = [
        {"Open": o, "High": 30.0, "Low": 5.0, "Close": c, "Volume": 1e9}
        for o, c in ((10.0, 20.0), (11.0, 7.0), (12.1, 25.0), (12.1, 6.0), (13.31, 9.0))
    ]
    rows[2]["Dividends"] = 0.5
    registry, records = _registry(), {PX[t]: _lines(days, rows) for t in NAMES}
    end = datetime(2025, 6, 2, tzinfo=UTC)
    settings = harness.Settings(VENUES["ibkr-us-stocks"], regime="uk")
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(harness, "prepared", lambda m, *_: m)
        m = harness.strategy_market(registry, records, _strategy(), end, settings)
        shut = harness.strategy_market(registry, records, _strategy(fill="close"), end, settings)
    assert m.fill == "open" and shut.fill == "close"
    assert m.times == [opens.opening(_midnight(d)) for d in days]
    assert shut.times == [_midnight(d) for d in days]
    assert list(m.closes["A"].values()) == [10.0, 11.0, 12.1, 12.1, 13.31]
    assert list(shut.closes["A"].values()) == [20.0, 7.0, 25.0, 6.0, 9.0]
    assert m.dividends["A"] == {m.times[2]: 0.5}  # ex before the open of its day
    assert harness._period(m, "A", m.times[1], m.times[2]) == pytest.approx(12.6 / 11 - 1)
    spy = benchmarks.aligned_market(registry, records, "SPY", m, end, settings)
    assert list(spy.closes["SPY"].items()) == list(m.closes["A"].items())
    assert spy.dividends["SPY"].keys() == {m.times[2]}
    assert spy.fill == "open"


def test_the_rule_at_the_open_reads_no_price_of_its_own_day():
    days = _weekdays(date(2024, 3, 4), 4)
    rows = [{"Open": 10.0 + i, "Close": 10.0 + i} for i in range(4)]
    registry, records = _registry(), {PX["A"]: _lines(days, rows)}
    seen = []

    def targets(data, now):
        """Keep the newest bar that each decision can read."""
        seen.append((now, data.ticker("A")[-1].time))
        return {}

    policy = harness.strategy_policy(registry, _strategy(), records, targets)
    for d in days[1:]:
        policy(opens.opening(_midnight(d)), {})
    assert seen == [(opens.opening(_midnight(b)), _midnight(a).isoformat())
                    for a, b in zip(days, days[1:], strict=False)]  # fmt: skip


# The counts


def test_a_surprise_needs_a_count_and_a_mean_at_the_floor():
    assert counts.surprise(3.0, 1.0) == pytest.approx(math.log(4 / 2))
    assert counts.surprise(None, 1.0) is None
    assert counts.surprise(3.0, None) is None
    assert counts.surprise(3.0, 0.99) is None
    assert counts.mean_before([1.0, None, 3.0], least=2) == 2.0
    assert counts.mean_before([1.0, None, 3.0], least=3) is None


# The inputs


def _night_bars(days, per_night, skip=()):
    """The served batches of each night, and A's one bar a night with its mentions."""
    served, news = [], []
    for i, (a, b) in enumerate(zip(days, days[1:], strict=False)):
        start = datetime(a.year, a.month, a.day, 16, tzinfo=NY).astimezone(UTC)
        stop = opens.opening(_midnight(b))
        at = start + counts.BATCH
        while at <= stop and i not in skip:
            served.append(Bar(at.isoformat(), {"articles": 1.0}))
            at += counts.BATCH
        news.append(Bar(stop.isoformat(), {"mentions": per_night[i]}))
    return served, news


def _normal(days, i, mentions):
    """A night's count per 96 batches."""
    start = datetime(days[i].year, days[i].month, days[i].day, 16, tzinfo=NY)
    batches = (opens.opening(_midnight(days[i + 1])) - start) / counts.BATCH
    return 96 * mentions / batches


def _context(days, served, news, now, history=None, count=None):
    """A reading of A with the bars of the days before ``now``."""
    shown = [d for d in days if _midnight(d) + DAY <= now][: count or len(days)]
    prices = [Bar(_midnight(d).isoformat(), {"Close": 10.0}) for d in shown]
    by = now.timestamp()
    keep = [[b for b in bars if datetime.fromisoformat(b.time).timestamp() <= by]
            for bars in (served, news)]  # fmt: skip
    data = strategies.Data(_registry(), {PX["A"]: prices, EVERY: keep[0],
                                         Source(gdelt.DATASET, "A"): keep[1]})  # fmt: skip
    return Context(data, ("A",), {}, "A", now, history={} if history is None else history)


def test_overnight_news_is_the_night_s_count_against_the_nights_before():
    days = _weekdays(date(2024, 2, 1), 60)
    mentions = [20.0 + i % 3 for i in range(59)]
    mentions[-1] = 200.0
    served, news = _night_bars(days, mentions)
    now = opens.opening(_midnight(days[-1]))
    ctx = _context(days, served, news, now)
    out = reads.read(ctx, "overnight_news")
    scaled = [_normal(days, i, m) for i, m in enumerate(mentions)]
    # 59 nights, and the first 40 fill the trailing mean.
    assert len(out) == 59 - counts.LEAST
    assert out == pytest.approx(counts.abnormal(scaled)[counts.LEAST :])
    assert out[-1] > 1.5  # the newest bar's night ends at this open
    assert value({"overnight_news": {}}, ctx) == out[-1]
    assert value({"overnight_news": None}, ctx, 1) == out[-2]
    with pytest.raises(Short):
        value({"overnight_news": {}}, ctx, len(out))


def test_a_night_that_gdelt_missed_and_a_thin_ticker_read_as_normal():
    days = _weekdays(date(2024, 2, 1), 60)
    now = opens.opening(_midnight(days[-1]))
    served, news = _night_bars(days, [20.0] * 58 + [200.0], skip=(58,))
    assert reads.on_bars(_context(days, served, news, now))[-1] == 0.0
    served, news = _night_bars(days, [0.1] * 58 + [200.0])
    assert reads.on_bars(_context(days, served, news, now))[-1] == 0.0


def test_overnight_news_has_no_value_before_the_open_or_with_no_data():
    days = _weekdays(date(2024, 2, 1), 60)
    served, news = _night_bars(days, [20.0] * 59)
    now = opens.opening(_midnight(days[-1]))
    assert reads.on_bars(_context(days, served, news, now)) != []
    assert reads.on_bars(_context(days, served, news, now - timedelta(seconds=1))) == []
    assert reads.on_bars(_context(days, [], news, now)) == []
    assert reads.on_bars(_context(days[-1:], served, news, now)) == []  # no price yet
    ctx = _context(days, served, news, now)
    ctx.now = None
    assert reads.on_bars(ctx) == []
    same = _context(days, served, news, _midnight(days[-1]) + DAY)  # its bar is in, at midnight
    assert reads.on_bars(same) == []
    # A reading on the newest bar's own day has no finished night after it.
    late = _context(days, served, news, now)
    late.data.series[PX["A"]].append(Bar(now.isoformat(), {"Close": 10.0}))
    assert reads.on_bars(late) == []


def test_the_nights_grow_with_the_feed_and_match_a_fresh_reading():
    days = _weekdays(date(2024, 2, 1), 70)
    mentions = [20.0 + (7 * i) % 11 for i in range(69)]
    served, news = _night_bars(days, mentions, skip=(45,))
    series = {PX["A"]: [], EVERY: [], Source(gdelt.DATASET, "A"): []}
    data, history = strategies.Data(_registry(), series), {}
    for n in range(40, 70):
        now = opens.opening(_midnight(days[n]))
        fresh = _context(days, served, news, now)
        for src, bars in series.items():
            bars.extend(fresh.data.series[src][len(bars) :])
        grown = reads.on_bars(Context(data, ("A",), {}, "A", now, history=history))
        assert grown == pytest.approx(reads.on_bars(fresh))
    kept = history[("nights", "A")]
    assert len(kept.counts) == 69 and kept.counts[45] is None
    # A rebuilt price list starts the work again.
    series[PX["A"]] = list(series[PX["A"]])
    reads.on_bars(Context(strategies.Data(_registry(), series), ("A",), {}, "A", now,
                          history=history))  # fmt: skip
    assert history[("nights", "A")] is not kept


def test_a_halted_ticker_s_newest_night_runs_on_to_today():
    days = _weekdays(date(2024, 2, 1), 60)
    served, news = _night_bars(days, [20.0] * 59)
    whole = [Bar((opens.opening(_midnight(days[0])) + counts.BATCH * i).isoformat(), {})
             for i in range(96 * 90)]  # fmt: skip
    history = {}
    first = _context(days, whole, news, opens.opening(_midnight(days[-2])), history, 55)
    out = list(reads.on_bars(first))
    again = _context(days, whole, news, opens.opening(_midnight(days[-1])), history, 55)
    again.data.series[PX["A"]] = first.data.series[PX["A"]]  # no new bar, so the same list
    after = reads.on_bars(again)
    fresh = reads.on_bars(_context(days, whole, news, again.now, None, 55))
    assert len(after) == len(out) and after == pytest.approx(fresh)
    assert after[:-1] == out[:-1] and after[-1] != out[-1]


def test_log_range_is_the_log_of_parkinson_s_variance():
    bars = [Bar("2024-01-02T05:00:00+00:00", {"Close": 1.0, "High": 11.0, "Low": 10.0}),
            Bar("2024-01-03T05:00:00+00:00", {"High": 11.0, "Low": 10.0}),
            Bar("2024-01-04T05:00:00+00:00", {"Close": 1.0, "High": 10.0, "Low": 10.0}),
            Bar("2024-01-05T05:00:00+00:00", {"Close": 1.0})]  # fmt: skip
    ctx = Context(strategies.Data(_registry(), {PX["A"]: bars}), ("A",), {}, "A")
    out = reads.read(ctx, "log_range")
    assert out[0] == pytest.approx(math.log(math.log(1.1) ** 2 / (4 * math.log(2))))
    assert len(out) == 3 and math.isnan(out[1]) and math.isnan(out[2])
    assert value({"exp": {"of": {"log_range": {}}}}, ctx, 2) == pytest.approx(math.exp(out[0]))


def test_each_ticker_keeps_its_own_log_ranges_across_readings():
    bars = {t: [Bar("2024-01-02T05:00:00+00:00", {"Close": 1.0, "High": 11.0, "Low": 10.0})]
            for t in ("A", "B")}  # fmt: skip
    ctx = Context(strategies.Data(_registry(), {PX[t]: bars[t] for t in bars}), ("A", "B"), {}, "A")
    first = reads.read(ctx, "log_range")
    reads.read(replace(ctx, ticker="B"), "log_range")
    assert reads.read(ctx, "log_range") is first  # B's reading didn't make A start again


def test_log_hold_adds_the_squared_gap_to_the_next_open():
    var = math.log(1.1) ** 2 / (4 * math.log(2))
    bars = [Bar("2024-01-02T05:00:00+00:00", {"Close": 100.0, "High": 11.0, "Low": 10.0}),
            Bar("2024-01-03T05:00:00+00:00", {"Open": 1.0}),  # no close: not a bar of price
            Bar("2024-01-04T05:00:00+00:00", {"Close": 99.0, "High": 11.0, "Low": 10.0,
                                              "Open": 102.0}),
            Bar("2024-01-05T05:00:00+00:00", {"Close": 99.0, "High": 11.0, "Low": 10.0,
                                              "Open": 98.0, "Dividends": 1.0}),
            Bar("2024-01-08T05:00:00+00:00", {"Close": 99.0, "High": 11.0, "Low": 10.0}),
            Bar("2024-01-09T05:00:00+00:00", {"Close": 99.0, "High": 11.0,
                                              "Low": 10.0})]  # fmt: skip
    ctx = Context(strategies.Data(_registry(), {PX["A"]: bars}), ("A",), {}, "A")
    out = reads.read(ctx, "log_hold")
    assert out[0] == pytest.approx(math.log(var + math.log(1.02) ** 2))
    assert out[1] == pytest.approx(math.log(var))  # the dividend is added back to the open
    assert len(out) == 5 and math.isnan(out[2]) and math.isnan(out[3]) and math.isnan(out[4])
    assert value({"log_hold": {}}, ctx, 4) == out[0]


def test_log_hold_works_out_the_newest_value_again_when_the_next_bar_comes():
    def bar(day, open_):
        return Bar(f"2024-01-{day:02d}T05:00:00+00:00",
                   {"Close": 100.0, "High": 11.0, "Low": 10.0, "Open": open_})  # fmt: skip

    bars = [bar(2, 100.0), bar(3, 101.0)]
    data, history = strategies.Data(_registry(), {PX["A"]: bars}), {}
    ctx = Context(data, ("A",), {}, "A", history=history)
    first = reads.read(ctx, "log_hold")
    assert len(first) == 2 and math.isnan(first[1])
    bars.append(bar(4, 99.0))
    after = reads.read(ctx, "log_hold")
    fresh = reads.read(replace(ctx, history={}), "log_hold")
    assert after is first and after[:2] == fresh[:2] and math.isnan(after[2])
    assert after[1] == pytest.approx(reads.hold(math.log(math.log(1.1) ** 2 / (4 * math.log(2))),
                                                100.0, 99.0))  # fmt: skip


def test_hold_needs_positive_prices_and_shares_the_log_range_track():
    low = math.log(0.0001)
    assert reads.hold(low, 0.5, 0.5) == pytest.approx(low)  # a price under 1 is a price
    assert math.isnan(reads.hold(low, 0.0, 1.0)) and math.isnan(reads.hold(low, 1.0, 0.0))
    bars = [Bar(f"2024-01-0{d}T05:00:00+00:00", {"Close": 1.0, "High": 1.1, "Low": 1.0,
                                                 "Open": 1.0}) for d in (2, 3)]  # fmt: skip
    ctx = Context(strategies.Data(_registry(), {PX["A"]: bars}), ("A",), {}, "A", history={})
    ranges = reads.read(ctx, "log_range")
    reads.read(ctx, "log_hold")
    assert ctx.history[("A", "log_hold")][0] is ranges  # log_hold reads the same track


def test_a_rule_that_reads_overnight_news_reads_the_gdelt_series_once():
    rule = {"score": {"overnight_news": {}}, "sizing": SIZING}
    s = _strategy(tickers=("A", "B"), rule=rule)
    wanted = [Source(gdelt.DATASET, t) for t in ("A", "B", gdelt.ALL)]
    assert strategies.filed(_registry(), s) == wanted
    both = {**rule, "when": {"emotion": {"name": "fear"}}}
    assert strategies.filed(_registry(), replace(s, rule=both)) == wanted


# The pooled forecast

PARAMETERS = {"day": 20240201, "least": 30, "step": 5, "one": 1}
NODE = {"panel_forecast": {"y": {"log_range": {}}, "x": [{"log_range": {}}], "from": "day",
                           "least": "least", "step": "step"}}  # fmt: skip


def _ranges(days, logs):
    """Bars whose range gives each log variance."""
    return [
        Bar(
            _midnight(d).isoformat(),
            {"Close": 1.0, "Low": 1.0, "High": math.exp(math.sqrt(math.exp(x) * 4 * math.log(2)))},
        )
        for d, x in zip(days, logs, strict=True)
    ]


def _panel(seed=0, count=80):
    """A's and B's log variances on weekdays from 25 January 2024. B lists 20 days later."""
    rng = np.random.default_rng(seed)
    days = _weekdays(date(2024, 1, 25), count)
    logs = {"A": rng.normal(-9, 0.5, count), "B": rng.normal(-8, 0.5, count)}
    return days, logs


def _at(days, logs, n, history=None, node=NODE, ticker="A"):
    """The forecast after ``n`` days."""
    series = {PX[t]: _ranges(days[s:n], logs[t][s:n]) for t, s in (("A", 0), ("B", 20))}
    data = strategies.Data(_registry(), series)
    now = opens.opening(_midnight(days[n - 1] + DAY))
    ctx = Context(data, ("A", "B"), PARAMETERS, ticker, now,
                  history={} if history is None else history)  # fmt: skip
    return value(node, ctx)


def _expected(logs, n, fitted, ticker="A"):
    """The forecast by hand: 5 of A's days are before the first day, and B's start at 20."""
    pairs = [(logs[t][i], logs[t][i + 1]) for t, start in (("A", 5), ("B", 20))
             for i in range(start, 5 + fitted - 1)]  # fmt: skip
    x, y = np.array(pairs).T
    slope, intercept = np.polyfit(x, y, 1)
    return intercept + slope * logs[ticker][n - 1]


def test_a_panel_forecast_pools_the_tickers_and_refits_each_step():
    days, logs = _panel()
    with pytest.raises(Short):  # 29 days since the first one
        _at(days, logs, 34)
    for n, fitted in ((35, 30), (39, 30), (40, 35), (44, 35), (45, 40)):
        for ticker in ("A", "B"):
            found = _at(days, logs, n, ticker=ticker)
            assert found == pytest.approx(_expected(logs, n, fitted, ticker))


def test_a_panel_forecast_reads_no_later_day():
    days, logs = _panel()
    changed = {t: np.concatenate([x[:40], x[40:] + 3]) for t, x in logs.items()}
    assert _at(days, logs, 40) == _at(days, changed, 40)


def test_two_panel_forecasts_in_one_rule_keep_their_own_fits():
    days, logs = _panel()
    lagged = {
        "panel_forecast": {
            **NODE["panel_forecast"],
            "x": [{"lag": {"of": {"log_range": {}}, "bars": "one"}}],
        }
    }
    both = {"difference": {"a": NODE, "b": lagged}}
    apart = _at(days, logs, 50) - _at(days, logs, 50, node=lagged)
    assert apart != 0 and _at(days, logs, 50, node=both) == pytest.approx(apart)
    later = {"panel_forecast": {**NODE["panel_forecast"], "least": "more"}}
    with pytest.MonkeyPatch.context() as mp:  # the same inputs, but a later first fit
        mp.setitem(PARAMETERS, "more", 33)
        apart = _at(days, logs, 41) - _at(days, logs, 41, node=later)
        both = {"difference": {"a": NODE, "b": later}}
        assert apart != 0 and _at(days, logs, 41, node=both) == pytest.approx(apart)


def test_a_growing_feed_gives_the_same_forecasts_as_a_fresh_one():
    days, logs = _panel()
    series = {PX["A"]: [], PX["B"]: []}
    data, history, fits = strategies.Data(_registry(), series), {}, 0
    real = panel._fit
    with pytest.MonkeyPatch.context() as mp:

        def counted(*args):
            """Count the fits."""
            nonlocal fits
            fits += 1
            return real(*args)

        mp.setattr(panel, "_fit", counted)
        for n in range(35, 60):
            for t, start in (("A", 0), ("B", 20)):
                bars = _ranges(days[start:n], logs[t][start:n])
                series[PX[t]].extend(bars[len(series[PX[t]]) :])
            now = opens.opening(_midnight(days[n - 1] + DAY))
            ctx = Context(data, ("A", "B"), PARAMETERS, "A", now, history=history)
            found = [value(NODE, replace(ctx, ticker=t)) for t in ("A", "B")]
            mine, fits = fits, 0
            assert mine == (1 if (n - 35) % 5 == 0 else 0)
            assert found == pytest.approx([_at(days, logs, n, ticker=t) for t in ("A", "B")])
            fits = 0


def test_a_log_hold_panel_fits_the_same_whenever_the_run_starts():
    days, logs = _panel()
    rng = np.random.default_rng(1)
    gaps = {t: rng.normal(0, 0.01, len(days)) for t in logs}
    node = {"panel_forecast": {**NODE["panel_forecast"], "y": {"log_hold": {}}}}

    def bars(t, start, n):
        """The ticker's bars, each with an open that gaps from the close before."""
        out = _ranges(days[start:n], logs[t][start:n])
        return [Bar(b.time, {**b.values, "Open": math.exp(gaps[t][start + i])})
                for i, b in enumerate(out)]  # fmt: skip

    def fresh(n, ticker):
        """The forecast of a run that starts at day n."""
        series = {PX[t]: bars(t, s, n) for t, s in (("A", 0), ("B", 20))}
        data = strategies.Data(_registry(), series)
        now = opens.opening(_midnight(days[n - 1] + DAY))
        return value(node, Context(data, ("A", "B"), PARAMETERS, ticker, now, history={}))

    series = {PX["A"]: [], PX["B"]: []}
    data, history = strategies.Data(_registry(), series), {}
    for n in range(35, 52):
        for t, start in (("A", 0), ("B", 20)):
            series[PX[t]].extend(bars(t, start, n)[len(series[PX[t]]) :])
        now = opens.opening(_midnight(days[n - 1] + DAY))
        ctx = Context(data, ("A", "B"), PARAMETERS, "A", now, history=history)
        found = [value(node, replace(ctx, ticker=t)) for t in ("A", "B")]
        assert found == pytest.approx([fresh(n, t) for t in ("A", "B")])


def test_a_sample_with_no_value_is_left_out_and_a_forecast_with_none_is_short():
    days, logs = _panel()
    gap = {t: x.copy() for t, x in logs.items()}
    gap["A"][10] = -math.inf  # no range on that day: two samples have no value
    pairs = [(logs[t][i], logs[t][i + 1]) for t, start in (("A", 5), ("B", 20))
             for i in range(start, 34) if t == "B" or i not in (9, 10)]  # fmt: skip
    slope, intercept = np.polyfit(*np.array(pairs).T, 1)
    assert _at(days, gap, 35) == pytest.approx(intercept + slope * logs["A"][34])
    gap["A"][34] = -math.inf
    with pytest.raises(Short):
        _at(days, gap, 35)
    # A mean over 25 days needs the bars before the first day: they are read, not fitted.
    node = {
        "panel_forecast": {
            **NODE["panel_forecast"],
            "x": [{"mean": {"of": {"log_range": {}}, "window": "least"}}],
        }
    }
    with pytest.raises(Short):  # 5 samples of A at most have 30 bars, and B has none
        _at(days, logs, 31, node=node)
    assert math.isfinite(_at(days, logs, 45, node=node))


def test_too_few_samples_give_no_forecast():
    days, logs = _panel()
    few = {"A": np.full(80, -math.inf), "B": logs["B"]}
    with pytest.raises(Short):  # B's samples end at the last fitted day: 2 of them
        _at(days, {"A": few["A"], "B": np.concatenate([np.full(32, -math.inf), few["B"][32:]])},
            35, ticker="B")  # fmt: skip
    found = _at(days, {"A": few["A"], "B": np.concatenate([np.full(31, -math.inf),
                few["B"][31:]])}, 35, ticker="B")  # fmt: skip
    assert math.isfinite(found)  # 3 samples fit 2 numbers


def test_a_panel_forecast_is_read_now_only_and_its_numbers_are_checked():
    days, logs = _panel()
    with pytest.raises(ValueError, match="^panel_forecast is read at the newest bar only"):
        _at(days, logs, 60, node={"lag": {"of": NODE, "bars": "one"}})
    rule = {"score": NODE, "sizing": SIZING}
    assert spec.check(rule, PARAMETERS) == rule
    for name, bad, match in (
        ("day", 20241301, r"rule.score.panel_forecast.from: give a day as YYYYMMDD"),
        ("least", 0, r"rule.score.panel_forecast.least: a whole number, at least 1"),
        ("step", 1.5, r"rule.score.panel_forecast.step: a whole number, at least 1"),
    ):
        with pytest.raises(spec.SpecError, match=match):
            spec.check(rule, {**PARAMETERS, name: bad})
    spec.check(rule, {**PARAMETERS, "least": 1, "step": 1})


def test_a_rule_shrinks_each_share_by_its_forecast_variance():
    days, logs = _panel()
    parameters = {**PARAMETERS, "full": math.exp(-8.5), "gross": 1.5}
    rule = spec.check(expr.compile_rule({
        "score": "$one",
        "scale": "ratio($full, exp(panel_forecast(log_range, [log_range], day, least, step)))",
        "sizing": {**SIZING, "gross": "gross"}}), parameters)  # fmt: skip
    series = {PX[t]: _ranges(days[s:60], logs[t][s:60]) for t, s in (("A", 0), ("B", 20))}
    now = opens.opening(_midnight(days[59] + DAY))
    held = interpret(rule, ("A", "B"), parameters)(strategies.Data(_registry(), series), now)
    for t in ("A", "B"):
        variance = math.exp(_expected(logs, 60, 55, t))
        assert held[t] == pytest.approx(0.75 * min(1.0, parameters["full"] / variance))
