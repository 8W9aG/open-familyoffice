"""The disk memo of the site build's slow pure functions (site_cache/memo.py, #3353)."""

# Reads data: open_familyoffice

import multiprocessing
import os
import signal
import sqlite3
import sys
import textwrap
from pathlib import Path

import pytest

from open_familyoffice.site import labels, tearsheet, writeup
from open_familyoffice.site_cache import memo as site_memo

CALLS: list[tuple] = []


@site_memo.memo
def _square(x: int, *, plus: int = 0) -> dict[str, int]:
    """A pure function that counts its calls."""
    CALLS.append((x, plus))
    return {"value": x * x + plus}


@pytest.fixture(autouse=True)
def _no_calls():
    CALLS.clear()


def test_off_outside_active_so_each_call_computes(tmp_path):
    assert _square(3) == {"value": 9} and _square(3) == {"value": 9}
    assert len(CALLS) == 2
    assert not (tmp_path / site_memo.FOLDER).exists()


def test_a_second_build_reads_each_result_from_disk(tmp_path):
    with site_memo.active(tmp_path) as folder:
        assert _square(3) == {"value": 9}
        assert _square(3) == {"value": 9}  # in this build, from the results not yet saved
        assert _square(3, plus=1) == {"value": 10}  # another key
    assert CALLS == [(3, 0), (3, 1)]
    assert folder == tmp_path / site_memo.FOLDER
    (file,) = folder.iterdir()
    assert file.name == f"{__name__}._square-{site_memo.version(_square.__wrapped__)}.sqlite"
    with sqlite3.connect(file) as db:
        assert db.execute("SELECT count(*) FROM memo").fetchone() == (2,)
    db.close()
    site_memo._MEMOS[-1]._folder = None  # as a new process: read the file again
    with site_memo.active(tmp_path):
        assert _square(3) == {"value": 9} and _square(3, plus=1) == {"value": 10}
    assert CALLS == [(3, 0), (3, 1)]  # no new call


def test_each_hit_is_a_fresh_copy(tmp_path):
    with site_memo.active(tmp_path):
        first = _square(4)
        first["value"] = -1  # a caller changes its result
        assert _square(4) == {"value": 16}
    assert len(CALLS) == 1


def test_another_folder_reads_its_own_results(tmp_path):
    with site_memo.active(tmp_path / "a"):
        _square(5)
    with site_memo.active(tmp_path / "b"):
        _square(5)
    assert len(CALLS) == 2


def test_active_restores_the_folder_before_and_saves_on_an_error(tmp_path):
    with pytest.raises(RuntimeError), site_memo.active(tmp_path / "out"):
        with site_memo.active(tmp_path / "in"):
            _square(6)
        assert site_memo._ACTIVE[0] == tmp_path / "out" / site_memo.FOLDER
        raise RuntimeError
    assert site_memo._ACTIVE[0] is None
    assert any((tmp_path / "in" / site_memo.FOLDER).iterdir())


def test_an_error_is_not_kept(tmp_path):
    with site_memo.active(tmp_path):
        for _ in range(2):
            with pytest.raises(ValueError):
                labels.summary([], 1.0)
    assert not (tmp_path / site_memo.FOLDER).exists()  # nothing new to save


def test_the_key_is_the_arguments_and_the_order_of_keywords_does_not_count():
    assert site_memo.key((1,), {"a": 1, "b": 2}) == site_memo.key((1,), {"b": 2, "a": 1})
    assert site_memo.key((1,), {}) != site_memo.key((2,), {})
    assert len(site_memo.key((), {})) == 64


@pytest.fixture(autouse=True)
def _forget_test_packages():
    """Drop the packages that a test imports, so a later run imports them from its own folder."""
    yield
    for name in [m for m in sys.modules if m.split(".")[0] in ("pkg", "vpkg")]:
        del sys.modules[name]


def _package(root: Path, files: dict[str, str]) -> None:
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(textwrap.dedent(text))


def test_the_closure_follows_the_package_s_imports_at_any_depth(tmp_path, monkeypatch):
    pkg = tmp_path / "pkg"
    _package(pkg, {
        "__init__.py": "",
        "a.py": "import os\nfrom pkg import b\nfrom pkg.sub.c import thing\n",
        "b.py": "from . import d\nfrom .missing import x\n",  # relative, in a module
        "d.py": "import pkg.dd\n",  # absolute
        "dd.py": "",
        "e.py": "",  # only from the package sub's own relative import
        "g.py": "y = 1\n",  # only from two levels up in sub/c.py
        "lone.py": "",
        "sub/__init__.py": "from .. import e\n",
        "sub/c.py": "from ..g import y\nfrom . import f\nthing = 1\n",
        "sub/f.py": "",  # only from its neighbour, one level up
    })  # fmt: skip
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.setattr(site_memo, "PACKAGE", "pkg")
    found = site_memo.closure("pkg.a")
    assert sorted(found) == ["pkg", "pkg.a", "pkg.b", "pkg.d", "pkg.dd", "pkg.e", "pkg.g",
                             "pkg.sub", "pkg.sub.c", "pkg.sub.f"]  # fmt: skip
    assert found["pkg.sub"] == pkg / "sub" / "__init__.py"
    assert site_memo.closure("pkg.nothing") == {}


def test_the_version_follows_the_code_it_imports_and_no_other_code(tmp_path, monkeypatch):
    pkg = tmp_path / "vpkg"
    _package(pkg, {"__init__.py": "", "f.py": "from vpkg import g\ndef fn(): pass\n",
                   "g.py": "", "h.py": ""})  # fmt: skip
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.setattr(site_memo, "PACKAGE", "vpkg")
    from vpkg.f import fn  # type: ignore[import-not-found]

    first = site_memo.version(fn)
    assert len(first) == 16
    (pkg / "h.py").write_text("x = 1\n")
    assert site_memo.version(fn) == first
    (pkg / "g.py").write_text("x = 1\n")
    assert site_memo.version(fn) != first


def test_the_site_s_slow_functions_are_memoed(tmp_path):
    series = [(f"2020-01-{d:02d}T00:00:00+00:00", 0.01 * (-1) ** d, 0.0) for d in range(1, 29)]
    with site_memo.active(tmp_path):
        cold = (tearsheet.part("t", series), labels.summary([0.1, -0.05], 1.0),
                writeup.html("Call 555-0100.\n", "strategies"))  # fmt: skip
    names = sorted(p.name.rsplit("-", 1)[0] for p in (tmp_path / site_memo.FOLDER).iterdir())
    assert names == ["open_familyoffice.site.labels.summary",
                     "open_familyoffice.site.tearsheet.part",
                     "open_familyoffice.site.writeup.html"]  # fmt: skip
    for memo in site_memo._MEMOS:
        memo._folder = None  # as a new process
    with site_memo.active(tmp_path):
        warm = (tearsheet.part("t", series), labels.summary([0.1, -0.05], 1.0),
                writeup.html("Call 555-0100.\n", "strategies"))  # fmt: skip
    assert warm == cold and str(warm[0].equity) == str(cold[0].equity)


def test_memo_registers_each_function_it_wraps(tmp_path):
    def double(x: int) -> int:
        return 2 * x

    memoed = site_memo.memo(double)
    try:
        assert site_memo._MEMOS[-1].fn is double and memoed.__wrapped__ is double
        assert site_memo._MEMOS[-1].name == f"{__name__}.{double.__qualname__}"
        with site_memo.active(tmp_path):
            assert memoed(4) == 8
            assert site_memo.has(memoed, site_memo.key((4,), {}))
        (file,) = (tmp_path / site_memo.FOLDER).iterdir()  # saved at the end
        assert file.name == f"{__name__}.{double.__qualname__}-{site_memo.version(double)}.sqlite"
    finally:
        site_memo._MEMOS.pop()


def test_two_builds_in_one_process_and_folder_keep_adding_results(tmp_path):
    with site_memo.active(tmp_path):
        _square(7)
    with site_memo.active(tmp_path):  # the same memo, after its save
        assert _square(8) == {"value": 64} and _square(7) == {"value": 49}
    assert CALLS == [(7, 0), (8, 0)]


def _saved(folder: Path) -> int:
    """How many results of _square the disk holds."""
    files = list((folder / site_memo.FOLDER).glob(f"{__name__}._square-*.sqlite"))
    if not files:
        return 0
    with sqlite3.connect(files[0]) as db:
        (count,) = db.execute("SELECT count(*) FROM memo").fetchone()
    db.close()
    return count


def _killed_build(folder: Path) -> None:
    """Compute three results, then die as the kernel kills a build: no cleanup runs."""
    site_memo.SAVE_SECONDS = 0.0  # each new result is due at once
    with site_memo.active(folder):
        for x in (11, 12, 13):
            _square(x)
        os.kill(os.getpid(), signal.SIGKILL)


def test_a_killed_build_keeps_its_results_for_the_next_build(tmp_path):
    child = multiprocessing.get_context("spawn").Process(target=_killed_build, args=(tmp_path,))
    child.start()
    child.join()
    assert child.exitcode == -signal.SIGKILL
    with site_memo.active(tmp_path):
        assert [_square(x)["value"] for x in (11, 12, 13)] == [121, 144, 169]
    assert CALLS == []  # each came from the disk


def test_new_results_are_saved_once_each_interval(tmp_path, monkeypatch):
    now = [1000.0]
    monkeypatch.setattr(site_memo.time, "monotonic", lambda: now[0])
    with site_memo.active(tmp_path):
        now[0] += site_memo.SAVE_SECONDS - 0.5
        _square(1)
        assert _saved(tmp_path) == 0  # the wait starts with the build
        now[0] += 0.5
        _square(1)
        assert _saved(tmp_path) == 0  # a hit saves nothing
        _square(2)
        assert _saved(tmp_path) == 2
        now[0] += site_memo.SAVE_SECONDS - 0.5
        _square(3)
        assert _saved(tmp_path) == 2  # the wait starts again after a save
        now[0] += 0.5
        _square(4)
        assert _saved(tmp_path) == 4
        _square(5)
    assert _saved(tmp_path) == 5  # the rest, at the end


def test_a_save_covers_every_memo(tmp_path, monkeypatch):
    now = [0.0]
    monkeypatch.setattr(site_memo.time, "monotonic", lambda: now[0])
    with site_memo.active(tmp_path):
        _square(9)
        now[0] = site_memo.SAVE_SECONDS
        labels.summary([0.1, -0.05], 1.0)  # another memo's result is the one that is due
        assert _saved(tmp_path) == 1


def test_active_folder_has_put_and_flush(tmp_path, monkeypatch):
    import pickle

    k1 = site_memo.key((15,), {})
    k2 = site_memo.key((16,), {})
    assert site_memo.active_folder() is None
    assert not site_memo.has(_square, k1)
    site_memo.put(_square, k1, pickle.dumps({"value": 225}, protocol=5))  # no-op when inactive
    assert not (tmp_path / site_memo.FOLDER).exists()

    now = [0.0]
    monkeypatch.setattr(site_memo.time, "monotonic", lambda: now[0])
    with site_memo.active(tmp_path) as folder:
        assert site_memo.active_folder() == folder
        assert not site_memo.has(_square, k1)
        site_memo.put(_square, k1, pickle.dumps({"value": 225}, protocol=5))
        assert site_memo.has(_square, k1)
        assert _saved(tmp_path) == 0
        assert _square(15) == {"value": 225}
        assert CALLS == []  # hit from put without calling wrapped function
        now[0] = site_memo.SAVE_SECONDS
        site_memo.put(_square, k2, pickle.dumps({"value": 256}, protocol=5))
        assert _saved(tmp_path) == 2
        site_memo.put(_square, site_memo.key((17,), {}), pickle.dumps({"value": 289}, protocol=5))
        assert _saved(tmp_path) == 2
        site_memo.flush()
        assert _saved(tmp_path) == 3
    assert site_memo.active_folder() is None


def test_saved_results_are_read_by_key_without_retaining_other_rows(tmp_path):
    with site_memo.active(tmp_path) as folder:
        _square(2)
        _square(3)
        site_memo.flush()
        assert _square(2) == {"value": 4}
        (path,) = folder.iterdir()
        with sqlite3.connect(path) as db:
            db.execute("DELETE FROM memo WHERE key = ?", (site_memo.key((3,), {}),))
        db.close()
        assert _square(3) == {"value": 9}
    assert CALLS == [(2, 0), (3, 0), (3, 0)]
