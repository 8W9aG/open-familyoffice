"""A release claim has one holder, and a stale one is taken over (scripts/release_claims.py)."""

import importlib.util
import json
from pathlib import Path

import pytest

_SPEC = importlib.util.spec_from_file_location(
    "release_claims", Path(__file__).parents[1] / "scripts" / "release_claims.py"
)
release_claims = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(release_claims)

KEY = "release-after-v0.5.0"
OLD = f"Claim {KEY} by agent-old at 2026-12-01T00:00:00Z (1)"


def _held(monkeypatch, message=OLD, prs=(), latest="v0.5.0", winner=True):
    """Hold the release after v0.5.0 with ``message``. Return the claim calls as they happen."""
    calls = []

    def fake_claim(key, replace_sha=None):
        calls.append((key, replace_sha))
        won = winner and replace_sha == "oldsha"
        return (True, f"claim/{key}") if won else (False, message)

    def fake_gh(command, **kwargs):
        assert command[-2:] == ["--repo", release_claims.config().repo]
        answers = {
            "pr": [{"headRefName": h, "isCrossRepository": fork} for h, fork in prs],
            "release": {"tagName": latest},
        }
        stdout = json.dumps(answers[command[1]])
        return release_claims.subprocess.CompletedProcess(command, 0, stdout=stdout)

    monkeypatch.setattr(release_claims, "claim", fake_claim)
    monkeypatch.setattr(release_claims, "claim_ref", lambda key: ("oldsha", message))
    monkeypatch.setattr(release_claims, "agent_id", lambda cwd=None: "agent-me")
    monkeypatch.setattr(release_claims.subprocess, "run", fake_gh)
    return calls


def test_a_free_release_is_claimed_at_once(monkeypatch, capsys):
    monkeypatch.setattr(release_claims, "claim", lambda key: (True, f"claim/{key}"))
    monkeypatch.setattr(release_claims, "agent_id", lambda cwd=None: "agent-me")
    assert release_claims.claim_release("v0.5.0") == 0
    assert capsys.readouterr().out == (
        f"Release after v0.5.0: claimed as claim/{KEY} by agent-me\n"
    )


@pytest.mark.parametrize("prs", [(), [("release/0.6.0", True), ("fix/release/1", False)]])
def test_a_stale_claim_is_taken_over(monkeypatch, capsys, prs):
    """A fork's release branch, or another branch, doesn't hold the claim (#2166)."""
    calls = _held(monkeypatch, prs=prs)
    assert release_claims.claim_release("v0.5.0") == 0
    assert calls == [(KEY, None), (KEY, "oldsha")]
    assert "took over relinquished claim from agent-old" in capsys.readouterr().out


@pytest.mark.parametrize(
    "held",
    [
        {"message": OLD.replace("2026-12-01", "2099-01-01")},  # under 24 hours old
        {"prs": [("release/0.6.0", False)]},  # its release PR is open
        {"latest": "v0.6.0"},  # it published the release
    ],
)
def test_a_live_claim_is_kept(monkeypatch, capsys, held):
    calls = _held(monkeypatch, **held)
    assert release_claims.claim_release("v0.5.0") == 3
    assert calls == [(KEY, None)] and "Work an issue" in capsys.readouterr().out


def test_a_claim_that_is_gone_is_not_taken_over(monkeypatch):
    """The holder's branch can be deleted between the push and the read."""
    calls = _held(monkeypatch)
    monkeypatch.setattr(release_claims, "claim_ref", lambda key: None)
    assert release_claims.claim_release("v0.5.0") == 3 and calls == [(KEY, None)]


def test_a_lost_takeover_exits_3(monkeypatch, capsys):
    calls = _held(monkeypatch, winner=False)
    assert release_claims.claim_release("v0.5.0") == 3
    assert len(calls) == 2 and "took over" not in capsys.readouterr().out
