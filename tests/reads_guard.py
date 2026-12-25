"""Fails a test that reads a tracked file which its test file doesn't declare (#3131).

``make test BASE=origin/main`` and CI run only the test files that a change can affect
(``scripts/affected_tests.py``). For data, such as the registry or a paper, they trust the
``# Reads data:`` lines of each test file. This guard makes the lines complete. An audit hook
sees each file that a test opens and each folder that it lists. It also sees each path that a
test gives to a subprocess. It doesn't see what a subprocess then reads.

It skips a list of a package's folder. The package finds its own modules by one, and the import
graph has those modules.

A read counts for the whole test file, also a read at collection, such as the parameters of a
test. A list of a folder is covered when a declared path is inside the folder, because each
folder below it gives its own event.
"""

import os
import subprocess
import sys
from collections import defaultdict
from importlib import util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = util.spec_from_file_location("affected_tests", ROOT / "scripts" / "affected_tests.py")
affected = util.module_from_spec(_spec)
sys.modules[_spec.name] = affected  # a dataclass looks its module up
_spec.loader.exec_module(affected)

# Python's own reads of source: an import, a traceback, and pytest's rewrite of asserts. A search
# for installed packages lists each folder of sys.path, but only when the folder has changed.
SOURCE_READERS = (
    "<frozen importlib",
    "<frozen zipimport",
    "importlib/metadata",
    "linecache.py",
    "_pytest/assertion",
)


class Guard:
    """The tracked files and folders that each test file reads."""

    def __init__(self, root: Path = ROOT):
        """List the tracked files of ``root``. With none, as in mutmut's copy, it sees no read."""
        run = subprocess.run(
            ["git", "-c", "core.quotepath=off", "ls-files"],
            cwd=root,
            capture_output=True,
            text=True,
        )
        self.prefix = f"{root}{os.sep}"
        self.files = {f for f in run.stdout.splitlines() if not affected.is_full_run(f)}
        self.folders = {str(p) for f in self.files for p in Path(f).parents} - {"."}
        code = affected.packages(root) if self.files else ()
        self.listed = {f for f in self.folders if f.split("/")[0] not in code}
        self.groups = affected.read_groups(root) if self.files else {}
        self.reads: dict[str, set[str]] = defaultdict(set)
        self.current: str | None = None  # the test file that runs now
        self._noted: tuple[str | None, set[str]] = (None, set())  # a file, and paths it read

    def start(self, test: str) -> None:
        """Note the reads of ``test`` from now on, until ``current`` is set to None."""
        self.current = test
        if self._noted[0] != test:
            self._noted = (test, set())

    def hook(self, event: str, args: tuple) -> None:
        """Note a read of the current test file. This is an audit hook, so it must be fast."""
        if self.current is None:
            return
        if event == "open":
            # A test can open one file a thousand times, so a path that it read costs one lookup.
            if not (isinstance(args[0], str) and args[0] in self._noted[1]):
                self._note(args[0], self.files)
        elif event in ("os.listdir", "os.scandir"):
            self._note("." if args[0] is None else args[0], self.listed)
        elif event == "subprocess.Popen":
            words = args[1] if isinstance(args[1], (list, tuple)) else [args[1]]
            cwd = args[2] or "."
            for word in words:
                if isinstance(word, (str, bytes, os.PathLike)):
                    path = os.path.join(os.fsdecode(cwd), os.fsdecode(word))
                    if not path.endswith((".py", ".sh")):  # the graph has a script by its name
                        self._note(path, self.files | self.folders)

    def _note(self, path: object, among: set[str]) -> None:
        """Keep ``path`` when it is one of ``among`` and the test itself reads it."""
        if not isinstance(path, (str, bytes, os.PathLike)):
            return  # a file that is already open
        given = os.fsdecode(path)
        full = os.path.abspath(given)
        if not full.startswith(self.prefix):
            return
        name = full[len(self.prefix) :]
        if name in among and name != self.current and not self._code(name):
            self.reads[self.current].add(name)
            if given == full:  # a relative path can mean another file after a chdir
                self._noted[1].add(given)

    def _code(self, name: str) -> bool:
        """Whether this is Python's own read of a module, which the import graph covers."""
        frame = sys._getframe(3)
        for _ in range(12):
            if frame is None:
                return False
            if any(reader in frame.f_code.co_filename for reader in SOURCE_READERS):
                return name.endswith(".py") or name in self.folders
            frame = frame.f_back
        return False

    def undeclared(self, test: str) -> list[str]:
        """The paths that ``test`` read and doesn't declare, sorted."""
        if not self.reads[test]:
            return []
        text = Path(self.prefix, test).read_text(encoding="utf-8")
        declared = affected.declared(text, self.groups)
        return sorted(
            name
            for name in self.reads[test]
            if not affected.covers(declared, name)
            and not (name in self.folders and any(d.startswith(f"{name}/") for d in declared))
        )

    def check(self, test: str) -> None:
        """Raise ``AssertionError`` when ``test`` read something that it doesn't declare."""
        if missing := self.undeclared(test):
            shown = ", ".join(missing[:5]) + (", ..." if len(missing) > 5 else "")
            raise AssertionError(
                f"{test} reads {shown}. Declare it in a '# Reads data:' line of that file, so that "
                "a change to it selects this test (scripts/affected_tests.py). These names stand "
                f"for groups of paths: {', '.join(self.groups)} ([tool.labinacan.reads])"
            )
