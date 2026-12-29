"""Seed the local backtest cache from the Modal Volume, read only, given credentials (#1108)."""

import json
from datetime import UTC, datetime
from pathlib import Path

from open_familyoffice.store import migrations, volume_seed
from open_familyoffice.store.pullcache import pull_through
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.tick import pull
from open_familyoffice.units import Source

SPY = Source("yahoo-finance", "SPY")
VIX = Source("fred", "VIXCLS")
GONE = Source("fred", "NOPE")
SEEN = datetime(2026, 12, 1, 9, 7, tzinfo=UTC)


class FakeVolume:
    """A Volume that holds a store's files, and records each read."""

    def __init__(self, root: Path):
        self.root, self.reads = root, []

    def read_file(self, path):
        self.reads.append(path)
        data = (self.root / path).read_bytes()  # FileNotFoundError when missing, as Modal raises
        return [data[:5], data[5:]]  # in chunks


def _volume(tmp_path):
    """A Volume with SPY's daily and hourly bars and VIX, and their last pulls."""
    store = Store(tmp_path / "volume")
    store.record(SPY, [Bar("2026-11-27T05:00:00+00:00", {"Close": 600.0})], SEEN)
    store.record(SPY, [Bar("2026-11-27T05:00:00+00:00", {"Close": 601.0})],  # a revision
                 datetime(2026, 12, 1, 10, 7, tzinfo=UTC))  # fmt: skip
    store.record(SPY, [Bar("2026-11-28T14:30:00+00:00", {"Close": 602.0})], SEEN, "hourly")
    store.record(VIX, [Bar("2026-11-27T00:00:00+00:00", {"value": 16.0})], SEEN)
    store.pulled(SPY, SEEN)
    store.pulled(SPY, SEEN, "hourly")
    return FakeVolume(store.root), store


def test_only_the_wanted_series_are_copied_byte_for_byte_with_their_last_pull(tmp_path):
    volume, held = _volume(tmp_path)
    shared = Store(tmp_path / "shared")
    # The missing series comes first, so the ones after it are still seeded.
    found = volume_seed.seed(volume, shared, [(GONE, "daily"), (SPY, "daily"), (SPY, "hourly")])
    assert found == {"yahoo-finance/SPY": "seeded", "yahoo-finance/SPY@hourly": "seeded",
                     "fred/NOPE": "not on the Volume"}  # fmt: skip
    for horizon in ("daily", "hourly"):
        assert (shared.root / shared.file(SPY, horizon)).read_bytes() == (
            held.root / held.file(SPY, horizon)
        ).read_bytes()  # each as-of time kept
        assert shared.last_pull(SPY, horizon) == SEEN
    assert [r["values"]["Close"] for r in shared.records(SPY)] == [600.0, 601.0]  # the revision
    assert not (shared.root / shared.file(VIX)).exists()  # not wanted: not copied
    assert volume.reads[0] == "state.json" and "observations/fred/VIXCLS.jsonl" not in volume.reads


LATER = datetime(2026, 12, 9, 9, 7, tzinfo=UTC)  # a run a week after the Volume's last pull


def test_a_newer_local_series_is_left_alone_and_never_read_from_the_volume(tmp_path):
    volume, _ = _volume(tmp_path)
    shared = Store(tmp_path / "shared")
    shared.record(SPY, [Bar("2026-11-30T05:00:00+00:00", {"Close": 610.0})], SEEN)
    shared.pulled(SPY, datetime(2026, 12, 2, tzinfo=UTC))  # after the Volume's, and due at LATER
    before = (shared.root / shared.file(SPY)).read_bytes()
    found = volume_seed.seed(volume, shared, [(SPY, "daily"), (VIX, "daily")], LATER)
    assert found == {"yahoo-finance/SPY": "local", "fred/VIXCLS": "seeded"}  # the next one too
    assert (shared.root / shared.file(SPY)).read_bytes() == before
    assert volume.reads == ["state.json", "observations/fred/VIXCLS.jsonl"]


def test_a_local_series_pulled_at_the_same_time_as_the_volume_s_is_kept(tmp_path):
    volume, _ = _volume(tmp_path)
    shared = Store(tmp_path / "shared")
    shared.record(SPY, [Bar("2026-11-30T05:00:00+00:00", {"Close": 610.0})], SEEN)
    shared.pulled(SPY, SEEN)  # the same pull time: not newer, so not replaced
    assert volume_seed.seed(volume, shared, [(SPY, "daily")], LATER) == {
        "yahoo-finance/SPY": "local"}  # fmt: skip
    assert shared.bars(SPY)[-1].values["Close"] == 610.0


def test_an_older_local_series_takes_the_volume_s_copy_and_asks_no_provider(tmp_path):
    volume, held = _volume(tmp_path)
    shared = Store(tmp_path / "shared")
    stale = datetime(2026, 11, 20, tzinfo=UTC)  # a local pull days before the Volume's
    shared.record(SPY, [Bar("2026-11-19T05:00:00+00:00", {"Close": 590.0})], stale)
    shared.pulled(SPY, stale)
    found = volume_seed.seed(volume, shared, [(SPY, "daily")], SEEN)
    assert found == {"yahoo-finance/SPY": "refreshed"}
    copied = (shared.root / shared.file(SPY)).read_bytes()
    assert copied == (held.root / held.file(SPY)).read_bytes()
    assert shared.last_pull(SPY) == SEEN
    asked = []

    def fetch(symbol, horizon, last):
        asked.append(symbol)
        return []

    same_day = datetime(2026, 12, 1, 12, tzinfo=UTC)
    run = Store(tmp_path / "run")
    assert pull_through(run, shared, {"yahoo-finance": fetch}, {(SPY, "daily"): "daily"},
                        same_day) == {"yahoo-finance/SPY": "not due"}  # fmt: skip
    assert asked == [] and run.bars(SPY)[-1].values["Close"] == 601.0  # the Volume's bars


def _line(day, close, seen, **more):
    """A line of a daily bar in December 2026, seen at 09:00 on the day ``seen``."""
    return {"time": f"2026-12-{day:02}T05:00:00+00:00", "values": {"Close": close, **more},
            "seen_at": f"2026-12-{seen:02}T09:00:00+00:00"}  # fmt: skip


def _at(day):
    """The ``seen_at`` of :func:`_line` for one day."""
    return f"2026-12-{day:02}T09:00:00+00:00"


def test_a_merge_keeps_this_machine_s_lines_and_appends_what_the_volume_saw_later():
    mine = [_line(1, 1.0, 5), _line(2, 2.0, 5), _line(3, 3.0, 5)]
    theirs = [
        _line(1, 1.5, 2),  # Seen before the local line: left out.
        _line(2, 2.0, 6),  # The same values: left out.
        _line(3, 3.5, 5),  # Seen at the same time: left out.
        _line(1, 1.7, 7),  # Seen later: appended.
        _line(1, 1.7, 8),  # The values just appended: left out.
        _line(1, 1.8, 9),  # One more revision: appended.
        _line(4, 4.0, 2),  # A bar that the local series lacks: appended.
        _line(4, 4.5, 3),
    ]
    assert volume_seed.merged(mine, theirs, {_at(5)}) == [
        *mine, theirs[3], theirs[5], theirs[6], theirs[7]]  # fmt: skip


def test_a_merge_leaves_out_what_a_run_since_the_last_pull_never_read():
    # The tick saw a revision at 03:07. This machine pulled at 03:28 and didn't get it.
    mine, last = [_line(1, 1.0, 5), _line(2, 2.0, 5)], datetime.fromisoformat(_at(7))
    theirs = [
        _line(1, 1.5, 6),  # Seen before the local pull: left out.
        _line(2, 2.5, 7),  # Seen at its time: left out.
        _line(3, 3.0, 6),  # A bar that the local series lacks: appended.
        _line(2, 2.7, 8),  # Seen after it: appended.
    ]
    assert volume_seed.merged(mine, theirs, {_at(5)}, last) == [*mine, theirs[2], theirs[3]]
    # The same when every local line is a copy, and the last pull was this machine's.
    copied = [*mine, *theirs]
    assert volume_seed.merged(mine, copied, {_at(7)}, last) == [*mine, theirs[2], theirs[3]]
    assert volume_seed.merged(mine, copied, {_at(4)}, last) is copied  # the Volume's last pull
    # A correction of a vintage is taken whenever the Volume saw it.
    vintage, fixed = _line(1, 1.0, 5, known=100.0), _line(1, 1.5, 6, known=100.0)
    assert volume_seed.merged([vintage], [fixed], {_at(5)}, last) == [vintage, fixed]


def test_a_merge_drops_a_copied_line_that_the_volume_repaired():
    copied, repaired, mine = _line(1, 9.0, 2), _line(2, 2.0, 2), _line(3, 3.0, 5)
    theirs = [_line(1, 1.0, 2), repaired]  # the Volume rewrote the first bar's line
    assert volume_seed.merged([copied, repaired, mine], theirs, {_at(5)}) == [
        repaired, mine, theirs[0]]  # fmt: skip
    # A line that this machine and the Volume both hold isn't this machine's alone.
    assert volume_seed.merged([copied, repaired], theirs, {_at(2)}) == [
        copied, repaired]  # fmt: skip
    # With no line of this machine alone, the Volume's copy is taken whole.
    assert volume_seed.merged([copied, repaired], theirs, set()) is theirs
    assert volume_seed.merged([repaired], theirs, {_at(2)}) is theirs


def test_a_merge_treats_each_vintage_as_a_bar_of_its_own():
    first, second = _line(1, 1.0, 5, known=100.0), _line(1, 2.0, 5, known=300.0)
    theirs = [
        _line(1, 1.0, 2, known=100.0),  # a vintage kept already
        _line(1, 1.5, 2, known=200.0),  # a vintage that the local series lacks
        _line(1, 2.5, 6, known=300.0),  # a correction of a vintage, seen later
        _line(1, 0.5, 2, known=300.0),  # an older line of that vintage
    ]
    assert volume_seed.merged([first, second], theirs, {_at(5)}) == [
        first, second, theirs[1], theirs[2]]  # fmt: skip


def test_a_refresh_reads_each_series_own_pulls_and_keeps_its_lines(tmp_path):
    volume, held = _volume(tmp_path)
    shared = Store(tmp_path / "shared")
    stale = datetime(2026, 11, 20, tzinfo=UTC)
    bars = [Bar("2026-11-19T05:00:00+00:00", {"Close": 590.0})]
    needed = [(SPY, "daily"), (SPY, "hourly")]
    for _, horizon in needed:
        shared.record(SPY, bars, stale, horizon)
        shared.pulled(SPY, stale, horizon)
    shared.log_pull(SPY, stale, "ok", 1, horizon="hourly")  # only the hourly line is a pull's
    mine = shared.raw_records(SPY, "hourly")
    found = volume_seed.seed(volume, shared, needed, SEEN)
    assert set(found.values()) == {"refreshed"}
    assert shared.raw_records(SPY) == held.raw_records(SPY)
    assert shared.raw_records(SPY, "hourly") == mine + held.raw_records(SPY, "hourly")
    assert shared.last_pull(SPY, "hourly") == SEEN  # the Volume's, so the top-up starts there


def test_a_refresh_leaves_out_what_the_volume_saw_before_the_local_pull(tmp_path):
    held, shared = Store(tmp_path / "volume"), Store(tmp_path / "shared")
    bar = "2026-11-27T14:30:00+00:00"
    early, mine = datetime(2026, 12, 1, 3, 7, tzinfo=UTC), datetime(2026, 12, 1, 3, 28, tzinfo=UTC)
    first = datetime(2026, 11, 30, tzinfo=UTC)
    for store in (held, shared):
        store.record(SPY, [Bar(bar, {"Close": 600.0})], first, "hourly")
    held.record(SPY, [Bar(bar, {"Close": 601.0})], early, "hourly")
    held.pulled(SPY, SEEN, "hourly")
    shared.log_pull(SPY, mine, "ok", horizon="hourly")  # it returned the values already held
    shared.pulled(SPY, mine, "hourly")
    before = shared.raw_records(SPY, "hourly")
    found = volume_seed.seed(FakeVolume(held.root), shared, [(SPY, "hourly")], LATER)
    assert found == {"yahoo-finance/SPY@hourly": "refreshed"}
    assert shared.raw_records(SPY, "hourly") == before


def _corrected(tmp_path, local_pull):
    """A Volume that corrected SPY after its last pull, and a local cache with the old value."""
    held, shared = Store(tmp_path / "volume"), Store(tmp_path / "shared")
    bar = "2026-11-27T05:00:00+00:00"
    for store in (held, shared):
        store.record(SPY, [Bar(bar, {"Close": 600.0})], SEEN)
    held.pulled(SPY, SEEN)
    shared.pulled(SPY, local_pull)
    path = tmp_path / "corrections.jsonl"
    known = datetime(2026, 11, 28, tzinfo=UTC).timestamp()
    row = {"dataset": SPY.dataset, "symbol": SPY.symbol, "time": bar, "old": {"Close": 600.0},
           "values": {"Close": 606.0, "known": known}}  # fmt: skip
    path.write_text(json.dumps(row) + "\n")
    fixed = datetime(2026, 12, 3, tzinfo=UTC)
    migrations.append_revisions(held, path, fixed, apply=True)
    return held, shared, fixed


def test_a_correction_reaches_a_local_series_that_the_volume_has_not_pulled_since(tmp_path):
    held, shared, fixed = _corrected(tmp_path, SEEN)  # the same last pull (#4892)
    volume = FakeVolume(held.root)
    key = "yahoo-finance/SPY"
    assert volume_seed.seed(volume, shared, [(SPY, "daily")], LATER) == {key: "refreshed"}
    assert shared.raw_records(SPY) == held.raw_records(SPY)
    assert shared.bars(SPY)[-1].values["Close"] == 606.0
    assert shared.last_pull(SPY) == SEEN and shared.last_action("corrections", key) == fixed
    volume.reads.clear()  # the correction is taken once
    assert volume_seed.seed(volume, shared, [(SPY, "daily")], LATER) == {key: "local"}
    assert volume.reads == ["state.json"]


def test_a_correction_keeps_a_later_local_pull(tmp_path):
    mine = datetime(2026, 12, 4, tzinfo=UTC)  # this machine pulled after the correction
    held, shared, _ = _corrected(tmp_path, mine)
    shared.log_pull(SPY, mine, "ok")
    found = volume_seed.seed(FakeVolume(held.root), shared, [(SPY, "daily")], LATER)
    assert found == {"yahoo-finance/SPY": "refreshed"}
    assert shared.bars(SPY)[-1].values["Close"] == 606.0
    assert shared.last_pull(SPY) == mine  # not moved back to the Volume's


def test_a_new_copy_holds_the_corrections_already(tmp_path):
    held, _, fixed = _corrected(tmp_path, SEEN)
    fresh = Store(tmp_path / "fresh")
    volume = FakeVolume(held.root)
    key = "yahoo-finance/SPY"
    assert volume_seed.seed(volume, fresh, [(SPY, "daily")], LATER) == {key: "seeded"}
    assert fresh.last_pull(SPY) == SEEN and fresh.last_action("corrections", key) == fixed
    assert volume_seed.seed(volume, fresh, [(SPY, "daily")], LATER) == {key: "local"}


def test_a_local_series_with_no_pull_time_takes_the_volume_s_copy(tmp_path):
    volume, _ = _volume(tmp_path)
    shared = Store(tmp_path / "shared")
    shared.record(SPY, [Bar("2026-11-19T05:00:00+00:00", {"Close": 590.0})], SEEN)
    assert volume_seed.seed(volume, shared, [(SPY, "daily")], LATER) == {
        "yahoo-finance/SPY": "refreshed"}  # fmt: skip
    assert shared.last_pull(SPY) == SEEN


def test_a_due_local_series_stays_when_the_volume_can_t_show_a_newer_copy(tmp_path):
    volume, held = _volume(tmp_path)
    shared = Store(tmp_path / "shared")
    shared.record(VIX, [Bar("2026-11-19T00:00:00+00:00", {"value": 20.0})], SEEN)
    # The Volume holds VIX but has no pull time for it.
    found = volume_seed.seed(volume, shared, [(VIX, "daily"), (SPY, "daily")], LATER)
    assert found == {"fred/VIXCLS": "local", "yahoo-finance/SPY": "seeded"}  # the next one too
    assert volume.reads == ["state.json", "observations/yahoo-finance/SPY.jsonl"]
    # A pull time on the Volume, but its file is gone: the local copy stays.
    held.pulled(VIX, LATER)
    (held.root / held.file(VIX)).unlink()
    found = volume_seed.seed(volume, shared, [(VIX, "daily"), (GONE, "daily")], LATER)
    assert found == {"fred/VIXCLS": "local", "fred/NOPE": "not on the Volume"}
    assert shared.bars(VIX)[0].values["value"] == 20.0 and shared.last_pull(VIX) is None


def test_a_state_with_no_pulls_seeds_with_no_last_pull(tmp_path):
    volume, held = _volume(tmp_path)
    (held.root / "state.json").write_text(json.dumps({"actions": {}}))
    shared = Store(tmp_path / "shared")
    assert volume_seed.seed(volume, shared, [(SPY, "daily")]) == {"yahoo-finance/SPY": "seeded"}
    assert shared.last_pull(SPY) is None


def test_a_volume_with_no_state_seeds_with_no_last_pull(tmp_path):
    volume, held = _volume(tmp_path)
    (held.root / "state.json").unlink()
    shared = Store(tmp_path / "shared")
    assert volume_seed.seed(volume, shared, [(VIX, "daily")]) == {"fred/VIXCLS": "seeded"}
    assert shared.last_pull(VIX) is None and shared.bars(VIX)[0].values["value"] == 16.0
    assert json.loads((held.root / held.file(VIX)).read_text().splitlines()[0])["time"]


def test_the_top_up_fetches_only_what_the_volume_lacks(tmp_path):
    volume, _ = _volume(tmp_path)
    shared = Store(tmp_path / "shared")
    volume_seed.seed(volume, shared, [(SPY, "daily")])
    asked = []

    def fetch(symbol, horizon, last):
        asked.append(last)
        return [Bar("2026-11-30T05:00:00+00:00", {"Close": 612.0})]

    later = datetime(2026, 12, 3, tzinfo=UTC)  # the seeded pull is a day old: due again
    assert pull(shared, {"yahoo-finance": fetch}, {(SPY, "daily"): "daily"}, later) == {
        "yahoo-finance/SPY": "ok"}  # fmt: skip
    assert asked == ["2026-11-27T05:00:00+00:00"]  # from the Volume's last bar, not from scratch
    same_day = datetime(2026, 12, 1, 12, tzinfo=UTC)  # within a day of the Volume's last pull
    fresh = Store(tmp_path / "fresh")
    volume_seed.seed(volume, fresh, [(SPY, "daily")])
    assert pull(fresh, {"yahoo-finance": fetch}, {(SPY, "daily"): "daily"}, same_day) == {
        "yahoo-finance/SPY": "not due"}  # fmt: skip


def test_a_volume_needs_credentials(tmp_path, monkeypatch):
    monkeypatch.undo()  # conftest stops every other test from reading the Volume
    assert volume_seed.from_env({}, tmp_path) is None
    assert volume_seed.from_env({"MODAL_TOKEN_ID": "a"}, tmp_path) is None  # half a token
    looked = []

    class Modal:
        class Volume:
            @staticmethod
            def from_name(name):
                looked.append(name)
                return "volume"

    monkeypatch.setitem(__import__("sys").modules, "modal", Modal)
    tokens = {"MODAL_TOKEN_ID": "a", "MODAL_TOKEN_SECRET": "b"}
    assert volume_seed.from_env(tokens, tmp_path) == "volume"
    (tmp_path / ".modal.toml").write_text("[default]\n")
    assert volume_seed.from_env({}, tmp_path) == "volume"
    assert looked == ["open-familyoffice-data"] * 2
    # With no arguments it reads this process's environment and this user's home folder.
    empty = tmp_path / "empty"
    empty.mkdir()
    monkeypatch.setattr(Path, "home", lambda: empty)
    monkeypatch.delenv("MODAL_TOKEN_ID", raising=False)
    monkeypatch.delenv("MODAL_TOKEN_SECRET", raising=False)
    assert volume_seed.from_env() is None
    monkeypatch.setenv("MODAL_TOKEN_ID", "a")
    monkeypatch.setenv("MODAL_TOKEN_SECRET", "b")
    assert volume_seed.from_env() == "volume"
    monkeypatch.delenv("MODAL_TOKEN_ID")
    monkeypatch.setattr(Path, "home", lambda: tmp_path)  # its .modal.toml
    assert volume_seed.from_env() == "volume"


def test_the_report_counts_each_status():
    statuses = {"a": "seeded", "b": "seeded", "c": "local", "d": "not on the Volume",
                "e": "refreshed"}  # fmt: skip
    assert volume_seed.report(statuses) == (
        "seeded 2 series from the Volume, 1 refreshed from it, 1 already local, 1 not on the Volume"
    )


def test_a_backtest_seeds_its_cache_or_says_it_pulls_from_the_providers(tmp_path, capsys):
    import importlib
    import sys

    sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
    backtest = importlib.import_module("backtest")
    volume, _ = _volume(tmp_path)
    shared = Store(tmp_path / "shared")
    backtest.seed_cache(shared, {(SPY, "daily"): "daily"}, volume)
    assert "seeded 1 series from the Volume" in capsys.readouterr().err
    assert shared.bars(SPY)[0].values["Close"] == 601.0
    backtest.seed_cache(Store(tmp_path / "other"), {(SPY, "daily"): "daily"})  # no Volume
    assert "no Modal credentials" in capsys.readouterr().err
    assert not (tmp_path / "other").exists()


def test_a_cache_that_holds_every_series_not_due_never_reads_the_volume(tmp_path):
    volume, _ = _volume(tmp_path)
    shared = Store(tmp_path / "shared")
    volume_seed.seed(volume, shared, [(SPY, "daily")])
    volume.reads.clear()
    # A remote call starts Modal's threads, which then run beside the harness (#1771).
    same_day = datetime(2026, 12, 1, 12, tzinfo=UTC)  # the Volume's pull: not due
    assert volume_seed.seed(volume, shared, [(SPY, "daily")], same_day) == {
        "yahoo-finance/SPY": "local"}  # fmt: skip
    assert volume.reads == []
    found = volume_seed.seed(volume, shared, [(SPY, "daily"), (VIX, "daily")], same_day)
    assert found == {"yahoo-finance/SPY": "local", "fred/VIXCLS": "seeded"}  # the next one too


def test_the_seed_apart_starts_no_child_when_every_series_is_local_and_not_due(
    tmp_path, monkeypatch
):
    shared = Store(tmp_path / "shared")
    shared.record(SPY, [Bar("2026-11-30T05:00:00+00:00", {"Close": 610.0})], SEEN, "hourly")
    shared.pulled(SPY, SEEN, "hourly")
    monkeypatch.setattr(volume_seed, "ProcessPoolExecutor", None)  # a child would fail here
    plan = {(SPY, "hourly"): "hourly"}  # the backtest's plan: its keys are the series
    assert volume_seed.seed_apart(shared, plan, SEEN) == {"yahoo-finance/SPY@hourly": "local"}
    shared.pulled(SPY, datetime.now(UTC), "hourly")  # with no time given, the run is now
    assert volume_seed.seed_apart(shared, plan) == {"yahoo-finance/SPY@hourly": "local"}


def test_the_seed_apart_seeds_in_a_child_process(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))  # the child's Path.home(), with no .modal.toml
    monkeypatch.delenv("MODAL_TOKEN_ID", raising=False)
    monkeypatch.delenv("MODAL_TOKEN_SECRET", raising=False)
    shared = Store(tmp_path / "shared")
    shared.record(SPY, [Bar("2026-11-30T05:00:00+00:00", {"Close": 610.0})], SEEN, "hourly")
    pools, real = [], volume_seed.ProcessPoolExecutor
    context = volume_seed.multiprocessing.get_context

    def pool(**kwargs):
        pools.append((kwargs["max_workers"], kwargs["mp_context"].get_start_method()))
        return real(**kwargs)

    def asked(method):  # macOS spawns by default and Linux forks, so record the method asked for
        pools.append(method)
        return context(method)

    monkeypatch.setattr(volume_seed, "ProcessPoolExecutor", pool)
    monkeypatch.setattr(volume_seed.multiprocessing, "get_context", asked)
    # The spawned child doesn't see conftest's patch, so it reads the real credentials: none.
    shared.pulled(SPY, SEEN, "hourly")  # not due, but VIX is missing, so a child starts
    found = volume_seed.seed_apart(shared, [(SPY, "hourly"), (VIX, "daily")], SEEN)
    assert found == {"yahoo-finance/SPY@hourly": "local", "fred/VIXCLS": "not on the Volume"}
    assert pools == ["spawn", (1, "spawn")]  # one child, with none of this process's threads
    pools.clear()  # a local series that is due starts a child too
    assert volume_seed.seed_apart(shared, [(SPY, "hourly")], LATER) == {
        "yahoo-finance/SPY@hourly": "local"}  # fmt: skip
    assert pools == ["spawn", (1, "spawn")]


def test_the_child_seeds_from_the_credentials_volume(tmp_path, monkeypatch):
    volume, _ = _volume(tmp_path)
    shared = tmp_path / "shared"
    needed = [(SPY, "hourly"), (VIX, "daily")]
    gone = "not on the Volume"
    assert volume_seed.seed_from_env(shared, needed, SEEN) == {  # conftest: no credentials
        "yahoo-finance/SPY@hourly": gone, "fred/VIXCLS": gone}  # fmt: skip
    monkeypatch.setattr(volume_seed, "from_env", lambda: volume)
    assert volume_seed.seed_from_env(shared, needed, SEEN) == {
        "yahoo-finance/SPY@hourly": "seeded", "fred/VIXCLS": "seeded"}  # fmt: skip
    volume.reads.clear()  # SPY was pulled at SEEN, so it is not due at SEEN: no read
    assert volume_seed.seed_from_env(shared, [(SPY, "hourly")], SEEN) == {
        "yahoo-finance/SPY@hourly": "local"}  # fmt: skip
    assert volume.reads == []
    monkeypatch.setattr(volume_seed, "from_env", lambda: None)
    assert volume_seed.seed_from_env(shared, needed, SEEN) == {  # now local
        "yahoo-finance/SPY@hourly": "local", "fred/VIXCLS": "local"}  # fmt: skip


def test_a_backtest_with_credentials_seeds_apart_from_its_harness(tmp_path, capsys, monkeypatch):
    import importlib
    import sys

    sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
    backtest = importlib.import_module("backtest")
    asked = []
    monkeypatch.setattr(volume_seed, "from_env", lambda: "volume")  # credentials, no call made
    monkeypatch.setattr(volume_seed, "seed_apart",
                        lambda shared, plan: asked.append(plan) or {"a": "seeded"})  # fmt: skip
    backtest.seed_cache(Store(tmp_path / "shared"), {(SPY, "daily"): "daily"})
    assert asked == [{(SPY, "daily"): "daily"}]
    assert "seeded 1 series from the Volume" in capsys.readouterr().err


def test_with_no_time_given_the_seed_runs_at_the_current_utc_time(tmp_path, monkeypatch):
    volume, _ = _volume(tmp_path)
    shared = Store(tmp_path / "shared")
    shared.record(SPY, [Bar("2026-11-30T05:00:00+00:00", {"Close": 610.0})], SEEN)
    shared.pulled(SPY, LATER)
    zones = []

    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            zones.append(tz)
            return LATER

    monkeypatch.setattr(volume_seed, "datetime", Clock)
    monkeypatch.setattr(volume_seed, "ProcessPoolExecutor", None)  # a child would fail here
    assert volume_seed.seed(volume, shared, [(SPY, "daily")]) == {"yahoo-finance/SPY": "local"}
    assert volume_seed.seed_apart(shared, [(SPY, "daily")]) == {"yahoo-finance/SPY": "local"}
    assert zones == [UTC, UTC] and volume.reads == []  # not due at LATER: the Volume isn't read


def test_the_child_gets_the_run_s_time_and_the_store_s_lock(tmp_path, monkeypatch):
    # #3198: a locked shared cache stays locked in the child that seeds it.
    asked = []

    class Here:  # a pool that runs the child's work here, and records its arguments
        def __init__(self, **_kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *_exc):
            return False

        def submit(self, work, *args):
            asked.append(args)
            from concurrent.futures import Future

            done = Future()
            done.set_result(work(*args))
            return done

    seen = []
    monkeypatch.setattr(volume_seed, "ProcessPoolExecutor", Here)
    monkeypatch.setattr(volume_seed, "from_env", lambda: "volume")
    monkeypatch.setattr(volume_seed, "seed", lambda _v, shared, needed, now: seen.append(
        (shared.root, shared.locked, now)) or {"fred/VIXCLS": "seeded"})  # fmt: skip
    for locked in (True, False):
        shared = Store(tmp_path / "shared", locked=locked)
        found = volume_seed.seed_apart(shared, [(VIX, "daily")], SEEN)
        assert found == {"fred/VIXCLS": "seeded"}
        assert asked[-1] == (shared.root, [(VIX, "daily")], SEEN, locked)
        assert seen[-1] == (shared.root, locked, SEEN)


def test_a_due_hourly_series_reads_its_own_last_pull_not_the_daily_one(tmp_path):
    volume, _ = _volume(tmp_path)
    shared = Store(tmp_path / "shared")
    shared.record(SPY, [Bar("2026-11-30T14:30:00+00:00", {"Close": 610.0})], SEEN, "hourly")
    shared.pulled(SPY, datetime(2026, 12, 2, tzinfo=UTC), "hourly")  # after the Volume's
    # No daily pull here: read as the hourly one's, it would take the Volume's older copy.
    assert volume_seed.seed(volume, shared, [(SPY, "hourly")], LATER) == {
        "yahoo-finance/SPY@hourly": "local"}  # fmt: skip
    assert shared.bars(SPY, "hourly")[-1].values["Close"] == 610.0
