"""Read an issue's comments: whose they are, and whether the maintainer answered an agent.

Agents and the maintainer comment from one account. An agent's comment starts with an
agent's marker (:data:`AGENT_MARKS`). Any other comment of that account is the maintainer's.
Anyone can comment on a public issue, so only that account's comments count (:func:`own`).
``scripts/next_issue.py`` uses these to find answered issues.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import issue_state  # noqa: E402

# How every agent comment starts. Most start with a bold marker, such as **Plan** or
# **Question**. The others are the merge line of the next-issue skill, the fallback line of
# issue_state.py, and the line that the Linear sync posts.
QUESTION = "**Question**"  # how an agent's question to the maintainer starts
AGENT_MARKS = ("**", "Merged in #", "Working on this.", "<!-- linear-linkback")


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
    return [c for c in comments if (c.get("author") or {}).get("login") == issue_state.MAINTAINER]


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
