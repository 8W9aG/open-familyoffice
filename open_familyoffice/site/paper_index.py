"""Build ``papers/README.md`` from each paper's metadata file (#1087).

Each paper folder ``papers/<slug>/`` holds ``README.md`` and ``paper.yml`` (or ``CITATION.cff``).
Two paper pull requests never edit a shared index. The site build writes ``papers/README.md``
from those files, and ``make project-lint`` checks them on every pull request.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from open_familyoffice.storage import yaml_text

PAPERS = Path("papers")
INDEX = "README.md"
META = "paper.yml"
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
HEADER = (
    "# Papers\n\n"
    "Each folder holds one paper. `README.md` is the paper and `results.jsonl` is its"
    " recorded output. The site's Research section publishes the papers listed here,"
    " newest first, by the date before each one: the day it was first published."
    " The `write-paper` skill describes how to write one."
)


@dataclass(frozen=True)
class Entry:
    """One paper's line in ``papers/README.md``.

    Attributes:
        slug: The paper's folder name under ``papers/``.
        date: The release date (``YYYY-MM-DD``) from ``date-released``.
        title: The paper's title from its metadata file.
    """

    slug: str
    date: str
    title: str


def _parse_entry(folder: Path, meta_name: str) -> tuple[Entry | None, list[str]]:
    """Read and validate one paper folder's metadata file.

    Args:
        folder: A paper folder containing ``README.md``.
        meta_name: Metadata file name (``paper.yml`` or ``CITATION.cff``).

    Returns:
        ``(Entry, [])`` when valid, or ``(None, problems)`` when invalid.
    """
    path = folder / meta_name
    slug = folder.name
    if not path.is_file():
        return None, [f"{slug}: missing {meta_name} (run scripts/papers.py new)"]
    raw = yaml_text.parse(path.read_text(encoding="utf-8"))  # pragma: no mutate
    if not isinstance(raw, dict):
        return None, [f"{slug}: {meta_name} must be a YAML mapping"]
    problems: list[str] = []
    date_text = str(raw.get("date-released")).strip()
    if not DATE.fullmatch(date_text):
        problems.append(f"{slug}: {meta_name} date-released must be YYYY-MM-DD")
    title_val = raw.get("title")
    title_text = title_val.strip() if isinstance(title_val, str) else ""
    if not title_text or "\n" in title_text:
        problems.append(f"{slug}: {meta_name} title must be a non-empty single-line string")
    if problems:
        return None, problems
    return Entry(slug, date_text, title_text), []


def load_entries(folder: Path = PAPERS, meta_name: str = META) -> list[Entry]:
    """Load every paper entry from ``folder``, newest first by date then slug ascending.

    Args:
        folder: The papers folder.
        meta_name: Metadata file name inside each paper folder.

    Returns:
        Ordered list of valid paper entries.

    Raises:
        ValueError: When any paper folder has missing or invalid metadata.
    """
    entries: list[Entry] = []
    problems: list[str] = []
    for readme in sorted(folder.glob("*/README.md")):
        entry, errs = _parse_entry(readme.parent, meta_name)
        if entry is None:
            problems.extend(errs)
        else:
            entries.append(entry)
    if problems:
        raise ValueError("\n".join(problems))
    # Sort by slug ascending first, then stable-sort by date descending (newest first).
    by_slug = sorted(entries, key=lambda e: e.slug)
    return sorted(by_slug, key=lambda e: e.date, reverse=True)


def check_index(folder: Path = PAPERS, meta_name: str = META) -> list[str]:
    """Check every paper folder under ``folder`` for valid index metadata.

    Args:
        folder: The papers folder.
        meta_name: Metadata file name inside each paper folder.

    Returns:
        List of error messages, empty when every paper is valid.
    """
    problems: list[str] = []
    for readme in sorted(folder.glob("*/README.md")):
        _, errs = _parse_entry(readme.parent, meta_name)
        problems.extend(errs)
    return problems


def render_index(entries: Sequence[Entry]) -> str:
    """Render ``papers/README.md`` from ordered ``entries``.

    Args:
        entries: Paper entries, newest first.

    Returns:
        The complete Markdown text of ``papers/README.md``.
    """
    lines = [f"- {e.date}: [{e.title}]({e.slug}/README.md)" for e in entries]
    if not lines:
        return HEADER + "\n"
    return HEADER + "\n\n" + "\n".join(lines) + "\n"


def write_index(folder: Path = PAPERS, meta_name: str = META) -> Path:
    """Build and write ``folder / README.md`` from each paper's metadata file.

    Args:
        folder: The papers folder.
        meta_name: Metadata file name inside each paper folder.

    Returns:
        The written index path.
    """
    out = folder / INDEX
    text = render_index(load_entries(folder, meta_name))
    out.write_text(text, encoding="utf-8")  # pragma: no mutate, equivalent: UTF-8 is default
    return out


def main(argv: Sequence[str] | None = None) -> int:
    """Check paper index metadata or write ``papers/README.md``.

    Args:
        argv: Command-line arguments, or None for ``sys.argv[1:]``.

    Returns:
        0 on success, 1 when metadata checks fail.
    """
    parser = argparse.ArgumentParser(description="Build papers/README.md from paper metadata.")
    parser.add_argument("--check", action="store_true", help="Validate metadata without writing.")
    parser.add_argument("--folder", type=Path, default=PAPERS)
    parser.add_argument("--meta", default=META)
    args = parser.parse_args(list(argv) if argv is not None else None)
    problems = check_index(args.folder, args.meta)
    if problems:
        for problem in problems:
            print(problem, file=sys.stderr)
        return 1
    if not args.check:
        write_index(args.folder, args.meta)
    return 0


if __name__ == "__main__":
    sys.exit(main())
