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
