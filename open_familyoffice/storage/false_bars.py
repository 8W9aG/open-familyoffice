"""Yahoo's bars that another source shows to be false, left out of each read (#2292).

Each bar here has a close that the market did not have on its day. The harness pays the false
move as a return, and pays it back on the next bar. The list is short, and each bar has its
evidence. It is not a filter on the size of a move, because an extreme move may be real (#441).
AUDUSD's fall of 10 October 2008 is one, and FRED confirms it.

There are two kinds in the currency pairs:

- **Swapped dates.** In EURUSD and USDJPY, Yahoo filed the bars of 1 to 12 August 2008 with the
  day and the month swapped. The bar of 12 August (12/08) is on 8 December (08/12). The pair has
  no bar on the August day, except on 8 August, where both dates are the same. The bar's range
  holds FRED's rate of its August day, and not that of the day it is filed on. A weekend day
  has no rate, so its bar has FRED's rate of the trading day before.
- **False closes.** The close is more than 3% away from FRED's rates around it, and the next bar
  opens near those rates again. Most are below those rates, and the close is also the low of its
  bar. The holiday close of CADUSD on 2021-01-01 is above them (#2859). Only the date is matched,
  so the direction does not matter.

The evidence is FRED's H.10 rate, the noon buying rate in New York, read on 2026-12-09. The list
holds no price from Yahoo, because Yahoo's values stay out of the repository (#340).

A share can have a false close too (#4569). The close of BBOX.L on 2026-12-21 is above the high of
its own bar. Alpha Vantage has a close inside the bar.

A fund's net asset value can be false on a day too (#5012, #5105). XSCDX fell by 8.6% on
2010-10-01 and by 5.5% on 2012-04-02, and was back on the next bar. The fund's price and those of
like funds rose on both days. XRCSX fell by 8.4% and XPCMX by 6.4% on 2026-12-07, and both were
back on the next bar. Their prices and six other PIMCO funds' net asset values barely moved.

A series can also have a first true day (:data:`FIRST_DAYS`, #2625). Each daily bar before it is
false, or has no dividends. Yahoo quotes MGC=F (micro gold futures) at a tenth of its scale up to
2012-04-25. So its bar of 2012-04-27 shows a gain of about 900%, which no one could trade.

Yahoo has the prices of some London shares from years before it has their dividends (#4569). A
return from those years would be too low, so the reads start when the dividends do.

A continuous future's daily bar on a weekend is also false (#3275). A continuous future's symbol
ends with :data:`FUTURE`. From 2026-11-29, Yahoo gives each one a small bar on each Sunday, at New
York's midnight. It holds only the first hours of Monday's session, which opens on Sunday evening,
and Monday's own bar holds those hours too. As a session of its own, it would make a roll rule
count one session too many (``futures_rolls.roll_bars``). It would also be a return of its own. A
future's hourly bars on a Sunday evening are true, so only the daily bars are left out.

A currency pair's daily bar that Yahoo dates on a Saturday or a Sunday is also false (#4821). A
pull at the weekend gets the weekend's quote as such a bar, and ``yahoo_fx.restamp`` dates it
Friday or Saturday. Yahoo's own history has no such bar in any year from 2003. The next pull has
the true bar of Friday's session, dated Sunday, which opens at the false bar's close. With both,
a rule that counts bars would count one session twice.

The store's files keep these bars as Yahoo sent them. ``Store.records`` leaves them out.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime
from typing import TYPE_CHECKING, Any

from open_familyoffice.data.markets import yahoo_fx

if TYPE_CHECKING:
    from open_familyoffice.units import Source

DATASET = "yahoo-finance"  # the dataset of every false bar


@dataclass(frozen=True)
class FalseBar:
    """One false daily bar, with the evidence against it.

    Attributes:
        day: The bar's date as Yahoo gives it, in London.
        rate: FRED's rate on that day, or on the trading day before when it has none. None for a
            share or a fund, whose prices from other sources stay out of the repository too.
        why: What the bar is.
    """

    day: date
    rate: float | None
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


# FRED's series: DEXUSEU, DEXJPUS, DEXSZUS and DEXCAUS, in that order. CADUSD's rate is the inverse
# of DEXCAUS, which gives Canadian dollars to the US dollar.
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
    "CADUSD=X": (  # the mirror of USDCAD's bar, and 3.3% above FRED's rate (#2859)
        FalseBar(
            date(2021, 1, 1), 0.7841, "a false holiday close: FRED had 1.2753 and then 1.2781 CAD"
        ),
    ),
    "BBOX.L": (
        FalseBar(date(2026, 12, 21), None, "a false close, above the high of its own bar (#4569)"),
    ),
    "XSCDX": (  # the net asset value of SCD
        FalseBar(date(2010, 10, 1), None, "8.6% down, and like funds rose 0.6% to 1.0% (#5012)"),
        FalseBar(date(2012, 4, 2), None, "5.5% down, and like funds rose 1.0% to 1.2% (#5012)"),
    ),
    "XRCSX": (  # the net asset value of RCS
        FalseBar(
            date(2026, 12, 7), None, "8.4% down, back the next bar, price and peers flat (#5105)"
        ),
    ),
    "XPCMX": (  # the net asset value of PCM
        FalseBar(
            date(2026, 12, 7), None, "6.4% down, back the next bar, price and peers flat (#5105)"
        ),
    ),
}
_DAYS = {symbol: frozenset(b.day for b in bars) for symbol, bars in FALSE_BARS.items()}
# The first daily bar to read, by Yahoo symbol. The earlier bars are false or have no dividends.
# Yahoo's first dividend of IUKP.L is on 2013-01-23, and of SLXX.L and IHYG.L on 2013-02-20
# (#4599). Those of the other London shares are from November 1992 to April 1993. The bars of
# SGRO.L before 1990 are also on a false scale.
FIRST_DAYS: Mapping[str, date] = {
    "MGC=F": date(2012, 4, 27),  # a tenth of the scale before
    "IUKP.L": date(2013, 1, 1),
    "IHYG.L": date(2013, 1, 1),
    "SLXX.L": date(2013, 1, 1),
    "LAND.L": date(1993, 1, 1),
    "BLND.L": date(1993, 1, 1),
    "SGRO.L": date(1993, 1, 1),
}
FUTURE = "=F"  # the end of the Yahoo symbol of each continuous future
SATURDAY = 5  # date.weekday() of a Saturday. Sunday is 6.


def _weekday(line: dict[str, Any]) -> bool:
    """Whether a US daily bar's stamp is on a weekday.

    Args:
        line: The bar's line. A US bar's time is New York's midnight, on the same date in UTC.

    Returns:
        True from Monday to Friday.
    """
    return datetime.fromisoformat(line["time"]).weekday() < SATURDAY


def _pair_weekday(line: dict[str, Any]) -> bool:
    """Whether Yahoo dates a currency pair's daily bar on a weekday.

    Args:
        line: The bar's line, in any form that ``yahoo_fx.yahoo_date`` reads.

    Returns:
        True from Monday to Friday. Since August 2010, the store dates those bars from Sunday to
        Thursday.
    """
    return yahoo_fx.yahoo_date(line).weekday() < SATURDAY


def without(source: Source, lines: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The lines of a daily series, with no false bar.

    Args:
        source: The series.
        lines: Its lines, in the order the tick wrote them.

    Returns:
        The other lines, in the same order. A series with no kind of false bar gives ``lines``
        itself.
    """
    if source.dataset != DATASET:
        return lines
    if source.symbol.endswith(FUTURE):
        lines = [line for line in lines if _weekday(line)]
    if source.symbol.endswith(yahoo_fx.SUFFIX):
        lines = [line for line in lines if _pair_weekday(line)]
    first = FIRST_DAYS.get(source.symbol)
    if first is not None:  # the bar's time is midnight in New York, or in London in the winter
        return [line for line in lines if datetime.fromisoformat(line["time"]).date() >= first]
    days = _DAYS.get(source.symbol)
    if days is None:
        return lines
    return [line for line in lines if yahoo_fx.yahoo_date(line) not in days]
