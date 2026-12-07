"""Tests that project skills exist and cross-reference required procedures (#1162)."""

from pathlib import Path

ROOT = Path(__file__).parents[1]
SKILLS = ROOT / ".claude" / "skills"


def test_add_dataset_skill_exists_and_is_linked_from_issue_skills():
    skill = SKILLS / "add-dataset" / "SKILL.md"
    assert skill.is_file(), "missing .claude/skills/add-dataset/SKILL.md"
    body = skill.read_text(encoding="utf-8")
    assert "name: add-dataset" in body
    for required in (
        "modal volume get",
        "modal volume ls",
        "modal volume put",
        "modal run",
        "observations/",
        "publish",
    ):
        assert required in body, f"add-dataset skill missing {required!r}"

    for caller in ("work-an-issue", "next-issue"):
        text = (SKILLS / caller / "SKILL.md").read_text(encoding="utf-8")
        assert "add-dataset" in text, f"{caller} skill does not point to add-dataset"


def test_loop_skills_use_fresh_context_blocking_ci_and_one_line_results():
    for name in ("land-experiment", "next-issue"):
        body = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
        assert "\ncontext: fork\n" in body, f"{name} missing context: fork frontmatter"
        assert "scripts/agent_loop.sh" in body, f"{name} missing headless runner docs"
        assert "--watch --fail-fast" in body, f"{name} missing blocking CI wait"
        assert "RESULT:" in body, f"{name} missing one-line RESULT: format"
        assert "logs/lint.log" in body, f"{name} missing quiet lint redirection"
        assert "git diff --name-only origin/main | grep -q '^open_familyoffice/'" in body

    choose = (SKILLS / "choose-next-experiment" / "SKILL.md").read_text(encoding="utf-8")
    assert "--family" in choose
    assert "Grep `registry/`" in choose
    assert "web-fetch" in choose
    assert "OFO_UNATTENDED=1" in choose
    assert "docs/literature/" in choose
    land = (SKILLS / "land-experiment" / "SKILL.md").read_text(encoding="utf-8")
    assert "OFO_UNATTENDED=1" in land
