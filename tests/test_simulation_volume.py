"""phases/simulation_volume.py: share the cached simulations through the Modal Volume (#3216)."""

from __future__ import annotations

import json
import subprocess
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest
from modal.exception import NotFoundError, ResourceExhaustedError

from open_familyoffice.backtests import BACKTESTS
from open_familyoffice.phases import simulated
from open_familyoffice.phases import simulation_volume as sv
from open_familyoffice.store import patient, volume_seed

AT = datetime(2026, 12, 1, 9, 7, 5, 123456, tzinfo=UTC)
KIND, UNIT = "strategies", "s"


class FakeVolume:
    """A Volume in a local folder, which records each upload, read and removal."""

    def __init__(self, root: Path):
        self.root, self.puts, self.reads, self.removed = root, [], [], []

    def listdir(self, path):
        if not (self.root / path).is_dir():
            raise NotFoundError("No such file or directory")  # as Modal's own Volume does
        return [SimpleNamespace(path=f"{path}/{p.name}", size=p.stat().st_size)
                for p in (self.root / path).iterdir()]  # fmt: skip

    def read_file(self, path):
        self.reads.append(path)
        data = (self.root / path).read_bytes()
        return [data[:3], data[3:]]

    @contextmanager
    def batch_upload(self, force=False):
        assert force  # a rerun at the same time replaces its bundle
        yield SimpleNamespace(put_file=self._put)

    def _put(self, local, remote):
        assert remote.startswith("/simulations/")
        self.puts.append(Path(remote).name)
        target = self.root / remote.lstrip("/")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(Path(local).read_bytes())

    def remove_file(self, path):
        self.removed.append(path)
        (self.root / path).unlink()


@pytest.fixture
def volume(tmp_path):
    return FakeVolume(tmp_path / "volume")


def _bundle(root: Path, at=AT, data=b"bundle", record="record", unit=UNIT) -> Path:
    """A local bundle, bound to a record unless ``record`` is None."""
    path = simulated.path(KIND, unit, at, root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    if record is not None:
        simulated.bind(KIND, unit, at, record, root)
    return path


def _bound(root: Path, record: str, at=AT) -> bool:
    return simulated.bound(KIND, UNIT, at, record, root)


@pytest.mark.parametrize("at", [AT, AT.replace(microsecond=0),
                                datetime.fromisoformat("2026-12-01T09:07:05-05:30")])  # fmt: skip
def test_a_file_s_name_gives_its_time(at):
    assert sv.at_of(simulated.path(KIND, UNIT, at, Path()).name) == at


def test_a_shared_bundle_judges_its_record_on_another_machine(tmp_path, volume):
    one, two = tmp_path / "one", tmp_path / "two"
    _bundle(one)
    assert sv.share(volume, one, KIND, UNIT, AT, True, None) == []
    assert sv.fetch(volume, two, KIND, (UNIT, AT, "record")) == AT
    assert simulated.path(KIND, UNIT, AT, two).read_bytes() == b"bundle"
    assert _bound(two, "record") and not _bound(two, "other")


def test_a_bundle_that_was_damaged_on_the_volume_is_refused(tmp_path, volume, capsys):  # #4372
    one, two = tmp_path / "one", tmp_path / "two"
    _bundle(one)
    sv.share(volume, one, KIND, UNIT, AT, True, None)
    remote = simulated.path(KIND, UNIT, AT, volume.root / "simulations")
    remote.write_bytes(b"bundlf")  # as long as the one that was shared
    with pytest.raises(ValueError, match="is damaged: its SHA-256 differs"):
        sv.fetch(volume, two, KIND, (UNIT, AT, "record"))
    assert not simulated.path(KIND, UNIT, AT, two).exists()
    assert sv.fetch_all(volume, two, KIND, [(UNIT, AT, "record")]) == {}
    assert "is damaged" in capsys.readouterr().err
    remote.write_bytes(b"bundle")
    assert sv.fetch(volume, two, KIND, (UNIT, AT, "record")) == AT
    total = simulated.checksum(KIND, UNIT, AT, two)
    assert total.read_text() == simulated.checksum(KIND, UNIT, AT, one).read_text()


def test_a_share_keeps_the_checksum_that_the_simulation_wrote(tmp_path, volume):  # #4372
    one = tmp_path / "one"
    simulated.write_bundle(KIND, UNIT, AT, b"bundle", one)
    simulated.path(KIND, UNIT, AT, one).write_bytes(b"bundlf")  # damaged before the upload
    simulated.bind(KIND, UNIT, AT, "record", one)
    sv.share(volume, one, KIND, UNIT, AT, True, None)
    with pytest.raises(ValueError, match="is damaged"):
        sv.fetch(volume, tmp_path / "two", KIND, (UNIT, AT, "record"))


def test_a_bundle_bound_to_no_record_is_not_shared(tmp_path, volume):
    _bundle(tmp_path, record=None)
    assert sv.share(volume, tmp_path, KIND, UNIT, AT, True, AT) == []
    simulated.path(KIND, UNIT, AT, tmp_path).unlink()
    simulated.sidecar(KIND, UNIT, AT, tmp_path).write_text("x")
    assert sv.share(volume, tmp_path, KIND, UNIT, AT, True, AT) == []
    assert volume.puts == []


def test_a_rejudge_adds_its_record_and_uploads_no_bundle_again(tmp_path, volume):
    one, two = tmp_path / "one", tmp_path / "two"
    path = _bundle(one)
    sv.share(volume, one, KIND, UNIT, AT, True, None)
    _bundle(two, record="branch")  # the same bundle, with another machine's new record
    volume.puts.clear()
    sv.share(volume, two, KIND, UNIT, AT, False, None)
    assert volume.puts == [simulated.sidecar(KIND, UNIT, AT, one).name]
    for record in ("record", "branch"):  # main's record stays bound beside the branch's
        assert sv.fetch(volume, one, KIND, (UNIT, AT, record)) == AT and _bound(one, record)
    assert simulated.path(KIND, UNIT, AT, one) == path


def test_a_rejudge_of_a_bundle_that_the_volume_lacks_uploads_both(tmp_path, volume):
    _bundle(tmp_path)
    sv.share(volume, tmp_path, KIND, UNIT, AT, False, None)
    assert len(volume.puts) == 3
    (volume.root / "simulations/strategies/s" / simulated.sidecar(KIND, UNIT, AT).name).unlink()
    sv.share(volume, tmp_path, KIND, UNIT, AT, False, None)  # only the sidecar went
    assert len(volume.puts) == 4


def test_a_new_simulation_replaces_the_copy_and_forgets_its_records(tmp_path, volume):
    one, two = tmp_path / "one", tmp_path / "two"
    _bundle(one, record="old")
    sv.share(volume, one, KIND, UNIT, AT, True, None)
    _bundle(two, data=b"newer!", record="new")  # as long as the old one: the size says nothing
    sv.share(volume, two, KIND, UNIT, AT, True, None)
    assert sv.fetch(volume, tmp_path / "three", KIND, (UNIT, AT, "old")) is None
    assert sv.fetch(volume, tmp_path / "three", KIND, (UNIT, AT, "new")) == AT


def test_the_volume_keeps_the_two_newest_and_main_s(tmp_path, volume):
    times = [AT + timedelta(days=i) for i in range(5)]
    for at in times[:4]:
        _bundle(tmp_path, at)
        assert sv.share(volume, tmp_path, KIND, UNIT, at, True, None) == []  # main not readable
    _bundle(tmp_path, times[4])
    gone = sv.share(volume, tmp_path, KIND, UNIT, times[4], True, times[1])
    assert gone == [times[0], times[2]]
    assert len(volume.removed) == 6  # each with its sidecar and its checksum
    left = {sv.at_of(n) for n in sv.held(volume, KIND, UNIT) if n.endswith(sv.BUNDLE)}
    assert left == {times[1], times[3], times[4]}
    # An older bundle that was just made stays too.
    _bundle(tmp_path, times[0])
    assert sv.share(volume, tmp_path, KIND, UNIT, times[0], True, times[1]) == []


def test_a_modal_bundle_has_no_sidecar_and_is_the_newest(tmp_path, volume):
    remote = volume.root / "simulations"
    _bundle(remote, AT - timedelta(days=1))
    _bundle(remote, AT, b"modal", None)
    assert sv.fetch(volume, tmp_path, KIND, (UNIT, None, None)) == AT
    assert simulated.path(KIND, UNIT, AT, tmp_path).read_bytes() == b"modal"
    assert not simulated.sidecar(KIND, UNIT, AT, tmp_path).exists()
    assert sv.fetch(volume, tmp_path, KIND, (UNIT, AT, "record")) is None  # it names no record
    # A bundle is removed also when it has no sidecar.
    for day in (1, 2):
        _bundle(tmp_path, AT + timedelta(days=day))
        sv.share(volume, tmp_path, KIND, UNIT, AT + timedelta(days=day), True, AT - timedelta(1))
    assert [Path(p).name for p in volume.removed] == [simulated.path(KIND, UNIT, AT).name]


def test_a_unit_or_a_time_that_the_volume_lacks_gives_none(tmp_path, volume):
    assert sv.held(volume, KIND, UNIT) == {}
    assert sv.fetch(volume, tmp_path, KIND, (UNIT, None, None)) is None
    _bundle(volume.root / "simulations")
    assert sv.fetch(volume, tmp_path, KIND, (UNIT, AT + timedelta(1), "record")) is None
    assert volume.reads == []


def test_a_fetch_replaces_another_bundle_and_drops_its_records(tmp_path, volume):
    _bundle(volume.root / "simulations", data=b"theirs!", record="theirs")
    _bundle(tmp_path, data=b"own", record="own")
    assert sv.fetch(volume, tmp_path, KIND, (UNIT, AT, "theirs")) == AT
    assert simulated.path(KIND, UNIT, AT, tmp_path).read_bytes() == b"theirs!"
    assert _bound(tmp_path, "theirs") and not _bound(tmp_path, "own")
    volume.reads.clear()  # now the sizes agree, so only the sidecar is read
    assert sv.fetch(volume, tmp_path, KIND, (UNIT, AT, "theirs")) == AT
    assert [Path(p).suffix for p in volume.reads] == [".record"]


@pytest.fixture
def slept(monkeypatch):
    pauses = []
    monkeypatch.setattr(patient.time, "sleep", pauses.append)
    monkeypatch.setattr(sv, "main_run", lambda kind, unit: None)
    return pauses


def _refuse(volume, method, times, error):
    """Make the first calls of one of the Volume's methods fail."""
    real, left = getattr(volume, method), [error] * times

    def call(path):
        if left:
            raise left.pop()
        return real(path)

    setattr(volume, method, call)


@pytest.mark.parametrize("method", ["listdir", "read_file"])
def test_a_read_that_the_rate_limit_refuses_is_asked_again(tmp_path, volume, slept, method):
    one, two, three = tmp_path / "one", tmp_path / "two", tmp_path / "three"
    _bundle(one)
    sv.share_all(volume, one, KIND, [(UNIT, AT)], True)
    _bundle(two, record="branch")
    volume.puts.clear()
    _refuse(volume, method, 2, ResourceExhaustedError("Rate limit exceeded."))
    assert sv.share_all(volume, two, KIND, [(UNIT, AT)], False) == []
    assert slept == [15, 30]
    assert volume.puts == [simulated.sidecar(KIND, UNIT, AT).name]  # no bundle again
    _refuse(volume, method, 1, ResourceExhaustedError("Rate limit exceeded."))
    assert sv.fetch_all(volume, three, KIND, [(UNIT, AT, "record")]) == {UNIT: AT}
    assert slept == [15, 30, 15]
    assert _bound(three, "record") and _bound(three, "branch")  # both machines' records


@pytest.mark.parametrize(("error", "waits"), [
    (ResourceExhaustedError("Rate limit exceeded."), [15, 30, 60, 120]),
    (ConnectionError("gone"), []),
])  # fmt: skip
def test_a_refused_listing_is_reported_and_changes_nothing(
        tmp_path, volume, slept, capsys, error, waits):  # fmt: skip
    one, two = tmp_path / "one", tmp_path / "two"
    _bundle(one)
    sv.share_all(volume, one, KIND, [(UNIT, AT)], True)
    _bundle(two, record="branch")
    volume.puts.clear()
    _refuse(volume, "listdir", 10, error)
    assert sv.share_all(volume, two, KIND, [(UNIT, AT)], False) == [
        f"{UNIT}: simulation not shared: {type(error).__name__}: {error}"]  # fmt: skip
    assert slept == waits
    assert volume.puts == []  # the Volume's sidecar still names the first machine's record
    assert sv.fetch_all(volume, two, KIND, [(UNIT, AT, "record")]) == {}
    assert f"{UNIT}: simulation not fetched: {error}" in capsys.readouterr().err


def test_main_run_reads_the_record_on_main(monkeypatch):
    calls = []

    def run(args, **kw):
        calls.append((args, kw))
        return SimpleNamespace(stdout=json.dumps({"run": AT.isoformat()}))

    monkeypatch.setattr(subprocess, "run", run)
    assert sv.main_run("strategies", "s") == sv.main_run("portfolios", "p") == AT
    how = {"cwd": BACKTESTS.parent, "capture_output": True, "text": True, "check": True}
    assert calls == [(["git", "show", "origin/main:backtests/s.json"], how),
                     (["git", "show", "origin/main:backtests/portfolios/p.json"], how)]  # fmt: skip

    def fails(*_a, **_k):
        raise subprocess.CalledProcessError(128, "git")

    monkeypatch.setattr(subprocess, "run", fails)
    assert sv.main_run("strategies", "s") is None


def test_one_unit_that_fails_does_not_stop_the_others(tmp_path, volume, monkeypatch, capsys):
    monkeypatch.setattr(sv, "main_run", lambda kind, unit: None)
    for unit in ("a", "b"):
        _bundle(tmp_path, unit=unit)
    real = volume._put

    def put(local, remote):
        if "/a/" in remote:
            raise ConnectionError("gone")
        real(local, remote)

    volume._put = put
    items = [("a", AT), ("b", AT)]
    assert sv.share_all(volume, tmp_path, KIND, items, True) == [
        "a: simulation not shared: ConnectionError: gone"]  # fmt: skip
    two = tmp_path / "two"
    wants = [(u, AT, "record") for u in ("a", "b")]
    assert sv.fetch_all(volume, two, KIND, wants) == {"b": AT}
    volume.read_file = lambda path: (_ for _ in ()).throw(ConnectionError("gone"))
    assert sv.fetch_all(volume, tmp_path / "three", KIND, wants) == {}
    assert "b: simulation not fetched: gone" in capsys.readouterr().err


def test_each_unit_is_shared_with_its_own_record_on_main(tmp_path, volume, monkeypatch):
    calls, bars = [], []
    monkeypatch.setattr(sv, "Progress", lambda what, n: (
        bars.append((what, n)) or SimpleNamespace(step=lambda: bars.append("step"))))  # fmt: skip
    monkeypatch.setattr(sv, "main_run", lambda kind, unit: (kind, unit, "on main"))
    monkeypatch.setattr(sv, "share", lambda *args: calls.append(args))
    assert sv.share_all(volume, tmp_path, KIND, [("a", AT), ("b", AT)], False) == []
    assert calls == [(volume, tmp_path, KIND, u, AT, False, (KIND, u, "on main")) for u in "ab"]
    sv.fetch_all(volume, tmp_path, KIND, [("a", None, None)])
    assert bars == [("simulations shared", 2), "step", "step", ("simulations looked up", 1), "step"]


def test_the_work_runs_in_one_spawned_child_with_the_credentials_volume(monkeypatch, volume):
    made = []

    class Pool:
        """A pool that runs its task here and records how it was made."""

        def __init__(self, **kw):
            made.append(kw)

        def __enter__(self):
            return self

        def __exit__(self, *_exc):
            return None

        def submit(self, task, *args):
            return SimpleNamespace(result=lambda: task(*args))

    monkeypatch.setattr(volume_seed, "from_env", lambda: volume)
    monkeypatch.setattr(sv, "ProcessPoolExecutor", Pool)
    assert sv._apart(lambda *args: args, 1, 2) == (volume, 1, 2)
    assert made[0]["max_workers"] == 1
    assert made[0]["mp_context"].get_start_method() == "spawn"


def test_a_backtest_s_upload_is_fresh_by_default(tmp_path, monkeypatch, volume):
    calls = []
    monkeypatch.setattr(volume_seed, "from_env", lambda: volume)
    monkeypatch.setattr(sv, "_apart", lambda *args: calls.append(args) or [])
    sv.share_apart(KIND, [(UNIT, AT)], root=tmp_path)
    sv.share_apart(KIND, [(UNIT, AT)], False, tmp_path)
    assert calls == [(sv.share_all, tmp_path, KIND, [(UNIT, AT)], f) for f in (True, False)]


def test_with_no_credentials_nothing_runs(tmp_path, monkeypatch):
    monkeypatch.setattr(sv, "_apart", lambda *_a: pytest.fail("a child started"))
    sv.share_apart(KIND, [(UNIT, AT)])
    assert sv.fetch_apart(KIND, [(UNIT, AT, None)]) == {}
    monkeypatch.setattr(volume_seed, "from_env", lambda: object())
    sv.share_apart(KIND, [])  # nothing to do
    assert sv.fetch_apart(KIND, []) == {}


def test_with_credentials_the_work_runs_apart_on_the_cache(tmp_path, monkeypatch, capsys, volume):
    monkeypatch.setattr(volume_seed, "from_env", lambda: volume)
    monkeypatch.setattr(sv, "main_run", lambda kind, unit: None)
    monkeypatch.setattr(sv, "_apart", lambda work, *args: sv._from_env(work, args))
    _bundle(simulated.default_root())
    sv.share_apart(KIND, [(UNIT, AT)])
    assert len(volume.puts) == 3
    sv.share_apart(KIND, [(UNIT, AT)], fresh=False)
    assert len(volume.puts) == 4
    assert sv.fetch_apart(KIND, [(UNIT, AT, "record")], tmp_path / "two") == {UNIT: AT}
    assert _bound(tmp_path / "two", "record")
    capsys.readouterr()

    def dies(*_a):
        raise RuntimeError("the child died")

    monkeypatch.setattr(sv, "_apart", dies)
    sv.share_apart(KIND, [(UNIT, AT)])
    assert "simulations not shared: RuntimeError: the child died" in capsys.readouterr().err
