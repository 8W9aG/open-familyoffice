"""Pick the next issue to work: from the next release, or pulled into it when it has none.

The next release is the oldest open milestone. Its open issues are candidates when nobody has
started them (Linear: Todo or Backlog) and an agent may work on them (``issue_state.py --check``).
When there are none, every open issue without a milestone is a candidate instead. The exception is
`area: models`: no new model until every configured model reaches its coverage target. Candidates
rank by priority, then by the workstream that the release has served least, then the oldest.

An issue labelled ``muse`` is for Muse (``docs/muse.md``), not for this loop. It is never a
candidate, never answered, and never listed as unprioritised.

A candidate that another open issue blocks is skipped until that issue closes (#3842). The
relation is GitHub's native "blocked by" dependency, which ``scripts/linear_sync.py`` keeps
the same as Linear's.

A candidate that a merged PR closes is skipped too (#110). Its PR has landed, but the issue
stays open until the *Close merged issues* workflow runs, and its claim is already gone.

An answered issue comes before all of them. That is a started issue (In Progress or In
Review) where an agent asked the maintainer something and stopped, and the maintainer has
replied since. Agents and the maintainer comment from one account. So an agent's comment
is one that starts with an agent's marker (``issue_comments.AGENT_MARKS``), and any other
comment is the maintainer's. An issue is answered when its newest comment is the
maintainer's and an agent's comment comes before it. An answered issue whose reply another
agent has claimed is skipped (#1905). After 24 consecutive hours without a ``**Progress**``
update from its holder, that claim is relinquished (#2125). An ``In Progress`` issue whose
active claim is relinquished becomes a candidate again.

    python3 scripts/next_issue.py            # print the pick and the runners-up
    python3 scripts/next_issue.py --pull [N] # also add the pulled issue (or issue N) to the release
    python3 scripts/next_issue.py --json     # machine-readable
    python3 scripts/next_issue.py --unprioritised         # open issues with no priority
    python3 scripts/next_issue.py --prioritise 3525 high  # set the label and Linear's

Needs `gh` and LINEAR_API_KEY. The `work-an-issue` skill takes over from the pick.
"""

from __future__ import annotations

import json
import subprocess
import sys
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import issue_comments  # noqa: E402
import issue_state  # noqa: E402
from claims import active_claim, claim_holder, reply_key  # noqa: E402
from issue_comments import asked, claimant, reply_time, waiting_answer  # noqa: E402

PRIORITIES = {"urgent": 1, "high": 2, "medium": 3, "low": 4}  # Linear's numbering
NO_PRIORITY = 5
UNREAD_PRIORITY = "medium"  # anyone can open an issue: no agent reads an ineligible one
STARTED = ("In Progress", "In Review")
HELD_AREAS = ("area: models",)  # not pulled into a release (see the docstring)
RUNNERS_UP = 4


def gh_json(*args: str):
    """Run ``gh`` with ``args`` and parse its JSON output."""
    out = subprocess.run(["gh", *args], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def next_milestone() -> str | None:
    """The title of the oldest open milestone, which is the next release."""
    milestones = gh_json("api", f"repos/{issue_state.REPO}/milestones?state=open")
    return min((m["title"] for m in milestones), default=None)


def open_issues_all() -> list[dict]:
    """Every open issue, in a milestone or not."""
    return gh_json("issue", "list", "--repo", issue_state.REPO, "--state", "open", "--limit",
                   "1000", "--json", "number,title,labels,createdAt,milestone")  # fmt: skip


def open_issues(milestone: str | None) -> list[dict]:
    """Open issues in ``milestone``, or with no milestone when it is None."""
    return [i for i in open_issues_all() if (i.get("milestone") or {}).get("title") == milestone]


def linear_states() -> dict[str, dict]:
    """``{GitHub issue number: {"state": name, "priority": 1-4 or 0}}`` for open Linear issues."""
    query = (
        "query($k: String!, $a: String) { issues(first: 250, after: $a, filter: "
        '{team: {key: {eq: $k}}, state: {type: {nin: ["completed", "canceled"]}}}) '
        "{ pageInfo { hasNextPage endCursor } nodes { priority state { name } "
        "attachments { nodes { url } } } } }"
    )
    out, after = {}, None
    while True:
        page = issue_state.linear(query, {"k": issue_state.TEAM_KEY, "a": after})["issues"]
        for node in page["nodes"]:
            for attachment in node["attachments"]["nodes"]:
                if f"github.com/{issue_state.REPO}/issues/" in attachment["url"]:
                    number = attachment["url"].rsplit("/", 1)[1]
                    out[number] = {"state": node["state"]["name"], "priority": node["priority"]}
        if not page["pageInfo"]["hasNextPage"]:
            return out
        after = page["pageInfo"]["endCursor"]


def labels(issue: dict) -> list[str]:
    """The issue's label names."""
    return [label["name"] for label in issue.get("labels") or []]


def priority(issue: dict, linear: dict) -> int:
    """Linear's priority (1 urgent … 4 low), or the `priority:` label when Linear has none."""
    if linear.get("priority"):
        return linear["priority"]
    named = [
        PRIORITIES[n.split(": ", 1)[1]]
        for n in labels(issue)
        if n.startswith("priority: ") and n.split(": ", 1)[1] in PRIORITIES
    ]
    return min(named, default=NO_PRIORITY)


def area(issue: dict) -> str:
    """The issue's first `area:` label, or "none"."""
    return next((n for n in labels(issue) if n.startswith("area: ")), "none")


def rank(candidates: list[dict], states: dict, served: Counter) -> list[dict]:
    """Candidates by priority, then by how little their area has been served, then age.

    The order is greedy. Each issue placed counts against its area for the ones after it.
    So a run of picks spreads across workstreams, and no one area is drained first.
    """
    served, left, ordered = Counter(served), list(candidates), []

    def key(issue: dict):
        linear = states.get(str(issue["number"]), {})
        return (priority(issue, linear), served[area(issue)], issue["createdAt"])

    while left:
        best = min(left, key=key)
        ordered.append(best)
        left.remove(best)
        served[area(best)] += 1
    return ordered


def comments_of(number: str) -> list[dict]:
    """The issue's comments, oldest first."""
    view = gh_json("issue", "view", number, "--repo", issue_state.REPO, "--json", "comments")
    return view["comments"]


def answered(states: dict, resumed: dict | None = None) -> list[dict]:
    """Started open issues with a reply that no agent has acted on, each with ``answer``.

    An issue whose reply already has a claim is left out, because another agent resumes it
    (#1905). It stays answered until that agent posts its ``**Deviation**``. ``resumed`` gets
    its number and the agent that holds the claim.
    """
    out = []
    for number, linear in sorted(states.items()):
        if linear.get("state") not in STARTED:
            continue
        issue = gh_json("issue", "view", number, "--repo", issue_state.REPO, "--json",
                        "number,title,labels,createdAt,milestone,state,comments")  # fmt: skip
        comments = issue.pop("comments")
        reply = waiting_answer(comments) if issue["state"] == "OPEN" else None
        if reply is None or for_muse(issue):
            continue
        at = reply_time(comments)
        holder = claim_holder(reply_key(number, at))
        if holder is not None and not issue_comments.is_relinquished(holder, comments):
            if resumed is not None:
                resumed[number] = claimant(holder)
            continue
        out.append(issue | {"answer": reply, "reply_at": at})
    return out


def claim_command(issue: dict) -> str:
    """The command that claims ``issue`` (#6725).

    Args:
        issue: A pick or a runner-up. An answered one has ``reply_at``.

    Returns:
        The ``issue_state.py --claim`` command, with ``--reply`` for an answered issue.
    """
    reply = f" --reply {issue['reply_at']}" if issue.get("reply_at") else ""
    return f"python3 scripts/issue_state.py --claim {issue['number']}{reply}"


def for_muse(issue: dict) -> bool:
    """Whether the issue is Muse's (label ``muse``), which this loop never takes or ranks.

    Args:
        issue: The issue, with its ``labels``.

    Returns:
        True when the issue has the label ``muse``.

    Examples:
        >>> for_muse({"labels": [{"name": "muse"}]}), for_muse({"labels": []})
        (True, False)
    """
    return issue_state.MUSE in labels(issue)


def _relinquished(number: str) -> bool:
    """Whether an In Progress issue's active claim is relinquished (#2125).

    Args:
        number: The issue's number.
    """
    active = active_claim(number)
    return active is not None and issue_comments.claim_relinquished(active[2], comments_of(number))


def unstarted(issues: list[dict], states: dict) -> list[dict]:
    """Issues ready for pickup: unstarted, or In Progress with a relinquished claim."""
    out = []
    for issue in issues:
        if issue_state.PROPOSED in labels(issue) or for_muse(issue):
            continue
        state = states.get(str(issue["number"]), {}).get("state")
        if state not in STARTED or (state == "In Progress" and _relinquished(str(issue["number"]))):
            out.append(issue)
    return out


LINKS = """query($n: Int!, $owner: String!, $name: String!) {
  repository(owner: $owner, name: $name) { issue(number: $n) {
  blockedBy(first: 50) { nodes { number state } }
  closedByPullRequestsReferences(first: 20, includeClosedPrs: true) {
    nodes { number merged repository { nameWithOwner } } }
  } } }"""


def issue_links(number: str) -> tuple[list[int], list[int]]:
    """The open issues that block issue ``number``, and the merged PRs that close it.

    One GraphQL call gives both. The blockers are GitHub's "blocked by" relation (#3842). The
    PRs are those that GitHub links as closing the issue, such as by ``Closes #N`` (#110).

    Args:
        number: The issue's number.

    Returns:
        The numbers of the open blocking issues, then those of the merged closing PRs. An
        open PR that will close the issue is not in the second list.
    """
    owner, name = issue_state.REPO.split("/")
    data = gh_json("api", "graphql", "-f", f"query={LINKS}", "-F", f"n={number}",
                   "-f", f"owner={owner}", "-f", f"name={name}")  # fmt: skip
    issue = data["data"]["repository"]["issue"]
    blockers = [n["number"] for n in issue["blockedBy"]["nodes"] if n["state"] == "OPEN"]
    closers = issue["closedByPullRequestsReferences"]["nodes"]
    # A PR of another repository can name any issue, so only this repository's PRs count.
    ours = [n for n in closers if n["repository"]["nameWithOwner"] == issue_state.REPO]
    return blockers, [n["number"] for n in ours if n["merged"]]


def pick(
    ranked: list[dict], blocked: dict | None = None, merged: dict | None = None
) -> tuple[dict | None, list[dict]]:
    """The first eligible issue in ``ranked``, and up to RUNNERS_UP eligible ones after it.

    An issue that waits on the maintainer's answer (:func:`asked`) is skipped. So is one that
    an open issue blocks: ``blocked`` gets its number and its open blockers. So is one that a
    merged PR closes (#110): ``merged`` gets its number and those PRs.
    """
    chosen: list[dict] = []
    for issue in ranked:
        number = str(issue["number"])
        if not issue_state.eligibility(number)[0] or asked(comments_of(number)):
            continue
        by, prs = issue_links(number)
        if by or prs:
            for found, into in ((by, blocked), (prs, merged)):
                if found and into is not None:
                    into[number] = found
            continue
        chosen.append(issue)
        if len(chosen) > RUNNERS_UP:
            break
    return (chosen[0], chosen[1:]) if chosen else (None, [])


def choose() -> dict:
    """Decide the next issue. Returns the milestone, whether it was pulled, the pick and others."""
    milestone = next_milestone()
    states = linear_states()
    in_release = open_issues(milestone) if milestone else []
    released = gh_json("issue", "list", "--repo", issue_state.REPO, "--state", "all", "--limit",
                       "1000", "--json", "labels",
                       *(["--milestone", milestone] if milestone else []))  # fmt: skip
    served, blocked, merged, resumed = Counter(area(i) for i in released), {}, {}, {}
    links = {"blocked": blocked, "merged": merged, "resumed": resumed}
    replied, rest = pick(rank(answered(states, resumed), states, served), blocked, merged)
    best, others, pulled = unstarted_pick(in_release, states, served, blocked, merged)
    if replied is not None:
        normal = ([best] if best is not None else []) + others
        return {"milestone": milestone, "pulled": False, "resume": True, "pick": replied,
                "runners_up": (rest + normal)[:RUNNERS_UP]} | links  # fmt: skip
    return {"milestone": milestone, "pulled": pulled, "resume": False, "pick": best,
            "runners_up": others} | links  # fmt: skip


def unstarted_pick(
    in_release: list[dict], states: dict, served: Counter, blocked: dict, merged: dict
) -> tuple[dict | None, list[dict], bool]:
    """The pick from the release, else from the backlog, its runners-up, and if it was pulled.

    An answered pick uses this for its runners-up too, so they come from the backlog when the
    release has no candidate (#1905).

    Args:
        in_release: The open issues of the next release.
        states: The Linear state of each issue, by number.
        served: How many issues of each area the release has.
        blocked: Gets each skipped issue's open blockers, as :func:`pick` says.
        merged: Gets each skipped issue's merged closing PRs, as :func:`pick` says.

    Returns:
        The pick or ``None``, up to :data:`RUNNERS_UP` runners-up, and whether the pick came
        from the backlog. Each issue from the backlog has ``"backlog": True`` (#1841).
    """
    best, others = pick(rank(unstarted(in_release, states), states, served), blocked, merged)
    if best is not None:
        return best, others, False
    backlog = [i | {"backlog": True} for i in open_issues(None) if area(i) not in HELD_AREAS]
    best, others = pick(rank(unstarted(backlog, states), states, served), blocked, merged)
    return best, others, best is not None


def unprioritised(issues: list[dict], states: dict) -> list[dict]:
    """Open issues that neither Linear nor a `priority:` label gives a priority.

    Muse's issues (:func:`for_muse`) are left out.
    """
    return [
        i
        for i in issues
        if priority(i, states.get(str(i["number"]), {})) == NO_PRIORITY and not for_muse(i)
    ]


def set_priority(number: str, level: str) -> str:
    """Give issue ``number`` the `priority: <level>` label and the same priority in Linear.

    The same edit removes the issue's other `priority:` labels, so that it keeps one (#544).
    """
    others = [arg for other in PRIORITIES if other != level
              for arg in ("--remove-label", f"priority: {other}")]  # fmt: skip
    subprocess.run(
        ["gh", "issue", "edit", number, "--repo", issue_state.REPO,
         "--add-label", f"priority: {level}", *others],
        check=True,
        capture_output=True,
    )  # fmt: skip
    url = f"https://github.com/{issue_state.REPO}/issues/{number}"
    query = "query($u: String!) { attachmentsForURL(url: $u) { nodes { issue { id } } } }"
    nodes = issue_state.linear(query, {"u": url})["attachmentsForURL"]["nodes"]
    if not nodes:
        return f"#{number}: priority: {level} (not in Linear yet; the hourly sync copies it)"
    mutation = (
        "mutation($id: String!, $p: Int!) { issueUpdate(id: $id, input: {priority: $p}) "
        "{ success } }"
    )
    issue_state.linear(mutation, {"id": nodes[0]["issue"]["id"], "p": PRIORITIES[level]})
    return f"#{number}: priority: {level}"


def describe(issue: dict) -> str:
    """One line: number, title, area and priority label."""
    prio = next((n for n in labels(issue) if n.startswith("priority: ")), "no priority")
    return f"#{issue['number']} {issue['title']} ({area(issue)}, {prio})"


def pull_into(milestone: str, issue: dict) -> None:
    """Add ``issue`` to ``milestone`` and give it the release label."""
    version = milestone.lstrip("v")
    args = ["gh", "issue", "edit", str(issue["number"]), "--repo", issue_state.REPO,
            "--milestone", milestone, "--add-label", f"release: {version}"]  # fmt: skip
    subprocess.run(args, check=True, capture_output=True)


def release_due(hours: float = 24.0, now: datetime | None = None) -> str | None:
    """Return a status line when the latest GitHub release is at least ``hours`` old (#1448).

    Args:
        hours: Minimum release age in hours before a new release is due.
        now: Current UTC timestamp; defaults to ``datetime.now(UTC)``.

    Returns:
        Action line naming the last tag and age when due, or None when not yet due.
    """
    info = gh_json("release", "view", "--repo", issue_state.REPO, "--json", "tagName,publishedAt")
    published = datetime.fromisoformat(info["publishedAt"].replace("Z", "+00:00"))
    elapsed = ((now or datetime.now(UTC)) - published).total_seconds() / 3600.0
    if elapsed < hours:
        return None
    return f"release due: {info['tagName']} ({elapsed:.1f}h old, published {info['publishedAt']})"


def unprioritised_lines(issues: list[dict], states: dict) -> list[str]:
    """Each unprioritised issue: :func:`describe` if eligible, else only its number (#1528).

    Args:
        issues: The open issues.
        states: Linear's state and priority of each issue, by its number.
    """
    cmd = "python3 scripts/next_issue.py --prioritise {} " + UNREAD_PRIORITY
    return [describe(i) if issue_state.eligibility(str(i["number"]))[0] else
            f"#{i['number']} (not eligible: don't open it; run {cmd.format(i['number'])})"
            for i in unprioritised(issues, states)]  # fmt: skip


def preflight() -> list[str]:
    """Return actionable lines: release age, unprioritised, papers, graph, promotion, demotions."""
    import promote  # only the preflight needs these two and the package
    import statuses

    from open_familyoffice import unit_papers
    from open_familyoffice.graph import graph_versions

    lines = [due] if (due := release_due()) else []
    waiting = unprioritised_lines(issues := open_issues_all(), linear_states())
    graph = [stale] if (stale := graph_versions.rebuild_due(issues)) else []
    unissued = unit_papers.unissued(issues)
    promotion = [found] if (found := promote.line()) else []
    unprioritised = [f"unprioritised: {line}" for line in waiting]
    return lines + unprioritised + unissued + graph + promotion + statuses.due()


def skipped_lines(result: dict) -> list[str]:
    """One line for each issue that :func:`choose` skipped: blocked, merged or resumed.

    Args:
        result: What :func:`choose` returns.
    """
    lines = []
    for kind, found in (("blocked", "blocked by"), ("merged", "merged in")):
        for number, numbers in result.get(kind, {}).items():
            done = ", not closed yet" if kind == "merged" else ""
            listed = ", ".join(f"#{n}" for n in numbers)
            lines.append(f"  skipped #{number}: {found} {listed}{done}")
    for number, agent in result.get("resumed", {}).items():
        lines.append(f"  skipped #{number}: answered, and resumed by {agent}")
    return lines


def main() -> None:  # long-function: a dispatch over five subcommands, then the printed pick
    """Print the next issue. With --pull, add a pulled issue to the milestone."""
    args = sys.argv[1:]
    if args[:1] == ["--preflight"]:
        for line in preflight():
            print(line)
        return
    if args[:1] == ["--prioritise"] and len(args) == 3 and args[2] in PRIORITIES:
        print(set_priority(args[1].lstrip("#"), args[2]))
        return
    if args[:1] == ["--pull"] and len(args) == 2 and args[1].lstrip("#").isdigit():
        milestone = next_milestone() or sys.exit("No open milestone to pull the issue into.")
        pull_into(milestone, {"number": args[1].lstrip("#")})
        print(f"Added #{args[1].lstrip('#')} to {milestone}.")
        return
    if args[:1] == ["--unprioritised"]:
        for line in unprioritised_lines(open_issues_all(), linear_states()):
            print(line)
        return
    result = choose()
    if "--json" in sys.argv:
        print(json.dumps(result, indent=1))
        return
    if result["pick"] is None:
        sys.exit("No eligible issue, in the release or out of it.")
    where = f"pulled into {result['milestone']}" if result["pulled"] else result["milestone"]
    if result["resume"]:
        where = "answered: resume it"
    print(f"Next ({where}): {describe(result['pick'])}")
    if result["resume"]:
        print(f"  The maintainer's reply: {result['pick']['answer'][:300]}")
    print(f"  Claim it: {claim_command(result['pick'])}")
    print("  Exit 3 means another agent has it: claim the next runner-up.")
    for issue in result["runners_up"]:
        print(f"  then: {describe(issue)}")
        print(f"    {claim_command(issue)}")
        if issue.get("backlog"):  # claim it first, so a claim that exits 3 pulls nothing (#1841)
            print(f"    pull it in: python3 scripts/next_issue.py --pull {issue['number']}")
    for line in skipped_lines(result):
        print(line)
    if result["pulled"] and "--pull" in sys.argv and result["milestone"]:
        pull_into(result["milestone"], result["pick"])
        print(f"Added #{result['pick']['number']} to {result['milestone']}.")
    elif result["pulled"]:
        print("Run again with --pull to add it to the release.")


if __name__ == "__main__":
    main()
