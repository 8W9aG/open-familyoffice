"""The one-off fixes to the store's files (#891, #2789, #3962)."""

import json
from dataclasses import replace
from datetime import UTC, datetime

from open_familyoffice.store import migrations
from open_familyoffice.store.records import line_text
from open_familyoffice.store.store import EVALUATIONS, Bar, Store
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


def _text(store, source):
    return (store.root / store.file(source)).read_text()


def _corrections(tmp_path, *rows):
    path = tmp_path / "corrections.jsonl"
    keys = ("symbol", "time", "old", "values")
    lines = [{"dataset": "sec-insiders", **dict(zip(keys, row, strict=True))} for row in rows]
    path.write_text("".join(json.dumps(line) + "\n" for line in lines))
    return path


def test_corrections_are_appended_as_revisions_and_change_no_stored_line(tmp_path):
    store, one, two = Store(tmp_path), Source("sec-insiders", "1"), Source("sec-insiders", "2")
    first, now = datetime(2026, 1, 1, tzinfo=UTC), datetime(2026, 12, 24, tzinfo=UTC)
    store.record(
        one, [Bar(day, {"sells": 4.0}) for day in ("2025-01-01", "2025-01-02", "2025-01-03")], first
    )
    store.record(two, [Bar("2025-01-01", {"sells": 6.0})], first)
    before = {s: _text(store, s) for s in (one, two)}
    path = _corrections(
        tmp_path,
        ("1", "2025-01-01", {"sells": 4.0}, {"sells": 2.0}),
        ("2", "2025-01-01", {"sells": 6.0}, {"sells": 3.0}),
        ("1", "2025-01-02", {"sells": 4.0}, {"sells": 1.0}),
        ("1", "2025-01-03", {"sells": 5.0}, {"sells": 2.5}),  # the store has another value by now
        ("1", "2025-01-04", {"sells": 5.0}, {"sells": 2.5}),  # the store has no such day
    )
    assert migrations.append_revisions(store, path, now) == {
        "sec-insiders/1": {"to append": 2, "skipped": 2},
        "sec-insiders/2": {"to append": 1},
    }
    assert {s: _text(store, s) for s in (one, two)} == before
    assert store.last_action("corrections", "sec-insiders/1") is None  # a dry run
    assert migrations.append_revisions(store, path, now, apply=True) == {
        "sec-insiders/1": {"appended": 2, "skipped": 2},
        "sec-insiders/2": {"appended": 1},
    }
    assert _text(store, one).startswith(before[one])
    assert store.raw_records(one)[3:] == [
        {"time": "2025-01-01", "values": {"sells": 2.0}, "seen_at": now.isoformat()},
        {"time": "2025-01-02", "values": {"sells": 1.0}, "seen_at": now.isoformat()},
    ]
    after = _text(store, one)
    # The state notes the correction, which isn't a pull (#4892).
    assert store.last_action("corrections", "sec-insiders/1") == now
    assert store.last_action("corrections", "sec-insiders/2") == now
    assert store.last_pull(one) is None
    later = datetime(2026, 12, 25, tzinfo=UTC)  # this run appends nothing, so it notes nothing
    assert migrations.append_revisions(store, path, later, apply=True) == {
        "sec-insiders/1": {"already there": 2, "skipped": 2},
        "sec-insiders/2": {"already there": 1},
    }
    assert _text(store, one) == after
    assert store.last_action("corrections", "sec-insiders/1") == now


def test_a_correction_restores_a_value_that_an_earlier_one_replaced(tmp_path):
    store, one, day = Store(tmp_path), Source("sec-insiders", "1"), "2025-01-01"
    right, wrong = {"sells": 186.0, "known": 100.0}, {"sells": 0.0, "known": 100.0}
    first, second, now, later = (datetime(2026, 12, d, tzinfo=UTC) for d in (11, 23, 30, 31))
    store.record(one, [Bar(day, right)], first)
    store.record(one, [Bar(day, wrong)], second)
    before = _text(store, one)
    # A pull that returns the older vintage again writes nothing.
    assert store.record(one, [Bar(day, right)], now) == (0, 0)
    assert _text(store, one) == before
    path = _corrections(tmp_path, ("1", day, wrong, right))
    report = migrations.append_revisions(store, path, now, apply=True)
    assert report == {"sec-insiders/1": {"appended": 1}}
    assert store.raw_records(one)[2:] == [
        {"time": day, "values": right, "seen_at": now.isoformat()}
    ]
    assert store.bars(one)[-1].values["sells"] == 186.0
    again = migrations.append_revisions(store, path, later, apply=True)
    assert again == {"sec-insiders/1": {"already there": 1}}


def test_the_report_counts_the_lines_written_not_the_lines_asked_for(tmp_path):
    store, one, day = Store(tmp_path), Source("sec-insiders", "1"), "2025-01-01"
    store.record(one, [Bar(day, {"sells": 4.0})], datetime(2026, 1, 1, tzinfo=UTC))
    row = ("1", day, {"sells": 4.0}, {"sells": 2.0})
    path = _corrections(tmp_path, row, row)  # the file holds one correction twice
    now = datetime(2026, 12, 31, tzinfo=UTC)
    report = migrations.append_revisions(store, path, now, apply=True)
    assert report == {"sec-insiders/1": {"appended": 1}}
    assert len(store.raw_records(one)) == 2
