"""A source's symbol with a window of dates, ``SYMBOL@FROM..TO`` (#1352, #2531).

A window keeps only the bars from FROM to TO, both dates included. Alpha Vantage gives a
reused symbol's history for its last company only, so ``DD@..2017-08-31`` keeps the old
DuPont's bars. A new holding company can take over a company. The new company then files
under its own CIK. So one ticker names a dataset twice, as ExxonMobil does with
``34088@..2026-06-30`` and ``2115436@2026-07-01..`` (#2531). Each fetcher keeps only the bars
in its window, and a reader joins the parts in date order (:func:`symbols`, :func:`joined`).

A window can also be by filing date, ``SYMBOL@filed-DATE..`` (#4333). It keeps every period,
but reads no filing from before DATE. Merck took over Schering-Plough's CIK, and then filed its
own earlier years under it. So ``310158@filed-2009-11-03..`` has Merck's 2007, and nothing of
Schering-Plough's. Such a part can have the same period ends as the part before it.
"""

from __future__ import annotations

import functools
import re
from collections.abc import Callable, Sequence
from datetime import date
from typing import TYPE_CHECKING, Any

from open_familyoffice.store.records import KNOWN

if TYPE_CHECKING:
    from open_familyoffice.store.store import Bar
    from open_familyoffice.units import Ticker

WINDOW, SPAN = "@", ".."  # SYMBOL@FROM..TO: the bars from FROM to TO, both dates included
LAST = "9999-12-31"  # the last date of a window with no end: after every YYYY-MM-DD date
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
FILED = "filed-"  # before FROM, it makes FROM the first filing date, not the first bar's
# FROM..TO or filed-FROM.. at the start of the text after "@"
SPAN_TEXT = re.compile(rf"(?:{FILED})?[0-9-]*\.\.[0-9-]*")


def window(symbol: str) -> tuple[str, str, str]:
    """A symbol, and the first and last dates of its window. A bad window is a ``ValueError``.

    Args:
        symbol: ``SYMBOL``, or ``SYMBOL@FROM..TO``. FROM and TO are dates, YYYY-MM-DD, and
            either can be empty for no limit on that side. Or ``SYMBOL@filed-DATE..``, which
            limits the filings and not the bars (:func:`first_filing`).

    Returns:
        The symbol, the first date and the last date. With no limit, the first date is ""
        and the last is :data:`LAST`, so that every YYYY-MM-DD date is in between.

    Examples:
        >>> window("CELG")
        ('CELG', '', '9999-12-31')
        >>> window("DD@2019-06-03..")
        ('DD', '2019-06-03', '9999-12-31')
        >>> window("HSH@..2012-06-27")
        ('HSH', '', '2012-06-27')
        >>> window("310158@filed-2009-11-03..")
        ('310158', '', '9999-12-31')
    """
    name, first, last = _dates(symbol)
    return name, "" if _by_filing(symbol) else first, last


def first_filing(symbol: str) -> str:
    """The first filing date that a symbol's window reads. A bad window is a ``ValueError``.

    Args:
        symbol: The symbol, with or without a window (:func:`window`).

    Returns:
        The date of a window by filing date. Else the window's first date, or "" with none.

    Examples:
        >>> first_filing("310158@filed-2009-11-03..")
        '2009-11-03'
        >>> first_filing("2115436@2026-07-01..")
        '2026-07-01'
    """
    return _dates(symbol)[1]


def _by_filing(symbol: str) -> bool:
    """Whether a symbol's window is by filing date (:data:`FILED`).

    Args:
        symbol: The symbol, with or without a window.

    Returns:
        True for ``SYMBOL@filed-DATE..``.
    """
    return symbol.partition(WINDOW)[2].startswith(FILED)


def _dates(symbol: str) -> tuple[str, str, str]:
    """A symbol, and the two dates of its window, whether they limit the bars or the filings.

    Args:
        symbol: The symbol, with or without a window.

    Returns:
        The symbol, the first date or "", and the last date or :data:`LAST`.

    Raises:
        ValueError: The window isn't FROM..TO, or a side isn't a date. Or a window by filing
            date has no first date, or has a last one.
    """
    name, at, span = symbol.partition(WINDOW)
    if not at:
        return name, "", LAST
    filed = span.startswith(FILED)
    first, dots, last = span.removeprefix(FILED).partition(SPAN)
    if not dots:
        raise ValueError(f"{symbol!r}: the window is not FROM..TO")
    for side in (first, last):
        if side and not _is_date(side):
            raise ValueError(f"{symbol!r}: {side!r} is not a date, YYYY-MM-DD")
    if filed and (last or not first):
        raise ValueError(f"{symbol!r}: a window by filing date is {FILED}DATE..")
    return name, first, last or LAST


def _is_date(text: str) -> bool:
    """Whether a text is a day that exists, written YYYY-MM-DD.

    Args:
        text: The text.

    Returns:
        True for a date such as "2019-06-03". False for "2019-6-3", "20190603" or "2019-02-30".
    """
    if not DATE.fullmatch(text):
        return False
    try:
        date.fromisoformat(text)
    except ValueError:
        return False
    return True


def split(symbol: str) -> tuple[str, str]:
    """A symbol without its window, and the symbol with nothing after its window.

    A window can come before a field, as in "34088@..2026-06-30.revenue" for ``sec-xbrl``.

    Args:
        symbol: The symbol, with or without a window.

    Returns:
        The symbol for the fetcher, and the symbol for :func:`window`. Both are the symbol
        itself when it has no window. A window that isn't FROM..TO is left for :func:`window`
        to refuse.

    Examples:
        >>> split("34088@..2026-06-30.revenue")
        ('34088.revenue', '34088@..2026-06-30')
        >>> split("2115436@2026-07-01...revenue")
        ('2115436.revenue', '2115436@2026-07-01..')
        >>> split("320193")
        ('320193', '320193')
    """
    name, at, rest = symbol.partition(WINDOW)
    if not at:
        return symbol, symbol
    found = SPAN_TEXT.match(rest)
    if found is None:
        return name, symbol
    return name + rest[found.end() :], name + WINDOW + found.group(0)


def windowed(fetch: Callable[..., list[Bar]], since: bool = False) -> Callable[..., list[Bar]]:
    """A fetcher that also reads a symbol with a window, and keeps only the window's bars.

    The SEC's fetchers read a CIK. A ticker can name two CIKs, each with its window, when a
    new holding company took its company over (#2531). So the fetcher reads the CIK, and
    then drops the bars out of the window.

    A bar in the window can still use a filing from before it, such as a filing compared with
    the one a year before. Under CIK 310158, those are Schering-Plough's before Merck's (#4329).
    So with ``since``, the fetcher also gets the window's first filing date
    (:func:`first_filing`), and reads no earlier filing.

    Args:
        fetch: The fetcher, which takes the symbol, the horizon and the last bar's time.
        since: Whether ``fetch`` takes the window's first filing date, as ``since``.

    Returns:
        The fetcher of windowed symbols. Its ``__wrapped__`` is ``fetch``.
    """

    @functools.wraps(fetch)
    def run(symbol: str, horizon: str, last: str | None, **kwargs: Any) -> list[Bar]:
        """The bars of the symbol without its window, then only those in its window.

        Args:
            symbol: The symbol, with or without a window (:func:`split`).
            horizon: The horizon, for ``fetch``.
            last: The time of the series' last bar, or None, for ``fetch``.
            **kwargs: Other arguments for ``fetch``, such as the store's root.

        Returns:
            The bars in the window, in their order.

        Raises:
            ValueError: The window is a bad one, or it is by filing date and ``fetch`` can't
                leave out the earlier filings.
        """
        bare, dated = split(symbol)
        if bare == symbol:
            return fetch(symbol, horizon, last, **kwargs)
        first = first_filing(dated)  # a bad window is refused before any request
        if since:
            kwargs["since"] = first
        elif _by_filing(dated):
            raise ValueError(f"{symbol!r}: this dataset has no window by filing date")
        return clip(fetch(bare, horizon, last, **kwargs), dated)

    return run


def clip(bars: Sequence[Bar], symbol: str) -> list[Bar]:
    """The bars whose date is in a symbol's window.

    Args:
        bars: The bars. The first ten characters of each bar's time are its date.
        symbol: The symbol, with or without a window (:func:`window`).

    Returns:
        The bars from the window's first date to its last date, both included, in their order.
    """
    _, first, last = window(symbol)
    return [b for b in bars if first <= b.time[:10] <= last]


def symbols(ticker: Ticker, dataset: str) -> list[str]:
    """Each symbol of a ticker in a dataset, the earliest window first.

    A ticker names a dataset more than once when its issuer changed, each symbol with its
    own window (#2531).

    Args:
        ticker: The ticker.
        dataset: The dataset, such as ``sec-xbrl``.

    Returns:
        The symbols, as the registry gives them, in the order of their windows' first dates,
        or first filing dates (:func:`first_filing`).
        An empty list when the ticker has no source in the dataset.
    """
    found = [s.symbol for s in ticker.sources if s.dataset == dataset]
    return sorted(found, key=first_filing)


def joined(parts: Sequence[list[Bar]]) -> list[Bar]:
    """The bars of a ticker's series, from all its parts, in time order.

    The parts are the series of :func:`symbols`, each clipped to its window. A part by filing
    date can have a time that an earlier part has too (#4333). Then the value known last is
    kept, as in one series. But a value that only repeats the other isn't a restatement, so
    the one known first is kept.

    Args:
        parts: The series of each part, the earliest window first. Each is in time order, with
            one bar at a time.

    Returns:
        The one part itself when there is only one, so that a cache that compares lists by
        identity still matches. An empty list when there is none. Otherwise a new list, with
        one bar at each time.
    """
    if len(parts) == 1:
        return parts[0]
    found: dict[str, Bar] = {}
    for part in parts:
        for bar in part:
            other = found.get(bar.time)
            found[bar.time] = bar if other is None else _current(other, bar)
    return [found[time] for time in sorted(found)]


def _current(a: Bar, b: Bar) -> Bar:
    """The bar to keep of two at the same time, from two parts of a series.

    Args:
        a: The bar of the earlier part.
        b: The bar of the later part.

    Returns:
        The one known first when their values are equal, else the one known last. A bar with no
        :data:`KNOWN` counts as known first. In a tie, the later part's.
    """
    first, last = sorted((a, b), key=lambda bar: bar.values.get(KNOWN, 0.0))
    same = {**first.values, KNOWN: 0.0} == {**last.values, KNOWN: 0.0}
    return first if same else last
