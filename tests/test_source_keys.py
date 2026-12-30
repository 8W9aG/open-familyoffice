"""The key of a cached simulation: which package source code a run used (#4233)."""

# Reads data: open_familyoffice

from __future__ import annotations

import ast
import hashlib
import re
from pathlib import Path

import pytest

from open_familyoffice.phases import code_names, source_keys
from open_familyoffice.phases.source_keys import FUNCTION, source_hashes, stale

RAN = """
import json
import open_familyoffice.sub.deep
from open_familyoffice import near, other as renamed
from open_familyoffice.costs import tax
from open_familyoffice.near import LIMIT, Box, helper
from open_familyoffice.sub import inner

LOCAL = 3
Unused = Note = 4

def go(near2: Unused = LOCAL) -> Note:
    from open_familyoffice import lazy
    json.dumps(1)
    return LIMIT, helper, near.TABLE, Box, tax.rate, inner.Y, lazy.Z, renamed.W

def idle():
    return near.UNREAD
"""
NEAR = """
from open_familyoffice.base import ROOT
LIMIT = ROOT * 2
UNREAD = 1

def named():
    return UNREAD

def called(x):
    return below(x)

def below(x):
    return x

TABLE = {"a": named, "b": called(3)}

def helper():
    return hidden()

def hidden():
    return 1

class Box:
    size = LIMIT

    def used(self):
        return below(1)

    def unused(self):
        return UNREAD
"""


@pytest.fixture
def root(tmp_path, monkeypatch) -> Path:
    """A fake package. ``ran.go`` is what the tests run."""
    root = tmp_path / "open_familyoffice"
    for folder in ("sub", "evaluation", "costs", "strategies"):
        (root / folder).mkdir(parents=True)
        (root / folder / "__init__.py").write_text("")
    texts = {"__init__": "", "ran": RAN, "near": NEAR, "base": "ROOT = 1\nFAR = 2\n",
             "lazy": "Z = 1\n", "other": "W = 1\nV = 1\n", "sub/inner": "Y = 1\n",
             "sub/deep": "D = 1\n", "costs/tax": "def rate():\n    return LOW\n\nLOW = 1\n",
             "strategies/__init__": "def records():\n    return KEPT\n\nKEPT = 1\n"}  # fmt: skip
    for name, text in texts.items():
        (root / f"{name}.py").write_text(text)
    monkeypatch.setattr(source_keys, "PACKAGE", root)
    code_names.parsed.cache_clear()  # so that each test parses its own files
    return root


def _key(root: Path, *used: str, started: tuple[str, ...] = ()) -> dict[str, str]:
    """The key of a run of functions, each given as ``file::name`` in the package."""
    return source_hashes({f"{root}/{u}" for u in used}, {f"{root}/{s}" for s in started})


def _edit(path: Path, old: str, new: str) -> None:
    """Change one text of a file."""
    text = path.read_text()
    assert old in text
    path.write_text(text.replace(old, new))


def test_the_key_holds_what_ran_and_each_value_that_it_reads(root):
    found = _key(root, "ran.py::go", "/elsewhere/x.py::f", "gone.py::f")
    assert list(found) == sorted(found)
    named = {k for k, v in found.items() if v == FUNCTION}
    assert named == {"near.py::helper", "near.py::named"}
    assert set(found) - named == {
        "ran.py::go", "ran.py::LOCAL", "ran.py::LIMIT", "ran.py::helper", "ran.py::near",
        "ran.py::Box", "ran.py::tax", "ran.py::inner", "ran.py::renamed", "ran.py::json",
        "near.py::LIMIT", "near.py::ROOT", "near.py::TABLE", "near.py::Box", "near.py::called",
        "near.py::below", "base.py::ROOT", "sub/inner.py::Y", "lazy.py::Z", "other.py::W",
    }  # fmt: skip


@pytest.mark.parametrize(("file", "old", "new"), [
    ("ran.py", "return near.UNREAD", "return 5"),  # a function of the same file that didn't run
    ("near.py", "UNREAD = 1", "UNREAD = 2"),  # a value that only that function reads
    ("near.py", "return UNREAD\n\ndef called", "return 0\n\ndef called"),  # only in a table
    ("near.py", "return hidden()", "return 9"),  # named by the run, and never called
    ("near.py", "import ROOT", "import ROOT, FAR"),  # another name of the same import
    ("base.py", "FAR = 2", "FAR = 3"),
    ("other.py", "V = 1", "V = 2"),
    ("costs/tax.py", "LOW = 1", "LOW = 2"),  # the judge phase's own
    ("sub/deep.py", "D = 1", "D = 2"),
    ("__init__.py", "", "X = 1\n"),
])  # fmt: skip
def test_a_change_that_the_run_does_not_use_keeps_the_bundle(root, file, old, new):
    found = _key(root, "ran.py::go")
    _edit(root / file, old, new) if old else (root / file).write_text(new)
    assert stale(found) == []


@pytest.mark.parametrize(("file", "old", "new", "keys"), [
    ("ran.py", "json.dumps(1)", "json.dumps(2)", ["ran.py::go"]),
    ("ran.py", "LOCAL = 3", "LOCAL = 4", ["ran.py::LOCAL"]),
    ("ran.py", "import near, other", "import near, base", ["ran.py::renamed"]),
    ("base.py", "ROOT = 1", "ROOT = 5", ["base.py::ROOT"]),  # two imports away
    ("near.py", "return x", "return -x", ["near.py::below"]),  # a constant's call at import
    ("near.py", '{"a"', '{"c"', ["near.py::TABLE"]),
    ("near.py", "size = LIMIT", "size = 0", ["near.py::Box"]),
    ("near.py", "def helper():", "@cache\ndef helper():", ["near.py::helper"]),
    ("near.py", "def helper():", "def renamed():", ["near.py::helper"]),
    ("lazy.py", "Z = 1", "Z = 2", ["lazy.py::Z"]),
])  # fmt: skip
def test_a_change_that_the_run_uses_makes_the_bundle_stale(root, file, old, new, keys):
    found = _key(root, "ran.py::go")
    assert stale(found) == []
    _edit(root / file, old, new)
    assert stale(found) == keys


def test_a_file_that_went_makes_its_keys_stale(root):
    found = _key(root, "ran.py::go")
    (root / "base.py").unlink()
    assert stale(found) == ["base.py::ROOT"]


def test_a_function_that_ran_before_the_block_counts_when_the_run_names_it(root):
    # Such as a function whose result a cache kept, so it didn't run again in the block.
    found = _key(root, "ran.py::go", started=("near.py::helper", "near.py::hidden", "ran.py::idle"))
    assert found["near.py::helper"] != FUNCTION != found["near.py::hidden"]
    assert "ran.py::idle" not in found  # the run doesn't name it


def test_the_functions_that_prepare_a_run_are_in_its_key_when_they_ran(root):
    assert not any(k.startswith("strategies/") for k in _key(root, "ran.py::go"))
    found = _key(root, "ran.py::go", started=("strategies/__init__.py::records",))
    assert {"strategies/__init__.py::records", "strategies/__init__.py::KEPT"} <= found.keys()


def test_the_preparing_functions_are_functions_of_the_package():
    for key in source_keys.PREPARING:
        file, name = key.split(source_keys.MARK)
        module = code_names.parsed((source_keys.PACKAGE / file).read_text())
        (node,) = code_names.statements(module, name)
        assert isinstance(node, code_names.Def) and not code_names.caches(node)


STORE = """
from open_familyoffice import near, other

class Store:
    def records(self):
        return near.below(self.raw_records())

    def raw_records(self):
        return other.W

    def act(self):
        return near.UNREAD
"""
READING = ("strategies/__init__.py::records", "store/store.py::Store.records",
           "store/store.py::Store.raw_records", "store/store.py::Store.act",
           "near.py::below")  # fmt: skip


@pytest.fixture
def store(root) -> Path:
    """The fake package's store, at the real one's path."""
    path = root / "store" / "store.py"
    path.parent.mkdir()
    path.write_text(STORE)
    return path


def test_the_store_s_read_is_in_the_key_without_the_rest_of_its_class(root, store):
    found = _key(root, "ran.py::go", started=READING)
    assert {k for k in found if k.startswith("store/")} == {
        "store/store.py::Store.records", "store/store.py::Store.raw_records",
        "store/store.py::near", "store/store.py::other"}  # fmt: skip
    assert _counts(found, "near.py::below") and "other.py::W" in found
    assert "near.py::UNREAD" not in found


@pytest.mark.parametrize(("file", "old", "new", "keys"), [
    ("near.py", "return x", "return -x", ["near.py::below"]),  # a cleaner
    ("other.py", "W = 1", "W = 2", ["other.py::W"]),  # what a method that it calls reads
    ("store/store.py", "return other.W", "return 5", ["store/store.py::Store.raw_records"]),
    ("store/store.py", "def records", "def gone", ["store/store.py::Store.records"]),
    ("store/store.py", "return near.UNREAD", "return 5", []),  # a method that reads no series
    ("near.py", "UNREAD = 1", "UNREAD = 2", []),
])  # fmt: skip
def test_a_change_to_the_store_counts_only_where_it_reads(root, store, file, old, new, keys):
    found = _run(root, "def go():\n    return 1\n", *READING)
    assert stale(found) == []
    _edit(root / file, old, new)
    assert stale(found) == keys


def test_a_bundle_with_no_key_for_the_store_s_read_is_stale(root, store):
    found = _key(root, "ran.py::go", started=READING)
    old = {k: v for k, v in found.items() if not k.startswith("store/")}
    assert stale(old) == [source_keys.READ]
    del old[source_keys.RECORDS]  # such as a portfolio, whose bars come another way
    assert stale(old) == []


CLEANERS = ("cot_weeks.py::weekly", "false_bars.py::without", "late_posts.py::corrected",
            "proxy_facts.py::without", "settled_bars.py::settled",
            "share_counts.py::without")  # fmt: skip
FACTS = "data/filings/early_facts.py::without"  # the cleaner beside its fetcher (#4816)


@pytest.fixture
def copied(tmp_path, monkeypatch) -> Path:
    """A copy of the real package, whose files a test can change."""
    root = tmp_path / "open_familyoffice"
    for path in source_keys.PACKAGE.rglob("*.py"):
        out = root / path.relative_to(source_keys.PACKAGE)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(path.read_bytes())
    monkeypatch.setattr(source_keys, "PACKAGE", root)
    return root


def test_the_real_store_s_cleaners_are_in_the_key_and_its_ledgers_are_not(copied):
    started = (*source_keys.PREPARING, *(f"storage/{c}" for c in CLEANERS), FACTS)
    found = source_hashes(set(), {f"{copied}/{s}" for s in started})
    assert all(_counts(found, f"storage/{c}") for c in CLEANERS)
    assert _counts(found, FACTS)
    assert stale(found) == []
    _edit(copied / "store" / "store.py", '"orders": orders', '"placed": orders')
    assert stale(found) == []
    _edit(copied / "storage" / "false_bars.py", "source.dataset != DATASET", "False")
    assert stale(found) == ["storage/false_bars.py::without"]


def test_each_method_that_the_store_s_read_calls_on_itself_is_listed():
    # The walk doesn't follow ``self``, so a method left out here could change bars unseen.
    file, _, name = source_keys.READ.partition(source_keys.MARK)
    module = code_names.parsed((source_keys.PACKAGE / file).read_text())
    owner = name.split(".")[0]
    todo, reached = [name.split(".")[1]], set()
    while todo:
        method = todo.pop()
        reached.add(method)
        (node,) = code_names.statements(module, f"{owner}.{method}")
        used = {n.attr for n in ast.walk(node) if isinstance(n, ast.Attribute)
                and isinstance(n.value, ast.Name) and n.value.id == "self"}  # fmt: skip
        todo += used - {"root"} - reached  # the folder is data, not code
    listed = {k.split(".")[-1] for k in source_keys.PREPARING if k.startswith(f"{file}::{owner}.")}
    assert listed == reached


def test_only_the_methods_that_ran_read_names(root):
    ran = _key(root, "near.py::Box.used")
    assert {"near.py::Box", "near.py::below"} <= ran.keys() and "near.py::UNREAD" not in ran
    assert "near.py::UNREAD" in _key(root, "near.py::Box.unused")
    assert "near.py::UNREAD" in _key(root, "near.py::Box.unused.<locals>.inner")


def test_a_decorated_function_counts_although_it_never_ran(root):
    # Its result can come from a cache on disk, so what it calls counts too.
    _edit(root / "near.py", "def helper():", "@memo\ndef helper():")
    found = _key(root, "ran.py::go")
    assert found["near.py::helper"] != FUNCTION != found["near.py::hidden"]
    _edit(root / "near.py", "@memo", "@contextmanager")
    assert _key(root, "ran.py::go")["near.py::helper"] == FUNCTION


def test_a_judging_module_counts_only_when_it_ran(root):
    assert not any(k.startswith("costs/") for k in _key(root, "ran.py::go"))
    assert {"costs/tax.py::rate", "costs/tax.py::LOW"} <= _key(root, "costs/tax.py::rate").keys()


def test_a_name_that_cannot_be_followed_hashes_the_whole_file(root):
    whole = hashlib.sha256((root / "other.py").read_bytes()).hexdigest()
    (root / "ran.py").write_text("from open_familyoffice import other, near\n"
                                 "def go():\n    return read(other), near.missing\n")  # fmt: skip
    found = _key(root, "ran.py::go")
    assert found["other.py"] == whole and "near.py" not in found
    (root / "other.py").write_text("W = 1\nV = 2\n")
    assert stale(found) == ["other.py"]
    (root / "ran.py").write_text("from open_familyoffice.other import *\ndef go():\n    return W\n")
    assert "ran.py" in _key(root, "ran.py::go")
    (root / "near.py").write_text("def __getattr__(name):\n    return 1\n")
    (root / "ran.py").write_text("from open_familyoffice import near\ndef go():\n"
                                 "    return near.missing\n")  # fmt: skip
    assert "near.py" in _key(root, "ran.py::go")


def test_a_lambda_of_a_constant_hashes_its_whole_file(root):
    assert set(_key(root, "base.py::<lambda>")) == {"base.py"}
    assert _key(root, "base.py::<module>") == {}  # an import alone uses nothing


def test_a_package_that_imports_its_own_submodule_is_followed_once(root):
    (root / "sub" / "__init__.py").write_text("from open_familyoffice.sub import inner\n")
    (root / "ran.py").write_text("import open_familyoffice.sub\ndef go():\n"
                                 "    return open_familyoffice.sub.inner.Y\n")  # fmt: skip
    assert "sub/inner.py::Y" in _key(root, "ran.py::go")


def test_a_module_chosen_by_a_condition_is_read_for_its_attribute(root):
    (root / "ran.py").write_text("from open_familyoffice import base, other\nFLAG = 1\n"
                                 "def go():\n    return (base if FLAG else other).W\n")  # fmt: skip
    found = _key(root, "ran.py::go")
    assert {"ran.py::FLAG", "other.py::W"} <= found.keys()
    assert "base.py" not in found and "other.py" not in found


def test_a_name_that_a_function_binds_is_not_the_module_s(root):
    (root / "ran.py").write_text(
        "a = b = c = d = e = 1\n"
        "def go(a):\n    global d\n    b = 1\n    d = 2\n"
        "    return a, b, d, [c for c in ()], c, (lambda e: e)\n"
    )
    found = _key(root, "ran.py::go")
    assert set(found) == {"ran.py::go", "ran.py::c", "ran.py::d"}


def test_a_statement_that_changes_a_constant_counts(root):
    text = "T = {}\nU = 1\nT['a'] = 1\nT.update(b=2)\nif U:\n    T = {}\n"
    (root / "ran.py").write_text(f"{text}def go():\n    return T\n")
    found = _key(root, "ran.py::go")
    assert set(found) == {"ran.py::go", "ran.py::T", "ran.py::U"}
    for old, new in (("['a'] = 1", "['a'] = 3"), ("b=2", "b=3"), ("T = {}\ndef", "T = 0\ndef")):
        (root / "ran.py").write_text(f"{text}def go():\n    return T\n")
        assert stale(found) == []
        _edit(root / "ran.py", old, new)
        assert "ran.py::T" in stale(found)


def test_a_bundle_from_before_4233_compares_whole_files(root):
    old = {"near.py": hashlib.sha256((root / "near.py").read_bytes()).hexdigest(),
           "__init__.py": "any"}  # fmt: skip
    assert stale(old) == []  # the root file is left out (#3738)
    _edit(root / "near.py", "UNREAD = 1", "UNREAD = 2")
    assert stale(old) == ["near.py"]


def test_a_moved_file_is_compared_at_its_new_path(root):
    moved = root / "data" / "markets" / "actions.py"
    moved.parent.mkdir(parents=True)
    moved.write_text("Z = 1\nY = 1\n")
    sha = code_names.digest(code_names.parsed("Z = 1\nY = 1\n"), "Z")
    old = {"actions.py": hashlib.sha256(moved.read_bytes()).hexdigest(), "actions.py::Z": sha}
    assert stale(old) == []
    moved.write_text("Z = 1\nY = 2\n")
    assert stale(old) == ["actions.py"]


def test_the_root_init_holds_only_its_docstring_and_the_version():
    # The cache's key leaves this file out, so code here could change a simulation unseen.
    doc, version = ast.parse((source_keys.PACKAGE / source_keys.VERSIONED).read_text()).body
    assert isinstance(doc, ast.Expr) and isinstance(doc.value, ast.Constant)
    assert isinstance(version, ast.Assign) and isinstance(version.value, ast.Constant)
    assert [ast.unparse(t) for t in version.targets] == ["__version__"]


def test_each_judging_module_is_a_file_of_the_package():
    # A judging module that moved would else be hashed, and each change to it would stop a rejudge.
    assert [n for n in source_keys.JUDGING if not (source_keys.PACKAGE / n).is_file()] == []


def test_module_file_names_only_the_package_s_files(root):
    assert source_keys._module_file("open_familyoffice.sub") == root / "sub" / "__init__.py"
    assert source_keys._module_file("open_familyoffice.near") == root / "near.py"
    assert source_keys._module_file("open_familyoffice.nothing") is None
    assert source_keys._module_file("json") is None


def _run(root: Path, text: str, *started: str) -> dict[str, str]:
    """The key of ``ran.go`` with another text of its file."""
    (root / "ran.py").write_text(text)
    return _key(root, "ran.py::go", started=started)


def _counts(found: dict[str, str], key: str) -> bool:
    """Whether a key's function counts with its code, not only as a named function."""
    return found[key] != FUNCTION


def test_a_call_at_import_brings_what_it_runs_through_each_import(root):
    (root / "base.py").write_text("def last():\n    return 1\n\ndef other():\n    return 2\n")
    (root / "near.py").write_text(
        "from open_familyoffice import base\nfrom open_familyoffice.base import other\n"
        "class Maker:\n    def make(self):\n        return base.last(), other\n"
        "def helper():\n    len('')\n    return other\n")  # fmt: skip
    found = _run(root, "from open_familyoffice.near import Maker\nX = Maker().make()\n"
                       "def go():\n    return X\n")  # fmt: skip
    assert _counts(found, "base.py::last") and _counts(found, "base.py::other")
    found = _run(root, "from open_familyoffice.near import helper\nX = helper()\n"
                       "def go():\n    return X\n")  # fmt: skip
    assert _counts(found, "base.py::other")  # a name after a call, which isn't called itself
    found = _run(root, "from open_familyoffice import near\nX = near.helper()\n"
                       "def go():\n    return X\n")  # fmt: skip
    assert _counts(found, "base.py::other")
    found = _run(root, "from open_familyoffice.near import helper\nX = [helper() for _ in 'a']\n"
                       "def go():\n    return X\n")  # fmt: skip
    assert _counts(found, "base.py::other")


FOUR = "def deco(f):\n    return f\n\ndef made():\n    return 1\n\ndef only():\n    return 2\n\n"


def test_a_decorator_and_a_default_that_is_called_run_at_import(root):
    found = _run(root, f"{FOUR}@deco\ndef go(a=made(), b=only):\n    return a, b\n")
    assert _counts(found, "ran.py::deco") and _counts(found, "ran.py::made")
    assert not _counts(found, "ran.py::only")


def test_a_class_s_decorator_and_body_run_at_import(root):
    found = _run(root, f"{FOUR}@deco\nclass Kept:\n    a = made()\n    b = only\n\n"
                       "def go():\n    return Kept\n")  # fmt: skip
    assert _counts(found, "ran.py::deco") and _counts(found, "ran.py::made")
    assert not _counts(found, "ran.py::only")


def test_a_decorated_function_that_started_brings_only_what_ran(root):
    text = f"{FOUR}@deco\ndef go():\n    return only\n"
    assert not _counts(_run(root, text, "ran.py::go"), "ran.py::only")
    text = (f"{FOUR}class Kept:\n    @deco\n    def m(self):\n        return only\n\n"
            "def go():\n    return Kept\n")  # fmt: skip
    assert _counts(_run(root, text), "ran.py::only")  # it can come from a cache on disk
    assert not _counts(_run(root, text, "ran.py::Kept.m"), "ran.py::only")


def test_a_function_whose_inner_function_ran_counts_as_itself_only(root):
    text = f"{FOUR}def outer():\n    return only\n\ndef go():\n    return outer\n"
    found = _run(root, text, "ran.py::outer.<locals>.inner")
    assert _counts(found, "ran.py::outer") and not _counts(found, "ran.py::only")


def test_a_preparing_function_only_names_what_did_not_run(root):
    (root / "strategies" / "__init__.py").write_text(
        "def aside():\n    return 1\n\ndef records():\n    return aside\n"
    )
    found = _key(root, "ran.py::go", started=("strategies/__init__.py::records",))
    assert not _counts(found, "strategies/__init__.py::aside")


def test_a_name_is_followed_through_a_module_that_imports_it(root):
    (root / "near.py").write_text("from open_familyoffice.sub import inner\n")
    found = _run(root, "from open_familyoffice import near\ndef go():\n    return near.inner.Y\n")
    assert {"near.py::inner", "sub/inner.py::Y"} <= found.keys()
    assert "sub/inner.py" not in found
    found = _run(root, "from open_familyoffice.sub.inner import Y\ndef go():\n    return Y.real\n")
    assert "sub/inner.py::Y" in found
    found = _run(root, "Y = 1\ndef go():\n    return Y.real\n")
    assert "ran.py::Y" in found


def test_a_judging_module_or_the_root_as_a_value_is_left_out(root):
    found = _run(root, "import open_familyoffice\nfrom open_familyoffice.costs import tax\n"
                       "def go():\n    return tax, open_familyoffice\n")  # fmt: skip
    assert set(found) == {"ran.py::go", "ran.py::tax", "ran.py::open_familyoffice"}


def test_an_entry_with_no_function_counts_as_its_whole_file(root):
    assert set(_key(root, "other.py")) == {"other.py"}


def test_a_nested_choice_of_modules_reads_the_attribute_of_each(root):
    for name in "abcd":
        (root / f"{name}.py").write_text("W = 1\n")
    found = _run(root, "from open_familyoffice import a, b, c, d\nX = 1\ndef go():\n"
                       "    return ((a if X else b) if X else (c if X else d)).W\n")  # fmt: skip
    assert {f"{name}.py::W" for name in "abcd"} <= found.keys()


def test_each_import_inside_a_function_is_followed(root):
    found = _run(
        root,
        "def go():\n    from open_familyoffice import other\n"
        "    from open_familyoffice import lazy\n    return other.W, lazy.Z\n",
    )
    assert {"other.py::W", "lazy.py::Z"} <= found.keys()


@pytest.mark.parametrize(("text", "bound"), [
    ("import a.b", {"a": ("a", "")}),
    ("import a.b as c", {"c": ("a.b", "")}),
    ("from a.b import c, d as e", {"c": ("a.b", "c"), "e": ("a.b", "d")}),
    ("from . import a", {}),
    ("from .b import a", {}),
])  # fmt: skip
def test_alias_gives_the_module_and_the_name_that_an_import_binds(text, bound):
    assert code_names.alias(ast.parse(text).body[0]) == bound


@pytest.mark.parametrize(("text", "names"), [
    ("def f(a):\n    b = 1", {"f"}),
    ("import a, b", {"a", "b"}),
    ("a = b.c = d", {"a", "b"}),
    ("a: int = b", {"a"}),
    ("a += b", {"a"}),
    ("a.b(c)", {"a", "c"}),
    ("if a:\n    import b\n    def c(): pass\nelse:\n    d = 1", {"a", "b", "c", "d"}),
])  # fmt: skip
def test_binds_gives_each_name_that_a_statement_can_change(text, names):
    assert code_names.binds(ast.parse(text).body[0]) == names


@pytest.mark.parametrize(("line", "kept"), [
    ("", False), ("@property", False), ("@contextlib.contextmanager", False),
    ("@a.b.setter", False), ("@contextmanager()", False), ("@functools.cache", True),
    ("@functools.lru_cache(maxsize=1)", True), ("@property\n@memo", True),
])  # fmt: skip
def test_caches_names_a_decorator_that_can_keep_a_result(line, kept):
    assert code_names.caches(ast.parse(f"{line}\ndef f(): pass").body[0]) is kept


def test_digest_hashes_the_exact_text_of_each_statement_of_a_name():
    text = "import x as a, y\na = (1,\n     2)\nb = 1\n@deco\ndef f():\n    pass\n"
    module = code_names.parsed(text)

    def sha(part: str) -> str:
        return hashlib.sha256(part.encode()).hexdigest()

    assert code_names.digest(module, "a") == sha("import ('x', '')\na = (1,\n     2)\n")
    assert code_names.digest(module, "f") == sha("@deco\ndef f():\n    pass\n")
    assert code_names.digest(module, "gone") is None


def test_digest_hashes_a_method_alone():
    text = ("class A:\n    x = 1\n    @p\n    def f(self): pass\n    def g(self): pass\n\n"
            "def h(): pass\n")  # fmt: skip
    module = code_names.parsed(text)
    own = hashlib.sha256(b"    @p\n    def f(self): pass\n").hexdigest()
    assert code_names.digest(module, "A.f") == own
    for name in ("A.x", "A.gone", "h.f", "gone.f"):  # not a method of a class
        assert code_names.digest(module, name) is None


def test_an_attribute_of_a_value_still_brings_what_made_the_value(root):
    found = _run(root, "Z = 1\nY = Z\ndef go():\n    return Y.real\n")
    assert set(found) == {"ran.py::go", "ran.py::Y", "ran.py::Z"}


def test_a_call_that_the_run_never_reached_counts_as_a_name_only(root):
    found = _run(root, f"{FOUR}def go():\n    if False:\n        only()\n")
    assert not _counts(found, "ran.py::only")


def test_an_import_inside_code_that_runs_at_import_is_followed_the_same_way(root):
    (root / "base.py").write_text("def other():\n    return 2\n")
    found = _run(root, "def make():\n    from open_familyoffice.base import other\n"
                       "    return other\nX = make()\ndef go():\n    return X\n")  # fmt: skip
    assert _counts(found, "base.py::other")


FUND_TABLE = """
from open_familyoffice.base import ROOT

class Fund:
    def __init__(self, x=0):
        self.x = x

FUNDS: dict = {
    "SPY": Fund(ROOT),
    "TLT": Fund(2),
}

def marks(closes):
    return [disposal_days(a) for a in closes if a in FUNDS]

def disposal_days(asset):
    return FUNDS[asset].x

def total():
    return sum(f.x for f in FUNDS.values())
"""
TABLE = "offshore_funds/__init__.py::FUNDS"
MARKS = "offshore_funds/__init__.py::marks"


@pytest.fixture
def funds(root) -> Path:
    """The fake package's table of funds, at the real one's path."""
    path = root / "offshore_funds" / "__init__.py"
    path.parent.mkdir()
    path.write_text(FUND_TABLE)
    return path


def _traded(root: Path, assets: set[str] | None, *used: str) -> dict[str, str]:
    """The key of a run of ``marks`` and of ``used`` that traded some assets."""
    ran = {f"{root}/{u}" for u in (MARKS, *used)}
    return source_hashes(ran, set(), assets)


@pytest.mark.parametrize(("old", "new", "changed"), [
    ('"TLT": Fund(2),', '"TLT": Fund(2),\n    "IHE": Fund(3),', []),  # a fund is onboarded
    ('"TLT": Fund(2)', '"TLT": Fund(5)', []),  # a fund that the run doesn't trade
    ('"SPY": Fund(ROOT)', '"SPY": Fund( ROOT )', []),  # only its layout
    ('"SPY": Fund(ROOT)', '"SPY": Fund(9)', [f"{TABLE}[SPY]"]),
    ('    "SPY": Fund(ROOT),\n', "", [f"{TABLE}[SPY]"]),
    ('"TLT": Fund(2),', '"TLT": Fund(2),\n    "NEW": Fund(3),', [f"{TABLE}[NEW]"]),
    ('"TLT": Fund(2),', "**{},", [f"{TABLE}[NEW]", f"{TABLE}[SPY]"]),  # it can't be read now
    ("self.x = x", "self.x = -x", ["offshore_funds/__init__.py::Fund"]),
])  # fmt: skip
def test_only_a_traded_fund_s_entry_makes_the_bundle_stale(root, funds, old, new, changed):
    found = _traded(root, {"SPY", "NEW"})
    assert TABLE not in found and found[f"{TABLE}[NEW]"] == code_names.ABSENT
    assert f"{TABLE}[TLT]" not in found and stale(found) == []
    _edit(funds, old, new)
    assert stale(found) == changed


def test_an_asset_s_name_can_hold_a_bracket(root, funds):
    _edit(funds, '"SPY"', '"S[1]"')
    found = _traded(root, {"S[1]"})
    assert found[f"{TABLE}[S[1]]"] != code_names.ABSENT and stale(found) == []


def test_a_value_that_a_fund_s_entry_reads_still_counts(root, funds):
    found = _traded(root, {"SPY"})
    _edit(root / "base.py", "ROOT = 1", "ROOT = 5")
    assert stale(found) == ["base.py::ROOT"]


def test_the_whole_table_counts_when_its_entries_are_not_enough(root, funds):
    whole = code_names.digest(code_names.parsed(FUND_TABLE), "FUNDS")
    ran = "offshore_funds/__init__.py::total"
    for found in (_traded(root, None), _traded(root, set()), _traded(root, {"SPY"}, ran)):
        assert found[TABLE] == whole and not any(k.startswith(f"{TABLE}[") for k in found)
    # Code of another file reads the table, so no function of its own file ran.
    (root / "other.py").write_text("from open_familyoffice.offshore_funds import FUNDS\n"
                                   "def every():\n    return list(FUNDS)\n")  # fmt: skip
    found = source_hashes({f"{root}/other.py::every"}, set(), {"SPY"})
    assert found[TABLE] == whole and f"{TABLE}[SPY]" not in found
    funds.write_text(FUND_TABLE + '\nFUNDS["GLD"] = Fund(1)\n')
    found = _traded(root, {"SPY"})
    assert TABLE in found and f"{TABLE}[SPY]" not in found


def test_a_table_outside_the_list_is_hashed_whole(root):
    found = source_hashes({f"{root}/ran.py::go"}, set(), {"a"})
    assert "near.py::TABLE" in found and "near.py::TABLE[a]" not in found


def test_table_entry_takes_the_last_value_of_a_key_and_gives_none_for_no_plain_dict():
    module = code_names.parsed('A = {"x": 1, "x": 2}\nB = {"x": 2}\nC = dict(x=2)\ndef d(): ...\n')
    assert code_names.table_entry(module, "A", "x") == code_names.table_entry(module, "B", "x")
    assert code_names.table_entry(module, "B", "x") == hashlib.sha256(b"2").hexdigest()
    assert code_names.table_entry(module, "B", "y") == code_names.ABSENT
    assert [code_names.table_entry(module, n, "x") for n in ("C", "d", "gone")] == [None] * 3


def test_each_table_and_its_readers_are_real():
    for key, readers in source_keys.TABLES.items():
        file, name = key.split(source_keys.MARK)
        module = code_names.parsed((source_keys.PACKAGE / file).read_text())
        assert code_names.table_entry(module, name, "SPY") not in (None, code_names.ABSENT)
        assert all(code_names.plain_function(module, r) for r in readers)


def test_no_other_file_of_the_package_reads_a_table():
    for key in source_keys.TABLES:
        file, name = key.split(source_keys.MARK)
        module = file.removesuffix("/__init__.py").removesuffix(".py").replace("/", ".")
        reads = re.compile(rf"\b{module.split('.')[-1]}(\.{name}\b| import .*\b{name}\b)")
        assert reads.search(f"from open_familyoffice.{module} import Fund, {name}")
        found = [p for p in source_keys.PACKAGE.rglob("*.py")
                 if p != source_keys.PACKAGE / file and reads.search(p.read_text())]  # fmt: skip
        assert found == []
