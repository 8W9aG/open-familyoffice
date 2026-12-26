"""Safe writes for a store that several processes use at once (#3198)."""

import json
import threading
from datetime import UTC, datetime

import pytest

from open_familyoffice.storage import files
from open_familyoffice.store.store import Store
from open_familyoffice.units import Source

NOW = datetime(2026, 12, 16, tzinfo=UTC)
SPY = Source("prices", "SPY")


def test_an_atomic_write_makes_the_folder_and_leaves_no_part(tmp_path):
    path = tmp_path / "a" / "b.json"
    files.write_atomic(path, "héllo\n")
    assert path.read_bytes() == "héllo\n".encode()
    files.write_atomic(path, b"\x00\x01")
    assert path.read_bytes() == b"\x00\x01"
    assert [f.name for f in path.parent.iterdir()] == ["b.json"]


def test_a_cut_atomic_write_keeps_the_old_file_and_removes_its_part(tmp_path, monkeypatch):
    path = tmp_path / "b.json"
    path.write_text("old")

    def cut(_src, _dst):
        raise OSError("stopped")

    monkeypatch.setattr(files.os, "replace", cut)
    with pytest.raises(OSError, match="stopped"):
        files.write_atomic(path, "new")
    assert path.read_text() == "old"
    assert [f.name for f in tmp_path.iterdir()] == ["b.json"]


def test_two_atomic_writes_use_two_part_files(tmp_path, monkeypatch):
    parts, real = [], files.os.replace
    monkeypatch.setattr(files.os, "replace", lambda a, b: (parts.append(a), real(a, b)))
    files.write_atomic(tmp_path / "s.json", "1")
    files.write_atomic(tmp_path / "s.json", "2")
    assert len(set(parts)) == 2
    assert all(p.startswith(str(tmp_path / ".s.json.")) and p.endswith(".part") for p in parts)


def _run_while_locked(root, names, then, wait):
    """Run ``then`` in a thread while ``names`` are locked, and check whether it waited.

    Args:
        root: The store's folder.
        names: The names to hold.
        then: The function that the thread runs.
        wait: True when it must wait for the locks. It must then still run 0.3 s after its
            start. Else it must end while the locks are held.
    """
    thread = threading.Thread(target=then, daemon=True)
    with files.hold_locks(root, names):
        thread.start()
        thread.join(0.3 if wait else None)
        assert thread.is_alive() == wait
    thread.join()  # it ends once the locks are free


def _hold(root, names):
    """Take and free the locks of ``names``."""
    with files.hold_locks(root, names):
        pass


def test_a_lock_makes_another_holder_wait_and_frees_at_the_end(tmp_path):
    both = ["prices/TLT", "prices/SPY"]
    _run_while_locked(tmp_path, ["prices/SPY"], lambda: _hold(tmp_path, both), wait=True)
    _run_while_locked(tmp_path, ["prices/SPY"], lambda: _hold(tmp_path, ["prices/TLT"]), wait=False)
    _hold(tmp_path, ["prices/SPY"])  # free again
    assert sorted(f.name for f in (tmp_path / files.LOCKS).iterdir()) == [
        "prices%2FSPY.lock", "prices%2FTLT.lock"]  # fmt: skip


def test_a_name_is_quoted_into_one_file_in_the_folder(tmp_path):
    with files.hold_locks(tmp_path, ["../x", "a%2Fb", "a/b", "a/b"]):
        pass
    assert sorted(f.name for f in (tmp_path / files.LOCKS).iterdir()) == [
        "..%2Fx.lock", "a%252Fb.lock", "a%2Fb.lock"]  # fmt: skip


def test_no_names_lock_nothing_and_make_no_folder(tmp_path):
    with files.hold_locks(tmp_path, []):
        pass
    assert not tmp_path.joinpath(files.LOCKS).exists()


def test_a_locked_store_folds_its_state_under_the_lock(tmp_path):
    store = Store(tmp_path, locked=True)
    assert store.locked
    _run_while_locked(tmp_path, ["state.json"], lambda: store.pulled(SPY, NOW), wait=True)
    assert json.loads((tmp_path / "state.json").read_text())["pulls"] == {
        "prices/SPY": NOW.isoformat()}  # fmt: skip


def test_an_unlocked_store_takes_no_lock(tmp_path):
    store = Store(tmp_path)
    assert not store.locked
    _run_while_locked(tmp_path, ["state.json"], lambda: store.pulled(SPY, NOW), wait=False)
    assert [f.name for f in (tmp_path / files.LOCKS).iterdir()] == ["state.json.lock"]  # the test's


def test_a_file_s_lock_is_outside_its_folder_and_is_one_for_each_file(tmp_path, monkeypatch):
    monkeypatch.setattr(files.tempfile, "gettempdir", lambda: str(tmp_path / "tmp"))
    store = tmp_path / "store"
    store.mkdir()
    done = []

    def hold(path):
        with files.hold_file(path):
            done.append(path)

    path = store / "E0.jsonl"
    with files.hold_file(path):
        same = threading.Thread(target=hold, args=(store / ".." / "store" / "E0.jsonl",))
        same.start()
        hold(store / "E1.jsonl")
        same.join(0.3)
        assert same.is_alive() and done == [store / "E1.jsonl"]
    same.join(10)
    assert len(done) == 2
    assert list(store.iterdir()) == []
    locks = tmp_path / "tmp" / files.MACHINE / files.LOCKS
    assert len(list(locks.iterdir())) == 2


def test_a_file_s_lock_folder_is_open_to_this_user_only(tmp_path, monkeypatch):  # #4372
    monkeypatch.setattr(files.tempfile, "gettempdir", lambda: str(tmp_path / "tmp"))
    folder = tmp_path / "tmp" / files.MACHINE
    for _ in range(2):  # a new folder, and then one that an older version made
        with files.hold_file(tmp_path / "E0.jsonl"):
            assert folder.stat().st_mode & 0o777 == 0o700
        folder.chmod(0o755)


def test_a_lock_folder_that_another_user_can_control_is_refused(tmp_path, monkeypatch):  # #4372
    (tmp_path / "real").mkdir()
    (tmp_path / "link").symlink_to(tmp_path / "real")
    (tmp_path / "file").touch()
    for name in ("link", "file"):
        with pytest.raises(PermissionError, match=f"{name} is not a folder of this user"):
            files.private_folder(tmp_path / name)
    owner = files.os.getuid()
    monkeypatch.setattr(files.os, "getuid", lambda: owner + 1)
    with pytest.raises(PermissionError, match="real is not a folder of this user"):
        files.private_folder(tmp_path / "real")
