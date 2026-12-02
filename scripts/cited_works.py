"""Every work that a paper cites has a review page, or waits for one (issue #5346, #1087).

A reference in a paper's *References* that carries an arXiv ID, a DOI or an ACL Anthology
ID names a work. That work needs a page in ``docs/literature/`` whose Citation gives the
same identifier. A work with no page yet gets its own ``*.txt`` file in :data:`AWAITING`
(named by :func:`filename`). Paper and review pull requests then never conflict (#1087).
The file gives the identifier and the open ``area: literature`` issue that will write its page::

    2304.01373 #5331

``tests/test_papers.py`` fails on a cited work that has neither. It also fails on a file in
:data:`AWAITING` whose work now has a page, or that no paper cites any more. So the folder
only shrinks. The ``literature-review`` skill deletes the file when it writes the page.

    uv run python scripts/cited_works.py   # the cited works with no page, and their issues
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAPERS = ROOT / "papers"
LITERATURE = ROOT / "docs" / "literature"
AWAITING = PAPERS / "awaiting_review"
CITATION_CHARS = 4000  # how far into a review page its Citation reaches
IDENTIFIER = re.compile(
    r"arXiv:(\d{4}\.\d{4,5})"
    r"|arxiv\.org/(?:abs|pdf|html)/(\d{4}\.\d{4,5})"
    r"|doi\.org/(10\.[^\s)\]]+)"
    r"|aclanthology\.org/([\w.-]+?)/?[\s)\]]",
    re.IGNORECASE,
)


def filename(work: str) -> str:
    """Safe filename inside :data:`AWAITING` for one work identifier (#1087).

    Args:
        work: An arXiv ID, DOI or ACL Anthology ID.

    Returns:
        A lowercase ``*.txt`` filename.
    """
    return re.sub(r"[^a-z0-9._-]+", "_", work.lower()).strip("_") + ".txt"


def identifiers(text: str) -> list[str]:
    """The arXiv IDs, DOIs and ACL Anthology IDs in ``text``, lower case, in order.

    Args:
        text: Any Markdown.
    """
    found = []
    for match in IDENTIFIER.finditer(text + " "):
        value = next(group for group in match.groups() if group).lower().rstrip(".")
        if value not in found:
            found.append(value)
    return found


def cited_works(papers: Path = PAPERS) -> dict[str, list[str]]:
    """For each paper, the first identifier of each reference that has one.

    Args:
        papers: The papers folder.
    """
    out = {}
    for readme in sorted(papers.glob("*/README.md")):
        parts = readme.read_text(encoding="utf-8").split("\n## References\n", 1)
        if len(parts) < 2:
            continue
        section = parts[1].split("\n## ", 1)[0]
        works = [identifiers(line) for line in section.splitlines() if line.startswith("- ")]
        out[readme.parent.name] = [ids[0] for ids in works if ids]
    return out


def reviewed(literature: Path = LITERATURE) -> set[str]:
    """The identifiers that the review pages' Citations give.

    Args:
        literature: The literature folder.
    """
    out: set[str] = set()
    for page in literature.glob("*.md"):
        out.update(identifiers(page.read_text(encoding="utf-8")[:CITATION_CHARS]))
    return out


def _awaiting_entries(path: Path = AWAITING) -> dict[str, tuple[int, str]]:
    """Read awaiting works from a per-work directory or a legacy text file.

    Args:
        path: Directory of per-work ``*.txt`` files, or a single text file.

    Returns:
        Mapping of work identifier to ``(issue_number, source_label)``.
    """
    files = sorted(path.glob("*.txt")) if path.is_dir() else ([path] if path.is_file() else [])
    out: dict[str, tuple[int, str]] = {}
    for file in files:
        label = f"{path.name}/{file.name}" if path.is_dir() else file.name
        for line in file.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.startswith("#"):
                work, issue = line.split()[:2]
                out[work.lower()] = (int(issue.lstrip("#")), label)
    return out


def awaiting(path: Path = AWAITING) -> dict[str, int]:
    """The listed works with no page yet, and each one's literature issue.

    Args:
        path: Directory of per-work ``*.txt`` files, or a legacy list file.

    Returns:
        Mapping of lowercase work identifier to literature issue number.
    """
    return {work: issue for work, (issue, _) in _awaiting_entries(path).items()}


def problems(papers: Path = PAPERS, literature: Path = LITERATURE,
             path: Path = AWAITING) -> list[str]:  # fmt: skip
    """Each cited work with no page and no awaiting file, and each entry that should go.

    Args:
        papers: The papers folder.
        literature: The literature folder.
        path: The directory (or file) of works that await review.

    Returns:
        List of problem descriptions, empty when every cited work is accounted for.
    """
    pages, listed = reviewed(literature), _awaiting_entries(path)
    cited = {work: paper for paper, works in cited_works(papers).items() for work in works}
    where = f"{path.name}/" if path.is_dir() or not path.suffix else path.name
    out = [f"{paper}: {work} has no page in docs/literature/ and no file in {where}"
           for work, paper in sorted(cited.items()) if work not in pages | set(listed)]  # fmt: skip
    for work, (_, label) in sorted(listed.items()):
        if work in pages:
            out.append(f"{label}: {work} has a page now; delete it")
        elif work not in cited:
            out.append(f"{label}: {work} is cited by no paper; delete it")
    return out


def main() -> int:
    """Print each cited work that has no page, with its issue, and any problem.

    Returns:
        0 when clean, 1 when any problem is found.
    """
    for work, issue in sorted(awaiting().items()):
        print(f"{work} #{issue}")
    found = problems()
    print("\n".join(found) or "Every cited work has a page or an awaiting file.", file=sys.stderr)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
