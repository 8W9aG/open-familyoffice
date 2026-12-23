"""The two stages of a mutation run on a branch's changes (#3821).

``mutation.py --base <ref>`` calls :func:`run_stages`. The focused stage is mutmut's own run,
with the changed modules' own test files and the test files that the branch changes. Most
mutants die there.

The wide stage takes the mutants that are left. For each one it runs, in parallel, every test
file that imports a changed module. mutmut would run those tests one at a time, for over an
hour. A test can fail for another reason than the mutant, such as a time limit on a busy
machine. So a failure counts as a kill only when the test passes on the unchanged code and
then fails again on the mutant. The stage stops at the first mutant that survives, because
the run then fails whatever the others do.

Both stages work in ``mutants/``. When only test files changed since the last finished run,
the folder stays, and mutmut collects its statistics again for the changed test files alone.
It still runs every mutant again.

Each run of mutmut or pytest has its own process, because both keep the mutated modules in
memory. This file is that process's script: ``python scripts/mutation_stages.py <spec.json>``.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mutation_runs import statuses  # noqa: E402  (a script beside this one)

FAILING = ("survived", "no tests", "timeout", "suspicious", "not checked")
MUTANTS = Path("mutants")  # where mutmut works
KEY, RESULTS = "stages-key.txt", "stages-results.json"  # this script's files in it
# The copy shares the files' blocks where the file system can. It takes 2 s for 1 GB on APFS.
# mutmut's own copy took over 2 minutes.
COPY = ["cp", "-Rp", "-c" if sys.platform == "darwin" else "--reflink=auto"]


def parallel(tests: list[str]) -> list[str]:
    """The pytest-xdist options for a pass over ``tests``: a worker per file, up to the cores.

    Args:
        tests: The test files. An empty list is the whole suite.

    Returns:
        The options. One file needs none, because a worker's start costs more than it saves.

    Examples:
        >>> parallel(["tests/test_a.py"]), parallel([])
        ([], ['-n', 'auto'])
    """
    if not tests:
        return ["-n", "auto"]
    workers = min(len(tests), os.cpu_count() or 1)
    return ["-n", str(workers)] if workers > 1 else []


def git_lines(root: Path, *args: str, text: str | None = None) -> list[str]:
    """The non-empty lines that a git command prints.

    Args:
        root: The repository's root.
        *args: The git command's arguments.
        text: What the command reads from its standard input, if anything.

    Returns:
        The lines.
    """
    out = subprocess.run(["git", *args], cwd=root, check=True, capture_output=True, text=True,
                         input=text)  # fmt: skip
    return [line for line in out.stdout.splitlines() if line]


def is_test(path: str) -> bool:
    """Whether ``path`` is a test file, and not a helper, a ``conftest.py`` or a data file.

    Args:
        path: A path relative to the repository's root.

    Returns:
        True for ``tests/**/test_*.py``.

    Examples:
        >>> is_test("tests/site/test_a.py"), is_test("tests/conftest.py")
        (True, False)
    """
    name = Path(path).name
    return path.startswith("tests/") and name.startswith("test_") and name.endswith(".py")


def changed_names(root: Path = Path("."), base: str | None = None) -> set[str]:
    """The files that differ from the last commit, the new ones, and the branch's own.

    Args:
        root: The repository's root.
        base: The git ref whose merge base the branch's commits count from, or None to
            leave the commits out.

    Returns:
        The paths, relative to ``root``. A deleted file counts.
    """
    names = set(git_lines(root, "diff", "--name-only", "HEAD"))
    names |= set(git_lines(root, "ls-files", "--others", "--exclude-standard"))
    if base is not None:
        names |= set(git_lines(root, "diff", "--name-only", f"{base}...HEAD"))
    return names


def focused_tests(paths: list[str], base: str, root: Path = Path(".")) -> list[str]:
    """The tests of the focused stage.

    Args:
        paths: The package files to mutate.
        base: The git ref to compare with.
        root: The repository's root.

    Returns:
        The file ``test_<module>.py`` of each package file, where there is one, and the test
        files that the branch changes. The paths are relative to ``root``, sorted.
    """
    files = [Path(p) for p in paths]
    own = {f"test_{f.parent.name if f.stem == '__init__' else f.stem}.py" for f in files}
    found = {t.relative_to(root).as_posix() for t in (root / "tests").rglob("test_*.py")
             if t.name in own}  # fmt: skip
    found |= {n for n in changed_names(root, base) if is_test(n) and (root / n).is_file()}
    return sorted(found)


def fingerprint(paths: list[str], root: Path = Path(".")) -> str:
    """A hash of every file of the working tree but the test files.

    The hash does not change when a commit takes in the working tree's changes.

    Args:
        paths: The package files to mutate.
        root: The repository's root.

    Returns:
        The hash.
    """
    changed = changed_names(root)
    blobs = {}
    for line in git_lines(root, "ls-tree", "-r", "HEAD"):
        meta, _, name = line.partition("\t")
        blobs[name] = meta.split()[2]
    for name in changed:
        blobs.pop(name, None)
    present = sorted(n for n in changed if (root / n).is_file())
    hashes = git_lines(root, "hash-object", "--stdin-paths", text="\n".join(present))
    blobs.update(zip(present, hashes, strict=True))
    kept = sorted((n, h) for n, h in blobs.items() if not is_test(n))
    return hashlib.sha256(json.dumps([sorted(paths), kept]).encode()).hexdigest()


def copy(names: list[str], place: Path, root: Path = Path(".")) -> None:
    """Copy files and folders of the repository into a stage's folder.

    Args:
        names: The paths to copy, relative to ``root``. One that doesn't exist is left out.
        place: The stage's folder.
        root: The repository's root.
    """
    parents: dict[Path, list[str]] = {}
    for name in names:
        if (root / name).exists():
            parents.setdefault(place / Path(name).parent, []).append(str((root / name).resolve()))
    for parent, sources in parents.items():
        parent.mkdir(parents=True, exist_ok=True)
        subprocess.run([*COPY, *sources, str(parent)], check=True)


def _process(spec: dict, root: Path, **env: str) -> dict:
    """Run this file's :func:`main` on ``spec`` in a new process.

    Args:
        spec: What to run.
        root: The repository's root.
        **env: Environment variables to set.

    Returns:
        What the process wrote, or an empty dictionary when it ended before it could.
    """
    ask, answer = root / MUTANTS / "stages-spec.json", root / MUTANTS / "stages-answer.json"
    answer.unlink(missing_ok=True)
    ask.write_text(json.dumps({**spec, "answer": str(answer.resolve())}), encoding="utf-8")
    subprocess.run([sys.executable, str(Path(__file__).resolve()), str(ask.resolve())], cwd=root,
                   check=False, env={"OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", **os.environ,
                                     **env})  # fmt: skip
    return json.loads(answer.read_text(encoding="utf-8")) if answer.exists() else {}


def run_tests(mutant: str, tests: list[str], leave_out: list[str], seed: int | None,
              root: Path = Path(".")) -> tuple[int, list[str]]:  # fmt: skip
    """Run ``tests`` on one mutant, up to the first failure.

    Args:
        mutant: The mutant's name, or an empty string for the unchanged code.
        tests: Test files or test ids. An empty list is the whole suite.
        leave_out: The ids of tests not to run.
        seed: The test order's seed, or None for the usual order.
        root: The repository's root.

    Returns:
        pytest's exit status, and the ids of the tests that failed. A process that ended
        early, such as at a test's time limit, counts as a failure with no id.
    """
    options = [f"--deselect={t}" for t in leave_out]
    options += [] if seed is None else ["-p", "randomly", f"--randomly-seed={seed}"]
    spec = {"do": "test", "arguments": ["-x", *parallel(tests), *options, *tests]}
    # The copy's package comes before the repository's own, in pytest's workers too.
    env = {"MUTANT_UNDER_TEST": mutant, "PYTHONPATH": str((root / MUTANTS).resolve())}
    got = _process(spec, root, **env)
    return got.get("status", 1), got.get("failed", [])


def wide(mutant: str, tests: list[str], unfit: list[str], seed: int | None = None,
         root: Path = Path(".")) -> str:  # fmt: skip
    """The status of one mutant under ``tests``.

    Args:
        mutant: The mutant's name.
        tests: The test files. An empty list is the whole suite.
        unfit: The ids of tests that can't tell a mutant from the unchanged code. Each one
            that this run finds is added, so that no later run counts it.
        seed: The test order's seed, or None for the usual order.
        root: The repository's root.

    Returns:
        ``killed``, ``survived``, ``no tests``, or ``suspicious`` when pytest stopped with
        no test to blame.
    """
    while True:
        status, failed = run_tests(mutant, tests, unfit, seed, root)
        if not failed:
            return {0: "survived", 5: "no tests"}.get(status, "suspicious")
        # Judge each failed test alone: a parallel run can end with a kill and an unfit test.
        for test in failed:
            # A kill needs both: the test passes on the unchanged code, and fails here again.
            if run_tests("", [test], [], seed, root)[0] != 0:
                why = "it also fails on the unchanged code"
            elif run_tests(mutant, [test], [], seed, root)[0] != 0:
                return "killed"
            else:
                why = "it did not fail again on the mutant"
            print(f"Left out, because {why}: {test}", flush=True)
            unfit.append(test)


def run_stages(near: list[str], every: list[str], names: list[str], config: dict,
               seed: int | None = None, root: Path = Path(".")) -> dict[str, str]:  # fmt: skip
    """Run the focused stage, then the wide stage on the mutants that are left.

    Args:
        near: The focused stage's test files. With none, there is no focused stage.
        every: The wide stage's test files. An empty list is the whole suite. With no file
            beyond ``near``, there is no wide stage.
        names: The mutants to run.
        config: The mutmut config keys to override. ``also_copy`` is copied here, and only
            into a new folder: in a kept one, those files are the same.
        seed: The test order's seed, or None for the usual order.
        root: The repository's root.

    Returns:
        ``{mutant: status}``, also written for :func:`report`. A mutant that no stage could
        judge is ``not checked``.
    """
    place = root / MUTANTS
    key = fingerprint(config["only_mutate"], root)
    record = place / KEY
    if record.exists() and record.read_text(encoding="utf-8") == key:
        shutil.rmtree(place / "tests", ignore_errors=True)  # mutmut copies the tests again
    else:
        shutil.rmtree(place, ignore_errors=True)
        copy(config["also_copy"], place, root)
    place.mkdir(parents=True, exist_ok=True)
    record.unlink(missing_ok=True)  # an interrupted run leaves no key, so the next one is clean
    keys = {**config, "also_copy": [], "pytest_add_cli_args_test_selection": near,
            "pytest_add_cli_args_stats_run": parallel(near)}  # fmt: skip
    print(f"The focused stage: {len(names)} mutants, {len(near)} test files.", flush=True)
    found = _process({"do": "mutmut", "config": keys, "names": names if near else [],
                      "seed": seed}, root)  # fmt: skip
    last = {n: found.get(n, "not checked") for n in names}
    left = [n for n in names if last[n] in FAILING]
    if left and not (near and every and set(every) <= set(near)):
        print(f"The wide stage: {len(left)} mutants, {len(every) or 'all'} test files. A test"
              " in the focused files that kills one of these saves a run of this stage:",
              *left, sep="\n  ", flush=True)  # fmt: skip
        unfit: list[str] = []
        for name in left:
            last[name] = wide(name, every, unfit, seed, root)
            print(f"{last[name]} in the wide stage: {name}", flush=True)
            if last[name] in FAILING:
                print("The run fails, so the wide stage stops here. The mutants after this one"
                      " keep their focused result.", flush=True)  # fmt: skip
                break
    (place / RESULTS).write_text(json.dumps(last), encoding="utf-8")
    if found or not near:
        record.write_text(key, encoding="utf-8")
    return last


def report(root: Path = Path("."), every: bool = False) -> list[str]:
    """The last run's results, in the form of ``mutmut results``.

    Args:
        root: The repository's root.
        every: Also list the killed mutants.

    Returns:
        Lines such as ``    a__mutmut_1: survived``, or none before the first run.
    """
    path = root / MUTANTS / RESULTS
    last = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    return [f"    {n}: {s}" for n, s in sorted(last.items()) if every or s != "killed"]


def override(values: dict) -> None:
    """Make mutmut read the keys of ``values`` from here, and every other key from the config.

    Args:
        values: ``{config key: value}``.
    """
    from mutmut import configuration

    reader = configuration._config_reader

    def patched():
        read = reader()
        return lambda key, default: values[key] if key in values else read(key, default)

    configuration._config_reader = patched
    configuration.reset_config()


def order(seed: int) -> None:
    """Make mutmut run the tests in the order that pytest-randomly gives for ``seed``.

    Args:
        seed: The value of ``--randomly-seed``.
    """
    from mutmut import configuration

    args = configuration._config_reader()("pytest_add_cli_args", [])
    override({"pytest_add_cli_args": [*args, "-p", "randomly", f"--randomly-seed={seed}"]})


def _mutmut(spec: dict) -> dict[str, str]:
    """Write the mutated modules into ``mutants/``, and run mutmut on the named mutants.

    mutmut ends the process when a test fails on the unchanged code, or when no test reaches
    a mutant.

    Args:
        spec: The ``config`` keys to override, the ``names`` to run and the order's ``seed``.
            With no names, only the modules are written.

    Returns:
        ``{mutant: status}``.
    """
    from mutmut import __main__ as mutmut

    override(spec["config"])
    if spec["seed"] is not None:
        order(spec["seed"])
    if not spec["names"]:
        mutmut.copy_src_dir()
        mutmut.copy_also_copy_files()
        mutmut.create_mutants(os.cpu_count() or 1)
        return {}
    mutmut.cli(["run", *spec["names"]], standalone_mode=False)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        mutmut.cli(["results", "--all", "true"], standalone_mode=False)
    return statuses(out.getvalue())


class Failed:
    """A pytest plugin that keeps the ids of the tests and files that failed."""

    def __init__(self) -> None:
        self.ids: list[str] = []

    def pytest_runtest_logreport(self, report: Any) -> None:
        """Keep the id of a failed test, setup or teardown.

        Args:
            report: pytest's report.
        """
        if report.failed and report.nodeid not in self.ids:
            self.ids.append(report.nodeid)

    pytest_collectreport = pytest_runtest_logreport  # a test file that can't be imported


def _pytest(spec: dict) -> dict:
    """Run pytest in ``mutants/``.

    Args:
        spec: The ``arguments``, beside those of ``[tool.mutmut]``.

    Returns:
        The exit ``status`` and the ``failed`` ids.
    """
    text = Path("pyproject.toml").read_text(encoding="utf-8")
    ours = tomllib.loads(text)["tool"]["mutmut"].get("pytest_add_cli_args", [])
    # Python put this script's folder first. The tests must import the copy's scripts.
    here = Path(__file__).resolve().parent
    sys.path[:] = [p for p in sys.path if Path(p).resolve() not in (here, here.parent)]
    os.chdir(MUTANTS)
    import pytest

    failed = Failed()
    status = pytest.main(["--rootdir=.", *ours, *spec["arguments"]], plugins=[failed])
    return {"status": int(status), "failed": failed.ids}


def main(argv: list[str]) -> int:
    """Run mutmut or pytest in this process, and write what it found.

    Args:
        argv: The path of the spec that :func:`_process` wrote.

    Returns:
        0.
    """
    spec = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    found = {"mutmut": _mutmut, "test": _pytest}[spec["do"]](spec)
    Path(spec["answer"]).write_text(json.dumps(found), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
