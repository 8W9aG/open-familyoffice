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

from tests.conftest import LOOP_SECONDS, loop_env, run_loop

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
    """Run the loop in ``cwd``. Each call limits its runs, so no loop goes on for ever (#5024)."""
    assert "--runs" in args or "--dry-run" in args, "pass --runs: the loop has no limit without it"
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


def test_with_no_salvage_the_loop_refuses_uncommitted_changes_and_stops_on_them(tmp_path):
    main = _repo(tmp_path)
    env = _env(tmp_path, "echo x > left-behind.txt")
    done = _loop(main, env, "--runs", "3", "--no-salvage")
    assert done.returncode == 2
    assert "has uncommitted changes" in done.stderr and "left-behind.txt" in done.stderr
    worktree = tmp_path / "repo-next-issue"
    log = (worktree / "logs" / "next-issue.jsonl").read_text().splitlines()
    assert len(log) == 1  # the first run ran, and the second refused to start
    assert not (worktree / "logs" / "agent_loop.lock").exists()  # released on the way out

    # The next loop leaves that worktree for a person to look at, and takes the next one.
    quiet = _env(tmp_path, "true")
    again = _loop(main, quiet, "--runs", "1", "--no-salvage")
    assert again.returncode == 0, again.stderr
    assert f"{worktree} has uncommitted changes: trying the next" in again.stderr
    assert f"created the worktree {worktree}-2" in again.stderr
    # A named worktree with uncommitted changes is refused.
    named = _loop(main, quiet, "--runs", "1", "--worktree", str(worktree), "--no-salvage")
    assert named.returncode == 2 and "has uncommitted changes" in named.stderr
    assert "left-behind.txt" in named.stderr
    assert not _git(main, "branch", "--list", "wip/*")  # nothing was salvaged


def _wip(main: Path) -> str:
    """The one wip/ branch on origin."""
    _git(main, "fetch", "-q", "origin")
    branches = _git(main, "branch", "-r", "--list", "origin/wip/*").split()
    assert len(branches) == 1, branches
    return branches[0]


def test_a_run_that_leaves_changes_is_saved_to_a_pushed_branch_and_the_folder_reused(tmp_path):
    main = _repo(tmp_path)
    (main / "tracked.txt").write_text("old\n")
    _git(main, "add", "tracked.txt")
    _git(main, "commit", "-q", "-m", "tracked")
    _git(main, "push", "-q", "origin", "HEAD:main")
    # The run changes a tracked file, adds a new one and an ignored one, and fails.
    script = "echo new > tracked.txt; mkdir -p d; echo x > d/new.txt; echo l > logs/x.log; exit 1"
    done = _loop(main, _env(tmp_path, script), "--runs", "2", "--keep-going")
    assert done.returncode == 0, done.stderr
    worktree = tmp_path / "repo-next-issue"
    assert done.stderr.count(f"saved the uncommitted changes of {worktree} to wip/next-issue-") == 2
    assert "created the worktree" in done.stderr and f"{worktree}-2" not in done.stderr
    assert not _git(worktree, "status", "--porcelain")  # clean, at origin/main
    assert _git(worktree, "rev-parse", "HEAD") == _git(main, "rev-parse", "origin/main")
    assert (worktree / "logs" / "x.log").exists()  # git-ignored files stay
    _git(main, "fetch", "-q", "origin")
    branches = _git(main, "branch", "-r", "--list", "origin/wip/*").split()
    assert len(branches) == 2
    for branch in branches:
        assert _git(main, "show", f"{branch}:tracked.txt") == "new"
        assert _git(main, "show", f"{branch}:d/new.txt") == "x"
        files = _git(main, "ls-tree", "-r", "--name-only", branch).split()
        assert "logs/x.log" not in files and ".env" not in files
        message = _git(main, "log", "-1", "--format=%B", branch)
        assert "with status 1" in message and "Unfinished operation: none" in message
        assert _git(main, "rev-parse", f"{branch}^") == _git(main, "rev-parse", "origin/main")


def test_a_dirty_folder_at_start_is_saved_and_used(tmp_path):
    main = _repo(tmp_path)
    env = _env(tmp_path, "true")
    assert _loop(main, env, "--runs", "1").returncode == 0  # makes the worktree
    worktree = tmp_path / "repo-next-issue"
    # A branch with a commit that isn't pushed, and a file that isn't committed.
    _git(worktree, "switch", "-q", "-c", "feature")
    (worktree / "c.txt").write_text("c")
    _git(worktree, "add", "c.txt")
    _git(worktree, "commit", "-q", "-m", "not pushed")
    feature = _git(worktree, "rev-parse", "HEAD")
    (worktree / "u.txt").write_text("u")
    done = _loop(main, env, "--runs", "1")
    assert done.returncode == 0, done.stderr
    assert "when the loop started" in _git(main, "log", "-1", "--format=%B", _wip(main))
    assert "created the worktree" not in done.stderr
    branch = _wip(main)
    assert _git(main, "show", f"{branch}:u.txt") == "u"
    assert _git(main, "rev-parse", f"{branch}^") == feature  # the commit is pushed with it
    assert _git(main, "rev-parse", "feature") == feature  # the branch didn't move
    assert "Checked out: feature" in _git(main, "log", "-1", "--format=%B", branch)


def test_an_unfinished_merge_is_saved_with_both_parents_and_recorded(tmp_path):
    main = _repo(tmp_path)
    env = _env(tmp_path, "true")
    assert _loop(main, env, "--runs", "1").returncode == 0
    worktree = tmp_path / "repo-next-issue"
    base = _git(worktree, "rev-parse", "HEAD")
    _git(worktree, "switch", "-q", "-c", "theirs")
    (worktree / "f.txt").write_text("theirs\n")
    _git(worktree, "add", "f.txt")
    _git(worktree, "commit", "-q", "-m", "theirs")
    theirs = _git(worktree, "rev-parse", "HEAD")
    _git(worktree, "switch", "-q", "--detach", base)
    (worktree / "f.txt").write_text("ours\n")
    _git(worktree, "add", "f.txt")
    _git(worktree, "commit", "-q", "-m", "ours")
    ours = _git(worktree, "rev-parse", "HEAD")
    with pytest.raises(subprocess.CalledProcessError):
        _git(worktree, "merge", "-q", "theirs")  # a conflict leaves the merge unfinished
    done = _loop(main, env, "--runs", "1")
    assert done.returncode == 0, done.stderr
    assert f"unfinished operation: a merge of {theirs}" in done.stderr
    branch = _wip(main)
    assert _git(main, "log", "-1", "--format=%P", branch).split() == [ours, theirs]
    assert "<<<<<<<" in _git(main, "show", f"{branch}:f.txt")  # kept as it was
    assert f"Unfinished operation: a merge of {theirs}" in _git(
        main, "log", "-1", "--format=%B", branch
    )
    with pytest.raises(subprocess.CalledProcessError):
        _git(worktree, "rev-parse", "-q", "--verify", "MERGE_HEAD")  # the merge is gone


def test_an_unfinished_rebase_is_saved_and_its_state_removed(tmp_path):
    main = _repo(tmp_path)
    env = _env(tmp_path, "true")
    assert _loop(main, env, "--runs", "1").returncode == 0
    worktree = tmp_path / "repo-next-issue"
    base = _git(worktree, "rev-parse", "HEAD")
    _git(worktree, "switch", "-q", "-c", "topic")
    (worktree / "f.txt").write_text("topic\n")
    _git(worktree, "add", "f.txt")
    _git(worktree, "commit", "-q", "-m", "topic")
    _git(worktree, "switch", "-q", "--detach", base)
    (worktree / "f.txt").write_text("other\n")
    _git(worktree, "add", "f.txt")
    _git(worktree, "commit", "-q", "-m", "other")
    onto = _git(worktree, "rev-parse", "HEAD")
    with pytest.raises(subprocess.CalledProcessError):
        _git(worktree, "rebase", "-q", onto, "topic")
    done = _loop(main, env, "--runs", "1")
    assert done.returncode == 0, done.stderr
    assert "unfinished operation: a rebase of refs/heads/topic" in done.stderr
    assert "<<<<<<<" in _git(main, "show", f"{_wip(main)}:f.txt")
    assert not _git(worktree, "status", "--porcelain")
    status = subprocess.run(["git", "status"], cwd=worktree, capture_output=True, text=True)
    assert "rebase" not in status.stdout


def test_an_unfinished_cherry_pick_is_saved_by_a_git_with_no_name(tmp_path):
    main = _repo(tmp_path)
    env = _env(tmp_path, "true")
    assert _loop(main, env, "--runs", "1").returncode == 0
    worktree = tmp_path / "repo-next-issue"
    base = _git(worktree, "rev-parse", "HEAD")
    (worktree / "f.txt").write_text("picked\n")
    _git(worktree, "add", "f.txt")
    _git(worktree, "commit", "-q", "-m", "picked")
    picked = _git(worktree, "rev-parse", "HEAD")
    _git(worktree, "switch", "-q", "--detach", base)
    (worktree / "f.txt").write_text("here\n")
    _git(worktree, "add", "f.txt")
    _git(worktree, "commit", "-q", "-m", "here")
    with pytest.raises(subprocess.CalledProcessError):
        _git(worktree, "cherry-pick", picked)
    # No global or system config, so git has no name: the salvage gives it one.
    bare = {**env, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"}
    done = _loop(main, bare, "--runs", "1")
    assert done.returncode == 0, done.stderr
    assert f"unfinished operation: a CHERRY_PICK of {picked}" in done.stderr
    assert _git(main, "log", "-1", "--format=%an <%ae>", _wip(main)) == (
        "agent_loop <agent_loop@localhost>"
    )
    status = subprocess.run(["git", "status"], cwd=worktree, capture_output=True, text=True)
    assert "cherry-pick" not in status.stdout


def test_a_refused_push_keeps_the_local_branch_and_says_so(tmp_path):
    main = _repo(tmp_path)
    hook = tmp_path / "origin.git" / "hooks" / "pre-receive"
    hook.write_text("#!/usr/bin/env bash\ngrep -q refs/heads/wip/ && exit 1\nexit 0\n")
    hook.chmod(0o755)
    done = _loop(main, _env(tmp_path, "echo x > kept.txt"), "--runs", "1")
    assert done.returncode == 0, done.stderr
    assert "WORK NOT PUSHED: the push of wip/next-issue-" in done.stderr
    local = _git(main, "branch", "--list", "--format=%(refname:short)", "wip/*").split()
    assert len(local) == 1
    assert _git(main, "show", f"{local[0]}:kept.txt") == "x"
    assert not _git(tmp_path / "repo-next-issue", "status", "--porcelain")


def test_a_failed_salvage_resets_nothing_and_the_folder_counts_as_dirty(tmp_path):
    main = _repo(tmp_path)
    env = _env(tmp_path, "true")
    assert _loop(main, env, "--runs", "1").returncode == 0
    worktree = tmp_path / "repo-next-issue"
    (worktree / "w.txt").write_text("w")
    # A lock on the index makes "git add" fail, so the changes can't be put on a branch.
    index = _git(worktree, "rev-parse", "--path-format=absolute", "--git-path", "index.lock")
    Path(index).touch()
    done = _loop(main, env, "--runs", "1")
    assert done.returncode == 0, done.stderr
    assert f"SALVAGE FAILED in {worktree}" in done.stderr
    assert f"{worktree} has uncommitted changes: trying the next" in done.stderr
    assert (worktree / "w.txt").read_text() == "w"  # nothing reset
    named = _loop(main, env, "--runs", "1", "--worktree", str(worktree))
    assert named.returncode == 2 and "has uncommitted changes" in named.stderr


def test_the_loop_stops_when_more_than_max_dirty_folders_have_changes(tmp_path):
    main = _repo(tmp_path)
    env = _env(tmp_path, "true")
    for n in (1, 2, 3):
        name = "repo-next-issue" if n == 1 else f"repo-next-issue-{n}"
        _git(main, "worktree", "add", "-q", "--detach", str(tmp_path / name), "origin/main")
        (tmp_path / name / "x.txt").write_text("x")
    done = _loop(main, env, "--runs", "1", "--no-salvage")
    assert done.returncode == 2
    assert "3 worktrees have uncommitted changes that the loop did not save" in done.stderr
    assert "no free worktree" not in done.stderr
    assert not (tmp_path / "repo-next-issue-4").exists()  # it didn't move on


def test_the_loop_refuses_a_folder_that_isnt_its_worktree(tmp_path):
    main = _repo(tmp_path)
    env = _env(tmp_path, "true")
    other = tmp_path / "other"
    other.mkdir()
    done = _loop(main, env, "--runs", "1", "--worktree", str(other))
    assert done.returncode == 2 and "is not a worktree of" in done.stderr
    done = _loop(main, env, "--runs", "1", "--worktree", str(main))
    assert done.returncode == 2 and "is the main checkout: pass --here" in done.stderr
    done = _loop(other, env, "--runs", "1")
    assert done.returncode == 2 and "not in a git repository" in done.stderr


def test_the_loop_finds_no_repository_above_its_folder(tmp_path):
    # As when pytest's temporary folder is inside a checkout (#5024).
    outer = _repo(tmp_path)
    inside = outer / "logs" / "pt"
    inside.mkdir(parents=True)
    assert _git(inside, "rev-parse", "--show-toplevel") == str(outer.resolve())  # git finds it
    seen = tmp_path / "seen"
    done = _loop(inside, _env(tmp_path, f'touch "{seen}"'), "--runs", "1")
    assert done.returncode == 2 and "not in a git repository" in done.stderr
    assert not seen.exists()  # no run started
    assert not (tmp_path / "repo-next-issue").exists()


def test_a_call_of_the_loop_without_a_limit_is_refused(tmp_path):
    with pytest.raises(AssertionError, match="pass --runs"):
        _loop(tmp_path, {})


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
        cwd=main, env=loop_env(main, env),
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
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
        named = _loop(main, env, "--runs", "1", "--worktree", str(tmp_path / "repo-next-issue"))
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
        cwd=main, env=loop_env(main, env),
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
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
