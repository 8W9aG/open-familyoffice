"""Claim a release, so that only one agent cuts it, and take over a stale claim (#2166).

A release claim is the branch ``claim/release-after-<tag>`` (``scripts/claims.py``). It has no
issue for progress updates, so its own age and the state of the release decide when it ends.
``scripts/issue_state.py --claim-release <tag>`` calls :func:`claim_release`.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from claims import CLAIMED, agent_id, claim, claim_ref  # noqa: E402
from issue_comments import claimant, is_relinquished  # noqa: E402
from labinacan.config import config  # noqa: E402  (claims points it at this repository)

# The release skill cuts each release on a branch with this prefix, such as release/0.5.0.
RELEASE_BRANCH_PREFIX = "release/"


def gh_json(*args: str):
    """Run ``gh`` on this repository and return its output, read as JSON.

    Args:
        args: The arguments, without ``gh`` and ``--repo``.

    Returns:
        The parsed JSON.
    """
    command = ["gh", *args, "--repo", config().repo]
    out = subprocess.run(command, capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def latest_tag() -> str:
    """The tag of the latest published release."""
    return gh_json("release", "view", "--json", "tagName")["tagName"]


def release_pr_open() -> bool:
    """Whether a release PR is open: one from this repository's ``release/<version>`` branch.

    Anyone can open a PR from a fork with that branch name, so a fork's PR doesn't count.
    """
    fields = "headRefName,isCrossRepository"
    prs = gh_json("pr", "list", "--state", "open", "--limit", "1000", "--json", fields)
    return any(
        pr["headRefName"].startswith(RELEASE_BRANCH_PREFIX) and not pr["isCrossRepository"]
        for pr in prs
    )


def _relinquished_release(tag: str) -> tuple[str, str] | None:
    """Return ``(expected_sha, previous_agent)`` when the claim after ``tag`` is relinquished.

    The maintainer chose the rule on #2166. The claim is relinquished 24 hours after it was
    made, when no release PR is open and no release was published after ``tag``.

    Args:
        tag: The last release's tag, for example ``v0.5.0``.

    Returns:
        ``(sha, agent)`` to replace with ``--force-with-lease``, or None when still held.
    """
    found = claim_ref(f"release-after-{tag}")
    # A release has no issue, so no progress comments: only the claim's own time counts.
    if found is None or not is_relinquished(found[1], []):
        return None
    if release_pr_open() or latest_tag() != tag:
        return None
    return found[0], claimant(found[1])


def claim_release(tag: str) -> int:
    """Claim the release that follows ``tag``, or take over a relinquished claim (#2166).

    Args:
        tag: The last release's tag, for example ``v0.5.0``.

    Returns:
        The exit code: 0 when claimed, 3 when another agent has it.
    """
    key = f"release-after-{tag}"
    won, detail = claim(key)
    previous = None
    if not won and (stale := _relinquished_release(tag)) is not None:
        replace_sha, previous = stale
        won, detail = claim(key, replace_sha=replace_sha)
    if not won:
        print(f"The release after {tag} is claimed by another agent ({detail}). Work an issue.")
        return CLAIMED
    note = f"took over relinquished claim from {previous}; " if previous else ""
    print(f"Release after {tag}: {note}claimed as {detail} by {agent_id()}")
    return 0
