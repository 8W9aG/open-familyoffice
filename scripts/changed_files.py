"""The files that a branch changes, for the changed-files mode of `make lint BASE=<ref>` (#3340).

A check that reads one file at a time can find a new problem only in a file that changed. So
with a base, such a check reads only the changed files, and the lint takes seconds, not
minutes. The changed files are those of ``git diff <base>...HEAD``, plus the uncommitted and
the untracked files.

The full run is the safe answer. It is given (as ``None``) when the base does not resolve.
It is also given when the branch changes a file that sets what a check finds (:data:`CONFIG`).
The checks that need the whole repository, such as the link check and the baselines, always
read every file.

Run as a script, it prints the changed files among the given paths, one a line. The Make
targets that call a tool use it (``labinacan.mk``). For the full run, it prints the paths as
given.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from collections.abc import Iterable
from fnmatch import fnmatch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# A change to one of these can change a check's findings in a file that did not change, so
# it gives the full run.
CONFIG = (
    "pyproject.toml",
    "Makefile",
    "labinacan.mk",
    ".pymarkdown.yml",
    ".vale.ini",
    ".vale/*",
    ".github/workflows/labinacan-ci.yml",
    "scripts/changed_files.py",
    "scripts/repo_config.py",
    "scripts/check_*.py",
    "scripts/ste_prose.py",
    ".claude/skills/asd-ste100/*",
)


def _git(root: Path, *args: str) -> list[str] | None:
    """The lines that ``git <args>`` prints in ``root``.

    Args:
        root: The repository's root.
        *args: The arguments of the git command.

    Returns:
        The lines, or ``None`` when git fails, as for a base that does not resolve.
    """
    result = subprocess.run(["git", *args], capture_output=True, text=True, cwd=root)
    if result.returncode != 0:
        return None
    return [line for line in result.stdout.splitlines() if line]


def names(base: str, root: Path = ROOT) -> set[str] | None:
    """The files that the branch changes against ``base``, committed or not.

    Args:
        base: The git reference to compare with, such as ``origin/main``.
        root: The repository's root.

    Returns:
        The files, relative to ``root``, or ``None`` when the base does not resolve. A deleted
        file is in the set, and so are both the old and the new path of a moved one.
    """
    diff = ("-c", "core.quotepath=off", "diff", "--name-only", "--no-renames")
    committed = _git(root, *diff, f"{base}...HEAD")
    if committed is None:
        return None
    uncommitted = _git(root, *diff, "HEAD") or []
    new = ("-c", "core.quotepath=off", "ls-files", "--others", "--exclude-standard")
    return {*committed, *uncommitted, *(_git(root, *new) or [])}


def changed(base: str | None, root: Path = ROOT) -> set[str] | None:
    """The files that the branch changes against ``base``, or ``None`` for the full run.

    Args:
        base: The git reference to compare with, such as ``origin/main``. ``None`` or an
            empty string asks for the full run.
        root: The repository's root.

    Returns:
        The changed files, relative to ``root``. A deleted file is in the set, so a caller
        must skip a file that is not there. ``None`` when there is no base, when the base
        does not resolve, or when a file of :data:`CONFIG` changed.
    """
    if not base:
        return None
    found = names(base, root)
    if found is None:
        print(f"changed_files: {base} does not resolve, so every file is checked", file=sys.stderr)
        return None
    config = sorted(n for n in found if any(fnmatch(n, p) for p in CONFIG))
    if config:
        print(f"changed_files: {config[0]} changed, so every file is checked", file=sys.stderr)
        return None
    return found


def select(
    paths: Iterable[str],
    among: set[str],
    *,
    suffixes: tuple[str, ...] = (),
    exclude: tuple[str, ...] = (),
    root: Path = ROOT,
) -> list[str]:
    """The files of ``among`` that are one of ``paths`` or are in one of them, sorted.

    Args:
        paths: Files and folders, relative to the root.
        among: The changed files, from :func:`changed`.
        suffixes: Keep only the files that end with one of these. Empty keeps every file.
        exclude: Drop the files that match one of these ``fnmatch`` patterns.
        root: The repository's root.

    Returns:
        The files that are there, relative to the root.
    """
    folders = tuple(f"{p.rstrip('/')}/" for p in paths)
    files = set(paths)
    return sorted(
        n
        for n in among
        if (n in files or n.startswith(folders))
        and (not suffixes or n.endswith(suffixes))
        and not any(fnmatch(n, p) for p in exclude)
        and (root / n).is_file()
    )


def main(argv: list[str] | None = None) -> int:
    """Print the changed files among the given paths, or the paths for the full run.

    Args:
        argv: The command line, without the program's name.

    Returns:
        The exit code, 0.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", help="the git reference to compare with, such as origin/main")
    parser.add_argument("--suffix", action="append", default=[], help="keep only these endings")
    parser.add_argument("--exclude", action="append", default=[], help="drop these patterns")
    parser.add_argument("paths", nargs="*", help="files and folders, relative to the root")
    args = parser.parse_args(argv)
    found = changed(args.base)
    if found is None:
        out = args.paths
    else:
        out = select(args.paths, found, suffixes=tuple(args.suffix), exclude=tuple(args.exclude))
    for name in out:
        print(name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
