"""The store: observations with the time first seen, pulls, ledgers and state."""

import json
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.storage import files as files_module
from open_familyoffice.store.store import Bar, Store, known_lines, known_times
from open_familyoffice.units import Source

SPY = Source("yahoo-finance", "SPY")
NOW = datetime(2026, 1, 2, 10, 7, tzinfo=UTC)
LATER = datetime(2026, 1, 2, 11, 7, tzinfo=UTC)


def test_a_value_is_recorded_once_with_when_it_was_first_seen(tmp_path):
    store = Store(tmp_path / "data")
    bars = [Bar("2026-01-02T00:00:00+00:00", {"Close": 2.0}),
            Bar("2026-01-01T00:00:00+00:00", {"Close": 1.0})]  # fmt: skip
    assert store.record(SPY, bars, NOW) == (2, 0)
    assert store.record(SPY, bars, LATER) == (0, 0)  # nothing new
    lines = (tmp_path / "data" / "observations" / "yahoo-finance" / "SPY.jsonl").read_text()
    records = [json.loads(line) for line in lines.splitlines()]
    assert [r["time"][:10] for r in records] == ["2026-01-01", "2026-01-02"]  # in time order
    assert {r["seen_at"] for r in records} == {NOW.isoformat()}


def test_a_revised_value_is_recorded_again_and_replaces_the_old_one(tmp_path):
    store = Store(tmp_path)
    store.record(SPY, [Bar("2026-01-01T00:00:00+00:00", {"Close": 1.0})], NOW)
    new_bar = Bar("2026-01-02T00:00:00+00:00", {"Close": 3.0})
    assert store.record(SPY, [Bar("2026-01-01T00:00:00+00:00", {"Close": 1.5}), new_bar],
                        LATER) == (1, 1)  # fmt: skip
    assert store.bars(SPY) == [Bar("2026-01-01T00:00:00+00:00", {"Close": 1.5}), new_bar]
    lines = (tmp_path / "observations" / "yahoo-finance" / "SPY.jsonl").read_text().splitlines()
    assert [json.loads(x)["seen_at"] for x in lines] == [NOW.isoformat(), LATER.isoformat(),
                                                          LATER.isoformat()]  # fmt: skip


def test_a_bar_whose_time_can_t_be_read_is_refused(tmp_path):  # #4522
    store, source = Store(tmp_path), Source("prices", "AAA")
    bars = [Bar("2026-01-05T00:00:00+00:00", {"v": 1.0}), Bar("soon", {"v": 2.0})]
    with pytest.raises(ValueError, match=r"^prices/AAA: Invalid isoformat string: 'soon'$"):
        store.record(source, bars, datetime(2026, 1, 6, tzinfo=UTC))
    assert store.raw_records(source) == []  # the pull is refused whole


def test_a_symbol_with_odd_characters_gets_a_safe_file_name(tmp_path):
    index = Source("yahoo-finance", "^GSPC/X")
    Store(tmp_path).record(index, [Bar("2026-01-01T00:00:00+00:00", {"Close": 1.0})], NOW)
    assert (tmp_path / "observations" / "yahoo-finance" / "%5EGSPC%2FX.jsonl").is_file()
    assert Store(tmp_path).bars(index)[0].values == {"Close": 1.0}


def test_an_empty_store_has_nothing(tmp_path):
    store = Store(tmp_path / "missing")
    assert store.bars(SPY) == [] and store.pulls() == [] and store.ledger("strategies", "s") == []
    assert store.last_pull(SPY) is None and store.last_action("strategies", "s") is None


def test_pulls_are_logged_with_their_status_and_counts(tmp_path):
    store = Store(tmp_path)
    store.log_pull(SPY, NOW, "ok", 3, 1)
    store.log_pull(SPY, LATER, "no key")
    assert store.pulls() == [
        {"at": NOW.isoformat(), "dataset": "yahoo-finance", "symbol": "SPY", "horizon": "daily",
         "status": "ok", "new": 3, "revised": 1},
        {"at": LATER.isoformat(), "dataset": "yahoo-finance", "symbol": "SPY",
         "horizon": "daily", "status": "no key", "new": 0, "revised": 0},
    ]  # fmt: skip


def test_the_state_keeps_each_last_pull_and_action(tmp_path):
    store = Store(tmp_path)
    store.pulled(SPY, NOW)
    store.acted("strategies", "hold", NOW)
    store.acted("portfolios", "mix", LATER)
    reopened = Store(tmp_path)
    assert reopened.last_pull(SPY) == NOW
    assert reopened.last_pull(Source("fred", "DGS10")) is None
    assert reopened.last_action("strategies", "hold") == NOW
    assert reopened.last_action("portfolios", "mix") == LATER
    state = json.loads((tmp_path / "state.json").read_text())
    assert state == {"pulls": {"yahoo-finance/SPY": NOW.isoformat()},
                     "actions": {"strategies/hold": NOW.isoformat(),
                                 "portfolios/mix": LATER.isoformat()}}  # fmt: skip


def test_a_ledger_keeps_each_action_in_order(tmp_path):
    store = Store(tmp_path)
    store.act("strategies", "hold", NOW, {"SPY": 1.0}, {"SPY": 500.0})
    store.act("strategies", "hold", LATER, {"SPY": 0.5}, {"SPY": 501.0})
    assert store.ledger("strategies", "hold") == [
        {"at": NOW.isoformat(), "targets": {"SPY": 1.0}, "prices": {"SPY": 500.0}},
        {"at": LATER.isoformat(), "targets": {"SPY": 0.5}, "prices": {"SPY": 501.0}},
    ]


def test_the_files_have_their_exact_names_and_the_state_sorted_keys(tmp_path):
    # The exact names, case and all: a case-insensitive disk would hide a wrong case.
    store = Store(tmp_path)
    store.record(SPY, [Bar("2026-01-01T00:00:00+00:00", {"Close": 1.0})], NOW)
    store.log_pull(SPY, NOW, "ok")
    store.act("strategies", "hold", NOW, {}, {})
    store.acted("strategies", "hold", NOW)
    assert sorted(p.name for p in tmp_path.iterdir()) == [
        "ledgers",
        "observations",
        "pulls.jsonl",
        "state.json",
    ]
    assert [p.name for p in (tmp_path / "ledgers" / "strategies").iterdir()] == ["hold.jsonl"]
    assert (tmp_path / "state.json").read_text().startswith('{\n "actions"')


def test_an_unchanged_value_before_a_new_one_does_not_stop_the_record(tmp_path):
    store = Store(tmp_path)
    old = Bar("2026-01-01T00:00:00+00:00", {"Close": 1.0})
    store.record(SPY, [old], NOW)
    assert store.record(SPY, [old, Bar("2026-01-02T00:00:00+00:00", {"Close": 2.0})], LATER) == (
        1,
        0,
    )
    assert len(store.bars(SPY)) == 2


def test_a_value_twice_in_one_pull_is_recorded_once(tmp_path):
    # Yahoo can return the same bar twice.
    store = Store(tmp_path)
    bar = Bar("2026-01-01T00:00:00+00:00", {"Close": 1.0})
    assert store.record(SPY, [bar, bar], NOW) == (1, 0)
    lines = (tmp_path / "observations" / "yahoo-finance" / "SPY.jsonl").read_text().splitlines()
    assert len(lines) == 1


def test_records_keeps_every_line_with_when_it_was_seen(tmp_path):
    store = Store(tmp_path)
    assert store.records(SPY) == []
    store.record(SPY, [Bar("2026-01-02T00:00:00+00:00", {"Close": 100.0})], NOW)
    store.record(SPY, [Bar("2026-01-02T00:00:00+00:00", {"Close": 25.0})], LATER)
    assert store.records(SPY) == [
        {
            "time": "2026-01-02T00:00:00+00:00",
            "values": {"Close": 100.0},
            "seen_at": NOW.isoformat(),
        },
        {
            "time": "2026-01-02T00:00:00+00:00",
            "values": {"Close": 25.0},
            "seen_at": LATER.isoformat(),
        },
    ]


FRED = Source("fred", "CPIAUCSL")


def _ts(*day):
    return datetime(*day, tzinfo=UTC).timestamp()


def _vintages():
    """January's value: 300 as released on 12 Feb, 301 as revised on 12 Mar."""
    jan = "2026-01-01T00:00:00+00:00"
    return [Bar(jan, {"value": 300.0, "known": _ts(2026, 2, 13)}),
            Bar(jan, {"value": 301.0, "known": _ts(2026, 3, 13)})]  # fmt: skip


def test_every_vintage_is_kept_once_however_often_it_is_pulled(tmp_path):
    store = Store(tmp_path)
    assert store.record(FRED, _vintages(), datetime(2026, 4, 1, tzinfo=UTC)) == (1, 1)
    assert store.record(FRED, _vintages(), datetime(2026, 4, 2, tzinfo=UTC)) == (0, 0)
    assert [r["values"]["value"] for r in store.records(FRED)] == [300.0, 301.0]
    assert store.bars(FRED)[0].values["value"] == 301.0  # the latest vintage


def test_a_value_without_known_reverts_as_a_revision(tmp_path):
    store = Store(tmp_path)
    src = Source("yahoo-finance", "SPY")
    for i, v in enumerate((1.0, 2.0, 1.0)):
        store.record(
            src,
            [Bar("2026-01-01T00:00:00+00:00", {"Close": v})],
            datetime(2026, 1, 2 + i, tzinfo=UTC),
        )
    assert [r["values"]["Close"] for r in store.records(src)] == [1.0, 2.0, 1.0]


def test_as_of_reads_each_value_as_it_was_known_then(tmp_path):
    store = Store(tmp_path)
    store.record(FRED, _vintages(), datetime(2026, 4, 1, tzinfo=UTC))
    assert store.as_of(FRED, datetime(2026, 2, 12, tzinfo=UTC)) == []  # not released yet
    first = store.as_of(FRED, datetime(2026, 2, 13, tzinfo=UTC))
    assert [b.values["value"] for b in first] == [300.0]  # known from 00:00 the day after
    assert [b.values["value"] for b in store.as_of(FRED, datetime(2026, 3, 20, tzinfo=UTC))] == [
        301.0
    ]


def test_as_of_uses_seen_at_for_values_without_known(tmp_path):
    store = Store(tmp_path)
    src = Source("yahoo-finance", "SPY")
    store.record(
        src, [Bar("2026-01-01T00:00:00+00:00", {"Close": 1.0})], datetime(2026, 1, 2, tzinfo=UTC)
    )
    store.record(
        src, [Bar("2026-01-01T00:00:00+00:00", {"Close": 2.0})], datetime(2026, 1, 5, tzinfo=UTC)
    )
    assert store.as_of(src, datetime(2026, 1, 1, tzinfo=UTC)) == []
    assert store.as_of(src, datetime(2026, 1, 2, tzinfo=UTC))[0].values == {"Close": 1.0}
    assert store.as_of(src, datetime(2026, 1, 4, tzinfo=UTC))[0].values == {"Close": 1.0}
    assert store.as_of(src, datetime(2026, 1, 5, tzinfo=UTC))[0].values == {"Close": 2.0}


def test_as_of_keeps_the_later_vintage_when_lines_come_out_of_order(tmp_path):
    store = Store(tmp_path)
    late, early = _vintages()[1], _vintages()[0]
    store.record(FRED, [late], datetime(2026, 4, 1, tzinfo=UTC))
    store.record(FRED, [early], datetime(2026, 4, 2, tzinfo=UTC))
    assert store.as_of(FRED, datetime(2026, 5, 1, tzinfo=UTC))[0].values["value"] == 301.0
    assert store.bars(FRED)[0].values["value"] == 301.0
    tie = Bar("2026-01-01T00:00:00+00:00", {"value": 302.0, "known": _ts(2026, 3, 13)})
    store.record(FRED, [tie], datetime(2026, 4, 3, tzinfo=UTC))
    assert (
        store.as_of(FRED, datetime(2026, 5, 1, tzinfo=UTC))[0].values["value"] == 302.0
    )  # a tie: the later line
    assert store.bars(FRED)[0].values["value"] == 302.0


def test_as_of_keeps_each_time_of_the_series(tmp_path):
    store = Store(tmp_path)
    bars = [
        *_vintages(),
        Bar("2026-02-01T00:00:00+00:00", {"value": 302.0, "known": _ts(2026, 3, 13)}),
    ]
    store.record(FRED, bars, datetime(2026, 4, 1, tzinfo=UTC))
    assert [b.time[:10] for b in store.as_of(FRED, datetime(2026, 4, 1, tzinfo=UTC))] == [
        "2026-01-01",
        "2026-02-01",
    ]


def test_a_vintage_repeated_in_one_pull_is_kept_once(tmp_path):
    store = Store(tmp_path)
    first, second = _vintages()
    assert store.record(FRED, [first, second, first], datetime(2026, 4, 1, tzinfo=UTC)) == (1, 1)
    assert len(store.records(FRED)) == 2


def test_a_known_vintage_doesnt_stop_the_new_ones_after_it(tmp_path):
    store = Store(tmp_path)
    store.record(FRED, _vintages(), datetime(2026, 4, 1, tzinfo=UTC))
    feb = Bar("2026-02-01T00:00:00+00:00", {"value": 302.0, "known": _ts(2026, 3, 13)})
    assert store.record(FRED, [*_vintages(), feb], datetime(2026, 4, 2, tzinfo=UTC)) == (1, 0)


def test_a_back_fill_delay_dates_only_the_first_line_of_each_time():
    t = "2026-01-02T05:00:00+00:00"
    lines = [
        {"time": t, "values": {"Close": 1.0}, "seen_at": "2026-03-01T00:00:00+00:00"},
        {"time": t, "values": {"Close": 1.5}, "seen_at": "2026-03-10T00:00:00+00:00"},
    ]
    day = timedelta(days=1)
    when = datetime(2026, 1, 3, 4, 59, tzinfo=UTC)
    assert known_lines(lines, when, day) == {}  # a day after its own time: not yet
    assert known_lines(lines, when.replace(hour=5), day)[t]["values"] == {"Close": 1.0}
    later = datetime(2026, 3, 9, tzinfo=UTC)
    assert known_lines(lines, later, day)[t]["values"] == {"Close": 1.0}  # the revision is hidden
    assert known_lines(lines, datetime(2026, 3, 10, tzinfo=UTC), day)[t]["values"] == {"Close": 1.5}
    assert known_lines(lines, datetime(2026, 2, 1, tzinfo=UTC)) == {}  # with no delay: unseen
    assert known_lines(lines, datetime(2026, 3, 1, tzinfo=UTC))[t]["values"] == {"Close": 1.0}


def test_a_ledger_of_an_unknown_kind_is_refused(tmp_path):
    import pytest

    with pytest.raises(ValueError, match="no ledgers of kind 'STRATEGIES'"):
        Store(tmp_path).ledger("STRATEGIES", "x")
    assert Store(tmp_path).ledger("portfolios", "x") == []


@pytest.mark.parametrize("dataset", ["../outside", "a/b", ".hidden", ""])
def test_a_dataset_that_isn_t_a_registry_id_is_refused(tmp_path, dataset):
    store = Store(tmp_path)
    with pytest.raises(ValueError, match="is not a registry id$"):
        store.records(Source(dataset, "X"))


def test_state_is_swapped_in_whole_so_a_cut_write_keeps_the_old_file(tmp_path, monkeypatch):
    store, source = Store(tmp_path), Source("prices", "X")
    first = datetime(2026, 1, 1, tzinfo=UTC)
    store.pulled(source, first)
    before = (tmp_path / "state.json").read_text()
    assert not list(tmp_path.glob("*.part"))  # the new file was swapped in

    def cut(_src, _dst):
        raise OSError("the tick was stopped")

    monkeypatch.setattr(files_module.os, "replace", cut)
    with pytest.raises(OSError):
        store.pulled(source, datetime(2026, 1, 2, tzinfo=UTC))
    assert (tmp_path / "state.json").read_text() == before
    assert store.last_pull(source) == first


def test_state_is_written_into_a_store_whose_folders_don_t_exist_yet(tmp_path):
    store = Store(tmp_path / "a" / "b")
    store.pulled(Source("prices", "X"), datetime(2026, 1, 1, tzinfo=UTC))
    assert (tmp_path / "a" / "b" / "state.json").exists()


def _journal(root):
    return [json.loads(line) for line in (root / "state.jsonl").read_text().splitlines()]


def _swaps(monkeypatch):
    """Count each swap of a new ``state.json``."""
    swaps, real = [], files_module.os.replace
    monkeypatch.setattr(files_module.os, "replace", lambda a, b: (swaps.append(b), real(a, b)))
    return swaps


def test_a_batch_writes_the_state_once_however_many_series_it_pulls(tmp_path, monkeypatch):
    # Counts, not seconds: the cost of one pull must not grow with the series before it (#2229).
    swaps, store, sizes = _swaps(monkeypatch), Store(tmp_path), [0]
    sources = [Source("prices", f"S{i:04}") for i in range(500)]
    with store.batch():
        for source in sources:
            store.pulled(source, NOW)
            sizes.append((tmp_path / "state.jsonl").stat().st_size)
            assert store.last_pull(source) == NOW
        assert swaps == [] and not (tmp_path / "state.json").exists()
    assert len({b - a for a, b in zip(sizes, sizes[1:], strict=False)}) == 1  # the same each time
    assert swaps == [tmp_path / "state.json"]
    assert not (tmp_path / "state.jsonl").exists()
    state = json.loads((tmp_path / "state.json").read_text())
    assert state == {"pulls": {f"prices/{s.symbol}": NOW.isoformat() for s in sources},
                     "actions": {}}  # fmt: skip


def test_a_batch_reads_the_state_from_memory(tmp_path, monkeypatch):
    store = Store(tmp_path)
    store.pulled(SPY, NOW)
    with store.batch(), monkeypatch.context() as patch:
        patch.setattr(store, "_state", lambda: pytest.fail("read the disk"))
        assert store.last_pull(SPY) == NOW
        store.acted("strategies", "hold", LATER)
        assert store.last_action("strategies", "hold") == LATER


def test_a_cut_off_batch_keeps_its_finished_pulls(tmp_path, monkeypatch):
    store, other = Store(tmp_path), Source("fred", "DGS10")
    store.pulled(SPY, NOW)
    batch = store.batch()
    batch.__enter__()  # never left, as when the process is stopped
    store.pulled(SPY, LATER)
    store.acted("strategies", "hold", LATER)
    assert _journal(tmp_path) == [
        {"section": "pulls", "name": "yahoo-finance/SPY", "at": LATER.isoformat()},
        {"section": "actions", "name": "strategies/hold", "at": LATER.isoformat()},
    ]
    with (tmp_path / "state.jsonl").open("a") as f:
        f.write('{"at": "2026-')  # the write that was cut off
    reopened = Store(tmp_path)
    assert reopened.last_pull(SPY) == LATER
    assert reopened.last_action("strategies", "hold") == LATER
    with reopened.batch():  # folds the old journal in first, so no line joins the cut one
        assert not (tmp_path / "state.jsonl").exists()
        assert reopened.last_pull(SPY) == LATER
        reopened.pulled(other, LATER)
        assert len(_journal(tmp_path)) == 1
    assert Store(tmp_path).last_pull(SPY) == Store(tmp_path).last_pull(other) == LATER


def test_a_write_outside_a_batch_folds_a_left_journal_and_wins_over_it(tmp_path):
    cut = Store(tmp_path)
    batch = cut.batch()
    batch.__enter__()
    cut.pulled(SPY, NOW)
    cut.acted("strategies", "hold", NOW)
    Store(tmp_path).pulled(SPY, LATER)
    assert not (tmp_path / "state.jsonl").exists()
    assert Store(tmp_path).last_pull(SPY) == LATER
    assert Store(tmp_path).last_action("strategies", "hold") == NOW


def test_an_error_in_a_batch_still_writes_what_was_done(tmp_path):
    store = Store(tmp_path)
    with pytest.raises(RuntimeError, match="stopped"), store.batch():
        store.pulled(SPY, NOW)
        raise RuntimeError("stopped")
    assert "yahoo-finance/SPY" in (tmp_path / "state.json").read_text()
    assert not (tmp_path / "state.jsonl").exists()
    store.pulled(SPY, LATER)  # the batch is over, so this writes at once
    assert LATER.isoformat() in (tmp_path / "state.json").read_text()


def test_a_batch_in_a_batch_is_part_of_the_outer_one(tmp_path, monkeypatch):
    swaps, store = _swaps(monkeypatch), Store(tmp_path)
    with store.batch():
        with store.batch():
            store.pulled(SPY, NOW)
        assert swaps == [] and store.last_pull(SPY) == NOW
        store.acted("strategies", "hold", NOW)
    assert len(swaps) == 1
    assert Store(tmp_path).last_action("strategies", "hold") == NOW


def test_a_batch_with_no_update_writes_nothing(tmp_path):
    with Store(tmp_path / "new").batch():
        pass
    assert not (tmp_path / "new").exists()


def test_two_batches_on_one_root_keep_each_other_s_updates(tmp_path):
    # Two backtests can share the local cache. The first to end removes the journal of both.
    one, two, other = Store(tmp_path), Store(tmp_path), Source("fred", "DGS10")
    with one.batch():
        one.pulled(SPY, NOW)
        with two.batch():
            two.pulled(other, NOW)
            (tmp_path / "state.jsonl").unlink()  # even when the other's fold missed the line
            one.acted("strategies", "hold", NOW)
    end = Store(tmp_path)
    assert end.last_pull(SPY) == end.last_pull(other) == NOW
    assert end.last_action("strategies", "hold") == NOW


def test_hourly_bars_are_a_series_of_their_own(tmp_path):
    store = Store(tmp_path)
    store.record(SPY, [Bar("2026-01-02T05:00:00+00:00", {"Close": 1.0})], NOW)
    store.record(SPY, [Bar("2026-01-02T15:30:00+00:00", {"Close": 2.0})], NOW, "hourly")
    assert (tmp_path / "observations" / "yahoo-finance" / "SPY.jsonl").is_file()
    assert (tmp_path / "observations" / "yahoo-finance" / "SPY@hourly.jsonl").is_file()
    assert [b.values for b in store.bars(SPY)] == [{"Close": 1.0}]
    assert [r["values"] for r in store.records(SPY, "hourly")] == [{"Close": 2.0}]
    store.pulled(SPY, NOW, "hourly")
    assert store.last_pull(SPY) is None and store.last_pull(SPY, "hourly") == NOW
    with pytest.raises(ValueError, match="^bars are daily or hourly, not 'weekly'$"):
        store.bars(SPY, "weekly")


def test_a_daily_bar_doesnt_hide_an_hourly_bar_at_the_same_time(tmp_path):
    store = Store(tmp_path)
    bar = Bar("2026-01-02T05:00:00+00:00", {"Close": 1.0})
    store.record(SPY, [bar], NOW)
    assert store.record(SPY, [bar], NOW, "hourly") == (1, 0)  # new to the hourly series
    assert store.bars(SPY, "hourly") == [bar]


def test_mirror_makes_the_file_hold_exactly_the_lines_with_their_seen_at(tmp_path):
    store = Store(tmp_path)
    assert store.mirror(SPY, []) is False  # no file and no lines: nothing to write
    assert not (tmp_path / "observations").exists()
    one, two = "2026-01-01T00:00:00+00:00", "2026-01-02T00:00:00+00:00"
    store.record(SPY, [Bar(one, {"Close": 1.0}), Bar(two, {"Close": 2.0})], NOW)
    path = tmp_path / "observations" / "yahoo-finance" / "SPY.jsonl"
    before = path.read_text()
    assert store.mirror(SPY, store.raw_records(SPY)) is False
    assert path.read_text() == before
    earlier = "2025-12-31T00:00:00+00:00"
    kept = {"time": two, "values": {"Close": 2.0}, "seen_at": earlier}
    assert store.mirror(SPY, [kept]) is True
    assert len(path.read_text().splitlines()) == 1 and store.raw_records(SPY) == [kept]
    assert not list(path.parent.glob("*.part"))


def test_mirror_reads_and_writes_the_horizon_s_own_file(tmp_path):
    store = Store(tmp_path)
    days = [Bar(f"2026-01-0{d}T05:00:00+00:00", {"Close": 1.0}) for d in (2, 3)]
    store.record(SPY, days, NOW)
    store.record(SPY, [Bar("2026-01-02T15:30:00+00:00", {"Close": 2.0})], NOW, "hourly")
    assert store.mirror(SPY, [], "hourly") is True
    assert store.records(SPY, "hourly") == [] and len(store.records(SPY)) == 2
    # The daily file holds these lines, but the hourly one doesn't: so the hourly one is written.
    assert store.mirror(SPY, store.raw_records(SPY), "hourly") is True
    assert store.raw_records(SPY, "hourly") == store.raw_records(SPY)


def test_mirror_swaps_its_file_in_whole_so_a_cut_write_keeps_the_old_one(tmp_path, monkeypatch):
    store = Store(tmp_path)
    store.record(SPY, [Bar("2026-01-02T05:00:00+00:00", {"Close": 1.0})], NOW)
    path = tmp_path / "observations" / "yahoo-finance" / "SPY.jsonl"
    before = path.read_text()

    def cut(_src, _dst):
        raise OSError("the run was stopped")

    monkeypatch.setattr(files_module.os, "replace", cut)
    with pytest.raises(OSError):
        store.mirror(SPY, [])
    assert path.read_text() == before
    assert [f.name for f in path.parent.iterdir()] == ["SPY.jsonl"]  # the part file is removed


@pytest.mark.parametrize(("text", "line"), [
    ('{"a": 1}\n{"a": \n{"a": 3}\n', 2),  # a write that was cut off
    ('{"a": 1}\n{"a": 2\n"b": 3}\n', 2),  # cut in two at a comma: joined, it is one record
    ('{"a": 1}\n{"a": 2},{"a": 3}\n', 2),  # two records on one line
    ('{"a": 1}\n\n{"a": 3}\n', 2),  # an empty line
])  # fmt: skip
def test_a_broken_line_is_named_with_its_file(tmp_path, text, line):
    (tmp_path / "pulls.jsonl").write_text(text)
    with pytest.raises(ValueError, match=rf"^pulls\.jsonl, line {line}: .*\(char \d+\)$"):
        Store(tmp_path).pulls()


def test_the_records_of_a_file_share_their_keys(tmp_path):
    (tmp_path / "pulls.jsonl").write_text('{"tone": 1.5}\n{"tone": 2}\n')
    first, second = Store(tmp_path).pulls()
    assert (first, second) == ({"tone": 1.5}, {"tone": 2})
    assert next(iter(first)) is next(iter(second))  # one copy of each key, not one a line (#3944)


def test_an_empty_file_has_no_records(tmp_path):
    (tmp_path / "pulls.jsonl").write_text("")
    assert Store(tmp_path).pulls() == []


JAN, FEB = "2026-01-{:02d}T05:00:00+00:00", "2026-02-{:02d}T00:00:00+00:00"


def _line(day, pull, **values):
    """A bar of 5 to 25 January, as a pull of February saw it."""
    return {
        "time": JAN.format(day),
        "values": {"Close": 1.0, **values},
        "seen_at": FEB.format(pull),
    }


def _known(lines, delay):
    """The time at which each line became public, in ISO 8601."""
    return [datetime.fromtimestamp(at, UTC).isoformat() for at, _ in known_times(lines, delay)]


def test_a_bar_that_a_later_pull_adds_between_held_bars_is_known_from_that_pull():
    day = timedelta(days=1)
    first = [_line(10, 1), _line(20, 1)]
    held = [JAN.format(11), JAN.format(21)]  # a day after each bar's own time
    # Two late bars of one pull, and then a revision of one of them (#4181).
    late = [_line(12, 2), _line(13, 2), _line(12, 3, Close=2.0)]
    assert _known(first + late, day) == [*held, FEB.format(2), FEB.format(2), FEB.format(3)]
    # A bar before the first one held, or after the last one, keeps the delay.
    outside = [_line(5, 2), _line(25, 2)]
    assert _known(first + outside, day) == [*held, JAN.format(6), JAN.format(26)]
    # A pull that extends both ends has late bars only between the bars held before it.
    both = [_line(5, 2), _line(7, 2), _line(15, 2), _line(25, 2)]
    assert _known(first + both, day) == [*held, JAN.format(6), JAN.format(8), FEB.format(2),
                                         JAN.format(26)]  # fmt: skip
    # The next pull's bars count from the longer span: 7 January is now between held bars.
    assert _known([*first, _line(5, 2), _line(7, 3)], day)[-2:] == [JAN.format(6), FEB.format(3)]


def test_one_pull_has_no_late_bar_whatever_the_order_of_its_lines():
    lines = [_line(10, 1), _line(20, 1), _line(15, 1)]
    assert _known(lines, timedelta(days=1))[-1] == JAN.format(16)


def test_a_late_bar_of_a_delay_of_0_or_with_known_keeps_its_own_time():
    first = [_line(10, 1), _line(20, 1)]
    # A delay of 0: the bar's time is when its source published it, such as an SEC filing's.
    assert _known([*first, _line(15, 2)], timedelta(0))[-1] == JAN.format(15)
    released = datetime.fromisoformat(JAN.format(17)).timestamp()
    assert _known([*first, _line(15, 2, known=released)], timedelta(days=1))[-1] == JAN.format(17)


def test_a_run_pinned_before_a_late_bar_s_pull_does_not_read_it():
    lines, day = [_line(10, 1), _line(20, 1), _line(15, 3)], timedelta(days=1)
    pinned = datetime(2026, 2, 2, tzinfo=UTC)
    assert sorted(known_lines(lines, pinned, day)) == [JAN.format(10), JAN.format(20)]
    assert JAN.format(15) in known_lines(lines, datetime(2026, 2, 3, tzinfo=UTC), day)


def test_a_late_bar_lies_strictly_between_the_first_and_the_last_bar_held():
    first, day = [_line(10, 1), _line(15, 1), _line(20, 1)], timedelta(days=1)
    # Between the first two of three held bars: the span starts at the earliest one.
    assert _known([*first, _line(12, 2)], day)[-1] == FEB.format(2)
    # The time of the first or the last bar, written in New York's zone, is not between them.
    for end in (10, 20):
        same = {**_line(end, 2), "time": f"2026-01-{end}T00:00:00-05:00"}
        assert _known([*first, same], day)[-1] == JAN.format(end + 1)
