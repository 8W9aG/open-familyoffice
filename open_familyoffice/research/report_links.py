"""Links and anchors in the site's page of a report (#2433) or a write-up (#4049).

A report is Markdown in ``docs/tickers/``. It names issues as ``#<number>`` and units as ids
in backticks, and it links other files of the repo by relative paths. On the site, these
functions change the parsed Markdown tokens, not the HTML text:

- Each ``##`` heading gets an ``id``, so that a contents list can link to it.
- ``#<number>`` in text links to the GitHub issue.
- A backticked id links to its page, when it is a registered unit's id.
- A relative link to another file of the repo links to its page on the site. When the site
  has no page for it, the link goes to the file on GitHub (:func:`site_page`).

A unit's write-up (:mod:`open_familyoffice.site.writeup`) uses only :func:`site_page`.

Text in a link that the author wrote stays as it is.
"""

from __future__ import annotations

import posixpath
import re
from collections.abc import Callable, Sequence
from urllib.parse import urlsplit

from markdown_it.token import Token

from open_familyoffice.data.markets.web import REPOSITORY

ISSUES = f"{REPOSITORY}/issues/"  # an issue's page is this, then its number
_ISSUE = re.compile(r"(?<![\w&/])#(\d+)\b")  # "#2297", not "&#39;" nor "page#2"
_SLUG = re.compile(r"[^a-z0-9]+")
FOLDER = "docs/tickers"  # the reports' folder in the repository
# A file of the repository, and its page from the site's root. The first match counts.
_PAGES = (
    (re.compile(r"papers/([\w.-]+)/README\.md"), r"research/\1/index.html"),
    (re.compile(r"docs/literature/README\.md"), "research/literature/index.html"),
    (re.compile(r"docs/literature/([\w.-]+)\.md"), r"research/literature/\1.html"),
    (re.compile(r"docs/tickers/([\w.-]+)\.md"), r"tickers/\1.html"),
    (re.compile(r"registry/(datasets|tickers|strategies|portfolios)/([\w.-]+)\.(?:md|yaml)"),
     r"\1/\2.html"),
)  # fmt: skip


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


def site_page(href: str, folder: str = FOLDER) -> str:
    """The link that a page of the site needs for a link in a file of the repository.

    Args:
        href: The link's target, relative to ``folder``.
        folder: The folder of the file that holds the link, from the repository's root. The
            file's page must be one folder below the site's root, as a unit's page is.

    Returns:
        The target's page on the site, or its file on GitHub when the site has no page for
        it. An anchor stays. An external link, an anchor alone, a link from the host's root
        a link that leaves the repository and a malformed link are not changed.

    Examples:
        >>> site_page("../literature/expected-returns-ilmanen.md")
        '../research/literature/expected-returns-ilmanen.html'
        >>> site_page("../../papers/soccer-loss-effect/README.md#data", "registry/strategies")
        '../research/soccer-loss-effect/index.html#data'
        >>> site_page("SPINCO-2078008.md")
        '../tickers/SPINCO-2078008.html'
        >>> site_page("../analyses/perf.md")
        'https://github.com/8W9aG/open-familyoffice/blob/main/docs/analyses/perf.md'
        >>> site_page("https://example.com/a.md")
        'https://example.com/a.md'
    """
    try:
        parts = urlsplit(href)
    except ValueError:  # such as "http://[", which is no address
        return href
    if parts.scheme or parts.netloc or not parts.path or parts.path.startswith("/"):
        return href
    path = posixpath.normpath(posixpath.join(folder, parts.path))
    if path.split("/")[0] == "..":
        return href
    anchor = f"#{parts.fragment}" if parts.fragment else ""
    for pattern, page in _PAGES:
        if found := pattern.fullmatch(path):
            return f"../{found.expand(page)}{anchor}"
    return f"{REPOSITORY}/blob/main/{path}{anchor}"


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
