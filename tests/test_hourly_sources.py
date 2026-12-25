"""A ticker's hourly source: what an hourly strategy reads in its place (#1360)."""

# Reads data: units

import re
from dataclasses import replace
from datetime import UTC, datetime, timedelta

from open_familyoffice import backtests, tick, tick_reads
from open_familyoffice.schedule import DAILY, HOURLY
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import REGISTRY, Source, load
from scripts import backtest
from tests.test_units import DATASET, TICKER, _write, root  # noqa: F401  (a fixture)

FIRST, LONG = Source("prices", "AAA"), Source("bars", "AAA.H")
START = datetime(2026, 1, 5, 14, 30, tzinfo=UTC)


def _hourly_source(folder):
    """Give AAA an hourly source, in a dataset of hourly bars only."""
    _write(folder, "datasets", "bars", DATASET.replace("[daily, hourly]", "[hourly]"))
    _write(folder, "tickers", "AAA",
           TICKER.format(symbol="AAA") + "hourly:\n  dataset: bars\n  symbol: AAA.H\n")  # fmt: skip


def _horizon(folder, strategy, status, horizon):
    path = folder / "strategies" / f"{strategy}.yaml"
    text = re.sub(r"(?m)^status: .*$", f"status: {status}", path.read_text())
    path.write_text(re.sub(r"(?m)^horizon: .*$", f"horizon: {horizon}", text))


def test_the_tick_pulls_the_hourly_source_for_an_hourly_strategy_only(root):  # noqa: F811
    _hourly_source(root)
    _horizon(root, "hold-a", "prelive", "hourly")
    _horizon(root, "pair", "live", "daily")
    needs = tick.needs(load(root))
    assert needs[LONG, HOURLY] == "hourly"
    assert (LONG, DAILY) not in needs
    assert needs[FIRST, DAILY] == "daily"
    _horizon(root, "hold-a", "prelive", "daily")
    assert all(s != LONG for s, _ in tick.needs(load(root)))


def test_the_live_reads_take_each_horizons_source(root, tmp_path):  # noqa: F811
    _hourly_source(root)
    registry = load(root)
    store = Store(tmp_path / "store")
    seen = START + timedelta(hours=1)  # each bar seen at its close
    store.record(LONG, [Bar(START.isoformat(), {"Close": 7.0})], seen, HOURLY)
    store.record(FIRST, [Bar(START.isoformat(), {"Close": 1.0})], seen, HOURLY)
    day = datetime(2026, 1, 2, 5, tzinfo=UTC)
    store.record(FIRST, [Bar(day.isoformat(), {"Close": 3.0})], seen, DAILY)
    later = START + timedelta(hours=2)
    assert tick_reads.fills(registry, store, ["AAA"], later, HOURLY) == {"AAA": 7.0}
    assert tick_reads.fills(registry, store, ["AAA"], later, DAILY) == {"AAA": 3.0}
    assert tick_reads.portfolio_closes(registry, store, ["AAA"], later, HOURLY) == {"AAA": [7.0]}
    assert tick_reads.portfolio_closes(registry, store, ["AAA"], later, DAILY) == {"AAA": [3.0]}
    hourly = replace(registry.strategies["hold-a"], horizon="hourly")
    assert tick_reads.newest_bar(registry, store, hourly, later) == START
    # With no hourly bars, the fallback reads the daily bars of the first source.
    empty = Store(tmp_path / "daily-only")
    empty.record(FIRST, [Bar(day.isoformat(), {"Close": 3.0})], seen, DAILY)
    assert tick_reads.fills(registry, empty, ["AAA"], later, HOURLY, fallback=True) == {"AAA": 3.0}
    assert tick_reads.portfolio_closes(registry, empty, ["AAA"], later, HOURLY) == {"AAA": [3.0]}


def test_an_hourly_strategys_record_hashes_its_tickers_hourly_sources():
    registry = load(REGISTRY)
    hourly = registry.strategies["spy-intraday-momentum"]
    daily = replace(hourly, horizon="daily")  # the same tickers, read as daily bars
    spy = registry.tickers["SPY"]
    assert spy.hourly is not None
    moved = replace(spy, hourly=Source("other", "SPY"))
    other = replace(registry, tickers={**registry.tickers, "SPY": moved})
    none = replace(registry, tickers={**registry.tickers, "SPY": replace(spy, hourly=None)})
    hashes = [backtests.context_fingerprint(r, hourly) for r in (registry, other, none)]
    assert len(set(hashes)) == 3
    assert len({backtests.context_fingerprint(r, daily) for r in (registry, other, none)}) == 1


def test_missing_tickers_looks_for_an_hourly_strategys_hourly_source(root):  # noqa: F811
    _hourly_source(root)
    registry = load(root)
    unit = registry.strategies["hold-a"]
    hourly = replace(unit, horizon="hourly")
    bars = [{"time": START.isoformat()}]
    assert backtest.missing_tickers(registry, hourly, {FIRST: bars}) == ["AAA"]
    assert backtest.missing_tickers(registry, hourly, {LONG: bars}) == []
    assert backtest.missing_tickers(registry, unit, {LONG: bars}) == ["AAA"]
