"""The bars of Yahoo's currency pairs that FRED shows to be false, left out of each read (#2292).

Each bar here has a close that the market did not have on its day. The harness pays the false
move as a return, and pays it back on the next bar. The list is short, and each bar has its
evidence. It is not a filter on the size of a move, because an extreme move may be real (#441).
AUDUSD's fall of 10 October 2008 is one, and FRED confirms it.

There are two kinds:

- **Swapped dates.** In EURUSD and USDJPY, Yahoo filed the bars of 1 to 12 August 2008 with the
  day and the month swapped. The bar of 12 August (12/08) is on 8 December (08/12). The pair has
  no bar on the August day, except on 8 August, where both dates are the same. The bar's range
  holds FRED's rate of its August day, and not that of the day it is filed on. A weekend day
  has no rate, so its bar has FRED's rate of the trading day before.
- **False closes.** The close is also the low of its bar. It is more than 3% below FRED's rates
  around it, and the next bar opens near those rates again.

The evidence is FRED's H.10 rate, the noon buying rate in New York, read on 2026-12-09. The list
holds no price from Yahoo, because Yahoo's values stay out of the repository (#340).

The store's files keep these bars as Yahoo sent them. ``Store.records`` leaves them out.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import TYPE_CHECKING, Any

from open_familyoffice import yahoo_fx

if TYPE_CHECKING:
    from open_familyoffice.units import Source

DATASET = "yahoo-finance"  # the dataset of every false bar


@dataclass(frozen=True)
class FalseBar:
    """One false daily bar, with the evidence against it.

    Attributes:
        day: The bar's date as Yahoo gives it, in London.
        rate: FRED's rate on that day, or on the trading day before when it has none.
        why: What the bar is.
    """

    day: date
    rate: float
    why: str


def _swapped(month: int, rate: float, august: float) -> FalseBar:
    """A bar of August 2008 that Yahoo filed on the 8th of another month.

    Args:
        month: The month it is filed in, which is its true day of August.
        rate: FRED's rate on the day it is filed on.
        august: FRED's rate on its true day, or on the trading day before.

    Returns:
        The false bar.
    """
    true = date(2008, 8, month)
    return FalseBar(date(2008, month, 8), rate, f"the bar of {true}, when FRED had {august}")


# FRED's series: DEXUSEU, DEXJPUS, DEXSZUS and DEXCAUS, in that order.
FALSE_BARS: Mapping[str, tuple[FalseBar, ...]] = {
    "EURUSD=X": (
        _swapped(1, 1.4717, 1.5567),
        _swapped(2, 1.4505, 1.5567),
        _swapped(4, 1.5705, 1.5569),
        _swapped(5, 1.5409, 1.5468),
        _swapped(7, 1.5653, 1.5341),
        _swapped(9, 1.4126, 1.5047),
        _swapped(10, 1.3680, 1.5047),
        _swapped(12, 1.2942, 1.4905),
    ),
    "USDJPY=X": (  # its bar of 2008-09-08 is real: FRED's 107.91 is in its range
        _swapped(1, 109.29, 107.59),
        _swapped(2, 107.34, 107.59),
        _swapped(4, 102.55, 108.23),
        _swapped(5, 103.87, 108.20),
        _swapped(7, 107.35, 109.44),
        _swapped(10, 99.73, 110.09),
        _swapped(12, 92.77, 109.78),
    ),
    "USDCHF=X": (
        FalseBar(date(2009, 2, 6), 1.1694, "a false close: FRED had 1.1566 on 2009-02-09"),
    ),
    "USDCAD=X": (
        FalseBar(date(2021, 1, 1), 1.2753, "a false holiday close: FRED had 1.2781 on 2021-01-04"),
    ),
}
_DAYS = {symbol: frozenset(b.day for b in bars) for symbol, bars in FALSE_BARS.items()}


def yahoo_day(line: Mapping[str, Any]) -> date:
    """The date that Yahoo gives a stored daily FX bar, whichever stamp the line has.

    A line stored before #933 has Yahoo's own stamp. A later one has the day before
    (:func:`yahoo_fx.restamp`).

    Args:
        line: A line of the series, with its ``time`` and ``values``.

    Returns:
        Yahoo's date, in London.

    Examples:
        >>> yahoo_day({"time": "2008-10-07T23:00:00+00:00", "values": {"Close": 1.0, "High": 1.0}})
        datetime.date(2008, 10, 8)
        >>> yahoo_day({"time": "2008-10-07T00:00:00+00:00", "values": {"Close": 1.0}})
        datetime.date(2008, 10, 8)
    """
    time = str(line["time"])
    close = yahoo_fx.day_of(time) if yahoo_fx.is_old(line) else datetime.fromisoformat(time)
    return close.date() + timedelta(days=1)


def without(source: Source, lines: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The lines of a daily series, with no false bar.

    Args:
        source: The series.
        lines: Its lines, in the order the tick wrote them.

    Returns:
        The other lines, in the same order. A series with no false bar gives ``lines`` itself.
    """
    days = _DAYS.get(source.symbol) if source.dataset == DATASET else None
    return lines if days is None else [line for line in lines if yahoo_day(line) not in days]
