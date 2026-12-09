"""Yahoo's daily bars of a currency pair, stamped on the day of their close (#933).

Yahoo's daily bar for a pair such as ``EURUSD=X``, dated D, has its ``Open`` and ``Close``
sampled at D 00:00 UTC. That is the close of day D − 1. Its ``High`` and ``Low`` come from D
itself, up to 17 hours after that close (#933's measurement, against Yahoo's hourly bars). So:

- :func:`restamp` dates each daily bar D − 1 at 00:00 UTC, the day whose close it is. With the
  1-day back-fill delay (``fetchers.BACKFILL``), it is public at D 00:00 UTC, when its close
  was struck. It then lines up with SPY's and BTC's day.
- It drops ``High`` and ``Low``, which are later than the close. Keeping them would let a rule
  read up to 17 hours ahead.

yfinance stamps the bar at 00:00 in London. In summer that is D − 1 23:00 UTC, so each stamp is
first moved to the start of its London day.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Any
from zoneinfo import ZoneInfo

if TYPE_CHECKING:  # the store reads this module through false_bars, so it can't import the store
    from open_familyoffice.store import Bar

SUFFIX = "=X"  # Yahoo's suffix for a currency pair's symbol, such as EURUSD=X
LATER = ("High", "Low")  # the fields from day D, after the close: dropped
LONDON = ZoneInfo("Europe/London")  # the zone of yfinance's stamp for a pair's daily bar


def day_of(time: str) -> datetime:
    """The UTC day of the close that a daily FX bar holds: the day before its London date.

    Args:
        time: The bar's time as yfinance stamps it, ISO 8601 with a zone.

    Returns:
        That day, at 00:00 UTC.

    Examples:
        >>> day_of("2026-12-01T00:00:00+00:00").isoformat()  # winter: London is UTC
        '2026-11-30T00:00:00+00:00'
        >>> day_of("2026-06-30T23:00:00+00:00").isoformat()  # summer: 1 July 00:00 in London
        '2026-06-30T00:00:00+00:00'
    """
    london = datetime.fromisoformat(time).astimezone(LONDON).date()
    return datetime(london.year, london.month, london.day, tzinfo=UTC) - timedelta(days=1)


def restamp(bars: Iterable[Bar]) -> list[Bar]:
    """Daily FX bars, each dated on its close's day, with no ``High`` or ``Low``.

    Args:
        bars: Yahoo's daily bars of a currency pair, as yfinance stamps them.

    Returns:
        The bars, each at :func:`day_of` its time, without :data:`LATER`'s fields.
    """
    return [replace(b, time=day_of(b.time).isoformat(),
                    values={k: v for k, v in b.values.items() if k not in LATER})
            for b in bars]  # fmt: skip


def is_old(line: Mapping[str, Any]) -> bool:
    """Whether a stored line of a daily FX series is in the old form, before :func:`restamp`.

    The old form kept ``High`` and ``Low``. :func:`restamp` drops them, so a line without them
    is already restamped, and must not be moved a second day.

    Args:
        line: A line of the series' file, with its ``values``.

    Returns:
        True when it holds ``High`` or ``Low``.
    """
    return any(k in line["values"] for k in LATER)
