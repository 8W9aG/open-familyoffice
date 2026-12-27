"""The workflows install what each script that they run imports."""

# Reads data: .github, scripts/agent_loop_worktree.sh

import re
import tomllib
from pathlib import Path

import yaml

ROOT = Path(__file__).parents[1]
BARE = re.compile(r"(?<![\w/-])python3 (scripts/[\w./-]+\.py)")


def _needs_labinacan(script: Path, seen: set[Path] | None = None) -> bool:
    """Whether ``script`` imports labinacan, itself or through a script beside it."""
    seen = seen if seen is not None else set()
    if script in seen or not script.is_file():
        return False
    seen.add(script)
    text = script.read_text(encoding="utf-8")
    if re.search(r"^\s*(from|import) labinacan\b", text, re.M):
        return True
    local = re.findall(r"^\s*(?:from|import) (\w+)", text, re.M)
    return any(_needs_labinacan(script.parent / f"{name}.py", seen) for name in local)


def test_no_workflow_runs_a_script_that_needs_labinacan_with_bare_python():
    # A bare python3 has no labinacan: the Linear sync failed with ModuleNotFoundError.
    bad = [
        f"{workflow.name}: {path}"
        for workflow in sorted((ROOT / ".github" / "workflows").glob("*.yml"))
        for path in BARE.findall(workflow.read_text(encoding="utf-8"))
        if _needs_labinacan(ROOT / path)
    ]
    assert bad == []


def test_the_check_finds_a_script_that_imports_labinacan_through_another(tmp_path):
    (tmp_path / "a.py").write_text("import b\n")
    (tmp_path / "b.py").write_text("from labinacan.config import config\n")
    (tmp_path / "c.py").write_text("import json\n")
    assert _needs_labinacan(tmp_path / "a.py") and not _needs_labinacan(tmp_path / "c.py")


def test_auto_merge_merges_only_after_ci_passes():
    # Without required checks (a private repository on GitHub's free plan), `gh pr merge
    # --auto` merges at once. So the only merge is the one in merge_after_ci, after CI.
    text = (ROOT / ".github" / "workflows" / "auto-merge.yml").read_text(encoding="utf-8")
    body = text.split("merge_after_ci() {", 1)[1].split("\n          }\n", 1)[0]
    merges = re.findall(r"gh pr merge \"\$PR\" [^\n]*--squash", text)
    assert len(merges) == 1 and merges[0] in body
    assert 'if [ "$state" != passed ]; then' in body and "return 0" in body


def test_auto_merge_starts_mains_runs_after_its_merge():
    # A merge with the workflow token starts no push run (#104), so the job dispatches them.
    text = (ROOT / ".github" / "workflows" / "auto-merge.yml").read_text(encoding="utf-8")
    body = text.split("merge_after_ci() {", 1)[1].split("\n          }\n", 1)[0]
    assert body.rstrip().endswith("start_main_runs")
    own = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["tool"]
    runs = own["labinacan"].get("main_runs", ["labinacan-ci.yml", "deploy.yml"])
    for name in runs:
        assert "workflow_dispatch:" in (ROOT / ".github" / "workflows" / name).read_text()
    assert "actions: write" in text and 'gh workflow run "$workflow"' in text


def test_a_hung_checkout_is_stopped_and_done_again():
    # A checkout that hung for 18 minutes used up the time limit of its job (#4231).
    text = (ROOT / ".github" / "workflows" / "labinacan-ci.yml").read_text(encoding="utf-8")
    limited = []
    for name, job in yaml.safe_load(text)["jobs"].items():
        steps = [s for s in job["steps"] if s.get("uses", "").startswith("actions/checkout@")]
        if not steps or job.get("timeout-minutes", 360) > 20:
            continue
        limited.append(name)
        first, again = steps
        assert first["id"] == "checkout" and first["continue-on-error"] is True, name
        # Both checkouts at their slowest leave time for the job's own work.
        assert 3 <= first["timeout-minutes"] <= job["timeout-minutes"] / 2, name
        assert "steps.checkout.outcome != 'success'" in again["if"], name
        assert first.get("if", "") in again["if"], name
        assert "continue-on-error" not in again, name
        assert (first["uses"], first.get("with")) == (again["uses"], again.get("with")), name
    assert limited == ["lint", "test-shards", "tests", "mutation-ran"]


def test_the_secret_scan_reads_the_saved_work_of_an_agent_loop():
    # A wip/ branch gets no pull request, so only its push can start the scan (#4522).
    text = (ROOT / ".github" / "workflows" / "secret-scan.yml").read_text(encoding="utf-8")
    workflow = yaml.safe_load(text)
    assert workflow[True]["push"]["branches"] == ["main", "wip/**"]  # YAML reads "on" as True
    saved = (ROOT / "scripts" / "agent_loop_worktree.sh").read_text(encoding="utf-8")
    assert 'branch="wip/' in saved
    steps = workflow["jobs"]["gitleaks"]["steps"]
    (run,) = [s["run"] for s in steps if s.get("if") == "github.event_name == 'push'"]
    new_branch = run.split("else\n")[1]
    assert '--log-opts="origin/main..$AFTER"' in new_branch
