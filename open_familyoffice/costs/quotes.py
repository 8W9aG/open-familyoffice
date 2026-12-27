"""A ticker's quoted spread, from a published source, in place of the estimate (#841).

The harness estimates each month's spread from daily ranges (``spreads.py``). A range-based
estimate is mostly volatility when the true spread is tiny. It puts SPY at 25 to 45 basis
points, where its quoted spread is under one. On hourly bars, it puts GLD at about 10 basis
points and EURUSD at about 3, where the quoted spread is 1 (#1175). So the ticker of a
liquid fund, a large stock (#2302) or a currency pair can give its quoted spread in the
registry. It names the page that states the spread and the day it was read. The spread holds
from ``since``. Before decimalisation, a spread was a sixteenth or an eighth of a dollar, so
the estimate stays for the months before ``since``.

A month with neither an estimate nor a quoted spread is charged none. Yahoo's daily bars of a
currency pair have no high or low after 2010-08-03 (#933), so they give no estimate. So each
pair's ``since`` is 2010-09-01, the first month without one (#1358).

Some hourly bars keep the quoted spread at their own close (:data:`BAR_SPREAD`, #3296), as
Dukascopy's do from 2003. That quote is a bank's, on its own dealing venue. A retail client can
pay more, so it is only a lower bound. From 2013, EURUSD's median is about 0.2 to 0.4 basis
points, where the registry's published minimum is 1. So a fill on such a bar pays the wider of
the bar's quote and the registry's spread (:func:`own_spreads`). This holds before ``since`` too.

The volume of such a bar is the bank's own, not the market's, and the feed states no unit for it.
So it can't cap a fill at a share of what traded (#383), and :func:`traded` leaves it out (#3910).
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any

from open_familyoffice.fields import RegistryError, https, positive, read_fields

if TYPE_CHECKING:
    from open_familyoffice.units import Source  # units imports this module

BAR_SPREAD = "Spread"  # a bar's field: its quoted spread at its close, in units of the price
QUOTING = frozenset({"dukascopy"})  # the datasets whose hourly bars have BAR_SPREAD


@dataclass(frozen=True)
class Spread:
    """A quoted spread, and where it comes from.

    Attributes:
        bps: The spread, in basis points of the price.
        since: The first day it holds.
        source: The page that states it.
        checked: The day the page was read.
    """

    bps: float
    since: date
    source: str
    checked: date


def _day(path: Path, name: str, value: Any) -> date:
    """A field's date, from YAML's date or an ISO 8601 text.

    Args:
        path: The ticker's file, for the error.
        name: The field's name, for the error.
        value: The value.

    Returns:
        The date.

    Raises:
        RegistryError: The value isn't a date.
    """
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value))
    except ValueError:
        raise RegistryError(f"{path}: spread.{name} {value!r} is not a date") from None


def spread(path: Path, value: Any) -> Spread:
    """Read a ticker's ``spread`` block.

    Args:
        path: The ticker's file, for the error.
        value: The parsed block.

    Returns:
        The spread.
    """
    f = read_fields(path, value, {"bps", "since", "source", "checked"}, set())
    return Spread(positive(path, "spread.bps", f["bps"]), _day(path, "since", f["since"]),
                  https(path, f["source"]), _day(path, "checked", f["checked"]))  # fmt: skip


def quoted(estimated: Mapping[str, float], quote: Spread | None,
           months: Iterable[str]) -> dict[str, float]:  # fmt: skip
    """Each month's spread: the quoted one from its ``since``, else the estimate.

    Args:
        estimated: The estimated spread of each month ("YYYY-MM"), as a share of the price.
        quote: The ticker's quoted spread, or None.
        months: Every month the run trades in.

    Returns:
        The spread of each month, as a share of the price.
    """
    if quote is None:
        return dict(estimated)
    start = quote.since.strftime("%Y-%m")
    out = {m: s for m, s in estimated.items() if m < start}
    out |= {m: quote.bps / 10_000 for m in months if m >= start}
    return out


def own_spreads(bars: Iterable[tuple[datetime, Mapping[str, float]]],
            quote: Spread | None) -> dict[datetime, float]:  # fmt: skip
    """Each bar's spread, where the bar keeps its own quote (#3296).

    Args:
        bars: Each bar's stamp and fields.
        quote: The ticker's quoted spread from the registry, or None. It is the least that a
            fill pays, whatever its ``since``.

    Returns:
        The spread at each bar with a quote and a close above 0, as a share of the close: the
        wider of the bar's and the registry's. It is empty when ``quote`` is None, because a
        bank's quote alone is only a lower bound. A crossed quote, below 0, gives the registry's.
    """
    if quote is None:
        return {}
    least = quote.bps / 10_000
    return {t: max(v[BAR_SPREAD] / v["Close"], least)
            for t, v in bars if BAR_SPREAD in v and v.get("Close", 0.0) > 0}  # fmt: skip


def traded(bars: Iterable[tuple[datetime, Mapping[str, float]]]) -> dict[datetime, float]:
    """Each bar's volume, where it is the market's own and so can cap a fill (#383, #3910).

    Args:
        bars: Each bar's stamp and fields.

    Returns:
        The volume at each bar that has one. A bar with a dealer's quote (:data:`BAR_SPREAD`)
        has the dealer's own volume, so it is left out, and its fills aren't capped.
    """
    return {t: v["Volume"] for t, v in bars if "Volume" in v and BAR_SPREAD not in v}


def hourly_key(source: Source, quote: Spread | None) -> str:
    """An hourly source as a record's cost context hashes it (``backtests.context_fingerprint``).

    Args:
        source: The ticker's hourly source.
        quote: The ticker's quoted spread from the registry, or None.

    Returns:
        The dataset and the symbol. A dataset of a dealer's bars is marked when their own quotes
        set the fills' cost, and always as uncapped, because their volume caps no fill (#3910).
    """
    name = f"{source.dataset}/{source.symbol}"
    if source.dataset not in QUOTING:
        return name
    return name + (" at its quotes" if quote is not None else "") + " uncapped"
