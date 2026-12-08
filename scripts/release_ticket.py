"""The Linear ticket of a release, from its claim to its publication (#2131).

A release has no GitHub issue, so Linear had no ticket for it. This module makes one in the
project's Linear team, keyed by the previous tag, because the release is claimed before its
version is chosen:

    python3 scripts/issue_state.py --claim-release v0.5.0
    python3 scripts/issue_state.py --release-ticket v0.5.0 "In Review" --version v0.6.0 --link <PR>
    python3 scripts/issue_state.py --release-ticket v0.5.0 Released --link <the GitHub release>

A won claim opens the ticket ``Release after <tag>``, In Progress, before any step of the
release. An agent that resumes or takes over the release reuses the ticket that exists. So
each release has one ticket. ``--release-ticket`` moves it to
a state. ``--version`` adds the new version to its title, and each ``--link`` adds a URL to its
description once. Without LINEAR_API_KEY or a Linear team, both print a notice and the
release goes on. The `release` skill says when to call them.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import issue_state  # noqa: E402
from claims import agent_id  # noqa: E402
from release_claims import claim_release  # noqa: E402

FIND_TICKETS = """query($k: String!, $t: String!) { issues(
  filter: {team: {key: {eq: $k}}, title: {startsWith: $t}}) {
  nodes { id identifier title description url } } }"""
TEAM_ID = "query($k: String!) { teams(filter: {key: {eq: $k}}) { nodes { id } } }"
CREATE_TICKET = """mutation($i: IssueCreateInput!) {
  issueCreate(input: $i) { success issue { id identifier url } } }"""
UPDATE_TICKET = """mutation($id: String!, $i: IssueUpdateInput!) {
  issueUpdate(id: $id, input: $i) { success } }"""
USAGE = (
    "usage: issue_state.py --claim-release <tag>"
    " | --release-ticket <tag> <state> [--version <v>] [--link <url>]..."
)


def ticket_title(tag: str) -> str:
    """The title of the Linear ticket for the release that follows ``tag``.

    The title names the previous tag because the release is claimed before its version is
    chosen. ``update_release_ticket`` adds ``: <version>`` to it when the version is known.

    Args:
        tag: The last release's tag, for example ``v0.5.0``.

    Returns:
        The title, for example ``Release after v0.5.0``.
    """
    return f"Release after {tag}"


def linear_ready() -> bool:
    """Return True when a release ticket can be read and written in Linear.

    When LINEAR_API_KEY or the project's Linear team is not set, print a notice and return
    False. The release then goes on without a ticket.
    """
    if os.environ.get("LINEAR_API_KEY") and issue_state.TEAM_KEY:
        return True
    print("No LINEAR_API_KEY or linear_team, so the release has no Linear ticket.")
    return False


def release_ticket(tag: str) -> dict | None:
    """The team's Linear ticket for the release that follows ``tag``, or None.

    A title that only starts with the ticket's title does not match. For example, the ticket
    after ``v0.5.01`` is not the ticket after ``v0.5.0``.

    Args:
        tag: The last release's tag, for example ``v0.5.0``.

    Returns:
        The ticket's ``id``, ``identifier``, ``title``, ``description`` and ``url``.
    """
    title = ticket_title(tag)
    variables = {"k": issue_state.TEAM_KEY, "t": title}
    nodes = issue_state.linear(FIND_TICKETS, variables)["issues"]["nodes"]
    matches = [n for n in nodes if n["title"] == title or n["title"].startswith(f"{title}: ")]
    return matches[0] if matches else None


def set_ticket(ticket: dict, fields: dict) -> None:
    """Change the ``fields`` of the Linear ``ticket``.

    Args:
        ticket: The ticket, as ``release_ticket`` returns it. Only its ``id`` is read.
        fields: The ``IssueUpdateInput`` fields to set, such as ``stateId`` and ``title``.
    """
    issue_state.linear(UPDATE_TICKET, {"id": ticket["id"], "i": fields})


def open_release_ticket(tag: str) -> str:
    """Create the Linear ticket for the release that follows ``tag``, In Progress.

    When the ticket exists already, reuse it and move it to In Progress.

    Args:
        tag: The last release's tag, for example ``v0.5.0``.

    Returns:
        A line that names the ticket and its state.
    """
    if not linear_ready():
        return f"Release after {tag}: no Linear ticket"
    in_progress = issue_state.state_id("In Progress")
    found = release_ticket(tag)
    if found is not None:
        set_ticket(found, {"stateId": in_progress})
        return f"Release after {tag}: reused {found['identifier']}, In Progress ({found['url']})"
    team = issue_state.linear(TEAM_ID, {"k": issue_state.TEAM_KEY})["teams"]["nodes"][0]["id"]
    description = (
        f"The release that follows {tag}, claimed by {agent_id()} "
        f"on the branch `claim/release-after-{tag}`."
    )
    fields = {"teamId": team, "title": ticket_title(tag), "description": description,
              "stateId": in_progress}  # fmt: skip
    made = issue_state.linear(CREATE_TICKET, {"i": fields})["issueCreate"]["issue"]
    return f"Release after {tag}: created {made['identifier']}, In Progress ({made['url']})"


def update_release_ticket(
    tag: str, state: str, version: str | None = None, links: tuple[str, ...] = ()
) -> str:
    """Move the release ticket to ``state``, give it its version, and add its links.

    Args:
        tag: The last release's tag, for example ``v0.5.0``.
        state: One of ``issue_state.STATES``, for example ``In Review`` when the release PR
            opens. ``In Progress`` opens the ticket when it doesn't exist yet.
        version: The new release's version, such as ``v0.6.0``, added to the title.
        links: URLs to add to the description, such as the release PR. A link that the
            description has already is not added again.

    Returns:
        A line that names the ticket and its state.

    Raises:
        ValueError: When ``state`` is not one of ``issue_state.STATES``.
    """
    if state not in issue_state.STATES:
        raise ValueError(f"{state!r} is not one of {issue_state.STATES}")
    if not linear_ready():
        return f"Release after {tag}: no Linear ticket"
    ticket = release_ticket(tag)
    if ticket is None and state == "In Progress":
        # The claim was won with no ticket, for example with no LINEAR_API_KEY set.
        return open_release_ticket(tag)
    if ticket is None:
        return f"Release after {tag}: no Linear ticket (claim the release first)"
    fields = {"stateId": issue_state.state_id(state)}
    if version:
        fields["title"] = f"{ticket_title(tag)}: {version}"
    description = ticket["description"] or ""
    new = [link for link in links if link not in description]
    if new:
        fields["description"] = "\n".join([description, *(f"- {link}" for link in new)])
    set_ticket(ticket, fields)
    return f"Release after {tag}: {ticket['identifier']}, {state}"


def ticket_command(args: list[str]) -> str:
    """Run ``<tag> <state> [--version <v>] [--link <url>]...``, the words of ``--release-ticket``.

    Args:
        args: The words after ``--release-ticket``.

    Returns:
        The line that ``update_release_ticket`` returns.

    Raises:
        SystemExit: When the words don't follow that form.
    """
    if len(args) < 2 or len(args) % 2:
        raise SystemExit(USAGE)
    tag, state, rest = args[0], args[1], args[2:]
    pairs = list(zip(rest[::2], rest[1::2], strict=True))
    if any(flag not in ("--version", "--link") for flag, _ in pairs):
        raise SystemExit(USAGE)
    versions = [value for flag, value in pairs if flag == "--version"]
    links = tuple(value for flag, value in pairs if flag == "--link")
    return update_release_ticket(tag, state, versions[-1] if versions else None, links)


def release_command(args: list[str]) -> int:
    """Run ``--claim-release <tag>`` or ``--release-ticket ...`` from ``issue_state.py``.

    A won claim opens the release's ticket at once, before any step of the release.

    Args:
        args: The command's words, from the flag on.

    Returns:
        The exit code: the claim's code, or 0 after a ticket's update.

    Raises:
        SystemExit: When the words don't follow either form.
    """
    if args[:1] == ["--release-ticket"]:
        print(ticket_command(args[1:]))
        return 0
    if args[:1] != ["--claim-release"] or len(args) != 2:
        raise SystemExit(USAGE)
    code = claim_release(args[1])
    if code == 0:
        print(open_release_ticket(args[1]))
    return code
