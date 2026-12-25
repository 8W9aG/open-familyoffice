"""A failed ``make test`` keeps its output, so that a rerun can't overwrite it (#2221)."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def _make(target: str, folder: Path, uv: str, *variables: str) -> subprocess.CompletedProcess:
    """Run a target in ``folder``, with the shell script ``uv`` in place of the real uv."""
    shutil.copy(ROOT / "labinacan.mk", folder)
    (folder / "Makefile").write_text(
        "DIST_NAME := x\nPACKAGES := x\ninclude labinacan.mk\n", encoding="utf-8"
    )
    fake = folder / "bin" / "uv"
    fake.parent.mkdir(exist_ok=True)
    fake.write_text(f"#!/bin/sh\n{uv}\n", encoding="utf-8")
    fake.chmod(0o755)
    # An outer `make test BASE=...` exports BASE, which would change the run under test (#4196).
    drop = ("MAKE", "TEST_", "BASE")
    env = {k: v for k, v in os.environ.items() if not k.startswith(drop)}
    env["PATH"] = f"{fake.parent}{os.pathsep}{env['PATH']}"
    return subprocess.run(
        ["make", target, *variables], cwd=folder, env=env, capture_output=True, text=True
    )


@pytest.mark.parametrize("target", ["test", "coverage"])
def test_a_failed_run_is_kept_after_the_next_run_passes(tmp_path, target):
    failed = _make(target, tmp_path, "echo the traceback; exit 1")
    (kept,) = (tmp_path / "logs").glob(f"{target}-failed-*.log")
    assert failed.returncode != 0
    assert failed.stdout.splitlines()[-1].endswith(f"logs/{kept.name}")

    assert _make(target, tmp_path, "echo all passed").returncode == 0
    assert "all passed" in (tmp_path / "logs" / f"{target}-last.log").read_text(encoding="utf-8")
    assert kept.read_text(encoding="utf-8") == "the traceback\n"


@pytest.mark.parametrize("target", ["test", "coverage"])
def test_a_run_that_passes_keeps_no_copy(tmp_path, target):
    assert _make(target, tmp_path, "echo all passed").returncode == 0
    assert not list((tmp_path / "logs").glob("*-failed-*.log"))


UV = """case "$*" in
  *affected_tests.py*) echo "$*" >> asked; [ -z "$FAIL" ] || exit 3
    printf 'tests/a.py\\ntests/b.py\\n';;
  *) echo "$*";;
esac"""


def test_with_base_only_the_affected_tests_run(tmp_path):
    run = _make("test", tmp_path, UV, "BASE=origin/main")
    assert run.returncode == 0
    assert (tmp_path / "asked").read_text().split()[-2:] == ["--base", "origin/main"]
    assert "run pytest -n auto tests/a.py tests/b.py" in run.stdout.splitlines()


def test_without_base_every_test_runs(tmp_path):
    run = _make("test", tmp_path, UV)
    assert "run pytest -n auto" in run.stdout.splitlines()
    assert not (tmp_path / "asked").exists()


def test_a_selection_that_fails_fails_the_run(tmp_path, monkeypatch):
    monkeypatch.setenv("FAIL", "1")
    run = _make("test", tmp_path, UV, "BASE=origin/main")
    assert run.returncode != 0
    assert "pytest" not in run.stdout.replace("uv run  pytest", "")
