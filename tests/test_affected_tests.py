"""The tests that a change can affect (scripts/affected_tests.py, #3131)."""

# Reads data: tests

import json
import subprocess
from pathlib import Path

import pytest
from reads_guard import affected

ROOT = Path(__file__).resolve().parents[1]

FILES = {
    "pyproject.toml": '[tool.mutmut]\nsource_paths = ["pkg"]\n'
    '[tool.labinacan.reads]\nunits = ["registry/a", "registry/b"]\n',
    "pkg/__init__.py": "",
    "pkg/core.py": "X = 1\n",
    "pkg/lazy.py": "def f():\n    from .core import X\n    return X\n",
    "pkg/alone.py": "",
    "pkg/rules/__init__.py": "import importlib\ndef load(n):\n"
    '    return importlib.import_module(f"{__name__}.{n}")\n',
    "pkg/rules/one.py": "",
    "pkg/table.py": 'import importlib\nN = {"a": "alone"}\ndef g(k):\n'
    '    return importlib.import_module(f"pkg.{N[k]}")\n',
    "scripts/tool.py": "",
    "scripts/run.sh": "python3 scripts/tool.py\n",
    "registry/a/x.yaml": "",
    "docs/x.md": "",
    "docs/unread.md": "",
    "tests/helper.py": "import pkg.lazy\n",
    "tests/test_affected_tests.py": "",
    "tests/test_lazy.py": "import helper\ndef test_one(): pass\ndef test_two(): pass\n",
    "tests/test_rules.py": "from pkg import rules\n",
    "tests/test_table.py": "import pkg.table\n",
    "tests/test_shell.py": 'S = "scripts/run.sh"\n',
    "tests/test_bare.py": 'import importlib\nt = importlib.import_module("tool")\n',
    "tests/test_patch.py": 'P = "pkg.alone.name"\n',
    "tests/test_units.py": "# Reads data: units\n",
    "tests/test_docs.py": '"""Docs."""\n\n# Reads data: docs/x.md\n',
    **{f"tests/test_other{n}.py": "" for n in range(20)},
}
ALWAYS = "tests/test_affected_tests.py"


def git(root: Path, *args: str) -> None:
    """Run git in ``root``, with an author, and fail on an error."""
    author = ["-c", "user.name=t", "-c", "user.email=t@example.com"]
    subprocess.run(["git", *author, *args], cwd=root, check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path):
    """A repository with a package, scripts, data and tests, on a branch of ``main``."""
    for name, text in FILES.items():
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(text)
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-q", "-m", "base")
    git(tmp_path, "checkout", "-q", "-b", "work")
    return tmp_path


def change(root: Path, *files: str) -> affected.Selection:
    """The selection after a line is added to each of ``files``."""
    for name in files:
        with (root / name).open("a") as f:
            f.write("\n# changed\n")
    return affected.select("main", root)


@pytest.mark.parametrize(
    ("changed", "tests"),
    [
        # Through a helper, a relative import inside a function and a parent package.
        ("pkg/core.py", ["pkg/core.py", "pkg/lazy.py", "tests/helper.py", "tests/test_lazy.py"]),
        # A module loaded by an f-string: every module below its fixed start.
        ("pkg/rules/one.py", ["pkg/rules/__init__.py", "pkg/rules/one.py", "tests/test_rules.py"]),
        # The file's strings complete the f-string's name. A dotted string names a module.
        ("pkg/alone.py", ["pkg/alone.py", "pkg/table.py", "tests/test_patch.py",
                          "tests/test_table.py"]),
        # A script by its path in a shell script, and by its bare name.
        ("scripts/tool.py", ["tests/test_bare.py", "tests/test_shell.py"]),
        ("scripts/run.sh", ["tests/test_shell.py"]),
        ("registry/a/x.yaml", ["tests/test_units.py"]),
        ("docs/x.md", ["tests/test_docs.py"]),
        ("docs/unread.md", []),
        ("tests/test_other3.py", ["tests/test_other3.py"]),
    ],
)  # fmt: skip
def test_a_change_selects_the_tests_that_use_the_file(repo, changed, tests):
    selection = change(repo, changed)
    wanted = {t for t in tests if t != "tests/helper.py"} | {ALWAYS}
    assert set(selection.tests) == wanted
    assert selection.coverage == changed.startswith("pkg/")


def test_a_new_file_and_a_committed_change_both_count(repo):
    (repo / "registry/b").mkdir()
    (repo / "registry/b/new.yaml").write_text("")
    change(repo, "docs/x.md")
    git(repo, "commit", "-q", "-am", "docs")
    got = affected.select("main", repo)
    assert set(got.tests) == {ALWAYS, "tests/test_docs.py", "tests/test_units.py"}
    assert got.reason == "3 of the 29 test files are affected"


@pytest.mark.parametrize("name", ["pyproject.toml", "uv.lock", "tests/conftest.py"])
def test_a_file_that_sets_how_the_tests_run_gives_the_full_suite(repo, name):
    assert change(repo, name) == affected.Selection(None, f"{name} changed")


@pytest.mark.parametrize(
    ("base", "why"),
    [("", "no base to"), (None, "no base to"), ("origin/nowhere", "no git ref origin/nowhere")],
)
def test_no_usable_base_gives_the_full_suite(repo, base, why):
    got = affected.select(base, repo)
    assert got.tests is None and got.coverage and got.reason.startswith(why)


def test_a_moved_code_file_gives_the_full_suite(repo):
    git(repo, "mv", "scripts/tool.py", "scripts/moved.py")
    assert affected.select("main", repo).reason == "scripts/tool.py was removed or moved"


def test_a_removed_test_gives_the_full_suite_and_a_moved_one_does_not(repo):
    lazy = repo / "tests/test_lazy.py"
    lazy.write_text("import helper\ndef test_one(): pass\n")
    assert affected.select("main", repo) == affected.Selection(
        None, "the test test_two was removed"
    )
    (repo / "tests/test_other1.py").write_text("async def test_two(): pass\n")
    assert set(affected.select("main", repo).tests) == {
        ALWAYS, "tests/test_lazy.py", "tests/test_other1.py"}  # fmt: skip


def test_a_change_that_most_tests_use_gives_the_full_suite(repo):
    names = [f"tests/test_other{n}.py" for n in range(14)]
    assert change(repo, *names).reason == "15 of the 29 test files are affected"
    assert affected.select("main", repo).tests is None
    git(repo, "checkout", "-q", names[0])
    assert len(affected.select("main", repo).tests) == 14


def test_reads_lines_add_up_and_expand_the_groups():
    text = (
        '"""Doc."""\n# Reads data: units, docs/\n# Reads data: papers/a\nx = "# Reads data: no"\n'
    )
    assert affected.declared(text, {"units": ["registry/a", "registry/b"]}) == {
        "registry/a", "registry/b", "docs", "papers/a"}  # fmt: skip


def test_the_shards_follow_the_number_of_files():
    def count(n: int) -> int:
        return len(affected.shards(affected.Selection(("t",) * n, "")))

    assert [count(n) for n in (1, 25, 26, 150, 400)] == [1, 1, 2, 6, 6]


def test_main_prints_the_files_or_cis_outputs(repo, monkeypatch, capsys):
    selection = affected.Selection(("tests/a.py", "tests/b.py"), "2 of 9", coverage=False)
    monkeypatch.setattr(affected, "select", lambda base: selection if base else affected.Selection(
        None, "no base"))  # fmt: skip
    assert affected.main(["--base", "main"]) == 0
    out, err = capsys.readouterr()
    assert out == "tests/a.py\ntests/b.py\n"
    assert err == "affected_tests: the affected tests: 2 of 9\n"
    affected.main(["--base", "main", "--github"])
    assert capsys.readouterr().out == "tests=tests/a.py tests/b.py\nshards=[1]\ncoverage=false\n"
    affected.main([])
    out, err = capsys.readouterr()
    assert (out, err) == ("", "affected_tests: every test: no base\n")
    affected.main(["--github"])
    lines = dict(line.split("=") for line in capsys.readouterr().out.splitlines())
    assert lines["tests"] == "" and lines["coverage"] == "true"
    assert len(json.loads(lines["shards"])) == affected.SHARDS


def test_every_reads_line_names_a_group_or_a_path_that_exists():
    groups = affected.read_groups(ROOT)
    assert all((ROOT / p).exists() for paths in groups.values() for p in paths)
    for test in sorted((ROOT / "tests").glob("test_*.py")):
        if test.name != Path(__file__).name:
            paths = affected.declared(test.read_text(encoding="utf-8"), groups)
            assert not [p for p in paths if not (ROOT / p).exists()], test.name


def test_every_full_run_file_exists():
    missing = [f for f in affected.FULL_RUN if not (ROOT / f).exists()]
    assert not missing
