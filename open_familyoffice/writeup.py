"""The short summary at the top of a strategy's or a portfolio's write-up (#1354).

A write-up, ``registry/<kind>/<id>.md``, starts its sections with one headed
:data:`HEADING`. That section holds exactly three list items, in this order::

    - **Claim:** the thesis in one sentence.
    - **Rule:** what the unit holds and when, in one sentence.
    - **Result:** what the test found, in one sentence, ending "; <verdict label>."

The unit's page shows these three lines as "In brief", and puts the rest of the write-up
behind "Read the full write-up". :func:`split` takes the section out of the write-up.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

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
