"""The Bank of Japan's target for the overnight call rate at each meeting (#1624).

The Bank publishes no table of its target. So each change to :data:`READ_TO` is listed here
(:data:`GUIDELINES`), read once from the statement of every meeting since 1998. A later
meeting's rate is read from its own statement, a web page or a PDF.

A range is its midpoint, so 0 to 0.1% is 0.05. Three choices of the list:

- Until 9 September 1998 the guideline named no number, only a rate below the discount rate.
- From 12 February 1999 to August 2000 the rate is 0. The Bank's guideline was "as low as
  possible", from about 0.15% at first. It called this its zero interest rate policy.
- There is no rate from 19 March 2001 to March 2006. The target was then the banks' current
  account balances. Nor is there one from 4 April 2013 to January 2016, with the monetary
  base as the target.

From 29 January 2016 to March 2024 the rate is the one on the Policy-Rate Balances.
"""

from __future__ import annotations

import io
import re
from collections.abc import Iterable
from datetime import date
from urllib.parse import urljoin, urlsplit

from open_familyoffice.data.macro.bank_pages import Get, month, page_text, plain, table_rows
from open_familyoffice.data.macro.boj_pages import BOJ_STATEMENTS, DAY

READ_TO = date(2026, 12, 18)  # the last meeting whose statement GUIDELINES has
GUIDELINES: tuple[tuple[date, float | None], ...] = (
    (date(1998, 9, 9), 0.25), (date(1999, 2, 12), 0.0), (date(2000, 8, 11), 0.25),
    (date(2001, 2, 28), 0.15), (date(2001, 3, 19), None), (date(2006, 3, 9), 0.0),
    (date(2006, 7, 14), 0.25), (date(2007, 2, 21), 0.5), (date(2008, 10, 31), 0.3),
    (date(2008, 12, 19), 0.1), (date(2010, 10, 5), 0.05), (date(2013, 4, 4), None),
    (date(2016, 1, 29), -0.1), (date(2024, 3, 19), 0.05), (date(2024, 7, 31), 0.25),
    (date(2025, 1, 24), 0.5), (date(2025, 12, 19), 0.75), (date(2026, 6, 16), 1.0),
    (date(2026, 9, 18), 1.25), (date(2026, 12, 18), 1.5),
)  # fmt: skip
_HOST = "www.boj.or.jp"  # the only host that a statement is read from
_LINK = re.compile(r'href="([^"]+)"')
# The guideline comes first in a statement. A dissenter's proposal of another rate follows it.
_TARGET = re.compile(r"overnight call rate to remain at around (minus )?([\d.]+)"
                     r"(?: to ([\d.]+))? ?percent")  # fmt: skip


def listed(day: date) -> float | None:
    """The target after a meeting that :data:`GUIDELINES` covers.

    Args:
        day: The meeting's last day, no later than :data:`READ_TO`.

    Returns:
        The rate in percent, or None when the Bank had no target for a rate.
    """
    return next((rate for start, rate in reversed(GUIDELINES) if start <= day), None)


def statement_text(raw: bytes) -> str:
    """A statement as plain text, its whitespace collapsed.

    Args:
        raw: The statement's bytes, a PDF or a web page.

    Returns:
        The text.
    """
    if not raw.startswith(b"%PDF"):
        return plain(raw.decode("utf-8", "replace"))
    import pypdf  # only a PDF statement needs it

    pages = pypdf.PdfReader(io.BytesIO(raw)).pages
    return " ".join(" ".join(page.extract_text() for page in pages).split())


def target(text: str) -> float | None:
    """The target for the call rate that a statement gives.

    Args:
        text: The statement (:func:`statement_text`).

    Returns:
        The rate in percent, the midpoint of a range, or None when it gives none.
    """
    found = _TARGET.search(text)
    if found is None:
        return None
    low = float(found.group(2))
    middle = round((low + float(found.group(3) or low)) / 2, 4)
    return -middle if found.group(1) else middle


def statements(page: str, url: str, day: date) -> list[str]:
    """The links of one day's statements on a year's list, without its reference papers.

    Args:
        page: The list (:data:`boj_pages.BOJ_STATEMENTS`).
        url: Its URL.
        day: The day.

    Returns:
        The URLs, in the list's order. A link that isn't https on the Bank's own host is left out.
    """
    out = []
    for row in table_rows(page):
        text, link = plain(row), _LINK.search(row)
        when = DAY.match(text)
        if when is None or link is None or "(Reference)" in text:
            continue
        if date(int(when.group(3)), month(when.group(1)), int(when.group(2))) == day:
            full = urljoin(url, link.group(1))
            if urlsplit(full)[:2] == ("https", _HOST):
                out.append(full)
    return out


def rates(days: Iterable[date], get: Get) -> dict[date, float]:
    """The target after each meeting that has one.

    Args:
        days: The meetings' last days.
        get: Reads one URL's bytes.

    Returns:
        The rate in percent by day. A meeting with no target for a rate is left out, and so
        is one whose statement isn't out or gives none.
    """
    out = {}
    for day in days:
        rate = listed(day) if day <= READ_TO else None
        if day > READ_TO:
            url = BOJ_STATEMENTS.format(year=day.year)
            for link in statements(page_text(get, url), url, day):
                rate = target(statement_text(get(link)))
                if rate is not None:
                    break
        if rate is not None:
            out[day] = rate
    return out
