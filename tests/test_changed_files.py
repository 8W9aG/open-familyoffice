"""The changed files of a branch, for `make lint BASE=<ref>` (scripts/changed_files.py, #3340)."""

import importlib.util
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
SCRIPT = ROOT / "scripts" / "changed_files.py"
_SPEC = importlib.util.spec_from_file_location("changed_files", SCRIPT)
changed_files = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(changed_files)


def git(root: Path, *args: str) -> None:
    """Run git in ``root``, with an author, and fail on an error."""
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
        cwd=root,
        check=True,
        capture_output=True,
    )


def write(root: Path, name: str, text: str = "x\n") -> None:
    """Write ``text`` to ``root/name``, with its folders."""
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """A repository whose ``main`` has two docs and a script, on a branch ``work``."""
    git(tmp_path, "init", "-q", "-b", "main")
    for name in ("docs/a.md", "docs/b.md", "scripts/tool.py", "pyproject.toml"):
        write(tmp_path, name)
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-q", "-m", "base")
    git(tmp_path, "checkout", "-q", "-b", "work")
    return tmp_path


def test_committed_uncommitted_and_untracked_changes_count(repo):
    write(repo, "docs/a.md", "committed\n")
    git(repo, "commit", "-q", "-am", "a")
    write(repo, "docs/b.md", "uncommitted\n")
    write(repo, "docs/new.md", "untracked\n")
    assert changed_files.changed("main", repo) == {"docs/a.md", "docs/b.md", "docs/new.md"}


def test_a_change_on_the_base_after_the_fork_does_not_count(repo):
    git(repo, "checkout", "-q", "main")
    write(repo, "docs/b.md", "on main\n")
    git(repo, "commit", "-q", "-am", "main moves on")
    git(repo, "checkout", "-q", "work")
    write(repo, "docs/a.md", "mine\n")
    git(repo, "commit", "-q", "-am", "a")
    assert changed_files.changed("main", repo) == {"docs/a.md"}


@pytest.mark.parametrize("base", [None, ""])
def test_no_base_is_the_full_run(repo, base):
    write(repo, "docs/a.md", "changed\n")
    assert changed_files.changed(base, repo) is None


def test_a_base_that_does_not_resolve_is_the_full_run(repo, capsys):
    write(repo, "docs/a.md", "changed\n")
    assert changed_files.changed("origin/nowhere", repo) is None
    assert "origin/nowhere does not resolve" in capsys.readouterr().err


@pytest.mark.parametrize(
    "name", ["pyproject.toml", ".vale/styles/STE/Rule.yml", "scripts/check_markdown.py"]
)
def test_a_changed_config_file_is_the_full_run(repo, capsys, name):
    write(repo, name, "changed\n")
    write(repo, "docs/a.md", "changed\n")
    assert changed_files.changed("main", repo) is None
    assert f"{name} changed" in capsys.readouterr().err


def test_select_keeps_the_changed_files_under_the_paths(repo):
    write(repo, "tests/fixtures/vale/bad.py")
    write(repo, "tests/test_x.py")
    write(repo, "tests/data.json")
    names = {
        "docs/a.md",
        "scripts/tool.py",
        "tests/test_x.py",
        "tests/data.json",
        "tests/fixtures/vale/bad.py",
        "scripts/gone.py",  # deleted: not there
        "scriptsx/other.py",  # a folder whose name only starts the same
    }
    got = changed_files.select(
        ["scripts", "tests/", "docs/a.md"],
        names,
        suffixes=(".py", ".md"),
        exclude=("tests/fixtures/vale/*",),
        root=repo,
    )
    assert got == ["docs/a.md", "scripts/tool.py", "tests/test_x.py"]


def test_select_with_no_suffix_keeps_every_kind(repo):
    names = {"docs/a.md", "pyproject.toml"}
    assert changed_files.select(["docs", "pyproject.toml"], names, root=repo) == sorted(names)


def test_main_prints_the_paths_for_the_full_run(capsys):
    assert changed_files.main(["scripts", "tests"]) == 0
    assert capsys.readouterr().out == "scripts\ntests\n"


def test_main_prints_the_changed_files(monkeypatch, capsys):
    calls = []

    def fake_changed(base):
        calls.append(base)
        return {"scripts/changed_files.py", "tests/test_changed_files.py", "README.md"}

    monkeypatch.setattr(changed_files, "changed", fake_changed)
    argv = ["--base", "origin/main", "--suffix", ".py", "--exclude", "tests/*", "scripts", "tests"]
    assert changed_files.main(argv) == 0
    assert calls == ["origin/main"]
    assert capsys.readouterr().out == "scripts/changed_files.py\n"


# The variables that labinacan.mk takes from the environment: those it sets with ``?=``.
MK_DEFAULTS = frozenset(
    re.findall(r"^([A-Za-z_][A-Za-z0-9_]*)\s*\?=", (ROOT / "labinacan.mk").read_text(), re.M)
)


def probe_env() -> dict[str, str]:
    """The caller's environment, less the variables of an outer make and of labinacan.mk.

    make exports a command-line variable such as ``BASE`` to its children (#3414). Without
    this, ``make coverage BASE=origin/main`` gives that ``BASE`` to the inner make.
    """
    return {
        k: v for k, v in os.environ.items() if not k.startswith("MAKE") and k not in MK_DEFAULTS
    }


@pytest.fixture
def probe(repo: Path):
    """``make -s probe <args>`` in ``repo``: a target that runs labinacan.mk's on_changed.

    The Makefile, labinacan.mk and the script are committed, so they are no change.
    """
    shutil.copy(ROOT / "labinacan.mk", repo)
    shutil.copy(SCRIPT, repo / "scripts")
    write(
        repo,
        "Makefile",
        "DIST_NAME := x\nPACKAGES := x\ninclude labinacan.mk\n"
        "probe:\n\t$(call on_changed,echo RAN,docs pyproject.toml,--suffix .md)\n",
    )
    git(repo, "add", ".")
    git(repo, "commit", "-q", "-m", "the probe")

    def run(*args: str) -> str:
        result = subprocess.run(
            ["make", "-s", "probe", *args],
            cwd=repo,
            env=probe_env(),
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, result.stderr
        return result.stdout

    return run


def test_make_runs_the_command_on_the_changed_files_only(repo, probe):
    assert probe("BASE=HEAD") == "No changed file for: echo RAN\n"
    write(repo, "docs/a.md", "changed\n")
    write(repo, "docs/notes.txt", "not Markdown\n")
    assert probe("BASE=HEAD") == "echo RAN docs/a.md\nRAN docs/a.md\n"
    assert probe() == "RAN docs pyproject.toml\n"


def test_labinacan_mk_defaults_include_base():
    assert "BASE" in MK_DEFAULTS


def test_a_base_in_the_callers_environment_does_not_reach_the_probe(repo, probe, monkeypatch):
    monkeypatch.setenv("BASE", "HEAD")
    monkeypatch.setenv("MAKEFLAGS", "BASE=HEAD")
    write(repo, "docs/a.md", "changed\n")
    assert "BASE" not in probe_env() and "MAKEFLAGS" not in probe_env()
    assert probe() == "RAN docs pyproject.toml\n"
