"""An hourly Yahoo bar is visible at its close, not a day after its start (#1229)."""

# Reads data: units

import sys
import types
from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

import pandas as pd
import pytest

from open_familyoffice import units
from open_familyoffice.data.markets import fetchers
from open_familyoffice.evaluation.harness import strategy_policy
from open_familyoffice.rules.feed import basis
from open_familyoffice.schedule import DAILY, HOURLY
from open_familyoffice.strategies import _ticker_delays, targets_for

NY = ZoneInfo("America/New_York")
DAYS = [datetime(2026, 3, d, tzinfo=NY) for d in (2, 3, 4, 5, 6)]  # Monday to Friday
STARTS = [(9, 30), (10, 30), (11, 30), (12, 30), (13, 30), (14, 30), (15, 30)]
LATER = "2026-04-01T00:00:00+00:00"  # a back-fill: every line was pulled weeks later


def _hourly(close_of):
    """SPY's back-filled hourly bars over the week, with ``close_of(day, hour)`` as Close."""
    lines = []
    for i, day in enumerate(DAYS):
        for h, m in STARTS:
            t = day.replace(hour=h, minute=m).astimezone(UTC)
            lines.append({"time": t.isoformat(), "values": {"Close": close_of(i, h)},
                          "seen_at": LATER})  # fmt: skip
    return lines


def _ny(day, hour, minute=30):
    return DAYS[day].replace(hour=hour, minute=minute)


def test_hourly_yahoo_bars_have_a_one_hour_delay_and_daily_bars_keep_theirs():
    assert fetchers.backfill(HOURLY)["yahoo-finance"] == timedelta(hours=1)
    assert fetchers.backfill(DAILY) == fetchers.BACKFILL
    assert fetchers.backfill(DAILY)["yahoo-finance"] == timedelta(days=1)
    # A dataset with no hourly entry keeps its daily delay, which can't look ahead.
    assert fetchers.backfill(HOURLY)["french-library"] == fetchers.BACKFILL["french-library"]


def test_no_hourly_bar_is_visible_before_its_close():
    lines, delay = _hourly(lambda i, h: 100.0 + i + h / 100), fetchers.backfill(HOURLY)
    for day in range(len(DAYS)):
        for h, _ in STARTS:
            start = _ny(day, h).astimezone(UTC)
            before = [b.time for b in basis(lines, start + timedelta(minutes=59),
                                            delay["yahoo-finance"])]  # fmt: skip
            at_close = [b.time for b in basis(lines, start + timedelta(hours=1),
                                              delay["yahoo-finance"])]  # fmt: skip
            assert start.isoformat() not in before
            assert at_close[-1] == start.isoformat()


def test_a_rule_at_1430_new_york_reads_that_days_1030_bar():
    registry = units.load()
    strategy = registry.strategies["spy-intraday-momentum"]
    spy = registry.tickers["SPY"].sources[0]
    seen = {}

    def targets(data, now):
        seen[now] = data.ticker("SPY")
        return {}

    records = {spy: _hourly(lambda i, h: 100.0 + i + h / 100)}
    now = _ny(3, 14).astimezone(UTC)  # Thursday 14:30 New York
    strategy_policy(registry, strategy, records, targets)(now, {})
    times = [b.time for b in seen[now]]
    assert _ny(3, 10).astimezone(UTC).isoformat() in times
    assert times[-1] == _ny(3, 13).astimezone(UTC).isoformat()  # closed at 14:30
    assert seen[now][-1].values["Close"] == 100.0 + 3 + 13 / 100


def test_the_registered_rule_acts_on_the_1430_bar_and_reads_the_bars_closed_by_then():
    """The rule acts at 14:30, so its lag of 5 bars reads the day before's last bar (#1235)."""
    registry = units.load()
    strategy = registry.strategies["spy-intraday-momentum"]
    spy = registry.tickers["SPY"].sources[0]

    def close(i, h):
        if h == 15:  # the last bar: down on Tuesday, up on Wednesday
            return {1: 90.0, 2: 110.0}.get(i, 100.0)
        return 100.0

    policy = strategy_policy(registry, strategy, {spy: _hourly(close)}, targets_for(strategy))
    # At 14:30 on Thursday the clock reads 14.5, and Wednesday's last bar rose: long.
    assert policy(_ny(3, 14).astimezone(UTC), {})["SPY"] > 0
    assert policy(_ny(2, 14).astimezone(UTC), {})["SPY"] < 0
    # At 15:30 the clock reads 15.5, out of the gate, so the rule holds nothing.
    assert policy(_ny(3, 15).astimezone(UTC), {}) == {}


def test_the_yahoo_pull_leaves_out_the_hourly_bar_that_is_still_open(monkeypatch):
    class Ticker:
        def __init__(self, symbol):
            pass

        def history(self, **kwargs):
            index = pd.DatetimeIndex(["2026-03-05 13:30", "2026-03-05 14:30"], tz=NY)
            return pd.DataFrame({"Close": [1.0, 2.0]}, index=index)

    monkeypatch.setitem(sys.modules, "yfinance", types.SimpleNamespace(Ticker=Ticker))
    # At 15:29 New York the 14:30 bar is still open. At 15:30 it has closed.
    open_at, closed_at = _ny(3, 15, 29).astimezone(UTC), _ny(3, 15).astimezone(UTC)
    assert [b.values["Close"] for b in fetchers.yahoo("SPY", HOURLY, None, open_at)] == [1.0]
    assert [b.values["Close"] for b in fetchers.yahoo("SPY", HOURLY, None, closed_at)] == [1, 2]
    # A daily pull keeps every bar, as it did before #1229.
    assert len(fetchers.yahoo("SPY", DAILY, None, open_at)) == 2
    # With no time given, the pull reads the clock: both bars closed long ago.
    assert len(fetchers.yahoo("SPY", HOURLY, None)) == 2


def test_each_ticker_takes_the_delay_of_the_bars_its_strategy_reads():
    registry = units.load()
    strategies = registry.strategies
    hourly, daily = strategies["spy-intraday-momentum"], strategies["treasury-month-end-tlt"]
    assert daily.horizon != HOURLY and daily.tickers == ("TLT",)
    got = _ticker_delays(registry, [hourly, daily])
    assert got == {"SPY": timedelta(hours=1), "TLT": timedelta(days=1)}


class _Stop(Exception):
    """Ends a run once a spy has seen what it needs."""


def test_the_quality_checks_read_an_hourly_strategy_s_bars_at_their_close(monkeypatch):
    from open_familyoffice.store import quality

    registry = units.load()
    spy = registry.tickers["SPY"].sources[0]
    seen = []

    def consistent(_records, _at, delay):
        seen.append(delay)
        raise _Stop

    monkeypatch.setattr(quality, "consistent", consistent)
    for horizon, delay in ((HOURLY, timedelta(hours=1)), (DAILY, timedelta(days=1))):
        with pytest.raises(_Stop):
            quality.checks(registry, {spy: []}, {"SPY": spy}, _ny(3, 15), horizon)
        assert seen[-1] == delay


def test_the_quality_checks_leave_out_a_close_at_or_below_zero(monkeypatch):
    from open_familyoffice.store import quality

    registry = units.load()
    spy = registry.tickers["SPY"].sources[0]
    lines = _hourly(lambda i, h: 0.0 if (i, h) == (1, 10) else 100.0 + i)
    seen = []

    def report(_times, closes, *_a):
        seen.append(closes)
        raise _Stop

    monkeypatch.setattr(quality, "_quality", report)
    with pytest.raises(_Stop):
        quality.checks(registry, {spy: lines}, {"SPY": spy}, _ny(4, 16), HOURLY)
    assert 0.0 not in seen[0] and len(seen[0]) == len(lines) - 1


def test_the_competitor_of_an_hourly_strategy_is_read_at_hourly_bars(monkeypatch):
    from open_familyoffice.evaluation import benchmarks

    registry = units.load()
    strategy = registry.strategies["spy-intraday-momentum-confirm"]
    assert benchmarks.competitor(registry, strategy) == "SPY" != strategy.benchmark
    seen = []
    monkeypatch.setattr(benchmarks, "_single_run", lambda *a: seen.append(a[-1]))
    assert benchmarks.competitor_run(registry, {}, strategy, None, None, None, None) is None
    assert seen == [HOURLY]


def test_the_harness_market_keeps_each_ticker_s_currency(monkeypatch):
    from open_familyoffice.evaluation import harness
    from tests.test_harness import AT, FREE, _registry, _walk

    reg, s = _registry(["AAA"])
    seen = {}

    def simulate(m, *_a, **_k):
        seen.update(m.dividend_sources)
        raise _Stop

    monkeypatch.setattr(harness, "simulate", simulate)
    with pytest.raises(_Stop):
        harness.evaluate(reg, {units.Source("prices", "AAA"): _walk(30, seed=1)}, s,
                         lambda _d, _n: {}, AT, harness.Settings(FREE))  # fmt: skip
    assert seen == {"AAA": "US"}  # a USD ticker with no dividend_source


def test_a_climb_charges_each_run_the_net_dividends(monkeypatch):
    from dataclasses import replace

    from open_familyoffice import climb
    from tests.test_harness import AT, FREE
    from tests.test_portfolios import TARGETS, _world

    reg, _p, records = _world()
    net = {"AAA": {}, "BBB": {}}
    seen = []
    monkeypatch.setattr(climb.portfolios, "withheld", lambda m, *_a: replace(m, dividends=net))
    monkeypatch.setattr(climb, "simulate", lambda m, *_a, **_k: seen.append(m.dividends))
    climb.alone_runs(reg, records, ["a", "b"], TARGETS, AT, climb.Settings(FREE))
    assert seen and all(d is net for d in seen)
