"""Links and anchors in a ticker research report's page on the site (#2433).

A report is Markdown in ``docs/tickers/``. It names issues as ``#<number>`` and units as ids
in backticks, and it links other files of the repo by relative paths. On the site, these
functions change the parsed Markdown tokens, not the HTML text:

- Each ``##`` heading gets an ``id``, so that a contents list can link to it.
- ``#<number>`` in text links to the GitHub issue.
- A backticked id links to its page, when it is a registered unit's id.
- A relative link to a review, a paper or another report links to its page on the site.

Text in a link that the author wrote stays as it is.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Sequence

from markdown_it.token import Token

from open_familyoffice.data.markets.web import REPOSITORY

ISSUES = f"{REPOSITORY}/issues/"  # an issue's page is this, then its number
_ISSUE = re.compile(r"(?<![\w&/])#(\d+)\b")  # "#2297", not "&#39;" nor "page#2"
_SLUG = re.compile(r"[^a-z0-9]+")
# A relative link in a report, and its page on the site, from the ticker's page.
_PAGES = (
    (re.compile(r"^\.\./literature/([\w.-]+)\.md$"), r"../research/literature/\1.html"),
    (re.compile(r"^\.\./\.\./papers/([\w.-]+)/README\.md$"), r"../research/\1/index.html"),
    (re.compile(r"^([\w.-]+)\.md$"), r"\1.html"),
)


def slug(title: str) -> str:
    """An anchor for a heading: lower case, with each run of other characters as one dash.

    Args:
        title: The heading's text.

    Returns:
        The anchor.

    Examples:
        >>> slug("1. What it is")
        '1-what-it-is'
        >>> slug("  The data! ")
        'the-data'
    """
    return _SLUG.sub("-", title.lower()).strip("-")


def anchor(tokens: Sequence[Token]) -> list[tuple[str, str]]:
    """Give each ``##`` heading an ``id``, from :func:`slug` of its text.

    Args:
        tokens: The tokens of a parsed document. The headings get the ``id`` in place.

    Returns:
        Each ``##`` heading's text and anchor, in order.
    """
    found = []
    for at, token in enumerate(tokens):
        if token.type == "heading_open" and token.tag == "h2":
            title = tokens[at + 1].content
            token.attrSet("id", slug(title))
            found.append((title, slug(title)))
    return found


Units = Callable[[str], "str | None"]  # a unit's id to the link to its page, or None


def link(tokens: Sequence[Token], units: Units) -> None:
    """Add the links of issues, units and other pages, in place.

    Args:
        tokens: The tokens of a parsed document.
        units: Gives a unit's id the link to its page, or None for text that is no id.
    """
    for token in tokens:
        if token.type == "inline" and token.children:
            token.children = _linked(token.children, units)


def _linked(children: list[Token], units: Units) -> list[Token]:
    """One line's tokens with the links added.

    Args:
        children: The inline tokens.
        units: As :func:`link` says.

    Returns:
        The new tokens. A token in a link that the author wrote is not changed, except
        that the link's own target is moved to its page on the site.
    """
    out: list[Token] = []
    depth = 0  # how many links the token is in
    for child in children:
        inside = depth > 0
        depth += (child.type == "link_open") - (child.type == "link_close")
        if child.type == "link_open":
            child.attrSet("href", site_page(str(child.attrGet("href"))))
        if inside:  # a token in the author's link, or its link_close
            out.append(child)
        elif child.type == "code_inline" and (page := units(child.content)) is not None:
            out += [_open(page), child, _close()]
        elif child.type == "text":
            out += _issues(child)
        else:
            out.append(child)
    return out


def site_page(href: str) -> str:
    """The site's page for a relative link in a report, or the link as it is.

    Args:
        href: The link's target.

    Returns:
        The target on the site.

    Examples:
        >>> site_page("../literature/expected-returns-ilmanen.md")
        '../research/literature/expected-returns-ilmanen.html'
        >>> site_page("../../papers/soccer-loss-effect/README.md")
        '../research/soccer-loss-effect/index.html'
        >>> site_page("SPINCO-2078008.md")
        'SPINCO-2078008.html'
        >>> site_page("https://example.com/a.md")
        'https://example.com/a.md'
    """
    for pattern, page in _PAGES:
        if pattern.match(href):
            return pattern.sub(page, href)
    return href


def _open(href: str) -> Token:
    """A link's opening token.

    Args:
        href: The link's target.

    Returns:
        The token.
    """
    token = Token("link_open", "a", 1)
    token.attrSet("href", href)
    return token


def _close() -> Token:
    """A link's closing token.

    Returns:
        The token.
    """
    return Token("link_close", "a", -1)


def _issues(text: Token) -> list[Token]:
    """A text token's parts, with each ``#<number>`` as a link to the issue.

    Args:
        text: The text token.

    Returns:
        Copies of the text token for the text, and a link around each issue's number.
    """
    out = []
    parts = _ISSUE.split(text.content)  # text, number, text, number, ..., text
    for at, part in enumerate(parts):
        if at % 2:
            out += [_open(ISSUES + part), text.copy(content=f"#{part}"), _close()]
        elif part:
            out.append(text.copy(content=part))
    return out
