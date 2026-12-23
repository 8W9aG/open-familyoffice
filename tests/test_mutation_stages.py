"""The focused and the wide stage of a mutation run (#3821)."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import types
from pathlib import Path

import pytest

SELECTION = "pytest_add_cli_args_test_selection"


def _script():
    path = Path(__file__).resolve().parents[1] / "scripts" / "mutation_stages.py"
    spec = importlib.util.spec_from_file_location("mutation_stages_script", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)


def _write(root: Path, files: dict[str, str]) -> None:
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text)


@pytest.fixture
def repo(tmp_path):
    """A repository with a package, its tests and a helper, on a base commit."""
    _git(tmp_path, "init", "-q", "-b", "main")
    _git(tmp_path, "config", "user.email", "t@example.org")
    _git(tmp_path, "config", "user.name", "T")
    _write(tmp_path, {"pkg/__init__.py": "", "pkg/a.py": "A = 1\n", ".gitignore": "*mutants/\n",
                      "tests/test_a.py": "", "tests/sub/test_pkg.py": "", "tests/test_b.py": "",
                      "tests/test_c.py": "", "tests/conftest.py": ""})  # fmt: skip
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "base")
    _git(tmp_path, "checkout", "-qb", "work")
    return tmp_path


def test_focused_tests_are_the_modules_own_and_the_branchs(repo):
    m = _script()
    assert m.focused_tests(["pkg/a.py"], "main", repo) == ["tests/test_a.py"]
    assert m.focused_tests(["pkg/__init__.py"], "main", repo) == ["tests/sub/test_pkg.py"]
    _write(repo, {"tests/test_b.py": "B = 1\n", "tests/conftest.py": "C = 1\n"})
    _git(repo, "commit", "-qam", "a committed test")
    (repo / "tests/test_c.py").unlink()  # a deleted test can't run
    _write(repo, {"tests/test_new.py": ""})  # untracked
    want = ["tests/test_a.py", "tests/test_b.py", "tests/test_new.py"]
    assert m.focused_tests(["pkg/a.py"], "main", repo) == want


def test_the_fingerprint_changes_with_any_file_but_a_test_file(repo):
    m = _script()
    before = m.fingerprint(["pkg/a.py"], repo)
    _write(repo, {"tests/test_b.py": "B = 1\n", "tests/test_new.py": ""})
    assert m.fingerprint(["pkg/a.py"], repo) == before
    assert m.fingerprint(["pkg/a.py", "pkg/b.py"], repo) != before
    seen = {before}
    for name in ("pkg/a.py", "tests/conftest.py", "data.json"):
        _write(repo, {name: "changed = 1\n"})
        seen.add(m.fingerprint(["pkg/a.py"], repo))
    assert len(seen) == 4
    dirty = m.fingerprint(["pkg/a.py"], repo)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "the same content")
    assert m.fingerprint(["pkg/a.py"], repo) == dirty
    (repo / "pkg/a.py").unlink()
    assert m.fingerprint(["pkg/a.py"], repo) not in seen


def test_copy_keeps_the_layout_and_leaves_out_what_is_missing(tmp_path):
    m = _script()
    _write(tmp_path, {"top.txt": "t", "data/small/a.json": "{}", "data/L.md": "L", "data/big": ""})
    place = tmp_path / "mutants"
    m.copy(["top.txt", "gone", "data/small", "data/L.md"], place, tmp_path)
    found = {p.relative_to(place).as_posix() for p in place.rglob("*") if p.is_file()}
    assert found == {"top.txt", "data/small/a.json", "data/L.md"}


@pytest.mark.parametrize(("files", "cores", "want"), [
    (0, 8, ["-n", "auto"]), (1, 8, []), (3, 8, ["-n", "3"]), (99, 8, ["-n", "8"]), (5, None, []),
])  # fmt: skip
def test_a_pass_has_a_worker_per_file_up_to_the_cores(monkeypatch, files, cores, want):
    m = _script()
    monkeypatch.setattr(m.os, "cpu_count", lambda: cores)
    assert m.parallel([f"t{i}" for i in range(files)]) == want


def _runs(monkeypatch, m, answers):
    """Stand in for :func:`run_tests`: give each answer in turn, and record the calls."""
    calls = []

    def run_tests(mutant, tests, leave_out, seed, root):
        calls.append((mutant, list(tests), list(leave_out)))
        return answers[len(calls) - 1]

    monkeypatch.setattr(m, "run_tests", run_tests)
    return calls


@pytest.mark.parametrize(("status", "want"), [
    (0, "survived"), (5, "no tests"), (1, "suspicious"), (2, "suspicious"),
])  # fmt: skip
def test_a_mutant_with_no_failed_test_is_not_killed(monkeypatch, status, want):
    m = _script()
    calls = _runs(monkeypatch, m, [(status, [])])
    assert m.wide("m1", ["t.py"], []) == want and calls == [("m1", ["t.py"], [])]


def test_a_kill_needs_a_test_that_passes_without_the_mutant_and_fails_again_with_it(monkeypatch):
    m = _script()
    unfit = ["old"]
    calls = _runs(monkeypatch, m, [(1, ["t::a"]), (0, []), (2, ["t::a"])])
    assert m.wide("m1", ["t.py"], unfit) == "killed" and unfit == ["old"]
    assert calls == [("m1", ["t.py"], ["old"]), ("", ["t::a"], []), ("m1", ["t::a"], [])]


def test_a_test_that_cannot_judge_the_mutant_is_left_out_of_the_next_run(monkeypatch, capsys):
    m = _script()
    unfit = []
    calls = _runs(monkeypatch, m, [
        (1, ["t::broken"]), (1, ["t::broken"]),  # it fails on the unchanged code too
        (1, ["t::slow"]), (0, []), (0, []),  # it failed once, and not again
        (0, []),
    ])  # fmt: skip
    assert m.wide("m1", ["t.py"], unfit) == "survived"
    assert unfit == ["t::broken", "t::slow"] and calls[-1] == ("m1", ["t.py"], unfit)
    out = capsys.readouterr().out
    assert "it also fails on the unchanged code: t::broken" in out
    assert "it did not fail again on the mutant: t::slow" in out


def test_a_broken_test_does_not_hide_a_kill_that_ends_the_same_run(monkeypatch):
    m = _script()
    unfit = []
    calls = _runs(monkeypatch, m, [(2, ["t::broken", "t::a"]), (1, ["t::broken"]), (0, []),
                                   (1, ["t::a"])])  # fmt: skip
    assert m.wide("m1", ["t.py"], unfit) == "killed" and unfit == ["t::broken"]
    assert calls[1:] == [("", ["t::broken"], []), ("", ["t::a"], []), ("m1", ["t::a"], [])]


def test_run_tests_gives_pytest_the_mutant_and_the_copys_package(monkeypatch, tmp_path):
    m = _script()
    seen = []
    answers = [{"status": 0, "failed": []}, {}]
    monkeypatch.setattr(m, "_process", lambda spec, root, **env: (
        seen.append((spec["arguments"], env)) or answers[len(seen) - 1]))  # fmt: skip
    assert m.run_tests("m1", ["a", "b"], ["b::x"], 4, tmp_path) == (0, [])
    assert m.run_tests("", ["a"], [], None, tmp_path) == (1, [])  # the process ended early
    path = str((tmp_path / "mutants").resolve())
    assert seen == [
        (["-x", "-n", "2", "--deselect=b::x", "-p", "randomly", "--randomly-seed=4", "a", "b"],
         {"MUTANT_UNDER_TEST": "m1", "PYTHONPATH": path}),
        (["-x", "a"], {"MUTANT_UNDER_TEST": "", "PYTHONPATH": path}),
    ]  # fmt: skip


def _stages(monkeypatch, m, focused, later):
    """Stand in for mutmut and for the wide stage; record what each is asked."""
    monkeypatch.setattr(m, "fingerprint", lambda paths, root: "key")
    specs, judged = [], []
    monkeypatch.setattr(m, "_process", lambda spec, root: specs.append(spec) or focused)
    monkeypatch.setattr(m, "wide", lambda name, tests, unfit, seed, root: (
        judged.append((name, tests, seed)) or later[name]))  # fmt: skip
    return specs, judged


CONFIG = {"only_mutate": ["pkg/a.py"], "also_copy": []}


def test_the_wide_stage_runs_only_what_is_left_and_stops_at_a_survivor(
    monkeypatch, tmp_path, capsys
):
    m = _script()
    specs, judged = _stages(monkeypatch, m, {"a": "killed", "b": "survived", "c": "no tests"},
                            {"b": "killed", "c": "survived"})  # fmt: skip
    got = m.run_stages(["t1"], ["t1", "t2"], ["a", "b", "c", "d"], CONFIG, 5, tmp_path)
    assert got == {"a": "killed", "b": "killed", "c": "survived", "d": "not checked"}
    assert judged == [("b", ["t1", "t2"], 5), ("c", ["t1", "t2"], 5)]  # not d
    assert specs == [{"do": "mutmut", "names": ["a", "b", "c", "d"], "seed": 5,
                      "config": {**CONFIG, SELECTION: ["t1"],
                                 "pytest_add_cli_args_stats_run": []}}]  # fmt: skip
    assert m.report(tmp_path) == ["    c: survived", "    d: not checked"]
    assert m.report(tmp_path, every=True)[0] == "    a: killed"
    out = capsys.readouterr().out
    assert "The wide stage: 3 mutants, 2 test files." in out and "stops here" in out


@pytest.mark.parametrize(("near", "every", "focused", "judged"), [
    (["t1", "t2"], ["t1"], {"a": "survived"}, []),  # the wide stage would add no test
    (["t1"], ["t1", "t2"], {"a": "killed"}, []),
    (["t1"], [], {"a": "survived"}, [("a", [], None)]),  # the whole suite
    ([], ["t1"], {}, [("a", ["t1"], None)]),  # no focused stage
])  # fmt: skip
def test_the_wide_stage_runs_only_when_it_can_change_a_result(
    monkeypatch, tmp_path, near, every, focused, judged
):
    m = _script()
    specs, seen = _stages(monkeypatch, m, focused, {"a": "killed"})
    got = m.run_stages(near, every, ["a"], CONFIG, None, tmp_path)
    assert seen == judged and got == {"a": "killed" if judged else focused["a"]}
    assert specs[0]["names"] == (["a"] if near else [])


def test_a_run_reuses_the_folder_only_after_a_finished_run_with_the_same_key(monkeypatch, tmp_path):
    m = _script()
    _stages(monkeypatch, m, {"a": "killed"}, {"a": "killed"})
    _write(tmp_path, {"data/a.json": "{}"})
    place = tmp_path / "mutants"

    def run() -> None:
        m.run_stages(["t1"], ["t1"], ["a"], {**CONFIG, "also_copy": ["data"]}, None, tmp_path)

    run()
    assert (place / "data/a.json").exists()
    _write(place, {"marker": "", "tests/test_gone.py": ""})
    run()
    assert (place / "marker").exists()
    assert not (place / "tests").exists()  # a deleted test doesn't stay
    monkeypatch.setattr(m, "fingerprint", lambda paths, root: "another key")
    run()
    assert not (place / "marker").exists() and (place / "data/a.json").exists()
    monkeypatch.setattr(m, "_process", lambda spec, root: {})  # mutmut ends with no result
    run()
    assert not (place / m.KEY).exists()
    _write(place, {"marker": ""})
    run()
    assert not (place / "marker").exists()


@pytest.mark.parametrize("seed", [None, 2])
def test_the_mutmut_process_overrides_the_config_and_gives_each_status(monkeypatch, seed):
    m = _script()
    configuration = types.ModuleType("mutmut.configuration")
    configuration._config_reader = lambda: lambda key, default: ["-q"]
    configuration.reset_config = lambda: None
    main = types.ModuleType("mutmut.__main__")
    calls = []

    def cli(args, standalone_mode):
        calls.append(args)
        if args[0] == "results":
            print("    m1: killed\n    m2: survived")

    main.cli = cli
    main.copy_src_dir = lambda: calls.append("sources")
    main.copy_also_copy_files = lambda: calls.append("others")
    main.create_mutants = lambda workers: calls.append("mutants")
    package = types.ModuleType("mutmut")
    package.__main__, package.configuration = main, configuration
    monkeypatch.setitem(sys.modules, "mutmut", package)
    monkeypatch.setitem(sys.modules, "mutmut.configuration", configuration)
    monkeypatch.setitem(sys.modules, "mutmut.__main__", main)
    spec = {"config": {SELECTION: ["t1"]}, "names": ["m1", "m2"], "seed": seed}
    assert m._mutmut(spec) == {"m1": "killed", "m2": "survived"}
    assert calls == [["run", "m1", "m2"], ["results", "--all", "true"]]
    read = configuration._config_reader()
    assert read(SELECTION, []) == ["t1"]
    order = [] if seed is None else ["-p", "randomly", "--randomly-seed=2"]
    assert read("pytest_add_cli_args", []) == ["-q", *order]
    calls.clear()
    assert m._mutmut({**spec, "names": []}) == {}  # no focused stage: only write the modules
    assert calls == ["sources", "others", "mutants"]


def test_the_pytest_process_runs_in_the_copy_and_names_what_failed(monkeypatch, tmp_path):
    m = _script()
    scripts = Path(m.__file__).resolve().parent
    _write(tmp_path, {"pyproject.toml": '[tool.mutmut]\npytest_add_cli_args = ["-q"]\n',
                      "mutants/a": ""})  # fmt: skip
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "path", [str(scripts), str(scripts.parent), *sys.path])

    def run(arguments, plugins):
        assert Path.cwd().name == "mutants" and arguments == ["--rootdir=.", "-q", "-x", "t"]
        assert str(scripts) not in sys.path and str(scripts.parent) not in sys.path
        for name, failed in (("t::a", True), ("t::b", False), ("t::a", True)):
            plugins[0].pytest_runtest_logreport(types.SimpleNamespace(nodeid=name, failed=failed))
        plugins[0].pytest_collectreport(types.SimpleNamespace(nodeid="u.py", failed=True))
        return 1

    monkeypatch.setattr(pytest, "main", run)
    assert m._pytest({"arguments": ["-x", "t"]}) == {"status": 1, "failed": ["t::a", "u.py"]}


def test_main_writes_what_the_run_found(monkeypatch, tmp_path):
    m = _script()
    monkeypatch.setattr(m, "_mutmut", lambda spec: {"m1": "killed"})
    out, spec = tmp_path / "out.json", tmp_path / "spec.json"
    spec.write_text(json.dumps({"do": "mutmut", "answer": str(out)}))
    assert m.main([str(spec)]) == 0 and json.loads(out.read_text()) == {"m1": "killed"}


def _real(repo):
    """A package of three functions. test_a tests f and h, and test_b tests g."""
    source = "".join(f"def {fn}():\n    return {i}\n\n\n" for i, fn in enumerate("fgh", 1))
    test = "\n\ndef test_{0}():\n    assert a.{0}() {1}\n"
    _write(repo, {
        "pyproject.toml": '[tool.mutmut]\nsource_paths = ["pkg"]\ntimeout_constant = 10\n',
        "pkg/a.py": source,
        "tests/test_a.py": "from pkg import a\n" + test.format("f", "== 1")
                           + test.format("h", "is not None"),
        "tests/test_b.py": "from pkg import a\n" + test.format("g", "== 2"),
    })  # fmt: skip
    return test, [f"pkg.a.x_{fn}__mutmut_1" for fn in "fgh"]


# Each of the next two needs a few seconds of CPU, and minutes on a machine far over its load.
@pytest.mark.timeout(900)
def test_the_stages_with_the_real_mutmut(repo):
    m = _script()
    test, names = _real(repo)
    near, every = ["tests/test_a.py"], ["tests/test_a.py", "tests/test_b.py"]
    got = m.run_stages(near, every, names, CONFIG, None, repo)
    assert got == dict(zip(names, ["killed", "killed", "survived"], strict=True))
    # Now a stronger test kills h, and a weaker one lets f through: no old kill hides that.
    marker = repo / "mutants/marker"
    marker.write_text("")
    _write(repo, {"tests/test_a.py": "from pkg import a\n" + test.format("f", "is not None")
                                     + test.format("h", "== 3")})  # fmt: skip
    got = m.run_stages(near, every, names, CONFIG, None, repo)
    assert got == dict(zip(names, ["survived", "no tests", "killed"], strict=True))
    assert marker.exists()


@pytest.mark.timeout(900)
def test_a_test_that_always_fails_kills_no_mutant_with_the_real_mutmut(repo):
    m = _script()
    _, names = _real(repo)
    _write(repo, {"tests/test_c.py": "def test_broken():\n    assert False\n"})
    every = ["tests/test_b.py", "tests/test_c.py"]
    got = m.run_stages([], every, names[1:], CONFIG, None, repo)  # with no focused stage
    assert got == dict(zip(names[1:], ["killed", "survived"], strict=True))
