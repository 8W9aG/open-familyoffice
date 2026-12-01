"""Moving the hourly bars that the tick wrote into daily series before #840 (#891)."""

import importlib.util
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

from open_familyoffice import migrations
from open_familyoffice.store import Bar, Store
from open_familyoffice.units import Registry, Source
from tests.test_harness import _registry

NOW = datetime(2026, 11, 30, tzinfo=UTC)
AAA = Source("prices", "AAA")
WINTER = "2026-01-05T05:00:00+00:00"  # 00:00 in New York, in winter
SUMMER = "2026-07-06T04:00:00+00:00"  # 00:00 in New York, in summer
OPEN = "2026-07-06T13:30:00+00:00"  # 09:30 in New York: an hourly bar
LATER = "2026-07-06T14:30:00+00:00"  # 10:30


def _world(tmp_path, horizon="hourly"):
    registry, s = _registry(["AAA"])
    s = replace(s, horizon=horizon)
    registry = Registry(registry.datasets, registry.tickers, {"s": s}, {})
    store = Store(tmp_path)
    for t, close in ((WINTER, 1.0), (OPEN, 2.0), (SUMMER, 3.0), (LATER, 4.0)):
        store.record(AAA, [Bar(t, {"Close": close})], NOW)  # all in the daily file, as before
    return registry, store


def test_a_daily_bar_is_midnight_in_new_york_in_winter_and_summer(monkeypatch):
    import time

    monkeypatch.setenv("TZ", "UTC")  # so the machine's own zone can't stand in for New York
    time.tzset()
    assert migrations.is_daily(WINTER) and migrations.is_daily(SUMMER)
    assert not migrations.is_daily(OPEN) and not migrations.is_daily(LATER)
    assert not migrations.is_daily("2026-07-06T04:00:01+00:00")
    assert not migrations.is_daily("2026-07-06T04:01:00+00:00")


def test_a_dry_run_counts_and_changes_nothing(tmp_path):
    registry, store = _world(tmp_path)
    before = store.records(AAA)
    report = migrations.split_hourly(store, registry)
    assert report == {"prices/AAA": "2 daily and 2 hourly lines: dry run, none moved"}
    assert store.records(AAA) == before and store.records(AAA, "hourly") == []


def test_apply_moves_only_the_hourly_lines_with_their_seen_at_and_once(tmp_path):
    registry, store = _world(tmp_path)
    report = migrations.split_hourly(store, registry, apply=True)
    assert report == {"prices/AAA": "2 daily and 2 hourly lines: moved 2, 2 of them new to the"
                                    " hourly file"}  # fmt: skip
    assert [b.time for b in store.bars(AAA)] == [WINTER, SUMMER]
    moved = store.records(AAA, "hourly")
    assert [line["time"] for line in moved] == [OPEN, LATER]
    assert all(line["seen_at"] == NOW.isoformat() for line in moved)
    again = migrations.split_hourly(store, registry, apply=True)
    assert again == {"prices/AAA": "2 daily and 0 hourly lines: none moved"}
    assert not list(tmp_path.rglob("*.tmp"))  # the rewrite left no temporary file


def test_a_line_already_in_the_hourly_file_isnt_written_twice(tmp_path):
    registry, store = _world(tmp_path)
    store.record(AAA, [Bar(OPEN, {"Close": 2.0})], NOW, "hourly")
    report = migrations.split_hourly(store, registry, apply=True)
    assert report["prices/AAA"].endswith("moved 2, 1 of them new to the hourly file")
    assert [line["time"] for line in store.records(AAA, "hourly")] == [OPEN, LATER]


def test_only_the_series_of_hourly_strategies_are_checked(tmp_path):
    registry, store = _world(tmp_path, horizon="daily")
    assert migrations.split_hourly(store, registry, apply=True) == {}
    assert len(store.records(AAA)) == 4  # untouched


def test_the_modal_function_commits_only_when_it_applies(monkeypatch):
    path = Path(__file__).resolve().parents[1] / "scripts" / "modal_app.py"
    spec = importlib.util.spec_from_file_location("modal_app", path)
    modal_app = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modal_app)
    calls = []

    def split(store, reg, apply):
        calls.append((store.root, apply))
        return {}

    monkeypatch.setattr(migrations, "split_hourly", split)
    monkeypatch.setattr(modal_app.volume, "commit", lambda: calls.append("commit"))
    modal_app.tick.local("split-hourly")
    assert calls == [(Path("/data"), False)]
    modal_app.tick.local("split-hourly", apply=True)
    assert calls[1:] == [(Path("/data"), True), "commit"]
