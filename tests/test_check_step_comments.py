"""Comments that start with a step number fail the lint (scripts/check_step_comments.py)."""

import importlib.util
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[1] / "scripts" / "check_step_comments.py"
spec = importlib.util.spec_from_file_location("check_step_comments", SCRIPT)
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


@pytest.mark.parametrize(
    ("path", "line"),
    [
        ("a.py", "    # 1. Scan evidence."),
        ("a.sh", "# 2) Build."),
        ("ci.yml", "      # 10. Upload."),
        ("Makefile", "# 3. Lint."),
        ("labinacan.mk", "# 3. Lint."),
        ("site.js", "  // 1. Read the tokens."),
        ("page.html", "{# 2. The header. #}"),
    ],
)
def test_a_numbered_step_comment_fails(path, line):
    assert check.offences(path, f"x = 1\n{line}\n") == [f"{path}:2: {line.strip()}"]


@pytest.mark.parametrize(
    ("path", "text"),
    [
        ("a.py", '"""Steps:\n\n1. Scan.\n2. Review.\n"""'),  # a docstring list
        ("a.py", "x = 1  # 1. inline, after code"),
        ("a.py", "# See §3 step 9."),
        ("a.py", "# 2026 is the year."),  # a number with no step mark
        ("notes.md", "# 1. A Markdown heading"),
        ("a.js", "# 1. not a JavaScript comment"),
    ],
)
def test_other_numbers_pass(path, text):
    assert check.offences(path, text) == []


def test_the_changed_mode_reads_only_the_changed_files(tmp_path, monkeypatch, capsys):
    for name in ("old.py", "new.py"):
        (tmp_path / name).write_text("# 1. Scan.\n")
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    subprocess.run(["git", "add", "."], cwd=tmp_path, check=True)
    monkeypatch.chdir(tmp_path)
    bases = []

    def changed(base):
        bases.append(base)
        return None if base is None else {"new.py"}

    monkeypatch.setattr(check, "changed", changed)
    assert check.main(["--base", "origin/main"]) == 1
    out = capsys.readouterr().out
    assert "new.py:1" in out and "old.py" not in out
    assert check.main([]) == 1
    assert "old.py:1" in capsys.readouterr().out
    assert bases == ["origin/main", None]
