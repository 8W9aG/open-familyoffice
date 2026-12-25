"""The guard that makes each test file declare the data that it reads (#3131)."""

import importlib.metadata
import subprocess
import sys

import pytest
from reads_guard import Guard

TEST = "tests/test_a.py"


@pytest.fixture
def guard(tmp_path, monkeypatch):
    """A guard on a small repository, with ``tests/test_a.py`` as the current test file."""
    files = {
        "pyproject.toml": '[tool.mutmut]\nsource_paths = ["pkg"]\n'
        '[tool.labinacan.reads]\nunits = ["registry/a"]\n',
        "registry/a/x.yaml": "",
        "registry/b/y.yaml": "",
        "docs/x.md": "",
        "pkg/mod.py": "",
        TEST: "# Reads data: units\n",
    }
    for name, text in files.items():
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(text)
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    subprocess.run(["git", "add", "."], cwd=tmp_path, check=True)
    (tmp_path / "untracked.txt").write_text("")
    monkeypatch.chdir(tmp_path)
    found = Guard(tmp_path)
    found.start(TEST)
    return found


@pytest.mark.parametrize(
    ("event", "args"),
    [
        ("open", ("registry/a/x.yaml", "r", 0)),  # declared
        ("os.scandir", ("registry",)),  # a declared folder is inside it
        ("os.listdir", ("pkg",)),  # the package finds its own modules
        ("os.scandir", (None,)),  # the root
        ("os.scandir", (5,)),
        ("open", (3, "r", 0)),  # a file that is already open
        ("open", ("pyproject.toml", "r", 0)),  # a change to it runs every test
        ("open", ("untracked.txt", "r", 0)),
        ("open", ("/etc/hosts", "r", 0)),
        ("open", (TEST, "r", 0)),
        ("open", ("docs", "r", 0)),  # rmtree opens folders by their bare names
        ("subprocess.Popen", ("python", ["python", "pkg/mod.py", "-q"], None, None)),
        ("socket.connect", ("docs/x.md",)),
    ],
)
def test_a_read_that_needs_no_line_passes(guard, event, args):
    guard.hook(event, args)
    guard.check(TEST)


@pytest.mark.parametrize(
    ("event", "args", "name"),
    [
        ("open", ("docs/x.md", "r", 0), "docs/x.md"),
        ("open", (b"registry/b/y.yaml", "r", 0), "registry/b/y.yaml"),
        ("open", ("pkg/mod.py", "r", 0), "pkg/mod.py"),  # its text, not an import
        ("os.scandir", ("docs",), "docs"),
        ("subprocess.Popen", ("git", ["git", "log", "docs"], None, None), "docs"),
        ("subprocess.Popen", ("cat", ("cat", "x.md"), "docs", None), "docs/x.md"),
        ("subprocess.Popen", ("docs/x.md", "docs/x.md", None, None), "docs/x.md"),
    ],
)
def test_an_undeclared_read_fails_and_names_the_path(guard, event, args, name):
    guard.hook(event, args)
    with pytest.raises(
        AssertionError, match=f"^{TEST} reads {name}. Declare it in a '# Reads data:'"
    ):
        guard.check(TEST)


def test_a_long_list_is_cut(guard):
    guard.reads[TEST] = {f"docs/{n}.md" for n in range(7)}
    with pytest.raises(AssertionError, match=r"docs/4\.md, \.\.\.\. Declare"):
        guard.check(TEST)


def test_the_message_names_the_groups(guard):
    guard.hook("open", ("docs/x.md", "r", 0))
    with pytest.raises(AssertionError, match=r"groups of paths: units \(\[tool"):
        guard.check(TEST)


def test_a_path_read_again_costs_one_lookup_and_counts_for_each_test_file(guard, tmp_path):
    path = str(tmp_path / "docs/x.md")
    guard.hook("open", (path, "r", 0))
    note, guard._note = guard._note, None  # a second look at the path would call it
    guard.hook("open", (path, "r", 0))
    guard._note = note
    guard.start("tests/test_b.py")
    guard.hook("open", (path, "r", 0))
    assert guard.reads == {TEST: {"docs/x.md"}, "tests/test_b.py": {"docs/x.md"}}


def test_a_relative_path_is_looked_up_each_time(guard, tmp_path, monkeypatch):
    (tmp_path / "other").mkdir()
    monkeypatch.chdir(tmp_path / "other")
    guard.hook("open", ("docs/x.md", "r", 0))  # other/docs/x.md
    guard.check(TEST)
    monkeypatch.chdir(tmp_path)
    guard.hook("open", ("docs/x.md", "r", 0))
    assert guard.undeclared(TEST) == ["docs/x.md"]


def test_nothing_counts_between_the_tests(guard):
    guard.current = None
    guard.hook("open", ("docs/x.md", "r", 0))
    assert not guard.reads


@pytest.mark.parametrize(
    "reader", ["<frozen importlib._bootstrap_external>", importlib.metadata.__file__]
)
def test_an_import_and_a_search_for_packages_are_no_reads(guard, reader):
    def importer(path):
        guard.hook("open", (path, "r", 0))

    def lister(path):
        guard.hook("os.listdir", (path,))

    code = compile("def get(call, path): call(path)", reader, "exec")
    space = {}
    exec(code, space)  # noqa: S102  (a frame with the importer's file name)
    space["get"](importer, "pkg/mod.py")
    space["get"](lister, "docs")
    guard.check(TEST)
    space["get"](importer, "docs/x.md")  # data that a module reads as it is imported counts
    assert guard.undeclared(TEST) == ["docs/x.md"]


def test_a_copy_with_no_tracked_file_sees_no_read(tmp_path):
    (tmp_path / "a.md").write_text("")
    guard = Guard(tmp_path)
    guard.start(TEST)
    guard.hook("open", (str(tmp_path / "a.md"), "r", 0))
    guard.check(TEST)


def test_the_suite_runs_under_the_guard():
    guard = sys.modules["conftest"].GUARD
    assert guard.current == "tests/test_reads_guard.py"
    assert "registry/README.md" in guard.files
