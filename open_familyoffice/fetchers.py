"""How the hourly tick pulls each dataset's series.

A fetcher takes a symbol, the horizon to pull it at, and the time of the series' last known value
(None on a first pull). It returns bars from a little before that time, so revised values are seen
again. :data:`FETCHERS` maps each dataset id to its fetcher; a dataset with none is logged.
"""

from __future__ import annotations

import functools
import io
import json
import math
import os
import urllib.parse
import urllib.request
import zipfile
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from typing import TYPE_CHECKING, Any

from open_familyoffice import aqr, earnings, insiders, membership, releases, spinoffs, web, xbrl
from open_familyoffice import fomc as calendar
from open_familyoffice import fred as api
from open_familyoffice import kalshi as kalshi
from open_familyoffice import polymarket as polymarket
from open_familyoffice.store import KNOWN, Bar

if TYPE_CHECKING:
    import pandas as pd

OVERLAP = timedelta(days=7)  # how far back a later pull starts, to see revisions
YAHOO_INTERVALS = {"hourly": "1h", "daily": "1d", "weekly": "1wk", "monthly": "1mo",
                   "quarterly": "3mo"}  # fmt: skip
YAHOO_HOURLY_HISTORY = "730d"  # the most hourly history that Yahoo gives
EDGAR_URL = "https://data.sec.gov/submissions/CIK{cik:010d}.json"
XBRL_URL = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"  # #473
# The EDGAR forms that mark an event, and the 8-K items that do (#273).
EDGAR_FORMS = ("25", "25-NSE", "15-12B", "15-12G", "15-15D")  # delisting, deregistration
EDGAR_ITEMS = ("2.01", "2.02", "3.01", "5.01")  # acquisition, earnings, delisting notice, control
NAME_CHANGE = "name change"  # the field of a former name's end
EARNINGS_CLOSE = "8-K 2.02 close"  # the first close after an earnings release (#567)
# The Kenneth R. French Data Library's daily factor files (#330). A symbol is "<file>.<column>",
# such as "ff5.SMB", because the three- and five-factor files each have their own SMB and HML.
FRENCH_URL = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
FRENCH_FILES = {
    "ff3": "F-F_Research_Data_Factors_daily_CSV.zip",  # Mkt-RF, SMB, HML, RF, from 1926
    "ff5": "F-F_Research_Data_5_Factors_2x3_daily_CSV.zip",  # adds RMW and CMA, from 1963
    "mom": "F-F_Momentum_Factor_daily_CSV.zip",  # Mom, from 1926
}
FRENCH_MISSING = (-99.99, -999.0)  # the library's marks of a missing value, in percent
# How long after its own time a back-filled value of each dataset was public (#302). A Yahoo daily
# bar is stamped at midnight in New York, and its close is out by that evening. FRED has each
# vintage's release time, and EDGAR events are stamped when accepted. French's files come out
# monthly (~56 days after the month's first day in Sep 2026, so 70 days leaves a margin).
# The macro calendar's fomc.ahead is known at its own time; its other series carry KNOWN.
ALPHA_VANTAGE_URL = "https://www.alphavantage.co/query"
DIVIDEND, PAY_LAG = "Dividend", "Pay lag"  # an Alpha Vantage dividend's fields (#274)
BACKFILL = {"yahoo-finance": timedelta(days=1), "spinco-prices": timedelta(days=1),
            "french-library": timedelta(days=70), "aqr-data-library": timedelta(days=70),
            "sec-edgar": timedelta(0), "macro-calendar": timedelta(0)}  # fmt: skip
# Yahoo's event fields. A bar keeps one only when it is not 0, that is, on an ex-date (#272).
YAHOO_ACTIONS = ("Dividends", "Stock Splits")
FRENCH_MAX = 20 * 1024 * 1024  # the most bytes a French download, or the file inside it, may have
_xbrl_cache: dict[int, dict[str, Any]] = {}  # the last company-facts file, keyed by CIK (#855)


def clear_xbrl() -> None:
    """Drop the cached XBRL company-facts document, so the next tick or test fetches afresh."""
    _xbrl_cache.clear()


class FetchSkipped(Exception):
    """A pull that can't run yet, such as one whose key isn't set. Its message says why."""


def _start(last: str | None) -> str | None:
    """The date to pull from: the overlap before the last known value, or None for all.

    Args:
        last: The time of the series' last known value, or None.

    Returns:
        The date, as YYYY-MM-DD, or None.
    """
    if last is None:
        return None
    return (datetime.fromisoformat(last) - OVERLAP).date().isoformat()


def _utc(stamp: pd.Timestamp) -> str:
    """A pandas timestamp as an ISO 8601 time in UTC. A time with no zone is taken as UTC.

    Args:
        stamp: The timestamp.

    Returns:
        The time.
    """
    utc = stamp.tz_localize(UTC) if stamp.tzinfo is None else stamp.tz_convert(UTC)
    return str(utc.isoformat())


def yahoo(symbol: str, horizon: str, last: str | None) -> list[Bar]:
    """Pull a Yahoo Finance series through yfinance, with its splits and dividends.

    The fields are Yahoo's own: Open, High, Low, Close, Adj Close and Volume. Yahoo adjusts
    Close for the splits it knows when it is pulled, and Adj Close for dividends too. An
    ex-date's bar also has ``Dividends`` or ``Stock Splits`` (:data:`YAHOO_ACTIONS`), which
    :mod:`open_familyoffice.actions` reads. A field with no value, or an event field of 0, is
    left out of its bar.

    Args:
        symbol: Yahoo's symbol, such as "SPY".
        horizon: The bars' horizon: one of YAHOO_INTERVALS.
        last: The time of the series' last known value, or None.

    Returns:
        The bars.
    """
    import yfinance  # here, so that only the tick needs it loaded

    start = _start(last)
    history = {"start": start} if start else {
        "period": YAHOO_HOURLY_HISTORY if horizon == "hourly" else "max"}  # fmt: skip
    frame = yfinance.Ticker(symbol).history(
        interval=YAHOO_INTERVALS[horizon], auto_adjust=False, actions=True, **history
    )
    return [Bar(_utc(stamp), {str(k): float(v) for k, v in row.items() if _kept(str(k), v)})
            for stamp, row in frame.iterrows()]  # fmt: skip


def _kept(name: str, value: float) -> bool:
    """Whether a Yahoo field goes into its bar: not NaN, and not an event field of 0.

    Args:
        name: The field's name.
        value: Its value.

    Returns:
        True to keep it.
    """
    return not math.isnan(value) and not (name in YAHOO_ACTIONS and value == 0)


def fred(symbol: str, horizon: str, last: str | None) -> list[Bar]:
    """Pull every vintage of a FRED series through ALFRED's real-time periods (#295).

    By default FRED gives today's vintage, where each revision has replaced the value as
    first published. So each pull asks for the whole real-time window, :data:`fred.ALL`.
    Each row is then one value of one observation as known over its real-time period.
    A bar keeps the observation's own time. Its ``known`` field gives when the value
    became public, 00:00 UTC on the day after the period's start (:func:`fred_known`).

    Every pull asks for the whole window and every observation, because old observations
    can be revised years later. :meth:`open_familyoffice.store.Store.record` keeps only the
    new vintages. FRED serves at most :data:`fred.SPAN` vintage dates in one request. So a
    longer window is asked for in parts (:func:`fred.windows`). A part cuts the real-time
    period of a value that crosses its start, and :func:`fred.merge` joins those again.

    Args:
        symbol: FRED's series id, such as "DGS10".
        horizon: Unused: FRED sets the frequency.
        last: Unused: every pull asks for all of the series.

    Returns:
        The bars, one per observation and vintage, each with the fields "value" and
        "known". FRED marks a missing value ".", which is left out.

    Raises:
        FetchSkipped: FRED_API_KEY isn't set.
    """
    del horizon, last  # FRED sets the frequency, and every pull asks for all vintages
    key = os.environ.get("FRED_API_KEY")
    if not key:
        raise FetchSkipped("no key: set FRED_API_KEY")
    rows: list[dict[str, str]] = []
    for start, end in api.windows(api.vintages(symbol, key)):
        rows += api.pages(symbol, key, start, end)
    return [Bar(f"{o['date']}T00:00:00+00:00",
                {"value": float(o["value"]), KNOWN: fred_known(o["realtime_start"])})
            for o in api.merge(rows) if o["value"] != "."]  # fmt: skip


def fred_known(realtime_start: str) -> float:
    """When a FRED vintage became public: 00:00 UTC on the day after its period starts.

    FRED dates its periods but gives no time of day. A value released on a day is safe to
    use from the start of the next one.

    Args:
        realtime_start: The vintage's real-time start, as YYYY-MM-DD.

    Returns:
        The time, in seconds since 1970 (UTC).
    """
    day = datetime.fromisoformat(realtime_start).replace(tzinfo=UTC) + timedelta(days=1)
    return day.timestamp()


def sec_edgar(symbol: str, horizon: str, last: str | None) -> list[Bar]:
    """Pull a company's corporate events from its EDGAR filings, or the spin-offs (#803).

    Each filing that marks an event is a bar at its acceptance time. The bar has a field of 1
    for each event: the form (:data:`EDGAR_FORMS`), or ``8-K <item>`` (:data:`EDGAR_ITEMS`).
    The end of a former name is a bar with :data:`NAME_CHANGE`. Only the recent filings
    count: at least a year's, or the last 1,000. The symbol ``spin-offs`` reads every
    spinco's Form 10 filings instead (:func:`spinoffs.bars`), from the quarter of ``last``.

    Args:
        symbol: The company's central index key (CIK), such as "320193", or ``spin-offs``.
        horizon: Unused: a filing has no horizon.
        last: The time of the series' last known value, or None.

    Returns:
        The events from a week before ``last``, or all of them, merged by time.
        :func:`_sec` raises FetchSkipped when SEC_USER_AGENT isn't set.
    """
    del horizon  # a filing has no horizon
    start = _start(last)
    if symbol == spinoffs.SYMBOL:
        first = date.fromisoformat(start) if start else spinoffs.FIRST
        return spinoffs.bars(spinoffs.paced(_sec), first, datetime.now(UTC).date())
    return edgar_events(json.loads(_sec(EDGAR_URL.format(cik=int(symbol)))), start)


def _sec(url: str) -> bytes:
    """A document from the SEC, asked for with the contact the SEC requires.

    Args:
        url: The document's URL, on data.sec.gov or www.sec.gov.

    Returns:
        Its bytes.

    Raises:
        FetchSkipped: SEC_USER_AGENT isn't set. The SEC asks each automated client to
            name itself and a contact.
        ValueError: The document is larger than ``web.MAX_BYTES``.
    """
    agent = os.environ.get("SEC_USER_AGENT")
    if not agent:
        raise FetchSkipped("no contact: set SEC_USER_AGENT")
    headers = {"User-Agent": agent}  # pragma: no mutate, equivalent: urllib normalises case
    request = urllib.request.Request(url, headers=headers)  # noqa: S310 (a fixed https URL)
    with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310 (a fixed https URL)
        return web.read(response, url)


def sec_xbrl(symbol: str, horizon: str, last: str | None) -> list[Bar]:
    """Pull one field of a company's XBRL fundamentals, every vintage of it (#473).

    Each value is a bar at its period end, with ``value`` and :data:`KNOWN` (the day after its
    filing). A restated value is a second bar at the same time, known later. Every pull returns
    every vintage, as for FRED, and the store keeps only what is new.

    Args:
        symbol: ``<CIK>.<field>``, such as "320193.revenue", with a field of ``xbrl.NAMES``.
        horizon: Unused: a filing has no horizon.
        last: Unused: every pull reads the whole file.

    Returns:
        The bars, by period end and then filing (:func:`xbrl.series`).

    Raises:
        ValueError: The symbol has no field, or one that isn't in ``xbrl.NAMES``.
    """
    del horizon, last  # a filing has no horizon, and each pull reads every vintage
    cik, _, field = symbol.partition(".")
    if field not in xbrl.NAMES:
        raise ValueError(f"{symbol!r} is not <CIK>.<field> with a field of {', '.join(xbrl.NAMES)}")
    number = int(cik)
    if number not in _xbrl_cache:
        document = json.loads(_sec(XBRL_URL.format(cik=number)))
        _xbrl_cache.clear()
        _xbrl_cache[number] = document
    return [Bar(f"{end}T00:00:00+00:00", {"value": value, KNOWN: fred_known(filed)})
            for end, filed, value in xbrl.series(_xbrl_cache[number], field)]  # fmt: skip


def edgar_events(submissions: dict[str, Any], start: str | None) -> list[Bar]:
    """The events in an EDGAR submissions document, as bars merged by time.

    Args:
        submissions: The parsed JSON of ``data.sec.gov/submissions/CIK##########.json``.
        start: The first date (YYYY-MM-DD) to keep, or None for all.

    Returns:
        The bars, in time order.
    """
    recent = submissions["filings"]["recent"]
    events: dict[str, dict[str, float]] = {}
    for n, form in enumerate(recent["form"]):
        if form in EDGAR_FORMS:
            found = [form]
        elif form == "8-K":
            items = (x.strip() for x in recent["items"][n].split(","))
            found = [f"8-K {i}" for i in items if i in EDGAR_ITEMS]
        else:
            continue
        when = _utc_text(recent["acceptanceDateTime"][n])
        for name in found:
            events.setdefault(when, {})[name] = 1.0
        if "8-K 2.02" in found:  # an earnings release: the close that can first react (#567)
            events[when][EARNINGS_CLOSE] = earnings.first_close(datetime.fromisoformat(when))
    for former in submissions.get("formerNames", []):
        events.setdefault(_utc_text(former["to"]), {})[NAME_CHANGE] = 1.0
    first = None if start is None else date.fromisoformat(start)
    return [Bar(time, events[time]) for time in sorted(events)
            if first is None or datetime.fromisoformat(time).date() >= first]  # fmt: skip


def french(symbol: str, horizon: str, last: str | None) -> list[Bar]:
    """Pull one daily factor from the Kenneth R. French Data Library (#330).

    The library rebuilds the whole history each month, so each pull reads the whole file.
    :meth:`open_familyoffice.store.Store.record` keeps only the values that changed, so a
    revision becomes a new line.

    Args:
        symbol: The file and the column, such as "ff5.SMB" (:data:`FRENCH_FILES`).
        horizon: Unused: the files are daily.
        last: Unused: every pull reads the whole history.

    Returns:
        The bars, one per day, each with the field "value" (:func:`french_bars`).

    Raises:
        ValueError: The symbol's file is not one of :data:`FRENCH_FILES`, or the download or
            the file in it is over :data:`FRENCH_MAX` bytes.
    """
    del horizon, last  # the files are daily, and every pull reads the whole history
    name, _, column = symbol.partition(".")
    if name not in FRENCH_FILES:
        raise ValueError(f"{symbol}: the file must be one of {', '.join(FRENCH_FILES)}")
    url = FRENCH_URL + FRENCH_FILES[name]
    with urllib.request.urlopen(url, timeout=60) as response:  # noqa: S310 (a fixed https URL)
        data = response.read(FRENCH_MAX + 1)
    if len(data) > FRENCH_MAX:
        raise ValueError(f"{symbol}: the download is over {FRENCH_MAX} bytes")
    archive = zipfile.ZipFile(io.BytesIO(data))
    info = archive.infolist()[0]
    if info.file_size > FRENCH_MAX:
        raise ValueError(f"{symbol}: the file in the download is over {FRENCH_MAX} bytes")
    raw = archive.read(info)  # zipfile reads no more than the stated size, and checks the CRC
    text = raw.decode("latin-1")  # pragma: no mutate, equivalent: a codec's name ignores case
    return french_bars(text, column)


def french_bars(text: str, column: str) -> list[Bar]:
    """One column of a French daily file, as bars.

    The file has notes, then a header line that starts with a comma, then one row per day
    as "YYYYMMDD, value, ...", in percent. A blank line and a copyright line end it.

    Args:
        text: The file's text.
        column: The column's name in the header line, such as "Mkt-RF".

    Returns:
        The bars, one per day at 00:00 UTC, each with the field "value" as a fraction, so
        0.09% is 0.0009. A value in :data:`FRENCH_MISSING` is left out.

    Raises:
        ValueError: The file has no header line, or the column is not in it.
    """
    lines = text.splitlines()
    header = next((i for i, line in enumerate(lines) if line.startswith(",")), None)
    if header is None:
        raise ValueError("no header line: a French file's starts with a comma")
    names = [name.strip() for name in lines[header].split(",")[1:]]
    if column not in names:
        raise ValueError(f"no column {column!r}: the file has {', '.join(names)}")
    index = names.index(column) + 1
    bars = []
    for line in lines[header + 1 :]:
        cells = [cell.strip() for cell in line.split(",")]
        day = cells[0]
        if not day.isdigit():
            break  # the blank line before the copyright
        value = float(cells[index])
        if value not in FRENCH_MISSING:
            bars.append(Bar(f"{day[:4]}-{day[4:6]}-{day[6:]}T00:00:00+00:00",
                            {"value": value / 100}))  # fmt: skip
    return bars


def _utc_text(stamp: str) -> str:
    """An EDGAR time, such as "2022-11-08T16:31:03.000Z", in this store's UTC form.

    Args:
        stamp: The time as EDGAR gives it.

    Returns:
        The time, ISO 8601 with "+00:00".
    """
    return datetime.fromisoformat(stamp).astimezone(UTC).isoformat()


def alpha_vantage(symbol: str, horizon: str, last: str | None) -> list[Bar]:
    """Pull a stock's or a fund's dividends from Alpha Vantage's ``DIVIDENDS`` (#274).

    Args:
        symbol: The ticker, such as "AAPL".
        horizon: Unused: a dividend has no horizon.
        last: The time of the series' last known value, or None.

    Returns:
        The dividends from a week before ``last``, or all of them (:func:`dividend_bars`).

    Raises:
        FetchSkipped: ALPHA_VANTAGE_API_KEY isn't set, or the reply has no data, such as
            when the day's limit of requests is used up. The message gives the reply's note.
    """
    del horizon  # a dividend has no horizon
    key = os.environ.get("ALPHA_VANTAGE_API_KEY")
    if not key:
        raise FetchSkipped("no key: set ALPHA_VANTAGE_API_KEY")
    query = {"function": "DIVIDENDS", "symbol": symbol, "apikey": key}
    url = f"{ALPHA_VANTAGE_URL}?{urllib.parse.urlencode(query)}"
    with urllib.request.urlopen(url, timeout=60) as response:  # noqa: S310 (a fixed https URL)
        reply = json.load(response)
    if "data" not in reply:
        raise FetchSkipped(f"no data: {' '.join(str(v) for v in reply.values())[:200]}")
    return dividend_bars(reply["data"], _start(last))


def dividend_bars(rows: list[dict[str, str]], start: str | None) -> list[Bar]:
    """Alpha Vantage's dividends as bars, each at its ex-date.

    Each bar has :data:`DIVIDEND`, the amount per share. When the reply gives the pay date,
    the bar has :data:`PAY_LAG`, the days from the ex-date to the pay date. When it gives the
    declaration date, the bar has :data:`KNOWN`, the start of the next day. Before about 2020
    the reply gives these dates as "None".

    Args:
        rows: The reply's ``data``.
        start: The first ex-date (YYYY-MM-DD) to keep, or None for all.

    Returns:
        The bars, in time order.
    """
    bars = []
    for row in rows:
        ex = row["ex_dividend_date"]
        if start is not None and ex < start:
            continue
        values = {DIVIDEND: float(row["amount"])}
        if row.get("payment_date", "None") != "None":
            lag = date.fromisoformat(row["payment_date"]) - date.fromisoformat(ex)
            values[PAY_LAG] = float(lag.days)
        if row.get("declaration_date", "None") != "None":
            values[KNOWN] = fred_known(row["declaration_date"])
        bars.append(Bar(f"{ex}T00:00:00+00:00", values))
    return sorted(bars, key=lambda b: b.time)


def macro_calendar(symbol: str, horizon: str, last: str | None) -> list[Bar]:
    """Pull one series of the macro calendar: an FOMC series, or a release's days (#570, #577).

    An FOMC series reads each year's historical page from 1936 to 2020, then the calendar
    page (:func:`fomc.fetch`). A release reads its days from FRED (:func:`releases.dates`),
    with the key that :func:`fred` uses. The store keeps only what is new.

    Args:
        symbol: ``fomc.statement``, ``fomc.minutes``, ``fomc.ahead``, or ``release.<id>``
            with an id of :data:`releases.RELEASES`, such as ``release.50``.
        horizon: Unused: an event has no horizon.
        last: Unused: every pull reads every page.

    Returns:
        The series' events (:func:`fomc.bars` or :func:`releases.bars`).

    Raises:
        ValueError: The symbol is none of these.
        FetchSkipped: The symbol is a release, and FRED_API_KEY isn't set.
    """
    del horizon, last  # an event has no horizon, and every pull reads every page
    # A symbol with a second dot is refused whichever dot splits it.
    source, _, series = symbol.partition(".")  # pragma: no mutate, equivalent
    if source == "release" and series.isdigit() and int(series) in releases.RELEASES:
        key = os.environ.get("FRED_API_KEY")
        if not key:
            raise FetchSkipped("no key: set FRED_API_KEY")
        return releases.bars(releases.dates(int(series), key), int(series))
    if source != "fomc" or series not in calendar.SERIES:
        names = ", ".join(f"fomc.{s}" for s in calendar.SERIES)
        raise ValueError(f"{symbol!r} is not one of {names}, or release.<id> of releases.RELEASES")
    return calendar.bars(calendar.fetch(), series)


# A fetcher: ``(symbol, horizon, last pull or None)`` to the series' bars (:data:`FETCHERS`).
Fetcher = Callable[[str, str, str | None], list[Bar]]
FETCHERS: dict[str, Fetcher] = {
    "yahoo-finance": yahoo, "fred": fred, "sec-edgar": sec_edgar, "sec-xbrl": sec_xbrl,
    "sec-insiders": functools.partial(insiders.fetch, get=spinoffs.paced(_sec)),  # #566
    "kalshi": kalshi.fetch, "polymarket": polymarket.fetch,  # prediction markets (#686)
    "macro-calendar": macro_calendar, "index-history": membership.fetch, "french-library": french,
    "aqr-data-library": aqr.fetch, "alpha-vantage": alpha_vantage,
}  # fmt: skip
