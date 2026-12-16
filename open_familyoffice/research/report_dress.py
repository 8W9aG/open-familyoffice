"""Tables and callouts in a ticker research report's page on the site (#3116).

The renderer (:mod:`reports`) parses a report's Markdown into tokens. :func:`dress` changes
those tokens, not the HTML text, as :mod:`report_links` does:

- Each table goes in a frame that scrolls, ``<div class="report-table">``.
- A caveat and a quote get the class of a callout. A caveat is a paragraph or a list item
  that starts with a bold label from :data:`CAVEATS`, such as ``**Survivorship:**``.

``templates/_ticker.html`` styles both classes.
"""

from __future__ import annotations

from collections.abc import Sequence

from markdown_it.token import Token

# The bold lead labels that mark a caveat, matched at the start of the label (#3116). A
# paragraph or list item that starts with one, such as "**Survivorship:**", is a callout.
CAVEATS = ("Survivorship", "Hindsight", "Look-ahead", "Delisting", "Caveat", "Caution",
           "Warning")  # fmt: skip
CAVEAT_CLASS = "report-caveat"  # the class of a caveat callout, styled in _ticker.html
TABLE_CLASS = "report-table"  # the class of the frame round each table, styled in _ticker.html


def caveat(inline: Token) -> bool:
    """Whether a line of text starts with a bold label from :data:`CAVEATS`.

    Args:
        inline: An ``inline`` token.

    Returns:
        True when its first token that is not empty text opens bold text, and that text
        starts with a label of :data:`CAVEATS`.

    Examples:
        >>> from markdown_it import MarkdownIt
        >>> md = MarkdownIt("commonmark")
        >>> caveat(md.parse("**Survivorship:** gone.")[1])
        True
        >>> caveat(md.parse("**Shape:** wide.")[1]), caveat(md.parse("Survivorship.")[1])
        (False, False)
    """
    children = [c for c in inline.children or () if c.type != "text" or c.content][:2]
    return [c.type for c in children] == ["strong_open", "text"] and children[1].content.startswith(
        CAVEATS
    )


def _frame(content: str) -> Token:
    """A raw HTML block, for the frame round a table.

    Args:
        content: The HTML.

    Returns:
        The token.
    """
    token = Token("html_block", "", 0)  # pragma: no mutate, equivalent: the renderer reads content
    token.content = content
    return token


def dress(tokens: Sequence[Token]) -> list[Token]:
    """Frame each table, and mark each caveat and quote as a callout (#3116).

    Args:
        tokens: The tokens of a parsed document. A callout's class is set in place.

    Returns:
        The tokens, with each table between the opening and the closing tag of a
        ``<div class="report-table">``. A quote, and a paragraph that :func:`caveat`
        finds, get the class :data:`CAVEAT_CLASS`. When the paragraph is the first in a list
        item, the item gets the class: a tight list doesn't render the paragraph's tag.
    """
    out: list[Token] = []
    for at, token in enumerate(tokens):
        if token.type == "table_open":
            out.append(_frame(f'<div class="{TABLE_CLASS}">\n'))
        out.append(token)
        if token.type == "table_close":
            out.append(_frame("</div>\n"))
        if token.type == "blockquote_open":
            token.attrSet("class", CAVEAT_CLASS)
        if token.type == "inline" and tokens[at - 1].type == "paragraph_open" and caveat(token):
            item = at >= 2 and tokens[at - 2].type == "list_item_open"
            tokens[at - 2 if item else at - 1].attrSet("class", CAVEAT_CLASS)
    return out
