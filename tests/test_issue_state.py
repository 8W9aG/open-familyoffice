"""Which issues an agent may work on (scripts/issue_state.py)."""

# Reads data: .github

import importlib.util
import sys
from pathlib import Path

import pytest

_SPEC = importlib.util.spec_from_file_location(
    "issue_state", Path(__file__).parents[1] / "scripts" / "issue_state.py"
)
issue_state = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(issue_state)
claims = sys.modules["claims"]  # issue_state imports it from scripts/
M = issue_state.MAINTAINER  # the project's maintainer, from [tool.labinacan]
OUT = f"not-{M}"  # an outsider: never the maintainer, whatever the project's answers


def _stub(monkeypatch, author, title="Something", thumbs=(), labels=(), edits=()):
    def gh_api(path):
        if path.endswith("/reactions?per_page=100"):
            when = "2026-11-10T00:00:00Z"
            return [{"content": "+1", "user": {"login": u}, "created_at": when} for u in thumbs]
        return {
            "user": {"login": author},
            "title": title,
            "reactions": {"+1": len(thumbs)},
            "labels": [{"name": n} for n in labels],
        }

    monkeypatch.setattr(issue_state, "gh_api", gh_api)
    monkeypatch.setattr(issue_state, "edits", lambda number: sorted(edits))


@pytest.mark.parametrize("author", [M, "dependabot[bot]", "github-advanced-security[bot]"])
def test_trusted_authors_are_eligible(monkeypatch, author):
    _stub(monkeypatch, author)
    assert issue_state.eligibility("1")[0]


@pytest.mark.parametrize("title", sorted(issue_state.automatic_titles()))
def test_workflow_issue_needs_a_workflows_title(monkeypatch, title):
    _stub(monkeypatch, "github-actions[bot]", title=title)
    assert issue_state.eligibility("1")[0]
    _stub(monkeypatch, "github-actions[bot]", title="Something else")
    assert not issue_state.eligibility("1")[0]


def test_a_red_main_issue_is_eligible_only_from_the_workflow(monkeypatch):
    # The maintainer decided this on #4224. Anyone can open an issue with this title.
    title = "Lint and tests failed on main"
    _stub(monkeypatch, "github-actions[bot]", title=title)
    assert issue_state.eligibility("1") == (True, f"opened by a workflow ({title})")
    _stub(monkeypatch, OUT, title=title)
    assert not issue_state.eligibility("1")[0]


def test_outside_issue_needs_the_maintainers_thumbs_up(monkeypatch):
    _stub(monkeypatch, OUT)
    assert not issue_state.eligibility("1")[0]
    _stub(monkeypatch, OUT, thumbs=[f"other-{M}"])
    assert not issue_state.eligibility("1")[0]
    _stub(monkeypatch, OUT, thumbs=[f"other-{M}", M])
    assert issue_state.eligibility("1") == (True, f"opened by {OUT}, thumbs up from {M}")


def test_an_edit_by_someone_else_after_the_thumbs_up_needs_a_new_approval(monkeypatch):
    before, after = "2026-11-09T00:00:00Z", "2026-11-11T00:00:00Z"
    _stub(monkeypatch, OUT, thumbs=[M], edits=[(before, OUT)])
    assert issue_state.eligibility("1")[0]
    _stub(monkeypatch, OUT, thumbs=[M], edits=[(after, M)])
    assert issue_state.eligibility("1")[0]
    _stub(monkeypatch, OUT, thumbs=[M], edits=[(before, M), (after, OUT)])
    ok, why = issue_state.eligibility("1")
    assert not ok and f"edited by {OUT} after" in why


def test_titles_are_read_from_the_configured_workflows_only():
    # Each listed workflow exists and names its titles in TITLE: lines. Others are not read.
    # A project may list none.
    assert all(w.exists() for w in issue_state.AUTOMATIC_WORKFLOWS)

    def titles(path: Path) -> set[str]:
        lines = (line.strip() for line in path.read_text().splitlines())
        return {line.removeprefix("TITLE:").strip() for line in lines if line.startswith("TITLE:")}

    listed = set().union(*(titles(w) for w in issue_state.AUTOMATIC_WORKFLOWS))
    assert issue_state.automatic_titles() == listed
    others = set(issue_state.WORKFLOWS.glob("*.yml")) - set(issue_state.AUTOMATIC_WORKFLOWS)
    assert not issue_state.automatic_titles() & set().union(*(titles(w) for w in others))


def test_in_progress_is_refused_for_an_ineligible_issue(monkeypatch):
    _stub(monkeypatch, OUT)
    monkeypatch.setattr("sys.argv", ["issue_state.py", "7", "In Progress"])
    with pytest.raises(SystemExit, match="Refused"):
        issue_state.main()


def test_proposed_issues_wait_for_triage(monkeypatch):
    _stub(monkeypatch, M, labels=["proposed", "area: pipeline"])
    allowed, reason = issue_state.eligibility("1")
    assert not allowed and "triaged" in reason


def test_release_moves_only_closed_issues(monkeypatch, capsys):
    monkeypatch.setattr(
        issue_state, "milestone_issues", lambda tag: [("1", "CLOSED"), ("2", "OPEN")]
    )
    moved = []
    monkeypatch.setattr(issue_state, "set_state", lambda n, s: moved.append((n, s)) or f"#{n}: {s}")
    assert issue_state.release("v1")
    assert moved == [("1", "Released")]
    assert "#2: still open" in capsys.readouterr().out
    assert issue_state.release("v1", dry_run=True) and len(moved) == 1


def test_release_reports_a_failure(monkeypatch):
    monkeypatch.setattr(issue_state, "milestone_issues", lambda tag: [("1", "CLOSED")])

    def fail(n, s):
        raise RuntimeError("no such state")

    monkeypatch.setattr(issue_state, "set_state", fail)
    assert not issue_state.release("v1")


def test_only_the_maintainers_issues_or_approved_ones_may_carry_the_muse_label(monkeypatch):
    _stub(monkeypatch, M)
    assert issue_state.muse_eligibility("1") == (True, f"opened by {M}")
    for bot in ("dependabot[bot]", "github-actions[bot]"):  # eligible for work, not for Muse
        _stub(monkeypatch, bot, title="Nightly reproduction failed")
        assert not issue_state.muse_eligibility("1")[0]
    _stub(monkeypatch, OUT, thumbs=[M])
    assert issue_state.muse_eligibility("1")[0]
    after = "2026-11-11T00:00:00Z"
    _stub(monkeypatch, OUT, thumbs=[M], edits=[(after, OUT)])
    assert not issue_state.muse_eligibility("1")[0]


def test_the_muse_check_exits_1_for_an_issue_that_may_not_have_the_label(monkeypatch, capsys):
    _stub(monkeypatch, OUT)
    monkeypatch.setattr(issue_state.sys, "argv", ["issue_state.py", "--muse-check", "#7"])
    with pytest.raises(SystemExit) as stop:
        issue_state.main()
    assert stop.value.code == 1
    out = capsys.readouterr().out
    assert f"#7: NOT eligible (opened by {OUT}, with no thumbs up from {M})" in out


MUSE_WORKFLOW = Path(__file__).parents[1] / ".github/workflows/muse-label.yml"


@pytest.mark.skipif(not MUSE_WORKFLOW.exists(), reason="no alphaXiv, so no muse-label workflow")
def test_the_muse_label_workflow_runs_the_check_on_labelled_issues():
    text = MUSE_WORKFLOW.read_text()
    assert '--muse-check "$NUMBER"' in text and "--remove-label muse" in text
    assert "contains(github.event.issue.labels.*.name, 'muse')" in text


@pytest.fixture
def agents(tmp_path, monkeypatch):
    """Two agents' clones of one bare remote, which holds the claims (#6725)."""
    remote = tmp_path / "remote.git"
    claims.git(["init", "--quiet", "--bare", str(remote)])
    clones = []
    for name in ("a", "b"):
        clone = tmp_path / name
        claims.git(["clone", "--quiet", str(remote), str(clone)])
        for key, value in (("user.name", name), ("user.email", f"{name}@example.com")):
            claims.git(["config", key, value], str(clone))
        clones.append(str(clone))
    monkeypatch.delenv(claims.AGENT_ENV, raising=False)
    return clones


def test_only_one_of_two_agents_wins_a_claim(agents):
    a, b = agents
    won, branch = claims.claim("issue-7", cwd=a)
    assert won and branch == "claim/issue-7"
    won, holder = claims.claim("issue-7", cwd=b)
    assert not won and holder.startswith(f"Claim issue-7 by {claims.agent_id(a)} at ")
    # The winner can't claim it twice either: the claim is the branch, not the agent.
    assert not claims.claim("issue-7", cwd=a)[0]
    assert claims.claim_holder("issue-8", cwd=b) is None


def test_each_reply_is_its_own_claim_and_unclaim_drops_them_all(agents):
    a, b = agents
    assert claims.claim(claims.reply_key("7", None), cwd=a)[0]
    reply = claims.reply_key("7", "20261125T080102Z")
    assert reply == "issue-7-reply-20261125T080102Z"
    assert claims.claim(reply, cwd=b)[0]
    assert not claims.claim(reply, cwd=a)[0]
    assert claims.claim("issue-70", cwd=a)[0]  # another issue, kept by unclaim
    assert sorted(claims.unclaim("7", cwd=a)) == [
        "claim/issue-7",
        "claim/issue-7-reply-20261125T080102Z",
    ]
    assert claims.unclaim("7", cwd=a) == []
    assert claims.claim_holder("issue-70", cwd=a) is not None


def test_a_push_that_fails_for_another_reason_raises(agents, tmp_path):
    with pytest.raises(RuntimeError, match="could not push claim/issue-7"):
        claims.claim("issue-7", remote=str(tmp_path / "missing.git"), cwd=agents[0])


def test_agent_ids_name_the_checkout_unless_set(agents, monkeypatch):
    a, b = agents
    assert claims.agent_id(a) != claims.agent_id(b)
    assert claims.agent_id(a) == claims.agent_id(a)
    assert claims.agent_id(a).startswith("agent-") and len(claims.agent_id(a)) == 14
    monkeypatch.setenv(claims.AGENT_ENV, "agent-laptop")
    assert claims.agent_id(a) == "agent-laptop"


def test_a_reply_time_must_be_letters_and_digits():
    with pytest.raises(ValueError, match="letters and digits"):
        claims.reply_key("7", "../main")


def _claims(monkeypatch, won=True, eligible=True):
    keys, states = [], []
    monkeypatch.setenv("LINEAR_API_KEY", "key")

    def claim(key, replace_sha=None):
        keys.append((key, replace_sha) if replace_sha else key)
        return (True, f"claim/{key}") if won else (False, "Claim by agent-other")

    monkeypatch.setattr(issue_state, "claim", claim)
    monkeypatch.setattr(issue_state, "claim_ref", lambda key: None)
    monkeypatch.setattr(issue_state, "issue_claims", lambda n: [])
    monkeypatch.setattr(issue_state, "comments_of", lambda n: [])
    monkeypatch.setattr(issue_state, "eligibility", lambda n: (eligible, "why"))
    monkeypatch.setattr(issue_state, "agent_id", lambda cwd=None: "agent-me")
    monkeypatch.setattr(issue_state, "set_state", lambda n, s: states.append((n, s)) or s)
    return keys, states


@pytest.mark.parametrize(
    ("argv", "key"),
    [(["--claim", "7"], "issue-7"), (["--claim", "#7", "--reply", "20261125T080102Z"],
      "issue-7-reply-20261125T080102Z")],
)  # fmt: skip
def test_a_won_claim_sets_in_progress(monkeypatch, argv, key):
    keys, states = _claims(monkeypatch)
    monkeypatch.setattr("sys.argv", ["issue_state.py", *argv])
    with pytest.raises(SystemExit) as exit_:
        issue_state.main()
    assert exit_.value.code == 0 and keys == [key] and states == [("7", "In Progress")]


def test_a_lost_claim_exits_3_and_sets_no_state(monkeypatch, capsys):
    keys, states = _claims(monkeypatch, won=False)
    assert issue_state.claim_issue("7") == claims.CLAIMED == 3
    assert (
        states == []
        and "claimed by another agent (Claim by agent-other)" in capsys.readouterr().out
    )


def test_an_ineligible_issue_is_never_claimed(monkeypatch):
    keys, states = _claims(monkeypatch, eligible=False)
    assert issue_state.claim_issue("7") == 1 and keys == [] and states == []


def test_claim_release_exits_with_the_claims_code(monkeypatch):
    import release_ticket  # noqa: PLC0415  (from scripts/, which issue_state puts on the path)

    tags = []
    monkeypatch.setattr(release_ticket, "claim_release", lambda tag: tags.append(tag) or 3)
    monkeypatch.setattr("sys.argv", ["issue_state.py", "--claim-release", "v0.5.0"])
    with pytest.raises(SystemExit) as exit_:
        issue_state.main()
    assert exit_.value.code == 3 and tags == ["v0.5.0"]


def test_whoami_and_unclaim_print(monkeypatch, capsys):
    monkeypatch.setattr(issue_state, "agent_id", lambda cwd=None: "agent-me")
    monkeypatch.setattr(issue_state, "unclaim", lambda n: [])
    for argv in (["--whoami"], ["--unclaim", "7"]):
        monkeypatch.setattr("sys.argv", ["issue_state.py", *argv])
        issue_state.main()
    assert capsys.readouterr().out == "agent-me\n#7: no claim branch\n"


def test_a_claim_with_no_linear_key_holds_and_sets_no_state(monkeypatch, capsys):
    keys, states = _claims(monkeypatch)
    monkeypatch.delenv("LINEAR_API_KEY")
    assert issue_state.claim_issue("7") == 0 and keys == ["issue-7"] and states == []
    assert "no LINEAR_API_KEY" in capsys.readouterr().out


def test_atomic_takeover_with_force_with_lease_has_one_winner(agents):
    """Taking over a relinquished claim uses --force-with-lease, so only one agent wins (#2125)."""
    a, b = agents
    assert claims.claim("issue-9", cwd=a) == (True, "claim/issue-9")
    old_sha, old_msg = claims.claim_ref("issue-9", cwd=b)
    assert old_msg.startswith(f"Claim issue-9 by {claims.agent_id(a)} at ")
    # Agent b atomically replaces old_sha; a competing takeover against old_sha fails.
    assert claims.claim("issue-9", cwd=b, replace_sha=old_sha) == (True, "claim/issue-9")
    won, holder = claims.claim("issue-9", cwd=a, replace_sha=old_sha)
    assert not won and holder.startswith(f"Claim issue-9 by {claims.agent_id(b)} at ")
    assert claims.claim_ref("issue-99", cwd=a) is None


def test_issue_claims_and_active_claim_find_the_newest_branch(agents):
    a, b = agents
    assert claims.issue_claims("12", cwd=a) == []
    assert claims.active_claim("12", cwd=a) is None
    assert claims.claim("issue-12", cwd=a)[0]
    assert claims.claim("issue-120", cwd=a)[0]  # another issue, ignored by issue_claims("12")
    reply = claims.reply_key("12", "20261207T100000Z")
    assert claims.claim(reply, cwd=b)[0]
    found = claims.issue_claims("12", cwd=a)
    assert {k for k, _, _ in found} == {"issue-12", reply}
    active = claims.active_claim("12", cwd=a)
    assert active is not None and active[0] == reply
    assert active[2].startswith(f"Claim {reply} by {claims.agent_id(b)} at ")


def test_claim_order_and_latest_claim_handle_timestamps_and_missing_values():
    assert claims.latest_claim([]) is None
    assert claims.claim_order("no timestamp here") == ("", -1)
    assert claims.claim_order("Claim x by a at 2026-12-07T00:00:00Z") == (
        "2026-12-07T00:00:00Z",
        -1,
    )
    earlier = ("issue-1", "sha1", "Claim issue-1 by a at 2026-12-07T00:00:00Z (10)")
    later = ("issue-1-reply-1", "sha2", "Claim issue-1-reply-1 by b at 2026-12-07T00:00:00Z (20)")
    assert claims.latest_claim([earlier, later]) == later


def test_comments_of_parses_gh_issue_view(monkeypatch):
    class Result:
        stdout = '{"comments": [{"author": {"login": "8W9aG"}, "body": "hi"}]}'

    monkeypatch.setattr(issue_state.subprocess, "run", lambda *a, **k: Result())
    assert issue_state.comments_of("7") == [{"author": {"login": "8W9aG"}, "body": "hi"}]


def test_claim_issue_takes_over_relinquished_claim_and_handles_race(monkeypatch, capsys):
    stale = "Claim issue-7 by agent-old at 2026-12-01T00:00:00Z (1)"
    fresh = "Claim issue-7 by agent-new at 2099-01-01T00:00:00Z (2)"
    states = []
    calls = []
    monkeypatch.setenv("LINEAR_API_KEY", "key")
    monkeypatch.setattr(issue_state, "eligibility", lambda n: (True, "ok"))
    monkeypatch.setattr(issue_state, "agent_id", lambda cwd=None: "agent-me")
    monkeypatch.setattr(issue_state, "set_state", lambda n, s: states.append((n, s)) or s)
    monkeypatch.setattr(issue_state, "issue_claims", lambda n: [("issue-7", "oldsha", stale)])
    monkeypatch.setattr(issue_state, "comments_of", lambda n: [])

    def win_takeover(key, replace_sha=None):
        calls.append((key, replace_sha))
        return (True, f"claim/{key}") if replace_sha == "oldsha" else (False, stale)

    monkeypatch.setattr(issue_state, "claim", win_takeover)
    assert issue_state.claim_issue("7") == 0
    assert calls == [("issue-7", None), ("issue-7", "oldsha")]
    assert states == [("7", "In Progress")]
    assert "took over relinquished claim from agent-old" in capsys.readouterr().out

    # Losing a takeover race exits 3 and does not set In Progress.
    states.clear()

    def lose_takeover(key, replace_sha=None):
        return (False, fresh) if replace_sha else (False, stale)

    monkeypatch.setattr(issue_state, "claim", lose_takeover)
    assert issue_state.claim_issue("7") == 3
    assert states == [] and "agent-new" in capsys.readouterr().out


def test_claim_issue_preserves_question_and_fresh_claims(monkeypatch):
    stale = "Claim issue-7 by agent-old at 2026-12-01T00:00:00Z (1)"
    fresh = "Claim issue-7 by agent-old at 2099-01-01T00:00:00Z (1)"
    monkeypatch.setenv("LINEAR_API_KEY", "key")
    monkeypatch.setattr(issue_state, "eligibility", lambda n: (True, "ok"))
    monkeypatch.setattr(issue_state, "claim", lambda key, replace_sha=None: (False, stale))
    monkeypatch.setattr(issue_state, "issue_claims", lambda n: [("issue-7", "oldsha", stale)])
    question = [
        {"author": {"login": M}, "body": "**Question** which?", "createdAt": "2026-12-01T01:00:00Z"}
    ]
    monkeypatch.setattr(issue_state, "comments_of", lambda n: question)
    assert issue_state.claim_issue("7") == 3
    monkeypatch.setattr(issue_state, "comments_of", lambda n: [])
    monkeypatch.setattr(issue_state, "issue_claims", lambda n: [("issue-7", "sha", fresh)])
    assert issue_state.claim_issue("7") == 3


def test_claim_issue_takes_over_relinquished_reply_claim(monkeypatch, capsys):
    stale = "Claim issue-7-reply-20261201T000000Z by agent-old at 2026-12-01T01:00:00Z (1)"
    fresh = "Claim issue-7-reply-20261201T000000Z by agent-old at 2099-01-01T01:00:00Z (1)"
    calls, states = [], []
    monkeypatch.setenv("LINEAR_API_KEY", "key")
    monkeypatch.setattr(issue_state, "eligibility", lambda n: (True, "ok"))
    monkeypatch.setattr(issue_state, "agent_id", lambda cwd=None: "agent-me")
    monkeypatch.setattr(issue_state, "set_state", lambda n, s: states.append((n, s)) or s)
    monkeypatch.setattr(issue_state, "comments_of", lambda n: [])

    def fake_claim(key, replace_sha=None):
        calls.append((key, replace_sha))
        return (True, f"claim/{key}") if replace_sha == "rsha" else (False, stale)

    monkeypatch.setattr(issue_state, "claim", fake_claim)
    monkeypatch.setattr(issue_state, "claim_ref", lambda key: ("rsha", fresh))
    assert issue_state.claim_issue("7", "20261201T000000Z") == 3
    assert states == []

    calls.clear()
    monkeypatch.setattr(issue_state, "claim_ref", lambda key: ("rsha", stale))
    assert issue_state.claim_issue("7", "20261201T000000Z") == 0
    assert calls == [
        ("issue-7-reply-20261201T000000Z", None),
        ("issue-7-reply-20261201T000000Z", "rsha"),
    ]
    assert states == [("7", "In Progress")]
    assert "took over relinquished claim from agent-old" in capsys.readouterr().out
