"""The Treasury's refunding statements and borrowing estimates, read from their web pages (#1396).

:func:`index` finds each quarter's document. :func:`statement` and :func:`estimates` read one.
Their wording has changed many times since 1997. So each reader refuses a document that it
can't read in full: a statement's sizes must add up to its total. ``refunding`` builds the
series from them.
"""

from __future__ import annotations

import html
import re
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta

from open_familyoffice.data.macro import markup
from open_familyoffice.data.macro.fomc import ET

START = (1997, 3)  # the first quarter whose two documents are web pages
WORDED = date(2000, 7, 31)  # the first estimates in today's wording, "Treasury expects to"
EARLIER = date(2013, 7, 31)  # the first statement at 08:30 ET, not 09:00
TERMS = (3, 5, 10)  # the original terms, in years, of the notes in a refunding since 1997

Quarter = tuple[int, int]

# An index's year is after a heading's tag. After a link's tag is the document's quarter. The
# two indexes differ in markup.
_YEAR = re.compile(r"(?:<p>)?\s*(\d{4})")
_LINK = re.compile(r'href="?(/[^\s">]+)')
_QUARTER = re.compile(r"\s*(\d)\w\w Quarter")
_DAY = re.compile(r"data-news-date=\"?(\d{4}-\d{2}-\d{2})")
_BODY = "field--name-field-news-body"
_DATE = r"(?:\w+day, )?([A-Z][a-z]+ \d{1,2})(?:, ?(\d{4}))?"
_NEXT = re.compile(r"[Rr]efunding (?:announcement |press ?conference )?"
                   r"(?:will|is scheduled to) (?:be held|be announced|take place) on "
                   + _DATE)  # fmt: skip
_TIME = re.compile(r"will be (?:held|released) (?:at )?(\d{1,2})(?::(\d\d))? ?"
                   r"([AaPp])\.?[Mm]\.?,? ?(?:on )?" + _DATE)  # fmt: skip
_TOTAL = re.compile(r"offering(?:, in this refunding,)? \$([\d.]+) ?billion")
_ITEM = re.compile(r"in (?:the|an) amount of \$(\d+(?:\.\d+)?)")
_TERM = re.compile(r"(\d+)(?:[ -]\d/\d)?[ -]year")
_SENTENCE = re.compile(r"[.;:] ")  # an item of the list ends with one of these
_KIND = re.compile(r"(note|bond)")
_MATURES = re.compile(r"(?:maturing (?:on )?|notes? of )[A-Z][a-z]+ \d{1,2}, (\d{4})")
_MONEY = r"\$([\d.,]+) ?(billion|trillion)"
_EXPECTS = re.compile(r"expects (to pay down|a net pay down|to borrow|to issue|net borrowing)"
                      r"[^$.]*" + _MONEY)  # fmt: skip
_CASH = re.compile(r"cash balance (?:of|on \w+ \d+ is) (?:approximately )?" + _MONEY)


@dataclass(frozen=True)
class Statement:
    """One refunding statement.

    Attributes:
        day: Its day.
        following: The day it gives for the next statement, or None.
        sizes: ``offering`` and each security's size, in USD billions.
    """

    day: date
    following: date | None
    sizes: Mapping[str, float]


@dataclass(frozen=True)
class Estimates:
    """One release of the borrowing estimates.

    Attributes:
        day: Its day.
        statement: The time it gives for that week's statement, in ET.
        numbers: Its numbers in USD billions, empty before :data:`WORDED`.
    """

    day: date
    statement: datetime
    numbers: Mapping[str, float]


# The estimates of August 2015, whose archive copy is a PDF, read once by hand.
PAST = {(2015, 3): Estimates(date(2015, 8, 3), datetime(2015, 8, 5, 8, 30, tzinfo=ET), {
    "borrowing": 127.0, "cash": 225.0, "next_borrowing": 270.0, "next_cash": 275.0})}  # fmt: skip


def index(page: str) -> dict[Quarter, str]:
    """An index page's documents.

    Args:
        page: The page (:data:`INDEXES`).

    Returns:
        Each quarter's link, from :data:`START`.

    Raises:
        ValueError: The page has no such link, so its markup changed.
    """
    out, year = {}, 0  # pragma: no mutate, equivalent: a heading comes first
    for tag in markup.tags(page):
        if "colspan=4" in tag[0] and (heading := _YEAR.match(page, tag.end())):
            year = int(heading[1])
        elif tag[0].startswith("<a ") and (named := _QUARTER.match(page, tag.end())):
            link, quarter = _LINK.search(tag[0]), int(named[1])
            if link and (year, quarter) >= START:
                out[year, quarter] = html.unescape(link[1])
    if not out:
        raise ValueError("a Treasury refunding index has no document")
    return out


def document(page: str) -> tuple[date, str]:
    """A press release's day and its text on one line.

    Args:
        page: The release's HTML.

    Returns:
        The day and the text.

    Raises:
        ValueError: The page has no day or no text.
    """
    day = _DAY.search(page)
    if day is None or _BODY not in page:
        raise ValueError("a Treasury refunding release has no day or no text")
    body = page.partition(_BODY)[2].partition(">")[2].partition("</article>")[0]  # fmt: skip
    return (date.fromisoformat(day[1]),
            re.sub(r"\s+", " ", html.unescape(markup.untagged(body))).strip())  # fmt: skip


def _day(text: str, year: str | None, after: date) -> date:
    """A day that a release names, whose year it can leave out.

    Args:
        text: Such as "May 2".
        year: Such as "2001", or empty.
        after: The release's day. With no year, the day is the first one after it.

    Returns:
        The day.
    """
    named = datetime.strptime(f"{text} {year or after.year}", "%B %d %Y").date()  # noqa: DTZ007
    return named if year or named > after else named.replace(year=named.year + 1)


def _billions(number: str, unit: str) -> float:
    """An amount in USD billions.

    Args:
        number: Such as "1,007" or "1.6".
        unit: "billion" or "trillion".

    Returns:
        The amount.
    """
    return round(float(number.replace(",", "")) * (1000 if unit == "trillion" else 1), 3)


def _nearest(pattern: re.Pattern[str], before: str, after: str) -> str | None:
    """The match nearest to a security's size: the last one before it, else the first after.

    Args:
        pattern: What to find.
        before: The sentence before the size.
        after: The sentence after it.

    Returns:
        The match, or None.
    """
    if found := pattern.findall(before):
        return str(found[-1])
    first = pattern.search(after)
    return first and first[1]


def security(before: str, after: str, day: date) -> str:
    """The name of a security on offer: its kind and its original term.

    Args:
        before: What its sentence says before its size, such as "A reopening of the 29
            3/4-year bond". It can give the maturity date and no term.
        after: What the sentence says after its size. It is read only for what ``before``
            leaves out, as in "A reopening, in the amount of $10.0 billion, of the note".
        day: The statement's day.

    Returns:
        Such as "note_10y". A bond is always "bond_30y".

    Raises:
        ValueError: The sentence gives no term and no maturity, or a term with no name here.
    """
    if _nearest(_KIND, before, after) == "bond":
        return "bond_30y"
    if term := _TERM.findall(before):
        years = int(term[-1])
    elif matures := _nearest(_MATURES, before, after):
        years = int(matures) - day.year
    else:
        raise ValueError(f"a refunding of {day} has a note with no term: {before!r}")
    for original in TERMS:
        if years <= original:
            return f"note_{original}y"
    raise ValueError(f"a refunding of {day} has a note of {years} years")


def _sizes(text: str, offering: float, day: date) -> dict[str, float]:
    """The size of each security on offer, read until they add up to the total.

    Args:
        text: The part of the statement to read.
        offering: The total, in USD billions.
        day: The statement's day.

    Returns:
        Each security's size (:func:`security`), in USD billions.

    Raises:
        ValueError: Two securities get one name, so one of them was read wrongly.
    """
    sizes: dict[str, float] = {}
    for item in _ITEM.finditer(text):
        if sum(sizes.values()) >= offering:
            break  # a cash management bill can come after the refunding's own securities
        name = security(_SENTENCE.split(text[: item.start()])[-1],
                        _SENTENCE.split(text[item.end() :])[0], day)  # fmt: skip
        if name in sizes:
            raise ValueError(f"the refunding of {day} gives {name} twice")
        sizes[name] = float(item[1])
    return sizes


def statement(page: str) -> Statement:
    """A refunding statement.

    Args:
        page: Its HTML.

    Returns:
        The statement.

    Raises:
        ValueError: It gives no total, or the sizes don't add up to it.
    """
    day, text = document(page)
    total = _TOTAL.search(text)
    if total is None:
        raise ValueError(f"the refunding statement of {day} has no total")
    offering = float(total[1])
    # The statement of October 2001 gives its sizes before the total.
    for sizes in (_sizes(part, offering, day) for part in (text[total.end() :], text)):
        if round(sum(sizes.values()) - offering, 1) == 0:
            break
    else:
        raise ValueError(f"the refunding of {day} offers {offering}, but its sizes are {sizes}")
    named = _NEXT.search(text)
    return Statement(day, _day(named[1], named[2], day) if named else None,
                     {"offering": offering} | sizes)  # fmt: skip


def estimates(page: str) -> Estimates:
    """A release of the borrowing estimates.

    Args:
        page: Its HTML.

    Returns:
        The estimates. When it names no time for the statement, that is two days later at the
        usual time, 09:00 ET before :data:`EARLIER` and 08:30 from it.

    Raises:
        ValueError: It is in today's wording, but has no two quarters' estimates.
    """
    day, text = document(page)
    if told := _TIME.search(text):
        hour, minute, half, named, year = told.groups()
        at = time(int(hour) % 12 + (12 if half.lower() == "p" else 0), int(minute or 0))
        on = _day(named, year, day)
    else:
        on = day + timedelta(days=2)
        at = time(9) if on < EARLIER else time(8, 30)
    numbers: dict[str, float] = {}
    if day >= WORDED:
        # The first two sums expected are this quarter's and the next's. Later ones repeat old
        # estimates. A cash balance belongs to the sum before it.
        found = list(_EXPECTS.finditer(text))[:2]
        if len(found) < 2:
            raise ValueError(f"the borrowing estimates of {day} don't give two quarters")
        this, following = found
        for prefix, match, end in (("", this, following.start()),
                                   ("next_", following, len(text))):  # fmt: skip
            amount = _billions(match[2], match[3])
            numbers[f"{prefix}borrowing"] = -amount if "pay down" in match[1] else amount
            if cash := _CASH.search(text, match.end(), end):
                numbers[f"{prefix}cash"] = _billions(*cash.groups())
    return Estimates(day, datetime.combine(on, at, tzinfo=ET), numbers)
