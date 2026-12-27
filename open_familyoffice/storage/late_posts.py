"""The FRED series that FRED posts after the day ALFRED gives them, dated when posted (#2297).

ALFRED, FRED's archive, dates each vintage, and ``fetchers.fred_known`` takes a vintage as known
from the start of the next day in UTC. That is right only when the vintage's date is the day of
the post. For the series in :data:`LATE`, ALFRED mostly gives the observation's own date, and FRED
posts the value during the next business day.

The evidence is the tick's own log on the Volume, read on 2026-12-09. The tick pulls each series
at 00:07 UTC each day. From 2026-11-29 to 2026-12-09 it saw 7 new values of each series. It also
saw 4 revisions of the VIX. Each one was missing from a pull that came after its ``known``.
Friday 2026-12-04's values had a ``known`` of Saturday. The first pull that had them was Tuesday's.
On the same days ``T10Y2Y`` and ``T10YIE`` were never missing, and ALFRED dates those on the
observation's day too. So this is a list, and not a rule for each series with such dates.

``VXVCLS``, Cboe's three-month index, joined on 2026-12-24 (#4098). FRED posts it in the same
release as the VIX, "CBOE Market Statistics". It updated the two one second apart on 2026-12-23,
at 14:37 UTC. That post brought the value of 22 December, whose ``known`` was 00:00 UTC on the
23rd. In the 700 days before, 481 of 482 values had the same first vintage date as the VIX's.

The other ICE BofA spreads joined on 2026-12-27 (#1716). FRED posts them in the same release as
``BAMLH0A0HYM2``, "ICE BofA Indices". On 2026-12-24 it updated five of them within 23 seconds, at
17:17 UTC, with the value of 23 December. ALFRED's vintages date that value on the 23rd.

The rule, where a business day is one on which the US federal government is open:

- **The first vintage of an observation** is known no earlier than the end of the next business day
  after the observation's date. ALFRED dates many VIX values from 2010 to 2017 on the day of the
  post. Those are that late already, and don't move.
- **A revision** is known no earlier than the end of the next business day after its vintage's date.
  ALFRED dated the 4 revisions on 2026-12-07, and FRED posted them on 2026-12-08.

The store's files keep the times as the fetcher made them, because the Volume is append-only.
``Store.records`` gives the corrected ones. Apply the rule once only: a second pass would move each
revision again.
"""

from __future__ import annotations

import functools
import math
from datetime import UTC, date, datetime, time, timedelta
from typing import TYPE_CHECKING, Any

from open_familyoffice.data.macro.cot_calendar import closed
from open_familyoffice.store.records import KNOWN

if TYPE_CHECKING:
    from open_familyoffice.units import Source

DATASET = "fred"  # the dataset of every late series
# Posted on the business day after their date.
LATE = frozenset({
    "BAMLC0A0CM", "BAMLC0A1CAAA", "BAMLC0A2CAA", "BAMLC0A3CA", "BAMLC0A4CBBB", "BAMLH0A0HYM2",
    "BAMLH0A1HYBB", "BAMLH0A2HYB", "BAMLH0A3HYC", "BAMLHE00EHYIOAS", "VIXCLS",
    "VXVCLS"})  # fmt: skip
DAY = timedelta(days=1)


@functools.cache
def posted(day: date) -> float:
    """The end of the next business day after ``day``, by when FRED has posted its value.

    Args:
        day: The observation's date, or a revision's vintage date.

    Returns:
        00:00 UTC after that business day, in seconds since 1970.

    Examples:
        >>> datetime.fromtimestamp(posted(date(2026, 12, 4)), UTC).isoformat()  # a Friday
        '2026-12-08T00:00:00+00:00'
    """
    post = day + DAY
    while closed(post):
        post += DAY
    return datetime.combine(post + DAY, time(), UTC).timestamp()


def corrected(source: Source, lines: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The lines of a series, with no value known before FRED posted it.

    Args:
        source: The series.
        lines: Its lines as the file has them, in the order the tick wrote them.

    Returns:
        The lines, in the same order. A line with no :data:`KNOWN` stays as it is, because it
        counts from when the tick saw it. A series that isn't in :data:`LATE` gives ``lines``
        itself.
    """
    if source.dataset != DATASET or source.symbol not in LATE:
        return lines
    first: dict[str, float] = {}  # each observation's first vintage
    for line in lines:
        known = line["values"].get(KNOWN, math.inf)
        first[line["time"]] = min(known, first.get(line["time"], known))
    return [_moved(line, first[line["time"]]) if KNOWN in line["values"] else line
            for line in lines]  # fmt: skip


def _moved(line: dict[str, Any], first: float) -> dict[str, Any]:
    """A line with its :data:`KNOWN` no earlier than the post.

    Args:
        line: The line, which has a :data:`KNOWN`.
        first: The :data:`KNOWN` of its observation's first vintage.

    Returns:
        A new line.
    """
    known, day = line["values"][KNOWN], date.fromisoformat(line["time"][:10])
    if known > first:  # a revision: its vintage's date is the day before its KNOWN
        day = max(day, datetime.fromtimestamp(known, UTC).date() - DAY)
    return {**line, "values": {**line["values"], KNOWN: max(known, posted(day))}}
