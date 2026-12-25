"""The job that opens an issue when the full test run on main fails (#4196)."""

# Reads data: .github

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).parents[1]
WORKFLOW = yaml.safe_load((ROOT / ".github/workflows/labinacan-ci.yml").read_text())
JOBS = WORKFLOW["jobs"]
REPORT = JOBS["report"]

# A stand-in for the GitHub CLI. It runs the job's own jq filters on canned replies, and
# keeps the arguments and the body of the call that writes.
FAKE_GH = """#!/usr/bin/env bash
filter=""
for ((i = 1; i <= $#; i++)); do
  [ "${!i}" = --jq ] && { next=$((i + 1)); filter="${!next}"; }
done
case "$1 $2" in
  "api "*) jq -r "$filter" jobs.json ;;
  "issue list") jq -r "$filter" issues.json ;;
  *) printf '%s\\n' "$@" > call.txt; cp issue.md posted.md ;;
esac
"""


def _job(name, conclusion, *steps):
    """One job of GitHub's reply, with each step as a (name, conclusion) pair."""
    listed = [{"name": step, "conclusion": result} for step, result in steps]
    return {"id": 1, "name": name, "conclusion": conclusion, "steps": listed}


def _report(folder, issues):
    """Run the job's script in ``folder``: the arguments of its write, and the body."""
    jobs = [
        _job("Lint", "success", ("Lint", "success")),
        _job("Tests (shard 2)", "cancelled", ("Install", "success"), ("Tests", "cancelled")),
        _job("Tests (shard 3)", "failure", ("Tests", "failure"), ("Why", "success")),
        _job("Accessibility (axe-core)", None, ("Build", None)),
        _job("Mutation testing", "skipped"),
    ]
    (folder / "jobs.json").write_text(json.dumps({"jobs": jobs}))
    (folder / "issues.json").write_text(json.dumps(issues))
    gh = folder / "bin" / "gh"
    gh.parent.mkdir()
    gh.write_text(FAKE_GH)
    gh.chmod(0o755)
    env = {
        "PATH": f"{gh.parent}{os.pathsep}{os.environ['PATH']}",
        "GH_REPO": "owner/repo",
        "GITHUB_RUN_ID": "77",
        "TITLE": REPORT["env"]["TITLE"],
        "FAILED_JOBS": REPORT["env"]["FAILED_JOBS"],
        "RUN": "https://example.test/runs/77",
        "HEAD": "abc123",
    }
    script = REPORT["steps"][0]["run"]
    bash = ["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", script]
    subprocess.run(bash, cwd=folder, env=env, check=True)
    return (folder / "call.txt").read_text().splitlines(), (folder / "posted.md").read_text()


def test_the_report_runs_only_on_main_when_lint_and_tests_fails():
    assert REPORT["needs"] == "tests" and JOBS["tests"]["name"] == "Lint and tests"
    condition = REPORT["if"]
    assert condition.startswith("${{ ") and condition.endswith(" }}")
    assert "||" not in condition
    assert set(condition[4:-3].split(" && ")) == {
        "!cancelled()",
        "github.event_name != 'pull_request'",
        "github.ref == 'refs/heads/main'",
        "needs.tests.result == 'failure'",
    }


def test_only_the_report_job_may_write_issues():
    assert WORKFLOW["permissions"] == {"contents": "read"}
    writers = {
        name: [scope for scope, level in job.get("permissions", {}).items() if level == "write"]
        for name, job in JOBS.items()
    }
    assert {name: scopes for name, scopes in writers.items() if scopes} == {"report": ["issues"]}


@pytest.mark.skipif(shutil.which("jq") is None, reason="needs jq")
def test_a_failed_run_opens_an_issue_that_names_the_failed_jobs(tmp_path):
    # Another issue whose title only contains this one doesn't count as the open one.
    other = [{"number": 5, "title": f"{REPORT['env']['TITLE']} again"}]
    call, body = _report(tmp_path, other)
    assert call[:4] == ["issue", "create", "--title", "Lint and tests failed on main"]
    assert "priority: high" in call and "area: code quality and tooling" in call
    assert "Run: https://example.test/runs/77\nCommit: abc123\n" in body
    assert "`gh run view 77 --log-failed`" in body
    assert [line for line in body.splitlines() if line.startswith("- ")] == [
        "- **Tests (shard 2)** failed at: Tests",
        "- **Tests (shard 3)** failed at: Tests",
    ]


@pytest.mark.skipif(shutil.which("jq") is None, reason="needs jq")
def test_a_second_failure_comments_on_the_open_issue(tmp_path):
    call, body = _report(tmp_path, [{"number": 9, "title": REPORT["env"]["TITLE"]}])
    assert call == ["issue", "comment", "9", "--body-file", "issue.md"]
    assert "**Tests (shard 3)** failed at: Tests" in body
