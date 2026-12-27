"""What the pages of the central banks share: reading a page, and reading its dates (#1399).

:mod:`central_bank_pages` and :mod:`boj_pages` read the banks' pages with these.
"""

from __future__ import annotations

import html
import re
import urllib.request
from collections.abc import Callable, Iterator
from datetime import date

from open_familyoffice.data.macro import markup
from open_familyoffice.data.markets import web

PAGE_MAX = 16 * 1024 * 1024  # the most bytes a page may have: each is under 2 MB
MONTHS = {m: n for n, m in enumerate(("January", "February", "March", "April", "May", "June",
          "July", "August", "September", "October", "November", "December"), 1)}  # fmt: skip
_ROW, _ROW_END = re.compile(r"<tr[^>]*>"), re.compile(r"</tr>")
_CELL, _CELL_END = re.compile(r"<t[dh][^>]*>"), re.compile(r"</t[dh]>")
_CAPTION, _TABLE_END = re.compile(r"<caption[^>]*>"), re.compile(r"</table>")

Get = Callable[[str], bytes]  # reads one URL's bytes


def fetch(url: str) -> bytes:
    """One page's bytes, from a bank.

    Args:
        url: The URL.

    Returns:
        The bytes.
    """
    # urllib sets a header's name in its own case, so another case of it is the same request.
    headers = {"User-Agent": web.AGENT}  # pragma: no mutate, equivalent: urllib fixes the case
    request = urllib.request.Request(url, headers=headers)  # noqa: S310 (fixed hosts)
    with urllib.request.urlopen(request, timeout=120) as response:  # noqa: S310 (fixed hosts)
        return web.read(response, url, PAGE_MAX)


def page_text(get: Get, url: str) -> str:
    """A page's text.

    Args:
        get: Reads one URL's bytes.
        url: The URL.

    Returns:
        The text, as UTF-8.
    """
    return get(url).decode("utf-8", "replace")


def plain(fragment: str) -> str:
    """A fragment of HTML as plain text, its whitespace collapsed.

    Args:
        fragment: The HTML.

    Returns:
        The text.
    """
    return " ".join(html.unescape(markup.untagged(fragment)).replace("\xa0", " ").split())


def month(name: str) -> int:
    """A month's number from its name, or from its first three letters, such as "Sept".

    Args:
        name: The name.

    Returns:
        The month, from 1 to 12.

    Raises:
        ValueError: The name is no month's.
    """
    for full, number in MONTHS.items():
        if len(name) >= 3 and full.startswith(name):
            return number
    raise ValueError(f"no month is called {name!r}")


def table_rows(fragment: str) -> list[str]:
    """The HTML inside each row of a table.

    Args:
        fragment: The table's HTML.

    Returns:
        The rows, without their own tags. A row that doesn't close is left out.
    """
    return [row for _, row in markup.blocks(fragment, _ROW, _ROW_END)]


def captioned(page: str) -> Iterator[tuple[int, str]]:
    """Each table with a year in its caption, such as the BoJ's "Table : 2026".

    Args:
        page: The page's HTML.

    Yields:
        The year, and the table's HTML after its caption.
    """
    for _, body in markup.blocks(page, _CAPTION, _TABLE_END):
        caption, _, table = body.partition("</caption>")
        if year := re.search(r"\d{4}", caption):
            yield int(year[0]), table


def cells(fragment: str) -> list[list[str]]:
    """The text of each cell of each row of a table.

    Args:
        fragment: The table's HTML.

    Returns:
        The rows, each a list of its cells' text. A row with no cells is left out.
    """
    rows = [[plain(cell) for _, cell in markup.blocks(row, _CELL, _CELL_END)]
            for row in table_rows(fragment)]  # fmt: skip
    return [row for row in rows if row]


def last_day(text: str, year: int) -> date:
    """The last day of a BoJ meeting, from its dates as a page gives them.

    Args:
        text: The dates, such as "Meeting on December 17 and 18, 2009", "Apr. 30 (Wed.),
            May 1 (Thurs.)", "Meetingon October 13" or "31 July–1 August". The last month
            named and the last day are the last day's.
        year: The year, when the text gives none.

    Returns:
        The last day.

    Raises:
        ValueError: The text has no month and day.
    """
    found = re.search(r",\s*(\d{4})\b", text)
    if found:
        year = int(found.group(1))
        text = text[: found.start()]
    names = [w for w in re.findall(r"[A-Z][a-z]+", text) if any(m.startswith(w) for m in MONTHS)]
    days = re.findall(r"\b\d{1,2}\b", text)
    name, day = (names or [None])[-1], (days or [None])[-1]
    if name is None or day is None:
        raise ValueError(f"can't read the meeting {text!r}")
    return date(year, month(name), int(day))
