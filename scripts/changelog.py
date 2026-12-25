"""Changelog fragments: one file per change in changelog.d/, gathered at each release.

Every pull request used to add its entry at the top of CHANGELOG.md's Unreleased
section. So each merge made every other open pull request conflict. Now a change adds
its own file, ``changelog.d/<name>.<type>.md``. The name is the issue number, or any
short slug. The type is one of the Keep a Changelog headings in lower case: added,
changed, deprecated, removed, fixed or security. The file holds one or more bullets, in
the form CHANGELOG.md uses.

    python3 scripts/changelog.py check
    python3 scripts/changelog.py next
    python3 scripts/changelog.py collect 0.0.20 2026-11-14 "Ships with protocol version **0.8**."

``check`` runs in ``make lint``. It fails on a badly named or empty fragment, and on an
entry in CHANGELOG.md's Unreleased section, which must stay empty. ``next`` proposes
the next version under Semantic Versioning, with its reasons (:func:`bump`). ``collect`` is
the release step. It writes the version's section from the fragments, then deletes them.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(Path(__file__).parent))
from repo_config import breaking, package  # noqa: E402  (a script beside this one)

CHANGELOG = ROOT / "CHANGELOG.md"
FRAGMENTS = ROOT / "changelog.d"
# Keep a Changelog's headings, in the order a version section lists them.
TYPES = ("added", "changed", "deprecated", "removed", "fixed", "security")
NAME = re.compile(rf"^[\w-]+\.({'|'.join(TYPES)})\.md$")
UNRELEASED = "## [Unreleased]\n"


def fragments(folder: Path = FRAGMENTS) -> list[Path]:
    """Every fragment file, sorted by name. README.md explains the folder and is skipped."""
    return sorted(p for p in folder.glob("*.md") if p.name != "README.md")


def problems(changelog: Path = CHANGELOG, folder: Path = FRAGMENTS) -> list[str]:
    """What ``check`` reports: bad fragment names, empty fragments, Unreleased entries."""
    out = []
    for path in fragments(folder):
        if not NAME.match(path.name):
            out.append(f"{path.name}: name it <issue or slug>.<{'|'.join(TYPES)}>.md")
        elif not path.read_text().lstrip().startswith("- "):
            out.append(f"{path.name}: start it with a '- ' bullet")
    text = changelog.read_text()
    start = text.index(UNRELEASED) + len(UNRELEASED)
    end = text.find("\n## [", start)
    if text[start : end if end >= 0 else None].strip():
        out.append(
            "CHANGELOG.md: the Unreleased section must be empty. "
            "Put the entry in changelog.d/ instead (scripts/changelog.py)."
        )
    return out


# An inline link or image target, ``](target)``, or a reference definition, ``[x]: target``.
LINK = re.compile(r"(\]\(|^\s*\[[^\]]+\]:\s+)([^)\s]+)", re.MULTILINE)
# A target that does not name a file relative to the fragment: a URL, an absolute path, an anchor.
NOT_RELATIVE = re.compile(r"^([a-zA-Z][a-zA-Z0-9+.-]*:|/|#)")


def relink(text: str, source: Path, target: Path) -> str:
    """``text`` with each relative link moved from the folder ``source`` to the folder ``target``.

    A fragment links relative to ``changelog.d/``, but its text goes into CHANGELOG.md, one
    folder up (#2607). A ``#anchor`` or ``?query`` after the path is kept. A URL, an absolute
    path or a bare anchor is not changed.

    Args:
        text: The fragment's Markdown.
        source: The folder that the links in ``text`` are relative to.
        target: The folder that the links must be relative to.

    Returns:
        ``text`` with its relative links rewritten.
    """

    def move(match: re.Match) -> str:
        """The matched link with its target rewritten, or unchanged when it is not relative.

        Args:
            match: A :data:`LINK` match: the opening in group 1, the target in group 2.

        Returns:
            The text to put in place of the match.
        """
        link = match.group(2)
        if NOT_RELATIVE.match(link):
            return match.group(0)
        path, tail = re.match(r"([^#?]*)(.*)", link).groups()
        moved = Path(os.path.relpath(source / path, target)).as_posix()
        return match.group(1) + moved + tail

    return LINK.sub(move, text)


def section(version: str, date: str, intro: str, folder: Path = FRAGMENTS,
            into: Path = ROOT) -> str:  # fmt: skip
    """The version's CHANGELOG section from the fragments, links relative to ``into``."""
    by_type: dict[str, list[str]] = {t: [] for t in TYPES}
    for path in fragments(folder):
        text = relink(path.read_text().strip(), folder, into)
        by_type[path.name.split(".")[-2]].append(text)
    parts = [f"## [{version}] - {date}", ""]
    if intro:
        parts += [intro, ""]
    for kind in TYPES:
        if by_type[kind]:
            parts += [f"### {kind.capitalize()}", "", *by_type[kind], ""]
    return "\n".join(parts) + "\n"


def collect(version: str, date: str, intro: str = "", changelog: Path = CHANGELOG,
            folder: Path = FRAGMENTS) -> int:  # fmt: skip
    """Write the version's section under Unreleased, delete the fragments, return their count."""
    found = fragments(folder)
    text = changelog.read_text()
    at = text.index(UNRELEASED) + len(UNRELEASED)
    rest = text[at:].lstrip("\n")
    new = section(version, date, intro, folder, changelog.parent)
    changelog.write_text(text[:at] + "\n" + new + rest)  # one blank line before ``rest`` (MD012)
    for path in found:
        path.unlink()
    return len(found)


# A fragment bullet that starts with this marks a change to the record schema, CLI or API.
BREAKING = "**Breaking.**"


def bump(current: str, kinds: list[str], breaking: bool) -> tuple[str, list[str]]:
    """The next version after ``current``, and the reasons for it (Semantic Versioning, #3173).

    ``kinds`` are the types of the waiting fragments. ``breaking`` is True for a change that
    breaks the record schema, the CLI, the Python API or the protocol. While the major number
    is 0, a breaking change bumps the minor number and anything else the patch. From 1.0, a
    breaking change bumps the major number, an ``added`` fragment the minor, and anything
    else the patch.
    """
    major, minor, patch = (int(part) for part in current.split("."))
    breaking = breaking or "removed" in kinds
    if breaking and major == 0:
        return f"0.{minor + 1}.0", ["a breaking change, and the version is 0.x: bump the minor"]
    if breaking:
        return f"{major + 1}.0.0", ["a breaking change: bump the major"]
    if major > 0 and "added" in kinds:
        return f"{major}.{minor + 1}.0", ["new features and no breaking change: bump the minor"]
    return f"{major}.{minor}.{patch + 1}", ["no breaking change: bump the patch"]


def _values(text: str, marker: str) -> set[str]:
    """What follows ``marker`` on each line that starts with it, without a comment.

    Args:
        text: Lines of code.
        marker: The start of the line, such as ``PROTOCOL_VERSION =``.

    Returns:
        The values, such as ``{"15"}``.
    """
    return {line.removeprefix(marker).split("#")[0].strip()
            for line in text.splitlines() if line.startswith(marker)}  # fmt: skip


def marker_changed(since: str, root: Path = ROOT) -> str | None:
    """The marker's name when its value changed between the tag ``since`` and the working tree.

    The project names the file and the marker in ``[tool.labinacan.breaking]``
    (``scripts/repo_config.py``). The file can have moved to another folder since the tag, which
    changes no value (#4209). So the old value comes from each file of its name at the tag.

    Args:
        since: The tag to compare with.
        root: The repository's root.

    Returns:
        The marker without its `` =``, or None when its value didn't change or there is none.
    """
    signal = breaking(root)
    if signal is None:
        return None
    path, marker = signal
    # git grep exits 1 when nothing matches, which is no error here.
    found = subprocess.run(
        ["git", "grep", "-hF", "-e", marker, since, "--", f":(glob)**/{Path(path).name}"],
        capture_output=True, text=True, cwd=root,
    )  # fmt: skip
    if found.returncode > 1:
        raise RuntimeError(f"git grep at {since}: {found.stderr.strip()}")
    now = _values((root / path).read_text(encoding="utf-8"), marker)
    return None if now and now <= _values(found.stdout, marker) else marker.rstrip(" =")


def propose(current: str, since: str, folder: Path = FRAGMENTS) -> tuple[str, list[str]]:
    """The next version and its reasons, from the fragments and the protocol since ``since``."""
    paths = fragments(folder)
    kinds = [NAME.match(path.name).group(1) for path in paths]
    marked = [p.name for p in paths if any(
        line.lstrip("- ").startswith(BREAKING) for line in p.read_text().splitlines())]  # fmt: skip
    changed = marker_changed(since)
    version, reasons = bump(current, kinds, bool(marked) or bool(changed))
    if changed:
        reasons.append(f"{changed} changed since {since}")
    if marked:
        reasons.append(f"marked {BREAKING}: {', '.join(marked)}")
    if "removed" in kinds:
        reasons.append("a removed fragment")
    return version, reasons


def main() -> None:
    """``check``, ``next``, or ``collect <version> <date> [intro]``."""
    args = sys.argv[1:]
    if args[:1] == ["check"]:
        found = problems()
        for problem in found:
            print(f"changelog: {problem}", file=sys.stderr)
        sys.exit(1 if found else 0)
    if args[:1] == ["next"]:
        init = (ROOT / package(ROOT) / "__init__.py").read_text(encoding="utf-8")
        current = re.search(r'__version__ = "([^"]+)"', init).group(1)
        since = subprocess.run(["git", "describe", "--tags", "--abbrev=0"], capture_output=True,
                               text=True, check=True, cwd=ROOT).stdout.strip()  # fmt: skip
        version, reasons = propose(current, since)
        print(f"{version} ({'; '.join(reasons)})")
        return
    if args[:1] == ["collect"] and len(args) in (3, 4):
        count = collect(args[1], args[2], args[3] if len(args) == 4 else "")
        print(f"Collected {count} fragments into CHANGELOG.md [{args[1]}]")
        return
    sys.exit("usage: changelog.py check | next | collect <version> <YYYY-MM-DD> [intro]")


if __name__ == "__main__":
    main()
