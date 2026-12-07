"""Read an issue's comments: whose they are, and whether the maintainer answered an agent.

Agents and the maintainer comment from one account. An agent's comment starts with an
agent's marker (:data:`AGENT_MARKS`). Any other comment of that account is the maintainer's.
Anyone can comment on a public issue, so only that account's comments count (:func:`own`).
``scripts/next_issue.py`` uses these to find answered issues.
"""

from __future__ import annotations

import re
import sys
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import claims  # noqa: E402, F401  (points labinacan.config at this repository)
from labinacan.config import config  # noqa: E402

MAINTAINER = config().maintainer
# How every agent comment starts. Most start with a bold marker, such as **Plan** or
# **Question**. The others are the merge line of the next-issue skill, the fallback line of
# issue_state.py, and the line that the Linear sync posts.
QUESTION = "**Question**"  # how an agent's question to the maintainer starts
PROGRESS = "**Progress**"  # how an agent's hourly progress update starts (#2125)
RELINQUISH_HOURS = 24.0  # hours without a progress update before a claim expires (#2125)
AGENT_MARKS = ("**", "Merged in #", "Working on this.", "<!-- linear-linkback")
_PROGRESS_AGENT = re.compile(rf"^{re.escape(PROGRESS)}\s*\((?:agent\s+)?([^\s)]+)\)")
_CLAIM_TIME = re.compile(r" at (\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z)\b")


def is_agent(body: str) -> bool:
    """Whether a comment is an agent's: it starts with one of :data:`AGENT_MARKS`.

    Args:
        body: The comment's text.
    """
    return body.lstrip().startswith(AGENT_MARKS)


def own(comments: list[dict]) -> list[dict]:
    """The comments the maintainer's login wrote, agents' and the maintainer's own.

    Anyone can comment on a public issue, so no one else's comment can answer a question
    or hold an issue back. Agents post as the maintainer's login, so both kinds stay.

    Args:
        comments: The issue's comments, each with its ``author``.
    """
    return [c for c in comments if (c.get("author") or {}).get("login") == MAINTAINER]


def waiting_answer(comments: list[dict]) -> str | None:
    """The maintainer's reply that an agent hasn't acted on yet, else ``None``.

    Only the maintainer's login's comments count (:func:`own`). The reply is the newest of
    them, when it isn't an agent's and an agent's comment is before it.

    Args:
        comments: The issue's comments, oldest first.
    """
    comments = own(comments)
    if not comments or is_agent(comments[-1]["body"]):
        return None
    if not any(is_agent(c["body"]) for c in comments[:-1]):
        return None
    return comments[-1]["body"]


def asked(comments: list[dict]) -> bool:
    """Whether the newest of the maintainer's login's comments is a ``**Question**``.

    Args:
        comments: The issue's comments, oldest first.
    """
    comments = own(comments)
    return bool(comments) and comments[-1]["body"].lstrip().startswith(QUESTION)


def reply_time(comments: list[dict]) -> str:
    """The time of the newest of the maintainer's login's comments.

    The resume of an answered issue claims a branch named with this time (#6725). So each
    reply is resumed by one agent, and a later reply can be resumed again.

    Args:
        comments: The issue's comments, oldest first, with an answer as the newest.

    Returns:
        The time, for example ``20261124T194025Z``.
    """
    return re.sub(r"[-:]", "", own(comments)[-1]["createdAt"])


def claimant(message: str) -> str:
    """The agent that a claim commit's message names, else the whole message.

    Args:
        message: For example ``Claim issue-4-reply-20261125T080102Z by agent-3f4d6ebc at ...``.
    """
    found = re.search(r" by (\S+)", message)
    return found.group(1) if found else message


def parse_iso(timestamp: str) -> datetime:
    """Parse an ISO-8601 UTC timestamp string into an aware UTC datetime.

    Args:
        timestamp: Timestamp string such as ``2026-12-07T18:00:00Z``.

    Returns:
        Aware UTC datetime.
    """
    return datetime.fromisoformat(timestamp.replace("Z", "+00:00")).astimezone(UTC)


def progress_agent(body: str) -> str | None:
    """The agent ID named by a ``**Progress**`` comment header, or None (#2125).

    Accepts ``**Progress** (agent <id>)`` and ``**Progress** (<id>)``.

    Args:
        body: The comment's text.

    Returns:
        The agent ID, or None when ``body`` is not a progress comment naming an agent.
    """
    found = _PROGRESS_AGENT.match(body.lstrip())
    return found.group(1) if found else None


def claim_time(message: str) -> datetime | None:
    """The UTC timestamp recorded in a claim commit message, or None.

    Args:
        message: For example ``Claim issue-4 by agent-3f4d6ebc at 2026-12-07T18:00:00Z (1)``.

    Returns:
        Aware UTC datetime, or None when the message carries no UTC timestamp.
    """
    found = _CLAIM_TIME.search(message)
    return parse_iso(found.group(1)) if found else None


def last_progress_at(comments: list[dict], agent: str, since: datetime) -> datetime | None:
    """The newest ``**Progress**`` timestamp from ``agent`` at or after ``since`` (#2125).

    Only comments from the maintainer's login (:func:`own`) count, so an outsider's
    comment cannot extend a claim.

    Args:
        comments: The issue's comments.
        agent: The claiming agent's ID.
        since: Earliest timestamp to count (the claim's timestamp).

    Returns:
        Aware UTC datetime of the newest matching progress update, or None.
    """
    times = [
        parse_iso(c["createdAt"])
        for c in own(comments)
        if progress_agent(c["body"]) == agent and parse_iso(c["createdAt"]) >= since
    ]
    return max(times, default=None)


def claim_inactive_hours(
    message: str, comments: list[dict], now: datetime | None = None
) -> float | None:
    """Hours since the claiming agent's newest progress update, or since the claim (#2125).

    Args:
        message: The claim commit's subject line.
        comments: The issue's comments.
        now: Current UTC timestamp. Defaults to ``datetime.now(UTC)``.

    Returns:
        Elapsed hours as a float, or None when ``message`` has no claim timestamp.
    """
    claimed_at = claim_time(message)
    if claimed_at is None:
        return None
    latest = last_progress_at(comments, claimant(message), since=claimed_at) or claimed_at
    current = now or datetime.now(UTC)
    return (current - latest).total_seconds() / 3600.0


def is_relinquished(
    message: str,
    comments: list[dict],
    hours: float = RELINQUISH_HOURS,
    now: datetime | None = None,
) -> bool:
    """Whether a claim has gone at least ``hours`` without a progress update (#2125).

    Args:
        message: The claim commit's subject line.
        comments: The issue's comments.
        hours: Consecutive hours of inactivity before relinquishment.
        now: Current UTC timestamp. Defaults to ``datetime.now(UTC)``.

    Returns:
        True when the claiming agent has been inactive for at least ``hours``.
    """
    inactive = claim_inactive_hours(message, comments, now=now)
    return inactive is not None and inactive >= hours


def claim_relinquished(
    message: str | None,
    comments: list[dict],
    hours: float = RELINQUISH_HOURS,
    now: datetime | None = None,
) -> bool:
    """Whether an In Progress claim is relinquished and not waiting on a reply (#2125).

    Args:
        message: The active claim commit's subject line, or None.
        comments: The issue's comments.
        hours: Consecutive hours of inactivity before relinquishment.
        now: Current UTC timestamp. Defaults to ``datetime.now(UTC)``.

    Returns:
        True when ``message`` is relinquished, no question waits, and no reply waits.
    """
    return (
        message is not None
        and not asked(comments)
        and waiting_answer(comments) is None
        and is_relinquished(message, comments, hours=hours, now=now)
    )
