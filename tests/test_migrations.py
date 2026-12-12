"""The one-off fixes to the store's files: hourly bars (#891) and evaluations' starts (#2789)."""

import importlib.util
import json
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

from open_familyoffice import migrations
from open_familyoffice.records import line_text
from open_familyoffice.store import EVALUATIONS, Bar, Store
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


# Evaluations whose start is after their series' first time (#2789)

EARLY = "2012-05-01T04:00:00+00:00"
WINDOW = "2020-01-02T05:00:00+00:00"
LAST = "2026-12-11T05:00:00+00:00"


def _evaluations(tmp_path):
    folder = tmp_path / EVALUATIONS / "strategies"
    folder.mkdir(parents=True)
    series = [[EARLY, 0.1, 0.0], [LAST, 0.2, 0.0]]
    good = {"unit": "g", "start": EARLY, "end": LAST, "series": series}
    bare = {"unit": "g", "start": WINDOW, "end": LAST}  # an old record with no series
    bad = {"unit": "g", "start": WINDOW, "end": LAST, "series": series}
    (folder / "g.jsonl").write_text("".join(map(line_text, [good, bad, bare])), encoding="utf-8")
    (folder / "a.jsonl").write_text(line_text(good), encoding="utf-8")  # first, and clean
    (folder / "z.jsonl").write_text(line_text(bad), encoding="utf-8")  # last, and early
    return folder


def test_a_dry_run_counts_the_early_series_and_changes_nothing(tmp_path):
    folder = _evaluations(tmp_path)
    before = (folder / "g.jsonl").read_text(encoding="utf-8")
    found = migrations.evaluation_starts(Store(tmp_path))
    dry = "records start after their series: dry run, none rewritten"
    assert found == {"strategies/g": f"1 of 3 {dry}", "strategies/z": f"1 of 1 {dry}"}
    assert (folder / "g.jsonl").read_text(encoding="utf-8") == before


def test_apply_moves_only_the_early_records_start_and_once(tmp_path):
    folder = _evaluations(tmp_path)
    found = migrations.evaluation_starts(Store(tmp_path), apply=True)
    assert found == {
        "strategies/g": "1 of 3 records start after their series: rewrote 1",
        "strategies/z": "1 of 1 records start after their series: rewrote 1",
    }
    lines = [json.loads(x) for x in (folder / "g.jsonl").read_text(encoding="utf-8").splitlines()]
    assert [line.get("start") for line in lines] == [EARLY, EARLY, WINDOW]
    assert lines[1]["series"][0][0] == EARLY and lines[1]["end"] == LAST
    assert not list(folder.glob("*.tmp"))
    assert migrations.evaluation_starts(Store(tmp_path), apply=True) == {}


def test_the_modal_evaluation_starts_task_commits_only_when_it_applies(monkeypatch):
    path = Path(__file__).resolve().parents[1] / "scripts" / "modal_app.py"
    spec = importlib.util.spec_from_file_location("modal_app", path)
    modal_app = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modal_app)
    calls = []

    def starts(store, apply):
        calls.append((store.root, apply))
        return {}

    monkeypatch.setattr(migrations, "evaluation_starts", starts)
    monkeypatch.setattr(modal_app.volume, "commit", lambda: calls.append("commit"))
    modal_app.tick.local("evaluation-starts")
    assert calls == [(Path("/data"), False)]
    modal_app.tick.local("evaluation-starts", apply=True)
    assert calls[1:] == [(Path("/data"), True), "commit"]
