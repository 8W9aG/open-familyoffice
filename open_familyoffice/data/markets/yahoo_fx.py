"""Yahoo's daily bars of a currency pair, stamped on the day of their close (#933, #2314).

Yahoo's daily bar for a pair such as ``EURUSD=X`` has a London date D. When its close was struck
depends on the date (#2314's measurement of all seven pairs):

- **From 2010-08-04 (:data:`CUTOVER`).** The ``Open`` and ``Close`` are sampled at D 00:00 UTC.
  That is the close of day D − 1. Its ``High`` and ``Low`` come from D itself, up to 17 hours
  after that close (#933's measurement, against Yahoo's hourly bars).
- **Before 2010-08-04.** The ``Close`` is struck at the end of D, and is the next bar's open.
  ``High`` and ``Low`` come from D, before the close. Between 2009-07-22 and 2009-10-22 most
  bars are in neither form, and some are in the later one. All of them are dated D. A bar
  dated one day late is only stale, but a bar dated one day early is a look-ahead.

So :func:`restamp` dates each bar at 00:00 UTC on the day of its close:

- A bar from :data:`CUTOVER` on is dated D − 1, without ``High`` and ``Low``. With the 1-day
  back-fill delay (``fetchers.BACKFILL``), it is public at D 00:00 UTC, when its close was struck.
  It then lines up with SPY's and BTC's day. Keeping ``High`` and ``Low`` would let a rule read up
  to 17 hours ahead.
- A bar before :data:`CUTOVER` is dated D, with all its fields.
- The bar of :data:`CUTOVER` is dropped. Its close is the close of the bar before, struck at the
  same time, and both would be dated 2010-08-03.

yfinance stamps the bar at 00:00 in London. In summer that is D − 1 23:00 UTC, so each stamp is
first moved to its London date.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from typing import TYPE_CHECKING, Any
from zoneinfo import ZoneInfo

if TYPE_CHECKING:  # the store reads this module through false_bars, so it can't import the store
    from open_familyoffice.store.store import Bar

SUFFIX = "=X"  # Yahoo's suffix for a currency pair's symbol, such as EURUSD=X
LATER = ("High", "Low")  # the fields from day D, after the close from CUTOVER on: dropped
LONDON = ZoneInfo("Europe/London")  # the zone of yfinance's stamp for a pair's daily bar
CUTOVER = date(2010, 8, 4)  # the first bar whose close is struck at the start of its day (#2314)


def london(time: str) -> date:
    """The London date of a time, which is Yahoo's date of a daily FX bar as yfinance stamps it.

    Args:
        time: The time, ISO 8601 with a zone.

    Returns:
        The date in London.

    Examples:
        >>> london("2026-06-30T23:00:00+00:00")  # summer: 1 July 00:00 in London
        datetime.date(2026, 7, 1)
    """
    return datetime.fromisoformat(time).astimezone(LONDON).date()


def stamp(day: date, values: Mapping[str, float]) -> tuple[str, dict[str, float]] | None:
    """The time and the values of the bar that Yahoo dates ``day``, dated on its close's day.

    Args:
        day: Yahoo's date of the bar, in London.
        values: The bar's values.

    Returns:
        The time, at 00:00 UTC, and the values that are kept. None for the bar of
        :data:`CUTOVER`, which is dropped.

    Examples:
        >>> stamp(date(2026, 12, 1), {"Close": 1.1, "High": 1.2})
        ('2026-11-30T00:00:00+00:00', {'Close': 1.1})
        >>> stamp(date(2008, 12, 1), {"Close": 1.1, "High": 1.2})
        ('2008-12-01T00:00:00+00:00', {'Close': 1.1, 'High': 1.2})
    """
    if day == CUTOVER:
        return None
    if day < CUTOVER:  # pragma: no mutate, equivalent: CUTOVER itself returned above
        return datetime(day.year, day.month, day.day, tzinfo=UTC).isoformat(), dict(values)
    close = datetime(day.year, day.month, day.day, tzinfo=UTC) - timedelta(days=1)
    return close.isoformat(), {k: v for k, v in values.items() if k not in LATER}


def restamp(bars: Iterable[Bar]) -> list[Bar]:
    """Daily FX bars, each dated on its close's day, as :func:`stamp` gives.

    Args:
        bars: Yahoo's daily bars of a currency pair, as yfinance stamps them.

    Returns:
        The bars, each at the time :func:`stamp` gives for its London date, without the bar of
        :data:`CUTOVER`.
    """
    stamped = ((b, stamp(london(b.time), b.values)) for b in bars)
    return [replace(b, time=s[0], values=s[1]) for b, s in stamped if s is not None]


def yahoo_date(line: Mapping[str, Any]) -> date:
    """Yahoo's London date of a stored line of a daily FX series, in any of its forms.

    A line with ``High`` or ``Low`` can have the yfinance stamp, which the tick stored until
    #933 merged. It can also be a bar before :data:`CUTOVER` that :func:`restamp` dated on its
    own day.
    Either way, its London date is Yahoo's date. A line without them is dated the day before
    Yahoo's date. That is the form :func:`restamp` gives from :data:`CUTOVER` on. It is also the
    form that #933's restamp gave every bar, before #2314.

    Args:
        line: A line of the series' file, with its ``time`` and ``values``.

    Returns:
        Yahoo's date, in London.

    Examples:
        >>> yahoo_date({"time": "2008-10-07T23:00:00+00:00", "values": {"Close": 1.0, "Low": 1.0}})
        datetime.date(2008, 10, 8)
        >>> yahoo_date({"time": "2008-10-07T00:00:00+00:00", "values": {"Close": 1.0}})
        datetime.date(2008, 10, 8)
    """
    time = str(line["time"])
    if any(k in line["values"] for k in LATER):
        return london(time)
    return datetime.fromisoformat(time).date() + timedelta(days=1)


def migrate(line: Mapping[str, Any]) -> dict[str, Any] | None:
    """A stored line of a daily FX series in the form that :func:`restamp` gives.

    Only a line with ``High`` or ``Low`` can be in the yfinance stamp, so only such a line moves.
    A line without them is already restamped and comes back as it is, so a second migration
    changes nothing. A line that #933's restamp dated a day early before :data:`CUTOVER` also has
    neither field, and stays as it is. Only a fresh pull between #933 and #2314 made such lines,
    and the Volume has none. Clear a store that has them, and pull its pairs again.

    Args:
        line: A line of the series' file, with its ``time`` and ``values``.

    Returns:
        The line at its new time, with the values that :func:`stamp` keeps and its other keys,
        such as ``seen_at``, as they are. None for the bar of :data:`CUTOVER`.
    """
    if not any(k in line["values"] for k in LATER):
        return dict(line)
    stamped = stamp(london(str(line["time"])), line["values"])
    return None if stamped is None else {**line, "time": stamped[0], "values": stamped[1]}


def is_old(line: Mapping[str, Any]) -> bool:
    """Whether :func:`migrate` changes or drops a stored line of a daily FX series.

    Args:
        line: A line of the series' file, with its ``time`` and ``values``.

    Returns:
        True when the line isn't in the form that :func:`restamp` gives.
    """
    return migrate(line) != line
