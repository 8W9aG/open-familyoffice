"""Alpha Vantage's earnings and IPO calendars, with a copy of each kept every day (#1406).

Both calendars give only the events still to come. An expected date moves, and the calendar
doesn't say what it gave before. So each pull saves the whole reply, unchanged, in the store as
``calendars/alpha-vantage/<symbol>/<time of the pull>.csv.gz``. No later pull changes a copy. The
copies are the record of what was expected at each time (:func:`expected`). A day with no copy
can't be read later.

The dataset has a symbol for each calendar (:data:`CALENDARS`). A pull adds one bar, at the time
of the pull:

- ``companies`` is the number of events in the calendar.
- ``week`` is the number of events expected in the :data:`WEEK` days from that day in New York.
- ``moved`` is the number of events whose date is not the one in the copy before. The first bar
  has no ``moved``. An event that is new, or that left the calendar, doesn't count.

The terms grant personal, non-commercial use, so nothing from the calendars reaches the site.
"""

from __future__ import annotations

import csv
import gzip
import io
import json
import os
import time
import urllib.parse
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

from open_familyoffice.data.markets import web
from open_familyoffice.data.markets.alpha_vantage_intraday import GAP, NEW_YORK, URL
from open_familyoffice.storage.files import write_atomic
from open_familyoffice.store.store import Bar

DATASET = "alpha-vantage-calendars"  # the dataset's id in the registry
FOLDER = Path("calendars") / "alpha-vantage"  # the copies' folder, under the store's root
SUFFIX = ".csv.gz"
STAMP = "%Y-%m-%dT%H%M%SZ"  # a copy's name: the time of its pull in UTC, which sorts by time
WEEK = 7  # the days that the field ``week`` counts
# Alpha Vantage gives an empty reply to a good request now and then. So a pull asks again.
TRIES = 3  # the most requests of one pull
WAIT = 20.0  # the pause before each request after the first, in seconds

Row = dict[str, str]  # one event, by the calendar's own column names
Get = Callable[[dict[str, str]], str]  # reads one query's reply as text


@dataclass(frozen=True)
class Calendar:
    """One of the calendars.

    Attributes:
        query: The request's fields, with no key.
        date: The column with an event's expected date, as YYYY-MM-DD.
        event: The columns that name an event, whatever its date.
        can_be_empty: Whether a calendar with no event can be true.
    """

    query: dict[str, str]
    date: str
    event: tuple[str, ...]
    can_be_empty: bool = False


CALENDARS = {
    # The replies for 3 and 6 months hold a part of the reply for 12 months.
    "earnings": Calendar({"function": "EARNINGS_CALENDAR", "horizon": "12month"}, "reportDate",
                         ("symbol", "fiscalDateEnding")),
    "ipo": Calendar({"function": "IPO_CALENDAR"}, "ipoDate", ("symbol",), can_be_empty=True),
}  # fmt: skip


def get(query: dict[str, str]) -> str:
    """One query's reply.

    Args:
        query: The query's fields, with no key.

    Returns:
        The reply's text: a CSV, or a JSON note such as the one for the rate limit.

    Raises:
        FetchSkipped: ALPHA_VANTAGE_API_KEY isn't set.
    """
    from open_familyoffice.data.markets.fetchers import FetchSkipped  # fetchers imports this module

    key = os.environ.get("ALPHA_VANTAGE_API_KEY")
    if not key:
        raise FetchSkipped("no key: set ALPHA_VANTAGE_API_KEY")
    url = f"{URL}?{urllib.parse.urlencode(query | {'apikey': key})}"
    with urllib.request.urlopen(url, timeout=60) as response:  # noqa: S310 (a fixed https URL)
        return web.read(response, DATASET).decode()


def events(calendar: Calendar, text: str) -> list[Row]:
    """A calendar's events.

    Args:
        calendar: The calendar.
        text: Its CSV.

    Returns:
        The rows, in the reply's order.

    Raises:
        ValueError: The text is a JSON note, or a CSV without the columns that this module reads.
    """
    if text.startswith("{"):
        raise ValueError(f"no calendar: {web.note(json.loads(text))}")
    reader = csv.DictReader(io.StringIO(text), restval="")  # a short row has empty ends
    if missing := {calendar.date, *calendar.event} - set(reader.fieldnames or ()):
        raise ValueError(f"the calendar has no column {', '.join(sorted(missing))}")
    return list(reader)


def ask(calendar: Calendar, read: Get) -> tuple[str, list[Row]]:
    """Request a calendar, again when the reply has no event, up to :data:`TRIES` times.

    Args:
        calendar: The calendar.
        read: Reads one query's reply.

    Returns:
        The reply's text and its events (:func:`events`).

    Raises:
        ValueError: The last reply has no calendar, or has no event where that can't be true.
    """
    for attempt in range(TRIES):
        time.sleep(WAIT if attempt else GAP)
        text = read(calendar.query)
        try:
            rows = events(calendar, text)
        except ValueError:
            if attempt == TRIES - 1:
                raise
            continue
        if rows:
            return text, rows
    if not calendar.can_be_empty:
        raise ValueError(f"the calendar has no event in {TRIES} replies")
    return text, rows


def expected(root: Path, symbol: str, as_of: datetime) -> list[Row] | None:
    """The events as a calendar gave them at a time: its newest copy by then.

    Args:
        root: The store's root.
        symbol: One of :data:`CALENDARS`.
        as_of: The time. A copy saved later is not read.

    Returns:
        The events, or None when there is no copy by then.
    """
    last = as_of.astimezone(UTC).strftime(STAMP) + SUFFIX
    names = [p.name for p in (root / FOLDER / symbol).glob(f"*{SUFFIX}") if p.name <= last]
    if not names:
        return None
    raw = (root / FOLDER / symbol / max(names)).read_bytes()
    return events(CALENDARS[symbol], web.gunzip(raw, DATASET, web.MAX_BYTES).decode())


def bar(calendar: Calendar, rows: list[Row], before: list[Row] | None, now: datetime) -> Bar:
    """One copy's bar.

    Args:
        calendar: The calendar.
        rows: The copy's events.
        before: The events of the copy before it, or None for the first copy.
        now: The time of the pull.

    Returns:
        The bar, with the fields that the module describes.
    """
    today = now.astimezone(NEW_YORK).date()
    first, end = today.isoformat(), (today + timedelta(days=WEEK)).isoformat()
    # ISO dates compare as text, so a date that the reply leaves empty is in no week.
    values = {"companies": float(len(rows)),
              "week": float(sum(first <= row[calendar.date] < end for row in rows))}  # fmt: skip
    if before is not None:
        old = {tuple(row[c] for c in calendar.event): row[calendar.date] for row in before}
        new = {tuple(row[c] for c in calendar.event): row[calendar.date] for row in rows}
        values["moved"] = float(sum(old.get(event, day) != day for event, day in new.items()))
    return Bar(now.astimezone(UTC).isoformat(), values)


def fetch(symbol: str, horizon: str, last: str | None, root: Path | None = None,
          read: Get = get, now: datetime | None = None) -> list[Bar]:  # fmt: skip
    """Save a copy of a calendar, and give its bar.

    Args:
        symbol: One of :data:`CALENDARS`.
        horizon: Unused: a calendar has no horizon.
        last: Unused: a pull always reads the whole calendar.
        root: The store's root, where the copies are kept (``fetchers.ROOTED``).
        read: Reads one query's reply.
        now: The time of the pull, or None for the clock's.

    Returns:
        The one bar.

    Raises:
        ValueError: There is no such calendar, or no root to keep the copy in.
    """
    del horizon, last  # each pull reads all of the calendar
    if symbol not in CALENDARS:
        raise ValueError(f"{symbol!r} is not one of {', '.join(CALENDARS)}")
    if root is None:
        raise ValueError(f"no store root: {DATASET} keeps its copies in the store")
    calendar = CALENDARS[symbol]
    text, rows = ask(calendar, read)
    # Read the clock after the reply, so that a copy is never dated before it.
    now = now or datetime.now(UTC)  # pragma: no mutate, equivalent: a local time converts the same
    before = expected(root, symbol, now)
    name = now.astimezone(UTC).strftime(STAMP) + SUFFIX
    write_atomic(root / FOLDER / symbol / name, gzip.compress(text.encode(), mtime=0))
    return [bar(calendar, rows, before, now)]
