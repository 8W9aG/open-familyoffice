"""The US Treasury's quarterly refunding as point-in-time events, with its numbers (#1396).

Each quarter the Treasury gives its borrowing estimates on a Monday. It gives the refunding
statement, with the sizes of the notes and bonds on offer, two days later. The Treasury's
archive has an index page for each kind (:data:`INDEXES`), with a link for each quarter. From
the third quarter of 1997 (:data:`refunding_pages.START`) the documents are web pages. Before
that they are scans, which are not read. ``refunding_pages`` reads the documents. The family
has five series in ``macro-calendar``:

- ``refunding.statement`` is each statement, with ``released`` 1 at its time. It is known
  from the first release that named its day. That is the statement before it, or else the
  estimates two days before.
- ``refunding.sizes`` holds the statement's numbers in USD billions, known only at its time:
  ``offering``, and the size of each security on offer, such as ``note_10y`` or ``bond_30y``.
  ``<name>_change`` is the change from the refunding before, if that one had it too. A
  reopening counts with its original term.
- ``refunding.estimates`` is each release of the estimates, with ``released`` 1 at 15:00 ET.
  It is known from 00:00 ET of the day before, as ``release.<id>`` is (:func:`releases.known`).
- ``refunding.borrowing`` holds the estimates in USD billions, known only at their time, from
  :data:`refunding_pages.WORDED`. ``borrowing`` is the net marketable borrowing expected in
  this quarter, less than 0 for a paydown. ``cash`` is the cash balance expected at its end.
  ``next_borrowing`` and ``next_cash`` are the next quarter's. ``revision`` is ``borrowing``
  less what the release a quarter before expected.
- ``refunding.ahead`` is one bar for each weekday at 00:00 ET. Its ``days`` is the number of
  weekdays to the next statement known then, as in ``fomc.ahead`` (:func:`fomc.ahead`).

The estimates give the time of that week's statement. No release gives the time of the
estimates. The Treasury's page of the newest documents gave 15:00 ET in 2010, 2014, 2018 and
2026. So that time is assumed for every year (:data:`ESTIMATES_AT`).
"""

from __future__ import annotations

import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta

from labinacan.progress import Progress

from open_familyoffice.data.macro import fomc, releases
from open_familyoffice.data.macro.fomc import ET
from open_familyoffice.data.macro.refunding_pages import (
    PAST,
    START,
    Estimates,
    Quarter,
    Statement,
    estimates,
    index,
    statement,
)
from open_familyoffice.data.markets import web
from open_familyoffice.store.store import KNOWN, Bar

FAMILY = "refunding"  # the family of symbols in macro-calendar
STATEMENT, SIZES, ESTIMATES, BORROWING, AHEAD = SERIES = (
    "statement", "sizes", "estimates", "borrowing", "ahead")  # fmt: skip
HOST = "https://home.treasury.gov"
_ARCHIVE = (f"{HOST}/policy-issues/financing-the-government/quarterly-refunding"
            "/quarterly-refunding-archives")  # fmt: skip
INDEXES = {STATEMENT: f"{_ARCHIVE}/official-remarks-on-quarterly-refunding-by-calendar-year",
           ESTIMATES: f"{_ARCHIVE}/quarterly-refunding-financing-estimates"
                      "-by-calendar-year"}  # fmt: skip
ESTIMATES_AT = time(15, 0)  # the estimates' time in ET

Get = Callable[[str], str]  # reads one URL's text


@dataclass(frozen=True)
class Refunding:
    """One quarter's two releases.

    Attributes:
        quarter: The year and the quarter.
        estimates: The borrowing estimates.
        statement: The statement, or None when it is still to come.
    """

    quarter: Quarter
    estimates: Estimates
    statement: Statement | None

    @property
    def at(self) -> datetime:
        """The statement's time: its own day, at the time that the estimates gave."""
        told = self.estimates.statement
        return told if self.statement is None else datetime.combine(
            self.statement.day, told.timetz())  # fmt: skip

    @property
    def estimated(self) -> datetime:
        """The time of the estimates."""
        return datetime.combine(self.estimates.day, ESTIMATES_AT, tzinfo=ET)


def fetch(url: str) -> str:
    """One page's text, from the Treasury.

    Args:
        url: The page.

    Returns:
        Its HTML.
    """
    headers = {"User-Agent": web.AGENT}  # pragma: no mutate, equivalent: urllib fixes the case
    request = urllib.request.Request(url, headers=headers)  # noqa: S310 (fixed https host)
    with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310 (fixed https host)
        return web.read(response, "treasury refunding").decode()


def since(last: str | None) -> Quarter:
    """The first quarter that a pull must read.

    Args:
        last: The time of the newest bar that the store has, or None.

    Returns:
        The quarter before that bar's, because a bar needs the refunding before its own.
        :data:`START` with no bar.
    """
    if last is None:
        return START
    day = datetime.fromisoformat(last).astimezone(ET).date()
    quarter = (day.month - 1) // 3 + 1
    return max(START, (day.year, quarter - 1) if quarter > 1 else (day.year - 1, 4))


def read(get: Get, first: Quarter) -> list[Refunding]:
    """Each quarter's documents, with a progress line.

    Args:
        get: Reads one URL's text.
        first: The first quarter to read (:func:`since`).

    Returns:
        The refundings, in time order.
    """
    told, said = (index(get(INDEXES[kind])) for kind in (ESTIMATES, STATEMENT))
    quarters = sorted(q for q in told if q >= first)
    progress = Progress("Treasury refundings read", len(quarters))
    out = []
    for quarter in quarters:
        found = PAST.get(quarter) or estimates(get(HOST + told[quarter]))
        out.append(Refunding(quarter, found, statement(get(HOST + said[quarter]))
                             if quarter in said else None))  # fmt: skip
        progress.step()
    return out


def _named(found: list[Refunding]) -> list[tuple[datetime, date]]:
    """Each release that named a statement's day.

    Args:
        found: The refundings, in time order.

    Returns:
        The pairs ``(the release's time, the day it named)``, in time order.
    """
    out = []
    for r in found:
        out.append((r.estimated, r.estimates.statement.date()))
        if r.statement and r.statement.following:
            out.append((r.at, r.statement.following))
    return out


def ahead(found: list[Refunding], until: date) -> list[Bar]:
    """For each weekday, the weekdays to the next statement known on that day.

    Args:
        found: The refundings, in time order.
        until: The last day.

    Returns:
        The bars, at 00:00 ET, from the day after the first estimates. ``days`` is 1 on the
        eve and 0 on the day. It is :data:`fomc.NONE_KNOWN` when the newest release named no
        day, or a day that has passed.
    """
    named, out = _named(found), []
    day = found[0].estimates.day + timedelta(days=1)
    while day <= until:
        midnight = datetime.combine(day, time(0), tzinfo=ET)
        # No release comes out at midnight, so "<=" would give the same.
        target = [to for at, to in named if at < midnight][-1]  # pragma: no mutate
        if day.weekday() < 5:
            days = fomc.weekdays(day, target) if target >= day else fomc.NONE_KNOWN
            out.append(Bar(midnight.astimezone(UTC).isoformat(), {"days": float(days)}))
        day += timedelta(days=1)
    return out


def _less(new: float, old: float) -> float:
    """A change in USD billions, without the noise of a float's last digits.

    Args:
        new: The new amount.
        old: The old one.

    Returns:
        ``new`` less ``old``, to the nearest million.
    """
    return round(new - old, 3)


def _numbers(series: str, now: Refunding, before: Refunding | None) -> dict[str, float]:
    """One release's numbers, with their changes from the refunding before.

    Args:
        series: :data:`SIZES` or :data:`BORROWING`.
        now: The refunding.
        before: The refunding before it, or None.

    Returns:
        The fields, empty when the release gives none.
    """
    if series == BORROWING:
        numbers, old = dict(now.estimates.numbers), before.estimates.numbers if before else {}
        if numbers and "next_borrowing" in old:
            numbers["revision"] = _less(numbers["borrowing"], old["next_borrowing"])
        return numbers
    sizes = now.statement.sizes if now.statement else {}
    old = before.statement.sizes if before and before.statement else {}
    return dict(sizes) | {f"{name}_change": _less(size, old[name])
                          for name, size in sizes.items() if name in old}  # fmt: skip


def bars(found: list[Refunding], series: str, now: datetime) -> list[Bar]:
    """One series' bars.

    A pull that starts after :data:`START` reads its first refunding only for the next one's
    changes, so that one gives no bar.

    Args:
        found: The refundings, in time order (:func:`read`).
        series: One of :data:`SERIES`.
        now: The time of the pull. A release still to come isn't kept.

    Returns:
        The bars, in time order. Each has :data:`KNOWN`, except in ``ahead``, whose bars are
        known at their own time.

    Raises:
        ValueError: There is no such series.
    """
    if series not in SERIES:
        raise ValueError(f"{series!r} is not one of {FAMILY}'s series: {', '.join(SERIES)}")
    if series == AHEAD:
        return ahead(found, now.astimezone(ET).date())
    out, named = [], _named(found)
    for i, r in enumerate(found):
        before = found[i - 1] if i else None
        # The estimates and the statement come out at different times, and a statement can be
        # still to come when its estimates are out.
        monday = series in (ESTIMATES, BORROWING)
        at = r.estimated if monday else r.at
        if (before is None and r.quarter != START) or at > now or not (monday or r.statement):
            continue
        fields, known = {"released": 1.0}, at.timestamp()
        if series == ESTIMATES:
            known = releases.known(at.date())
        elif series == STATEMENT:
            known = min([known] + [told.timestamp() for told, day in named if day == at.date()])
        else:
            fields = _numbers(series, r, before)
        if fields:
            out.append(Bar(at.astimezone(UTC).isoformat(), fields | {KNOWN: known}))
    return out


_CACHE: dict[str, dict[str, str]] = {}  # the pages, by the hour they were read in


def cached(get: Get, now: datetime) -> Get:
    """A reader that asks for each page once an hour, however many series a pull has.

    Args:
        get: Reads one URL's text.
        now: The time of the pull.

    Returns:
        The reader.
    """
    hour = now.strftime("%Y-%m-%dT%H")
    if hour not in _CACHE:
        _CACHE.clear()
    pages = _CACHE.setdefault(hour, {})

    def read_once(url: str) -> str:
        """One page, from the cache if it is there.

        Args:
            url: The page.

        Returns:
            Its text.
        """
        if url not in pages:
            pages[url] = get(url)
        return pages[url]

    return read_once


def pull(series: str, last: str | None) -> list[Bar]:
    """One series' bars now, from the documents that it needs (:func:`since`).

    Args:
        series: One of :data:`SERIES`.
        last: The time of the newest bar that the store has, or None.

    Returns:
        The bars.
    """
    now = datetime.now(UTC)
    return bars(read(cached(fetch, now), since(last)), series, now)
