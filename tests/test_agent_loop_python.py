"""Tests that scripts/agent_loop.sh runs its helpers with the project's Python (#4360)."""

# Reads data: scripts/agent_loop.sh, scripts/agent_loop_python.sh, pyproject.toml
# Reads data: scripts/agent_loop_worktree.sh

from __future__ import annotations

import json
import os
import re
import shlex
import stat
import subprocess
import tomllib
from pathlib import Path

import pytest
from packaging.specifiers import SpecifierSet

from tests.conftest import LOOP_SECONDS, run_loop

ROOT = Path(__file__).resolve().parents[1]
LOOP = ROOT / "scripts" / "agent_loop.sh"
PROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
REQUIRES = SpecifierSet(PROJECT["requires-python"])  # the Pythons that the project runs on
# The error that Python 3.10 gives for scripts/loop_clock.py.
OLD_ERROR = "ImportError: cannot import name 'UTC' from 'datetime'"
RESULT = {"type": "result", "is_error": False, "num_turns": 1, "result": "RESULT: ok",
          "usage": {"input_tokens": 1, "output_tokens": 1}}  # fmt: skip
pytestmark = pytest.mark.timeout(2 * LOOP_SECONDS)


def _tool(bin_dir: Path, name: str, body: str) -> Path:
    """Write an executable bash script ``name`` in ``bin_dir`` that runs ``body``."""
    bin_dir.mkdir(parents=True, exist_ok=True)
    path = bin_dir / name
    path.write_text(f"#!/usr/bin/env bash\n{body}\n", encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IEXEC)
    return path


def _old_python3(tmp_path: Path) -> dict[str, str]:
    """An environment whose ``python3`` on PATH fails as Python 3.10 does on the helpers."""
    bin_dir = tmp_path / "bin"
    _tool(bin_dir, "python3", f'echo "{OLD_ERROR}" >&2\nexit 1')
    return {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}"}


def _dry(env: dict[str, str], *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(LOOP), "next-issue", "--here", "--dry-run", *args],
        cwd=ROOT, env=env, capture_output=True, text=True, check=False,
    )  # fmt: skip


def test_the_provider_helper_runs_under_the_project_python_not_python3(tmp_path):
    done = _dry(_old_python3(tmp_path), "--provider", "deepseek")
    assert done.returncode == 0, done.stderr
    interpreter = shlex.split(done.stdout)[0]
    assert interpreter != str(tmp_path / "bin" / "python3")
    version = subprocess.check_output(
        [interpreter, "-c", "import platform; print(platform.python_version())"], text=True
    ).strip()
    assert REQUIRES.contains(version), f"{interpreter} is {version}, not {REQUIRES}"


def test_a_run_streams_through_token_usage_under_the_project_python(tmp_path):
    env = _old_python3(tmp_path)
    _tool(tmp_path / "bin", "claude", f"printf '%s\\n' '{json.dumps(RESULT)}'")
    log = tmp_path / "n.jsonl"
    done = run_loop(
        [str(LOOP), "next-issue", "--here", "--quiet", "--runs", "1",
         "--log", str(log), "--stop-file", str(tmp_path / "stop")],
        cwd=ROOT, env=env,
    )  # fmt: skip
    assert done.returncode == 0, done.stderr
    assert OLD_ERROR not in done.stderr
    assert "RESULT: ok" in done.stdout
    assert json.loads(log.read_text().splitlines()[-1])["result"] == "RESULT: ok"


def test_the_loop_stops_before_run_1_when_a_helper_cant_import(tmp_path):
    bin_dir = tmp_path / "bin"
    old = _tool(bin_dir, "old-python", f'echo "Traceback ..." >&2\necho "{OLD_ERROR}" >&2\nexit 1')
    _tool(bin_dir, "uv", f"echo {old}")
    done = _dry({**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}"})
    assert done.returncode == 2
    assert f"the loop's helpers do not run under {old}: {OLD_ERROR}" in done.stderr
    assert not done.stdout  # no command was printed


def test_the_loop_stops_when_uv_finds_no_python(tmp_path):
    bin_dir = tmp_path / "bin"
    _tool(bin_dir, "uv", "exit 2")
    done = _dry({**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}"})
    assert done.returncode == 2
    assert "uv found no Python for the project: run 'uv sync' in" in done.stderr


def test_the_loop_stops_when_uv_is_missing():
    dirs = os.environ["PATH"].split(os.pathsep)
    without = [d for d in dirs if not (Path(d) / "uv").exists()]
    assert len(without) < len(dirs), "uv is not on PATH"
    done = _dry({**os.environ, "PATH": os.pathsep.join(without)})
    assert done.returncode == 2
    assert "uv not found: install uv" in done.stderr


def test_agent_loop_runs_no_helper_with_a_bare_python3():
    helper = re.compile(r"\bpython3?\s+\"?\$scripts/")  # such as: python3 "$scripts/x.py"
    for script in ("agent_loop.sh", "agent_loop_worktree.sh", "agent_loop_python.sh"):
        text = (ROOT / "scripts" / script).read_text()
        assert not helper.findall(text), script
    assert '"$py" "$scripts/token_usage.py"' in LOOP.read_text()
