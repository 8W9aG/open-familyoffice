"""Read the markup of an official page in time that grows linearly with the page (#4522).

A pattern such as ``<tr.*?</tr>`` looks for its end from each ``<tr``. On a page with many
starts and no end, each search reads the rest of the page. So the time grows with the square of
the page's length. These functions stop at the first start that has no end, because no later
start can have one.
"""

from __future__ import annotations

import re
from collections.abc import Iterator

_TAG = re.compile(r"<[^>]*>")


def _last(text: str) -> int:
    """Where the last tag of a text ends.

    Args:
        text: The HTML.

    Returns:
        The index after the last ``>``, or 0 with none. Before it, each ``<`` has a ``>``.
    """
    return text.rfind(">") + 1  # pragma: no mutate, equivalent: one more character ends no tag


def tags(text: str) -> Iterator[re.Match[str]]:
    """Each tag of a text, in order.

    Args:
        text: The HTML.

    Returns:
        The matches, each from a ``<`` to the first ``>`` after it.
    """
    return _TAG.finditer(text, 0, _last(text))


def untagged(text: str) -> str:
    """A text with a space in place of each tag.

    Args:
        text: The HTML.

    Returns:
        The text. A ``<`` with no ``>`` after it stays.
    """
    end = _last(text)
    return _TAG.sub(" ", text[:end]) + text[end:]


def blocks(text: str, opening: re.Pattern[str],
           closing: re.Pattern[str]) -> Iterator[tuple[re.Match[str], str]]:  # fmt: skip
    """Each block of a text, from an opening tag to the first closing tag after it.

    Args:
        text: The HTML.
        opening: The opening tag. It ends with ``>``, and reads on only to the first one.
        closing: The closing tag, such as ``</tr>``.

    Yields:
        The match of the opening tag, and what is between it and the closing tag. A block with
        no closing tag is left out.
    """
    at = 0
    for head in opening.finditer(text, 0, _last(text)):
        if head.start() < at:  # inside the block before
            continue
        tail = closing.search(text, head.end())
        if tail is None:
            return
        yield head, text[head.end() : tail.start()]
        at = tail.end()


def items(text: str, opening: re.Pattern[str]) -> list[str]:
    """What follows each start of an item, up to the next one.

    Args:
        text: The HTML or the XML.
        opening: The start of an opening tag, such as ``<item``, with no group.

    Returns:
        The parts, each from after ``opening``, so with the tag's own attributes first.
    """
    return opening.split(text)[1:]
