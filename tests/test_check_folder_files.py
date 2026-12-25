"""Package folders hold at most 25 tracked files (scripts/check_folder_files.py, #1518)."""

# Reads data: open_familyoffice, scripts/folder_files_baseline.txt

import importlib.util
import subprocess
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "scripts" / "check_folder_files.py"
_SPEC = importlib.util.spec_from_file_location("check_folder_files", SCRIPT)
assert _SPEC is not None and _SPEC.loader is not None
check_folder_files = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(check_folder_files)


def _git_repo(tmp_path: Path, package: str = "pkg") -> Path:
    """Create a minimal git repository with ``pyproject.toml`` configured for ``package``."""
    tmp_path.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=tmp_path, check=True)
    subprocess.run(["git", "config", "user.name", "Test"], cwd=tmp_path, check=True)
    source_paths = f'["{package}"]' if package else "[]"
    (tmp_path / "pyproject.toml").write_text(
        f"[tool.mutmut]\nsource_paths = {source_paths}\n",
        encoding="utf-8",
    )
    (tmp_path / "scripts").mkdir(exist_ok=True)
    return tmp_path


def test_folder_at_limit_passes_and_over_limit_fails():
    over_at, stale_at = check_folder_files.check({"pkg": check_folder_files.MAX_FILES}, {})
    assert (over_at, stale_at) == ([], [])

    over_above, stale_above = check_folder_files.check(
        {"pkg": check_folder_files.MAX_FILES + 1}, {}
    )
    assert stale_above == []
    assert len(over_above) == 1
    assert "pkg: 26 files (max 25)" in over_above[0]


def test_baseline_folder_passes_at_count_and_fails_above():
    baseline = {"pkg": 40}
    assert check_folder_files.check({"pkg": 40}, baseline) == ([], [])

    over, stale = check_folder_files.check({"pkg": 41}, baseline)
    assert stale == []
    assert len(over) == 1
    assert "pkg: 41 files (baseline allows 40, max 25)" in over[0]


def test_stale_baseline_fails_when_lowered_at_limit_gone_or_redundant():
    over_low, stale_low = check_folder_files.check({"pkg": 35}, {"pkg": 40})
    assert over_low == []
    assert len(stale_low) == 1
    assert "Lower its line" in stale_low[0]

    over_done, stale_done = check_folder_files.check({"pkg": 25}, {"pkg": 40})
    assert over_done == []
    assert len(stale_done) == 1
    assert "Remove its line" in stale_done[0]

    over_gone, stale_gone = check_folder_files.check({}, {"pkg/old": 30})
    assert over_gone == []
    assert len(stale_gone) == 1
    assert "pkg/old: 0 files" in stale_gone[0]
    assert "Remove its line" in stale_gone[0]

    over_redundant, stale_redundant = check_folder_files.check({"pkg": 22}, {"pkg": 20})
    assert over_redundant == []
    assert len(stale_redundant) == 1
    assert "Remove its line" in stale_redundant[0]


def test_pycache_root_files_and_subfolders_do_not_count_toward_parent():
    paths = [
        "README.md",
        "pkg/a.py",
        "pkg\\b.py",
        "pkg/__pycache__/a.cpython-312.pyc",
        "pkg/brand/logo.svg",
        "pkg/sub/c.py",
        "pkg/sub/__pycache__/c.cpython-312.pyc",
    ]
    assert check_folder_files.folder_counts(paths) == {
        "pkg": 2,
        "pkg/brand": 1,
        "pkg/sub": 1,
    }
    assert check_folder_files.folder_counts([]) == {}


def test_read_and_write_baseline_round_trip(tmp_path: Path):
    baseline = tmp_path / "folder_files_baseline.txt"
    assert check_folder_files.read_baseline(baseline) == {}

    written = check_folder_files.write_baseline(
        {"pkg": 40, "pkg/ok": 25, "pkg/big": 50},
        baseline,
    )
    assert written == 2
    text = baseline.read_text(encoding="utf-8")
    data_lines = [line for line in text.splitlines() if line and not line.startswith("#")]
    assert data_lines == ["50 pkg/big", "40 pkg"]
    assert check_folder_files.read_baseline(baseline) == {"pkg/big": 50, "pkg": 40}

    assert check_folder_files.write_baseline({"pkg": 10}, baseline) == 0
    assert check_folder_files.read_baseline(baseline) == {}


def test_tracked_files_reads_git_and_skips_deleted_untracked_and_empty_packages(tmp_path: Path):
    empty_repo = _git_repo(tmp_path / "empty", package="")
    assert check_folder_files.tracked_files(empty_repo) == []

    repo = _git_repo(tmp_path / "repo", package="pkg")
    (repo / "pkg" / "sub").mkdir(parents=True)
    (repo / "pkg" / "kept.py").write_text("x = 1\n", encoding="utf-8")
    (repo / "pkg" / "gone.py").write_text("x = 2\n", encoding="utf-8")
    (repo / "pkg" / "sub" / "asset.svg").write_text("<svg/>\n", encoding="utf-8")
    subprocess.run(["git", "add", "pkg"], cwd=repo, check=True)
    (repo / "pkg" / "gone.py").unlink()
    (repo / "pkg" / "untracked.py").write_text("x = 3\n", encoding="utf-8")

    assert check_folder_files.tracked_files(repo) == ["pkg/kept.py", "pkg/sub/asset.svg"]


def test_main_check_and_write_baseline(tmp_path: Path, capsys):
    repo = _git_repo(tmp_path, package="pkg")
    pkg = repo / "pkg"
    sub = pkg / "sub"
    cache = pkg / "__pycache__"
    sub.mkdir(parents=True)
    cache.mkdir(parents=True)
    for i in range(check_folder_files.MAX_FILES):
        (pkg / f"m{i}.py").write_text("", encoding="utf-8")
    for i in range(10):
        (sub / f"s{i}.py").write_text("", encoding="utf-8")
    (cache / "m0.cpython-312.pyc").write_text("", encoding="utf-8")
    subprocess.run(["git", "add", "-f", "pkg"], cwd=repo, check=True)

    # 25 files in pkg, 10 in pkg/sub, and __pycache__ ignored: passes.
    assert check_folder_files.main([], root=repo) == 0
    assert capsys.readouterr().out == ""

    # Adding a 26th tracked file directly in pkg fails.
    (pkg / "m25.py").write_text("", encoding="utf-8")
    subprocess.run(["git", "add", "pkg/m25.py"], cwd=repo, check=True)
    assert check_folder_files.main([], root=repo) == 1
    assert "pkg: 26 files (max 25)" in capsys.readouterr().out

    # Writing the baseline records pkg at 26 and lets the check pass.
    assert check_folder_files.main(["--write-baseline"], root=repo) == 0
    assert "Wrote 1 folders" in capsys.readouterr().out
    assert check_folder_files.main([], root=repo) == 0
    assert capsys.readouterr().out == ""

    # A 27th file fails even with the 26-file baseline.
    (pkg / "m26.py").write_text("", encoding="utf-8")
    subprocess.run(["git", "add", "pkg/m26.py"], cwd=repo, check=True)
    assert check_folder_files.main([], root=repo) == 1
    assert "baseline allows 26, max 25" in capsys.readouterr().out


def test_repository_matches_committed_baseline(capsys):
    assert check_folder_files.main([]) == 0
    assert capsys.readouterr().out == ""
