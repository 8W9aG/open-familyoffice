"""Tests for the worktree of scripts/agent_loop.sh: each loop works in its own."""

# Reads data: scripts/agent_loop.sh

from __future__ import annotations

import json
import os
import stat
import subprocess
from pathlib import Path

import pytest
from load_clock import communicate, wait_until

from tests.conftest import LOOP_SECONDS, run_loop

ROOT = Path(__file__).resolve().parents[1]
LOOP = ROOT / "scripts" / "agent_loop.sh"
RESULT = {"type": "result", "is_error": False, "num_turns": 1, "result": "RESULT: ok",
          "usage": {"input_tokens": 1, "output_tokens": 1}}  # fmt: skip
# A test here runs the loop up to three times, each for up to LOOP_SECONDS under load (#2367).
pytestmark = pytest.mark.timeout(4 * LOOP_SECONDS)


def _git(cwd: Path, *args: str) -> str:
    done = subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
        cwd=cwd, capture_output=True, text=True, check=True,
    )  # fmt: skip
    return done.stdout.strip()


def _repo(tmp_path: Path) -> Path:
    """A clone of a bare origin with one commit on main, and a .env in the clone."""
    origin = tmp_path / "origin.git"
    _git(tmp_path, "init", "-q", "--bare", "-b", "main", str(origin))
    main = tmp_path / "repo"
    _git(tmp_path, "clone", "-q", str(origin), str(main))
    (main / ".gitignore").write_text(".env\nlogs/\n")
    _git(main, "add", ".gitignore")
    _git(main, "commit", "-q", "-m", "first")
    _git(main, "push", "-q", "origin", "HEAD:main")
    (main / ".env").write_text("LINEAR_API_KEY=from-main\nLOOP_TEST_KEY=not-for-agents\n")
    return main


def _env(tmp_path: Path, script: str) -> dict[str, str]:
    """PATH with a fake claude that runs ``script`` and then prints one result."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(parents=True, exist_ok=True)
    fake = bin_dir / "claude"
    fake.write_text(
        f"#!/usr/bin/env bash\n{script}\nprintf '%s\\n' '{json.dumps(RESULT)}'\n", encoding="utf-8"
    )
    fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
    env = {k: v for k, v in os.environ.items() if k != "LOOP_TEST_KEY"}
    return {**env, "PATH": f"{bin_dir}:{os.environ['PATH']}"}


def _loop(cwd: Path, env: dict[str, str], *args: str) -> subprocess.CompletedProcess[str]:
    return run_loop([str(LOOP), "next-issue", "--quiet", *args], cwd=cwd, env=env)


def test_the_loop_makes_its_worktree_and_runs_each_time_from_origin_main(tmp_path):
    main = _repo(tmp_path)
    seen = tmp_path / "seen"
    script = 'echo "$PWD $LINEAR_API_KEY ${LOOP_TEST_KEY:-unset} $(git rev-parse HEAD)"'
    env = _env(tmp_path, f'{script} >> "{seen}"')
    first = _loop(main, env, "--runs", "1")
    assert first.returncode == 0, first.stderr
    worktree = tmp_path / "repo-next-issue"
    assert f"created the worktree {worktree}" in first.stderr
    assert (worktree / ".env").is_symlink()
    assert (worktree / ".env").resolve() == (main / ".env").resolve()
    head = _git(main, "rev-parse", "origin/main")
    folder, key, other, at = seen.read_text().split()
    assert Path(folder).resolve() == worktree.resolve()
    assert (key, at) == ("from-main", head)  # the main checkout's .env, at origin/main
    assert other == "unset"  # a key that isn't in AGENT_KEYS stays out of the run (#1528)
    assert (worktree / "logs" / "next-issue.jsonl").exists()
    assert _git(main, "rev-parse", "--abbrev-ref", "HEAD") == "main"  # untouched

    # A new commit on origin/main: the next run starts from it, in the same worktree.
    (main / "a.txt").write_text("a")
    _git(main, "add", "a.txt")
    _git(main, "commit", "-q", "-m", "second")
    _git(main, "push", "-q", "origin", "HEAD:main")
    second = _loop(main, env, "--runs", "1")
    assert second.returncode == 0, second.stderr
    assert "created the worktree" not in second.stderr
    assert seen.read_text().splitlines()[1].split()[3] == _git(main, "rev-parse", "origin/main")


def test_the_loop_refuses_uncommitted_changes_and_stops_when_a_run_leaves_some(tmp_path):
    main = _repo(tmp_path)
    env = _env(tmp_path, "echo x > left-behind.txt")
    done = _loop(main, env, "--runs", "3")
    assert done.returncode == 2
    assert "has uncommitted changes" in done.stderr and "left-behind.txt" in done.stderr
    worktree = tmp_path / "repo-next-issue"
    log = (worktree / "logs" / "next-issue.jsonl").read_text().splitlines()
    assert len(log) == 1  # the first run ran, and the second refused to start
    assert not (worktree / "logs" / "agent_loop.lock").exists()  # released on the way out

    # The next loop leaves that worktree for a person to look at, and takes the next one.
    quiet = _env(tmp_path, "true")
    again = _loop(main, quiet, "--runs", "1")
    assert again.returncode == 0, again.stderr
    assert f"{worktree} has uncommitted changes: trying the next" in again.stderr
    assert f"created the worktree {worktree}-2" in again.stderr
    # A named worktree with uncommitted changes is refused.
    named = _loop(main, quiet, "--runs", "1", "--worktree", str(worktree))
    assert named.returncode == 2 and "has uncommitted changes" in named.stderr
    assert "left-behind.txt" in named.stderr


def test_the_loop_refuses_a_folder_that_isnt_its_worktree(tmp_path):
    main = _repo(tmp_path)
    env = _env(tmp_path, "true")
    other = tmp_path / "other"
    other.mkdir()
    done = _loop(main, env, "--worktree", str(other))
    assert done.returncode == 2 and "is not a worktree of" in done.stderr
    done = _loop(main, env, "--worktree", str(main))
    assert done.returncode == 2 and "is the main checkout: pass --here" in done.stderr
    done = _loop(other, env)
    assert done.returncode == 2 and "not in a git repository" in done.stderr


def test_the_loop_works_in_a_named_worktree_and_keeps_relative_paths(tmp_path):
    main = _repo(tmp_path)
    env = _env(tmp_path, "true")
    done = _loop(main, env, "--runs", "1", "--worktree", "../mine", "--log", "my.jsonl")
    assert done.returncode == 0, done.stderr
    assert (tmp_path / "mine" / ".git").exists()
    assert (main / "my.jsonl").exists()  # a relative --log is relative to where it started
    dry = _loop(main, env, "--dry-run")
    assert f"folder: {tmp_path / 'repo-next-issue'}" in dry.stderr
    assert not (tmp_path / "repo-next-issue").exists()  # a dry run makes nothing


def _wait_for(path: Path, seconds: float = 60) -> None:
    """Wait until ``path`` exists."""
    assert wait_until(path.exists, seconds), f"{path} never appeared"


def test_a_second_loop_takes_the_next_worktree_while_the_first_holds_its_own(tmp_path):
    main = _repo(tmp_path)
    started = tmp_path / "started"
    # The first loop's run waits for the file "go", so it holds its worktree meanwhile.
    env = _env(tmp_path, f'touch "{started}"; while [ ! -e "{tmp_path}/go" ]; do sleep 0.05; done')
    first = subprocess.Popen(
        [str(LOOP), "next-issue", "--quiet", "--runs", "1"],
        cwd=main, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )  # fmt: skip
    try:
        _wait_for(started)
        lock = tmp_path / "repo-next-issue" / "logs" / "agent_loop.lock"
        assert lock.is_symlink() and os.readlink(lock) == str(first.pid)
        second = _loop(main, _env(tmp_path / "other", "true"), "--runs", "1")
        assert second.returncode == 0, second.stderr
        assert f"{tmp_path / 'repo-next-issue'} is in use by another loop" in second.stderr
        assert f"created the worktree {tmp_path / 'repo-next-issue'}-2" in second.stderr
        assert not (tmp_path / "repo-next-issue-2" / "logs" / "agent_loop.lock").exists()
        named = _loop(main, env, "--worktree", str(tmp_path / "repo-next-issue"))
        assert named.returncode == 2
        assert f"is in use by another loop (process {first.pid})" in named.stderr
    finally:
        (tmp_path / "go").touch()
        first.communicate()
    assert first.returncode == 0
    assert not lock.exists()  # released when the first loop ended


def test_a_lock_whose_process_has_ended_is_taken_over(tmp_path):
    main = _repo(tmp_path)
    env = _env(tmp_path, "true")
    assert _loop(main, env, "--runs", "1").returncode == 0  # makes the worktree
    lock = tmp_path / "repo-next-issue" / "logs" / "agent_loop.lock"
    gone = subprocess.Popen(["true"])
    gone.wait()
    lock.symlink_to(str(gone.pid))
    done = _loop(main, env, "--runs", "1")
    assert done.returncode == 0, done.stderr
    assert f"took over the lock of process {gone.pid}, which has ended" in done.stderr
    assert "created the worktree" not in done.stderr  # the same worktree
    assert not lock.exists()


def test_two_ctrl_cs_release_the_lock_too(tmp_path, ctrl_c_twice):
    main = _repo(tmp_path)
    started = tmp_path / "started"
    env = _env(tmp_path, f'touch "{started}"; sleep 3600')
    loop = subprocess.Popen(
        [str(LOOP), "next-issue", "--quiet", "--runs", "1"],
        cwd=main, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )  # fmt: skip
    _wait_for(started)
    lock = tmp_path / "repo-next-issue" / "logs" / "agent_loop.lock"
    assert lock.is_symlink()
    ctrl_c_twice(loop)
    communicate(loop, 60)
    assert loop.returncode == 130
    assert not lock.exists()


def test_the_loop_gives_up_when_every_worktree_is_taken(tmp_path):
    main = _repo(tmp_path)
    for n in range(1, 10):
        name = "repo-next-issue" if n == 1 else f"repo-next-issue-{n}"
        (tmp_path / name).mkdir()  # a folder that isn't a worktree can't be used
    done = _loop(main, _env(tmp_path, "true"), "--runs", "1")
    assert done.returncode == 2
    assert "is not a worktree of" in done.stderr
    assert "no free worktree among" in done.stderr


def _flaky_git(tmp_path: Path, env: dict[str, str], failures: int) -> dict[str, str]:
    """PATH with a git whose first ``failures`` fetches fail, as when two loops fetch at once."""
    real = subprocess.run(["which", "git"], capture_output=True, text=True, check=True).stdout
    count = tmp_path / "fetches"
    fake = tmp_path / "bin" / "git"
    fake.write_text(
        "#!/usr/bin/env bash\n"
        'for a in "$@"; do if [ "$a" = fetch ]; then\n'
        f'  n=$(( $(cat "{count}" 2>/dev/null || echo 0) + 1 )); echo "$n" > "{count}"\n'
        f'  if [ "$n" -le {failures} ]; then\n'
        "    echo \"error: cannot lock ref 'refs/remotes/origin/main'\" >&2; exit 1\n"
        "  fi\n"
        "fi; done\n"
        f'exec {real.strip()} "$@"\n',
        encoding="utf-8",
    )
    fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
    return {**env, "AGENT_LOOP_FETCH_WAIT": "0"}


def test_the_loop_fetches_again_when_another_loop_holds_the_ref(tmp_path):
    main = _repo(tmp_path)
    env = _flaky_git(tmp_path, _env(tmp_path, "true"), failures=2)
    done = _loop(main, env, "--runs", "1")
    assert done.returncode == 0, done.stderr
    assert "fetch of origin/main failed (try 1 of 5): trying again" in done.stderr
    assert "fetch of origin/main failed (try 2 of 5): trying again" in done.stderr
    assert "try 3 of 5" not in done.stderr


def test_the_loop_stops_when_every_fetch_fails(tmp_path):
    main = _repo(tmp_path)
    env = _flaky_git(tmp_path, _env(tmp_path, "true"), failures=99)
    done = _loop(main, env, "--runs", "1")
    assert done.returncode == 2
    assert "fetch of origin/main failed 5 times: stopping" in done.stderr
    assert "try 5 of 5" not in done.stderr


def test_a_loop_that_runs_too_long_fails_with_its_stderr_so_far(monkeypatch):
    from tests import conftest

    monkeypatch.setattr(conftest, "LOOP_SECONDS", 1)
    # The limit counts on a LoadClock, and this sleep in real seconds. So the sleep is far longer
    # than the limit at any load, and only run_loop's kill ends it (#3955).
    with pytest.raises(pytest.fail.Exception) as failed:
        conftest.run_loop(["bash", "-c", "echo 'fetching origin/main' >&2; exec sleep 3600"])
    assert "the loop ran for more than 1 s" in str(failed.value)
    assert "fetching origin/main" in str(failed.value)  # where the loop was (#2367)
