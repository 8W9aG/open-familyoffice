"""The short summary at the top of a strategy's or a portfolio's write-up (#1354).

A write-up, ``registry/<kind>/<id>.md``, starts its sections with one headed
:data:`HEADING`. That section holds exactly three list items, in this order::

    - **Claim:** the thesis in one sentence.
    - **Rule:** what the unit holds and when, in one sentence.
    - **Result:** what the test found, in one sentence, ending "; <verdict label>."

The unit's page shows these three lines as "In brief", and puts the rest of the write-up
behind "Read the full write-up". :func:`split` takes the section out of the write-up.

A write-up links to other files of the repository, so that its links work on GitHub. On the
site, each such link goes to the file's page, or to GitHub when it has none (#4049).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from labinacan.site.maths import enable_maths
from labinacan.site.pii import redact_text
from markdown_it import MarkdownIt
from markdown_it.rules_core import StateCore
from markupsafe import Markup

from open_familyoffice.research.report_links import site_page
from open_familyoffice.site_cache.memo import memo

HEADING = "In brief"  # the heading of the summary's section
LABELS = ("Claim", "Rule", "Result")  # the summary's lines, in their order
MAX_WORDS = 80  # the most words that the three lines can have together, labels excluded

_SECTION = re.compile(rf"^## {re.escape(HEADING)}[ \t]*\n(.*?)(?=^## |\Z)", re.M | re.S)
_ITEM = re.compile(r"^- \*\*(\w+):\*\* (\S.*)$")


@dataclass(frozen=True)
class Brief:
    """The three lines of a write-up's summary, as Markdown."""

    claim: str
    rule: str
    result: str

    def words(self) -> int:
        """The number of words in the three lines, labels excluded.

        Returns:
            The count of the whitespace-separated words.
        """
        return len(f"{self.claim} {self.rule} {self.result}".split())


def split(text: str) -> tuple[Brief | None, str]:
    """A write-up's summary, and the write-up without the summary's section.

    Args:
        text: The write-up's Markdown.

    Returns:
        The summary, or None when the write-up has no :data:`HEADING` section, and the
        write-up with that section removed. With no summary, the text is unchanged.

    Raises:
        ValueError: The section is not exactly the three lines of :data:`LABELS`, in order.
    """
    found = _SECTION.search(text)
    if found is None:
        return None, text
    lines = [line for line in found.group(1).splitlines() if line.strip()]
    items = [_ITEM.match(line) for line in lines]
    labels = tuple(m.group(1) if m else None for m in items)
    if labels != LABELS:
        raise ValueError(
            f"the {HEADING!r} section must hold exactly the lines "
            + ", ".join(f"- **{label}:** ..." for label in LABELS)
            + f", in that order; found {lines!r}"
        )
    claim, rule, result = (m.group(2).strip() for m in items if m)
    return Brief(claim, rule, result), text[: found.start()] + text[found.end() :]


def render(root: Path, kind: str, unit_id: str) -> dict[str, Any]:
    """Render an optional companion Markdown write-up ``registry/<kind>/<id>.md`` to HTML.

    The write-up's summary (#1354) is taken out and rendered apart. The
    page shows it as "In brief", and the rest behind "Read the full write-up".

    Args:
        root: The registry folder.
        kind: Unit kind.
        unit_id: Unit slug.

    Returns:
        ``writeup``, the write-up's HTML without its summary, or None when no companion
        Markdown file exists. ``brief``, the summary's lines as (label, inline HTML)
        pairs, or None when the write-up has no summary. The HTML is
        :class:`~markupsafe.Markup`: the renderer escapes the Markdown's raw HTML.
    """
    path = root / kind / f"{unit_id}.md"
    if not path.is_file():
        return {"writeup": None, "brief": None}
    # UTF-8 is explicit for non-UTF-8 locales, which is equivalent on UTF-8 hosts.
    return html(path.read_text(encoding="utf-8"), kind)  # pragma: no mutate


@memo  # its personal-data search is slow, and a write-up seldom changes (#3353)
def html(markdown: str, kind: str) -> dict[str, Any]:
    """A write-up's HTML, from its Markdown, as :func:`render` gives it.

    Args:
        markdown: The write-up's text.
        kind: The unit's kind, whose folder the write-up's links start from.

    Returns:
        ``writeup`` and ``brief``, as :func:`render` describes them.
    """
    md = parser(kind)
    text = redact_text(markdown)
    brief, rest = split(text)
    lines = None
    if brief is not None:
        lines = [(label, _escaped(md.renderInline(getattr(brief, label.lower()))))
                 for label in LABELS]  # fmt: skip
    return {"writeup": _escaped(md.render(rest)), "brief": lines}


def parser(kind: str) -> MarkdownIt:
    """The Markdown renderer of a kind's write-ups, which moves their links to the site.

    Args:
        kind: The unit's kind.

    Returns:
        The renderer. It escapes raw HTML.

    Examples:
        >>> parser("strategies").renderInline("[P](../../papers/fund-copy/README.md)")
        '<a href="../research/fund-copy/index.html">P</a>'
    """

    def move(state: StateCore) -> None:
        """Move each link's target to the site, in place.

        Args:
            state: The parsed document.
        """
        for token in state.tokens:
            for child in token.children or ():
                if child.type == "link_open":
                    child.attrSet("href", site_page(str(child.attrGet("href")), f"registry/{kind}"))

    md = MarkdownIt("commonmark", {"html": False}).enable("table")
    enable_maths(md)
    md.core.ruler.push("site_links", move)  # pragma: no mutate, equivalent: only a name
    return md


def _escaped(html: str) -> Markup:
    """HTML from the write-up's renderer, marked safe for the templates.

    Args:
        html: The renderer's output. The renderer runs with ``html`` off, so it escapes
            any raw HTML in the Markdown.

    Returns:
        The same HTML, as Markup.
    """
    return Markup(html)  # noqa: S704 (the renderer escapes the Markdown's raw HTML)
