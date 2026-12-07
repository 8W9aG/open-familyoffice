"""Claim work with git branches, so that several agents can work at once (#6725).

A claim is a branch ``claim/<key>`` on the remote, with one empty commit that names the
agent. GitHub refuses a push to a branch that holds another commit, so of two agents that
claim one key, only one push succeeds. ``scripts/issue_state.py`` uses these helpers for
``--claim``, ``--claim-release``, ``--unclaim`` and ``--whoami``.
"""

from __future__ import annotations

import hashlib
import os
import re
import socket
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # the repository, for labinacan
from labinacan.config import env, use  # noqa: E402

use(Path(__file__).resolve().parents[1] / "pyproject.toml")  # this repository's values (#6629)

# Claims are branches under this prefix (#6725). CI runs on pushes to main only, so a
# claim starts no workflow.
CLAIM_PREFIX = "claim/"
# The exit code of a claim that another agent holds.
CLAIMED = 3
# Overrides the agent ID that agent_id derives from the checkout.
AGENT_ENV = env("AGENT")


def agent_id(cwd: str | None = None) -> str:
    """This agent's ID: :data:`AGENT_ENV` (``$<prefix>_AGENT``), else a hash of host and checkout.

    Each agent works in its own checkout (docs/development.md, *Several agents at once*),
    so the checkout names the agent. The hash keeps the host name and path private.

    Args:
        cwd: A directory in the checkout. None means the current directory.

    Returns:
        The ID, for example ``agent-3f9a1c2b``.
    """
    if os.environ.get(AGENT_ENV):
        return os.environ[AGENT_ENV]
    top = git(["rev-parse", "--show-toplevel"], cwd).stdout.strip()
    digest = hashlib.sha256(f"{socket.gethostname()}:{top}".encode()).hexdigest()
    return f"agent-{digest[:8]}"


def git(args: list[str], cwd: str | None = None, check: bool = True):
    """Run ``git`` with ``args`` in ``cwd``, with empty input.

    Args:
        args: The git arguments, without ``git``.
        cwd: The directory to run in. None means the current directory.
        check: Raise when git exits with an error.

    Returns:
        The completed process, with its output as text.
    """
    return subprocess.run(
        ["git", *args], cwd=cwd, input="", capture_output=True, text=True, check=check
    )


def claim_branch(key: str) -> str:
    """The claim branch of ``key``.

    Args:
        key: ``issue-<N>``, ``issue-<N>-reply-<time>`` or ``release-after-<tag>``.

    Returns:
        The branch name, without ``refs/heads/``.
    """
    return f"{CLAIM_PREFIX}{key}"


def _make_commit(key: str, cwd: str | None) -> str:
    """Create an empty orphan claim commit for ``key`` and return its SHA.

    Args:
        key: What to claim, for example ``issue-3371``.
        cwd: A directory in the checkout.

    Returns:
        The new commit's full SHA.
    """
    when = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    message = f"Claim {key} by {agent_id(cwd)} at {when} ({time.time_ns()})"
    tree = git(["hash-object", "-t", "tree", "-w", "--stdin"], cwd).stdout.strip()
    return git(["commit-tree", tree, "-m", message], cwd).stdout.strip()


def claim(
    key: str,
    remote: str = "origin",
    cwd: str | None = None,
    replace_sha: str | None = None,
) -> tuple[bool, str]:
    """Claim ``key`` by pushing a new commit to its claim branch on ``remote``.

    The commit has no parent and an empty tree, so the push sends no files. Its message
    names the agent and the time, so no two claims make the same commit. A branch that
    exists already holds another commit, so a normal push is not a fast-forward and the
    remote refuses it. Passing ``replace_sha`` uses ``--force-with-lease`` to atomically
    replace a relinquished claim (#2125).

    Args:
        key: What to claim, for example ``issue-3371``.
        remote: The git remote that holds the claims.
        cwd: A directory in the checkout.
        replace_sha: Expected remote commit SHA when taking over a relinquished claim.

    Returns:
        True and the branch when this agent now holds the claim. False and the holder's
        claim message when another agent holds it.

    Raises:
        RuntimeError: When the push fails and no claim branch exists, for example
            because the remote can't be reached.
    """
    branch = claim_branch(key)
    ref = f"refs/heads/{branch}"
    commit = _make_commit(key, cwd)
    lease = [f"--force-with-lease={ref}:{replace_sha}"] if replace_sha else []
    pushed = git(["push", "--quiet", *lease, remote, f"{commit}:{ref}"], cwd, check=False)
    if pushed.returncode == 0:
        return True, branch
    holder = claim_holder(key, remote, cwd)
    if holder is None:
        raise RuntimeError(f"could not push {branch}: {pushed.stderr.strip()}")
    return False, holder


def claim_ref(key: str, remote: str = "origin", cwd: str | None = None) -> tuple[str, str] | None:
    """The SHA and commit message of the claim on ``key`` that ``remote`` holds.

    Args:
        key: What was claimed, for example ``issue-3371``.
        remote: The git remote that holds the claims.
        cwd: A directory in the checkout.

    Returns:
        ``(sha, message)`` of the claim commit, or None when there is no claim or
        ``remote`` can't be read.
    """
    ref = f"refs/heads/{claim_branch(key)}"
    listed = git(["ls-remote", remote, ref], cwd, check=False)
    if listed.returncode != 0 or not listed.stdout.strip():
        return None
    sha = listed.stdout.split()[0]
    git(["fetch", "--quiet", remote, ref], cwd)
    message = git(["log", "-1", "--format=%s", "FETCH_HEAD"], cwd).stdout.strip()
    return sha, message


def claim_holder(key: str, remote: str = "origin", cwd: str | None = None) -> str | None:
    """The message of the claim on ``key`` that ``remote`` holds.

    Args:
        key: What was claimed, for example ``issue-3371``.
        remote: The git remote that holds the claims.
        cwd: A directory in the checkout.

    Returns:
        The claim commit's message. None when there is no claim, or when ``remote``
        can't be read.
    """
    found = claim_ref(key, remote, cwd)
    return found[1] if found else None


def issue_claims(
    number: str, remote: str = "origin", cwd: str | None = None
) -> list[tuple[str, str, str]]:
    """Every claim branch of issue ``number`` on ``remote``, including reply claims.

    Args:
        number: The issue's number.
        remote: The git remote that holds the claims.
        cwd: A directory in the checkout.

    Returns:
        ``(key, sha, message)`` for each claim branch of the issue.
    """
    base = f"refs/heads/{claim_branch(f'issue-{number}')}"
    listed = git(["ls-remote", remote, base, f"{base}-reply-*"], cwd, check=False)
    tokens = listed.stdout.split() if listed.returncode == 0 else []
    pairs = [
        (sha, ref)
        for sha, ref in zip(tokens[0::2], tokens[1::2], strict=True)
        if ref == base or ref.startswith(f"{base}-reply-")
    ]
    if not pairs:
        return []
    # Fetch all matching claim commits at once, then read their subjects locally.
    git(["fetch", "--quiet", remote, *(ref for _, ref in pairs)], cwd)
    shown = git(
        ["show", "--no-patch", "--format=%H%x00%s", *(sha for sha, _ in pairs)], cwd
    ).stdout.splitlines()
    messages = dict(line.split("\x00", 1) for line in shown if "\x00" in line)
    prefix = f"refs/heads/{CLAIM_PREFIX}"
    return [(ref.removeprefix(prefix), sha, messages[sha]) for sha, ref in pairs]


_CLAIM_ORDER = re.compile(r" at (\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z)(?: \((\d+)\))?")


def claim_order(message: str) -> tuple[str, int]:
    """Sort key ``(ISO time, nanoseconds)`` for comparing claim commit messages.

    Args:
        message: A claim commit's subject line.

    Returns:
        ``(timestamp, nanoseconds)``, or ``("", -1)`` when the message has no timestamp.
    """
    found = _CLAIM_ORDER.search(message)
    if not found:
        return ("", -1)
    return (found.group(1), int(found.group(2)) if found.group(2) else -1)


def latest_claim(records: list[tuple[str, str, str]]) -> tuple[str, str, str] | None:
    """The newest ``(key, sha, message)`` from ``records`` by claim timestamp.

    Args:
        records: Claim records as returned by :func:`issue_claims`.

    Returns:
        The newest claim record, or None when ``records`` is empty.
    """
    return max(records, key=lambda item: claim_order(item[2])) if records else None


def active_claim(
    number: str, remote: str = "origin", cwd: str | None = None
) -> tuple[str, str, str] | None:
    """The newest claim branch of issue ``number`` on ``remote``, or None.

    Args:
        number: The issue's number.
        remote: The git remote that holds the claims.
        cwd: A directory in the checkout.

    Returns:
        ``(key, sha, message)`` of the active claim, or None when unclaimed.
    """
    return latest_claim(issue_claims(number, remote, cwd))


def unclaim(number: str, remote: str = "origin", cwd: str | None = None) -> list[str]:
    """Delete every claim branch of issue ``number`` on ``remote``, reply claims too.

    Args:
        number: The issue's number.
        remote: The git remote that holds the claims.
        cwd: A directory in the checkout.

    Returns:
        The branches that were deleted.
    """
    base = f"refs/heads/{claim_branch(f'issue-{number}')}"
    listed = git(["ls-remote", remote, base, f"{base}-reply-*"], cwd).stdout.split()
    refs = [r for r in listed[1::2] if r == base or r.startswith(f"{base}-reply-")]
    if refs:
        git(["push", "--quiet", remote, *(f":{r}" for r in refs)], cwd)
    return [r.removeprefix("refs/heads/") for r in refs]


def reply_key(number: str, reply: str | None) -> str:
    """The claim key of issue ``number``, or of the resume after one reply.

    Args:
        number: The issue's number.
        reply: The reply's time, for example ``20261124T194025Z``. None claims the issue.

    Returns:
        ``issue-<number>``, or ``issue-<number>-reply-<reply>``.

    Raises:
        ValueError: When ``reply`` has a character other than a letter or a digit.
    """
    if reply is None:
        return f"issue-{number}"
    if not re.fullmatch(r"[0-9A-Za-z]+", reply):
        raise ValueError(f"a reply time is letters and digits only (20261124T194025Z): {reply!r}")
    return f"issue-{number}-reply-{reply}"
