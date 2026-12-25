"""Build the literature review index from one metadata file per review (#1086).

Each review ``docs/literature/<slug>.md`` carries a companion file
``docs/literature/<slug>.yaml``. It holds ``credit``, ``section``, ``status``, ``why``
and an optional short ``title``. Two review pull requests never edit a shared file. The
site build writes ``docs/literature/README.md`` from those files. ``make project-lint``
checks them on every pull request.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

import yaml

from open_familyoffice.storage import yaml_text

LITERATURE = Path("docs") / "literature"
INDEX = "README.md"
MAP = "map.json"
SITE_INDEX = Path("research") / "literature" / "index.html"
STATUSES = ("used", "planned", "not applicable")
SECTIONS = (
    "Evaluation: Sharpe inference and overfitting",
    "Forecasts, calibration and scoring",
    "Event-driven strategies",
    "Crypto market data",
    "Data sources and point-in-time data",
    "Causality and the dependency graph",
    "Trading costs and tax",
    "Bonds, FX and commodities",
    "Market power",
    "Off-topic mathematics",
)
REQUIRED = ("credit", "section", "status", "why")
ALLOWED = frozenset((*REQUIRED, "title"))
SLUG = re.compile(r"[a-z0-9][a-z0-9_-]*")
RESERVED_SLUGS = frozenset({"index", "readme"})
HEADER = (
    "# Literature review\n\n"
    "One page per paper or post. Each has its citation, a summary written from the source,"
    " and a separate discussion of how this project can or can't use it. The"
    " `literature-review` skill gives the procedure and the form of a page. The soundness"
    " checklist ([`../soundness.md`](../soundness.md)) draws the pages together.\n\n"
    "The statuses:\n\n"
    "- **used**: code, a skill or a rule depends on it.\n"
    "- **planned**: an open issue would use it.\n"
    "- **not applicable**: reviewed, and the project has no use for it."
)


@dataclass(frozen=True)
class Entry:
    """One review's row in the literature index.

    Attributes:
        slug: The review's file stem, without ``.md``.
        title: The link text shown in the index table.
        credit: The short author-year credit shown in parentheses.
        section: The ``##`` heading that groups the row.
        status: One of :data:`STATUSES`.
        why: One or two sentences explaining how this project uses the work.
    """

    slug: str
    title: str
    credit: str
    section: str
    status: str
    why: str


def _heading(page: Path) -> str:
    """The first level-1 heading of ``page``, or its stem when none is present.

    Args:
        page: A review Markdown file.

    Returns:
        The heading text without the leading ``# ``.
    """
    for line in page.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return page.stem


def _cell(value: object, field: str, path: Path) -> str:
    """Validate one table-cell field as a non-empty single-line string without pipes.

    Args:
        value: The parsed YAML value.
        field: The field's name, for error messages.
        path: The metadata file's path, for error messages.

    Returns:
        The stripped text.

    Raises:
        ValueError: The value is not a non-empty single-line string, or holds ``|``.
    """
    if not isinstance(value, str):
        raise ValueError(f"{path}: {field} must be text")
    text = value.strip()
    if not text or "\n" in text or "\r" in text or "|" in text:
        raise ValueError(f"{path}: {field} must be one non-empty line without '|'")
    return text


def load_entry(meta: Path) -> Entry:
    """Read and validate one review's ``<slug>.yaml`` metadata beside its Markdown page.

    Args:
        meta: Path to ``docs/literature/<slug>.yaml``.

    Returns:
        The validated :class:`Entry`.

    Raises:
        ValueError: The YAML is malformed, misses a required field, or breaks table rules.

    Examples:
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     p = Path(tmp)
        ...     _ = (p / "a.md").write_text("# Paper A\\n")
        ...     m = p / "a.yaml"
        ...     _ = m.write_text("credit: A, 2020\\nsection: S\\nstatus: used\\nwhy: Good.\\n")
        ...     load_entry(m).title
        'Paper A'
    """
    slug = meta.stem
    if not SLUG.fullmatch(slug) or slug in RESERVED_SLUGS:
        raise ValueError(f"{meta}: invalid review slug {slug!r}")
    # UTF-8 is explicit for non-UTF-8 locales, which is equivalent on UTF-8 hosts.
    raw = yaml_text.parse(meta.read_text(encoding="utf-8"))  # pragma: no mutate
    if not isinstance(raw, dict):
        raise ValueError(f"{meta}: expected a YAML mapping")
    unknown = sorted(set(raw) - ALLOWED)
    if unknown:
        raise ValueError(f"{meta}: unknown field(s): {', '.join(unknown)}")
    credit = _cell(raw.get("credit"), "credit", meta)
    section = _cell(raw.get("section"), "section", meta)
    status = _cell(raw.get("status"), "status", meta)
    if status not in STATUSES:
        raise ValueError(f"{meta}: status {status!r} not in {STATUSES}")
    why = _cell(raw.get("why"), "why", meta)
    page = meta.with_suffix(".md")
    # Default to the page's H1 heading so authors only write title when shortening it.
    if "title" in raw:
        title = _cell(raw["title"], "title", meta)
    else:
        title = _cell(_heading(page), "title", page)
    if "]" in title:
        raise ValueError(f"{meta}: title must not hold ']'")
    return Entry(meta.stem, title, credit, section, status, why)


def check_index(folder: Path = LITERATURE) -> list[str]:
    """List every pairing or metadata problem in ``folder``.

    Args:
        folder: The literature folder.

    Returns:
        One error message per problem, empty when every review is valid.

    Examples:
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     check_index(Path(tmp))
        []
    """
    if not folder.is_dir():
        return [f"{folder}: folder does not exist"]
    pages = {p.stem for p in folder.glob("*.md") if p.name != INDEX}
    metas = {p.stem for p in folder.glob("*.yaml")}
    problems = [f"{folder / f'{slug}.yaml'}: missing metadata for {slug}.md"
                for slug in sorted(pages - metas)]  # fmt: skip
    problems += [f"{folder / f'{slug}.yaml'}: no matching {slug}.md"
                 for slug in sorted(metas - pages)]  # fmt: skip
    for slug in sorted(pages & metas):
        try:
            load_entry(folder / f"{slug}.yaml")
        except (ValueError, yaml.YAMLError) as error:
            problems.append(str(error))
    return problems


def load_all(folder: Path = LITERATURE) -> list[Entry]:
    """Load every review's index entry in ``folder``, failing on any problem.

    Args:
        folder: The literature folder.

    Returns:
        Every :class:`Entry`, sorted by slug.

    Raises:
        ValueError: Any review lacks valid metadata, or an orphan metadata file exists.

    Examples:
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     p = Path(tmp)
        ...     _ = (p / "a.md").write_text("# A\\n")
        ...     _ = (p / "a.yaml").write_text(
        ...         "credit: A, 2020\\nsection: S\\nstatus: used\\nwhy: W.\\n"
        ...     )
        ...     [e.slug for e in load_all(p)]
        ['a']
    """
    problems = check_index(folder)
    if problems:
        raise ValueError("\n".join(problems))
    return [load_entry(meta) for meta in sorted(folder.glob("*.yaml"))]


def render_index(entries: Sequence[Entry]) -> str:
    """Render ``docs/literature/README.md`` from ``entries``.

    Preferred sections (:data:`SECTIONS`) appear first in fixed order, followed by any
    other sections sorted alphabetically. Rows inside each section sort by title and slug.

    Args:
        entries: The review entries.

    Returns:
        The complete Markdown text of the literature index.

    Examples:
        >>> row = Entry("a", "Paper A", "A, 2020", "Topic", "used", "Why.")
        >>> "| [Paper A](a.md) (A, 2020) | used | Why. |" in render_index([row])
        True
    """
    grouped: dict[str, list[Entry]] = {}
    for entry in entries:
        grouped.setdefault(entry.section, []).append(entry)
    ordered = [s for s in SECTIONS if s in grouped]
    ordered += sorted(s for s in grouped if s not in SECTIONS)
    parts = [HEADER]
    for section in ordered:
        rows = sorted(grouped[section], key=lambda e: (e.title.lower(), e.slug))
        lines = [f"## {section}", "", "| Page | Status | Why |", "| --- | --- | --- |"]
        lines += [f"| [{e.title}]({e.slug}.md) ({e.credit}) | {e.status} | {e.why} |" for e in rows]
        parts.append("\n".join(lines))
    return "\n\n".join(parts) + "\n"


def write_index(folder: Path = LITERATURE) -> Path:
    """Build and write ``folder / README.md`` from its per-review ``.yaml`` files.

    Args:
        folder: The literature folder.

    Returns:
        The written index path.

    Examples:
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     p = Path(tmp)
        ...     _ = (p / "a.md").write_text("# A\\n")
        ...     _ = (p / "a.yaml").write_text(
        ...         "credit: A, 2020\\nsection: S\\nstatus: used\\nwhy: W.\\n"
        ...     )
        ...     write_index(p).name
        'README.md'
    """
    out = folder / INDEX
    # UTF-8 is explicit for non-UTF-8 locales, which is equivalent on UTF-8 hosts.
    out.write_text(render_index(load_all(folder)), encoding="utf-8")  # pragma: no mutate
    return out


def patch_source_link(output_dir: Path) -> None:
    """Point the built literature index's Source link at the folder rather than README.md.

    Args:
        output_dir: The built site's root directory.

    Examples:
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     page = Path(tmp) / "research" / "literature" / "index.html"
        ...     page.parent.mkdir(parents=True)
        ...     _ = page.write_text("blob/main/docs/literature/README.md")
        ...     patch_source_link(Path(tmp))
        ...     page.read_text()
        'tree/main/docs/literature'
    """
    page = output_dir / SITE_INDEX
    if not page.is_file():
        return
    old = "blob/main/docs/literature/README.md"
    new = "tree/main/docs/literature"
    # UTF-8 is explicit for non-UTF-8 locales, which is equivalent on UTF-8 hosts.
    text = page.read_text(encoding="utf-8")  # pragma: no mutate
    if old in text:
        page.write_text(text.replace(old, new), encoding="utf-8")  # pragma: no mutate


def main(argv: Sequence[str] | None = None) -> int:
    """Check the literature metadata or write ``docs/literature/README.md``.

    Args:
        argv: Command-line arguments, or None for ``sys.argv[1:]``.

    Returns:
        0 on success, 1 when metadata checks fail.

    Examples:
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     main(["--check", "--folder", tmp])
        0
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="Validate metadata without writing.")
    parser.add_argument("--folder", type=Path, default=LITERATURE)
    args = parser.parse_args(list(argv) if argv is not None else None)
    problems = check_index(args.folder)
    if problems:
        for problem in problems:
            print(problem, file=sys.stderr)
        return 1
    if not args.check:
        write_index(args.folder)
    return 0


if __name__ == "__main__":
    sys.exit(main())
