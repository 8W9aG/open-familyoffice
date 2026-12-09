"""A release has one Linear ticket, from claim to publication (scripts/release_ticket.py)."""

import importlib.util
import sys
from pathlib import Path

import pytest

_SPEC = importlib.util.spec_from_file_location(
    "release_ticket", Path(__file__).parents[1] / "scripts" / "release_ticket.py"
)
release_ticket = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(release_ticket)
issue_state = sys.modules["issue_state"]  # release_ticket imports it from scripts/
PR = "https://github.com/o/r/pull/5"
GH_RELEASE = "https://github.com/o/r/releases/tag/v0.6.0"


class FakeLinear:
    """Linear's GraphQL API: one team, its tickets, and the tickets made and changed."""

    def __init__(self, tickets=()):
        self.tickets = [dict(t) for t in tickets]
        self.created, self.updates = [], []

    def __call__(self, query, variables):
        if "issueCreate" in query:
            self.created.append(variables["i"])
            made = {"id": "t-new", "identifier": "OFO-9", "url": "https://linear.app/OFO-9"}
            return {"issueCreate": {"issue": made}}
        if "issueUpdate" in query:
            self.updates.append((variables["id"], variables["i"]))
            return {"issueUpdate": {"success": True}}
        if "teams(" in query:
            return {"teams": {"nodes": [{"id": "team-1"}]}}
        assert "issues(" in query and variables["k"] == "OFO"
        found = [t for t in self.tickets if t["title"].startswith(variables["t"])]
        return {"issues": {"nodes": found}}


def _ticket(title="Release after v0.5.0", description="Claimed."):
    return {"id": "t-1", "identifier": "OFO-1", "title": title,
            "description": description, "url": "https://linear.app/OFO-1"}  # fmt: skip


@pytest.fixture
def fake_linear(monkeypatch):
    def make(tickets=()):
        fake = FakeLinear(tickets)
        monkeypatch.setenv("LINEAR_API_KEY", "key")
        monkeypatch.setattr(issue_state, "TEAM_KEY", "OFO")
        monkeypatch.setattr(issue_state, "linear", fake)
        monkeypatch.setattr(issue_state, "state_id", lambda name: f"s-{name}")
        monkeypatch.setattr(release_ticket, "agent_id", lambda cwd=None: "agent-me")
        return fake

    return make


def test_a_won_release_claim_creates_its_ticket_in_progress(fake_linear, monkeypatch, capsys):
    fake = fake_linear()
    monkeypatch.setattr(release_ticket, "claim_release", lambda tag: 0)
    assert release_ticket.release_command(["--claim-release", "v0.5.0"]) == 0
    assert fake.created == [{
        "teamId": "team-1", "title": "Release after v0.5.0", "stateId": "s-In Progress",
        "description": "The release that follows v0.5.0, claimed by agent-me "
                       "on the branch `claim/release-after-v0.5.0`.",
    }]  # fmt: skip
    assert "created OFO-9, In Progress (https://linear.app/OFO-9)" in capsys.readouterr().out


def test_a_lost_release_claim_opens_no_ticket(fake_linear, monkeypatch):
    fake = fake_linear()
    monkeypatch.setattr(release_ticket, "claim_release", lambda tag: 3)
    assert release_ticket.release_command(["--claim-release", "v0.5.0"]) == 3
    assert fake.created == [] and fake.updates == []


def test_a_resumed_release_reuses_its_ticket(fake_linear):
    fake = fake_linear([_ticket(title="Release after v0.5.0: v0.6.0")])
    line = release_ticket.open_release_ticket("v0.5.0")
    assert fake.created == [] and fake.updates == [("t-1", {"stateId": "s-In Progress"})]
    assert line == "Release after v0.5.0: reused OFO-1, In Progress (https://linear.app/OFO-1)"


def test_a_ticket_for_a_longer_tag_is_not_the_releases_ticket(fake_linear):
    fake = fake_linear([_ticket(title="Release after v0.5.01")])
    assert release_ticket.release_ticket("v0.5.0") is None
    release_ticket.open_release_ticket("v0.5.0")
    assert len(fake.created) == 1


def test_an_update_sets_the_state_version_and_each_link_once(fake_linear, capsys):
    fake = fake_linear([_ticket(description=f"Claimed.\n- {PR}")])
    words = ["v0.5.0", "Released", "--version", "v0.6.0", "--link", PR, "--link", GH_RELEASE]
    assert release_ticket.release_command(["--release-ticket", *words]) == 0
    assert fake.updates == [("t-1", {
        "stateId": "s-Released", "title": "Release after v0.5.0: v0.6.0",
        "description": f"Claimed.\n- {PR}\n- {GH_RELEASE}",
    })]  # fmt: skip
    assert capsys.readouterr().out == "Release after v0.5.0: OFO-1, Released\n"


def test_an_update_with_nothing_new_changes_only_the_state(fake_linear):
    fake = fake_linear([_ticket(description=None)])
    line = release_ticket.update_release_ticket("v0.5.0", "In Review")
    assert line == "Release after v0.5.0: OFO-1, In Review"
    assert fake.updates == [("t-1", {"stateId": "s-In Review"})]


def test_in_progress_opens_a_missing_ticket(fake_linear):
    fake = fake_linear()
    line = release_ticket.update_release_ticket("v0.5.0", "In Progress")
    assert line.startswith("Release after v0.5.0: created OFO-9") and len(fake.created) == 1


def test_another_state_with_no_ticket_says_to_claim_first(fake_linear):
    fake = fake_linear()
    line = release_ticket.update_release_ticket("v0.5.0", "In Review")
    assert line.endswith("(claim the release first)") and fake.updates == fake.created == []


def test_an_update_refuses_an_unknown_state(fake_linear):
    fake_linear()
    with pytest.raises(ValueError, match="Shipped"):
        release_ticket.update_release_ticket("v0.5.0", "Shipped")


@pytest.mark.parametrize("missing", ["key", "team"])
def test_no_linear_key_or_team_skips_the_ticket(monkeypatch, capsys, missing):
    def fail(query, variables):
        raise AssertionError("Linear was called")

    monkeypatch.setattr(issue_state, "linear", fail)
    monkeypatch.setenv("LINEAR_API_KEY", "" if missing == "key" else "key")
    monkeypatch.setattr(issue_state, "TEAM_KEY", "" if missing == "team" else "OFO")
    assert release_ticket.open_release_ticket("v0.5.0") == "Release after v0.5.0: no Linear ticket"
    assert release_ticket.update_release_ticket("v0.5.0", "Released").endswith("no Linear ticket")
    assert "No LINEAR_API_KEY or linear_team" in capsys.readouterr().out


@pytest.mark.parametrize(
    "words",
    [
        ["--release-ticket"],
        ["--release-ticket", "v0.5.0"],
        ["--release-ticket", "v0.5.0", "Released", "--version"],
        ["--release-ticket", "v0.5.0", "Released", "--pr", "x"],
        ["--claim-release"],
        ["--claim-release", "v0.5.0", "extra"],
        ["--other"],
    ],
)
def test_malformed_words_print_the_usage(words):
    with pytest.raises(SystemExit, match="usage: issue_state.py --claim-release"):
        release_ticket.release_command(words)


def test_the_last_version_wins_and_no_version_is_none(monkeypatch):
    calls = []
    monkeypatch.setattr(release_ticket, "update_release_ticket", lambda *a: calls.append(a) or "")
    release_ticket.ticket_command(["v0.5.0", "In Review", "--version", "v0.6", "--version", "v0.7"])
    release_ticket.ticket_command(["v0.5.0", "In Review"])
    assert calls == [("v0.5.0", "In Review", "v0.7", ()), ("v0.5.0", "In Review", None, ())]
