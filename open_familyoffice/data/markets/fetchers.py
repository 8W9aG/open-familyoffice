"""How the hourly tick pulls each dataset's series.

A fetcher takes a symbol, the horizon to pull it at, and the time of the series' last known value
(None on a first pull). It returns bars from a little before that time, so revised values are seen
again. :data:`FETCHERS` maps each dataset id to its fetcher; a dataset with none is logged.
"""

from __future__ import annotations

import functools
import json
import math
import os
import urllib.request
from collections.abc import Callable, Sequence
from datetime import UTC, date, datetime, timedelta
from typing import Any

from open_familyoffice.art import masterworks
from open_familyoffice.data import dukascopy
from open_familyoffice.data.filings import (
    earnings,
    filings,
    insiders,
    narrative,
    rights_offerings,
    spincos,
    spinoffs,
    xbrl,
    xbrl_class,
)
from open_familyoffice.data.filings import holdings as sec13f
from open_familyoffice.data.filings.filing_times import utc_text
from open_familyoffice.data.macro import (
    auctions,
    central_banks,
    cleveland_nowcast,
    cot,
    eia,
    gdelt,
    market_events,
    membership,
    refunding,
    release_forecasts,
    releases,
    wikipedia,
)
from open_familyoffice.data.macro import fomc as calendar
from open_familyoffice.data.macro import fred as api
from open_familyoffice.data.macro.banks import rates as bank_rates
from open_familyoffice.data.macro.energy import opec
from open_familyoffice.data.macro.fed import events as fed_events
from open_familyoffice.data.macro.usda import reports as usda
from open_familyoffice.data.markets import (
    alpha_vantage_earnings,
    alpha_vantage_intraday,
    aqr,
    coinbase,
    cups,
    insider_owners,
    kalshi,
    polymarket,
    polymarket_prices,
    polymarket_wallet_makers,
    polymarket_wallets,
    web,
    yahoo_fx,
)
from open_familyoffice.data.markets.alpha_vantage_dividends import DIVIDEND as DIVIDEND
from open_familyoffice.data.markets.alpha_vantage_dividends import PAY_LAG as PAY_LAG
from open_familyoffice.data.markets.alpha_vantage_dividends import (
    alpha_vantage as alpha_vantage,
)
from open_familyoffice.data.markets.alpha_vantage_dividends import (
    dividend_bars as dividend_bars,
)
from open_familyoffice.data.markets.alpha_vantage_prices import (
    alpha_vantage_prices as alpha_vantage_prices,
)
from open_familyoffice.data.markets.calendars import alpha_vantage as calendars
from open_familyoffice.data.markets.credit import dtcc
from open_familyoffice.data.markets.filers import holdings as filer_holdings
from open_familyoffice.data.markets.filers import sizes as filer_sizes
from open_familyoffice.data.markets.french_library import french
from open_familyoffice.data.markets.options import alpha_vantage as alpha_vantage_options
from open_familyoffice.data.markets.options import cboe_indices
from open_familyoffice.data.markets.wallets import positions as wallet_positions
from open_familyoffice.data.markets.yahoo_rows import YAHOO_ACTIONS as YAHOO_ACTIONS
from open_familyoffice.data.markets.yahoo_rows import kept as _kept
from open_familyoffice.data.markets.yahoo_rows import utc as _utc
from open_familyoffice.nft import collections as nft
from open_familyoffice.property import mortgage
from open_familyoffice.rules.bartime import HOUR
from open_familyoffice.schedule import DAILY, HOURLY
from open_familyoffice.storage.symbol_windows import windowed
from open_familyoffice.store.store import KNOWN, Bar

OVERLAP = timedelta(days=7)  # how far back a later pull starts, to see revisions
# Only the store's bar horizons: a 3-month bar once went into a daily file (#1548).
YAHOO_INTERVALS = {HOURLY: "1h", DAILY: "1d"}
YAHOO_HOURLY_HISTORY = "730d"  # the most hourly history that Yahoo gives
EDGAR_URL = "https://data.sec.gov/submissions/CIK{cik:010d}.json"
XBRL_URL = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"  # #473
# The EDGAR forms that mark an event, and the 8-K items that do (#273).
EDGAR_FORMS = ("25", "25-NSE", "15-12B", "15-12G", "15-15D")  # delisting, deregistration
EDGAR_ITEMS = ("2.01", "2.02", "3.01", "5.01")  # acquisition, earnings, delisting notice, control
NAME_CHANGE = "name change"  # the field of a former name's end
EARNINGS_CLOSE = "8-K 2.02 close"  # the first close after an earnings release (#567)
# Back-fill delays (#302): Yahoo's daily close is out that evening, French's ~56d on (70d margin).
ALPHA_VANTAGE_URL = "https://www.alphavantage.co/query"
BACKFILL = {"yahoo-finance": timedelta(days=1), "spinco-prices": timedelta(days=1),
            "spinco-prices-av": timedelta(days=1), "alpha-vantage-prices": timedelta(days=1),
            alpha_vantage_options.DATASET: timedelta(days=1),
            filings.DATASET: timedelta(0),  # accepted (#928)
            narrative.DATASET: timedelta(0),  # stamped at filing acceptance time (#800)
            "french-library": timedelta(days=70), "aqr-data-library": timedelta(days=70),
            cboe_indices.DATASET: timedelta(days=1),  # out at 22:30 UTC that day (#3925)
            masterworks.DATASET: timedelta(0),  # stamped at acceptance (#1710)
            dtcc.DATASET: timedelta(0),  # stamped when DTCC published the file (#1716)
            nft.DATASET: timedelta(days=1),  # a day's sales are all on the chain at its end (#1711)
            "sec-edgar": timedelta(0), "macro-calendar": timedelta(0),  # with release times
            release_forecasts.DATASET: timedelta(0),  # stamped at cutoff or settlement (#1405)
            cot.DATASET: timedelta(0), calendars.DATASET: timedelta(0),  # release or pull time
            alpha_vantage_earnings.DATASET: timedelta(0),  # at the reacting close (#3333)
            wikipedia.DATASET: timedelta(days=1),  # views come out hours after the day (#964)
            cleveland_nowcast.DATASET: cleveland_nowcast.DELAY,
            # A daily candle starts at 00:00 UTC and closes a day later (#935).
            coinbase.DATASET: timedelta(days=1)}  # fmt: skip
# An hourly bar is public at its close, not a day after its start (#1229). Yahoo's last US bar
# of a day starts at 15:30 New York time and closes at 16:00. It is public 30 minutes late.
# Other datasets keep their later daily delay. Dukascopy (#3287) stamps a bar at its start too.
HOURLY_BACKFILL = {"yahoo-finance": HOUR, coinbase.DATASET: HOUR,
                   alpha_vantage_intraday.DATASET: HOUR, dukascopy.DATASET: HOUR}  # fmt: skip
_xbrl_cache: dict[int, dict[str, Any]] = {}  # the last company-facts file, keyed by CIK (#855)


def backfill(bars: str = DAILY) -> dict[str, timedelta]:
    """Each dataset's back-fill delay for a series of ``bars``: the one rule (#302, #1229).

    Daily bars take :data:`BACKFILL`. Hourly bars take :data:`HOURLY_BACKFILL` where it has
    an entry, and :data:`BACKFILL` for the other datasets.

    Args:
        bars: The series' bars, :data:`schedule.DAILY` or :data:`schedule.HOURLY`.

    Returns:
        The delays, by dataset id.

    Examples:
        >>> backfill(HOURLY)["yahoo-finance"]
        datetime.timedelta(seconds=3600)
        >>> backfill(DAILY)["yahoo-finance"]
        datetime.timedelta(days=1)
    """
    return BACKFILL | HOURLY_BACKFILL if bars == HOURLY else BACKFILL


def clear_xbrl() -> None:
    """Drop the cached XBRL company-facts document, so the next tick or test fetches afresh."""
    _xbrl_cache.clear()
    xbrl_class.clear_cache()


PARTIAL = "partial: "  # how the message starts when a pull stopped part way (#3846)


class FetchSkipped(Exception):
    """A pull that can't run yet, such as one whose key isn't set. Its message says why.

    Attributes:
        bars: What the pull read before it stopped. The tick records them, and the series
            stays due. The message then starts with :data:`PARTIAL`.
    """

    def __init__(self, message: str, bars: Sequence[Bar] = ()) -> None:
        """Keep the reason and the bars.

        Args:
            message: Why the pull stopped.
            bars: What it read before that.
        """
        super().__init__(message)
        self.bars = list(bars)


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


def yahoo(symbol: str, horizon: str, last: str | None,
          now: datetime | None = None) -> list[Bar]:  # fmt: skip
    """Pull a Yahoo Finance series through yfinance, with its splits and dividends.

    The fields are Yahoo's own: Open, High, Low, Close, Adj Close and Volume. Yahoo adjusts
    Close for the splits it knows when it is pulled, and Adj Close for dividends too. An
    ex-date's bar also has ``Dividends`` or ``Stock Splits`` (:data:`YAHOO_ACTIONS`), which
    :mod:`open_familyoffice.data.markets.actions` reads. A field with no value, or an event
    field of 0, is left out of its bar.

    Yahoo also gives the hourly bar that is still open. The pull leaves it out, so the tick
    reads only closed hourly bars, as a backtest does (:data:`HOURLY_BACKFILL`, #1229). The
    next pull starts a week back (:data:`OVERLAP`), so it gets the bar once it closes.

    Args:
        symbol: Yahoo's symbol, such as "SPY".
        horizon: The bars' horizon: one of YAHOO_INTERVALS.
        last: The time of the series' last known value, or None.
        now: The time of the pull, which finds the open hourly bar. None is the clock's time.

    Returns:
        The bars.

    Raises:
        ValueError: The horizon isn't one of YAHOO_INTERVALS. The fetcher refuses it before it
            calls Yahoo (#1548).
    """
    if horizon not in YAHOO_INTERVALS:
        raise ValueError(f"Yahoo bars are {' or '.join(YAHOO_INTERVALS)}, not {horizon!r}")
    import yfinance  # here, so that only the tick needs it loaded

    start = _start(last)
    history = {"start": start} if start else {
        "period": YAHOO_HOURLY_HISTORY if horizon == "hourly" else "max"}  # fmt: skip
    frame = yfinance.Ticker(symbol).history(
        interval=YAHOO_INTERVALS[horizon], auto_adjust=False, actions=True, **history
    )
    bars = [Bar(_utc(stamp), {str(k): float(v) for k, v in row.items() if _kept(str(k), v)})
            for stamp, row in frame.iterrows()]  # fmt: skip
    if horizon != HOURLY:  # a currency pair's daily bar holds the close before its date (#933)
        return yahoo_fx.restamp(bars) if symbol.endswith(yahoo_fx.SUFFIX) else bars
    cutoff = (now or datetime.now(UTC)) - HOUR
    return [b for b in bars if datetime.fromisoformat(b.time) <= cutoff]


def fred(symbol: str, horizon: str, last: str | None) -> list[Bar]:
    """Pull every vintage of a FRED series through ALFRED's real-time periods (#295).

    By default FRED gives today's vintage, where each revision has replaced the value as
    first published. So each pull asks for the whole real-time window, :data:`fred.ALL`.
    Each row is then one value of one observation as known over its real-time period.
    A bar keeps the observation's own time. Its ``known`` field gives when the value
    became public, 00:00 UTC on the day after the period's start (:func:`fred_known`).

    Every pull asks for the whole window and every observation, because old observations
    can be revised years later. :meth:`open_familyoffice.store.store.Store.record` keeps only the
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
    if not (key := os.environ.get("FRED_API_KEY")):
        raise FetchSkipped("no key: set FRED_API_KEY")
    rows: list[dict[str, str]] = []
    for start, end in api.windows(api.vintages(symbol, key)):
        rows += api.pages(symbol, key, start, end)
    out = []
    for obs in api.merge(rows):
        if obs["value"] == ".":
            continue
        val = float(obs["value"])
        if math.isfinite(val):
            known = fred_known(obs["realtime_start"])
            out.append(Bar(f"{obs['date']}T00:00:00+00:00", {"value": val, KNOWN: known}))
    return out


def fred_known(realtime_start: str) -> float:
    """When a FRED vintage became public: 00:00 UTC on the day after its period starts.

    FRED gives no time of day, so a release counts from the next day. The store corrects the
    series that FRED posts later than that (:mod:`storage.late_posts`, #2297).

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
    count: at least a year's, or the last 1,000. Each pull returns all of them, whatever
    ``last`` is, because the one document holds them all. So the store adds an event that an
    earlier pull missed, such as an item added to :data:`EDGAR_ITEMS` later (#2722). The
    symbol ``spin-offs`` reads every spinco's Form 10 filings instead
    (:func:`spinoffs.bars`), from the quarter of ``last``. The symbol ``rights-offerings`` reads
    the final prospectuses of rights offerings (:func:`rights_offerings.bars`, #4813).

    Args:
        symbol: The company's central index key (CIK), such as "320193", ``spin-offs`` or
            ``rights-offerings``.
        horizon: Unused: a filing has no horizon.
        last: The time of the series' last known value, or None.

    Returns:
        A company's events, merged by time. The spin-offs or the rights offerings from a week
        before ``last``, or all of them. :func:`_sec` raises FetchSkipped when SEC_USER_AGENT
        isn't set.
    """
    del horizon  # a filing has no horizon
    if symbol == spinoffs.SYMBOL:
        start = _start(last)
        first = date.fromisoformat(start) if start else spinoffs.FIRST
        return spinoffs.bars(spinoffs.paced(_sec), first, datetime.now(UTC).date())
    if symbol == rights_offerings.SYMBOL:
        start = _start(last)
        first = date.fromisoformat(start) if start else rights_offerings.FIRST
        return rights_offerings.bars(
            spinoffs.retried(spinoffs.paced(_sec)), first, datetime.now(UTC).date()
        )
    return edgar_events(json.loads(_sec(EDGAR_URL.format(cik=int(symbol)))))


def _sec(url: str) -> bytes:
    """A document from the SEC, asked for with the contact the SEC requires.

    Args:
        url: The document's URL, on data.sec.gov or www.sec.gov.

    Returns:
        Its bytes.

    Raises:
        FetchSkipped: SEC_USER_AGENT isn't set. The SEC asks each automated client to
            name itself and a contact.
        ValueError: :func:`web.contact` refuses the agent, or the reply is over ``web.MAX_BYTES``.
    """
    agent = os.environ.get("SEC_USER_AGENT")
    if not agent:
        raise FetchSkipped("no contact: set SEC_USER_AGENT")
    headers = {"User-Agent": web.contact(agent)}  # pragma: no mutate, equivalent: urllib fixes case
    request = urllib.request.Request(url, headers=headers)  # noqa: S310 (a fixed https URL)
    with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310 (a fixed https URL)
        return web.read(response, url)


def sec_xbrl(symbol: str, horizon: str, last: str | None, since: str = "") -> list[Bar]:
    """Pull one field of a company's XBRL fundamentals, every vintage of it (#473, #4565).

    Args:
        symbol: ``<CIK>.<field>`` or ``<CIK>:<class>.<field>``, with a field of ``xbrl.NAMES``.
        horizon: Unused: a filing has no horizon.
        last: The newest stored bar's time, used to limit incremental class-XML reads.
        since: The first filing date to read, or "" for every filing.

    Returns:
        The bars, by period end and then filing (:func:`xbrl.series`).
    """
    del horizon  # a filing has no horizon
    number, share_class, field = xbrl.parse_symbol(symbol)
    if share_class is not None:
        document = xbrl_class.cached_document(number, share_class, _sec, last, since)
    else:
        if number not in _xbrl_cache:
            doc = json.loads(_sec(XBRL_URL.format(cik=number)))
            _xbrl_cache.clear()
            _xbrl_cache[number] = doc
        document = _xbrl_cache[number]
    return [Bar(f"{end}T00:00:00+00:00", {"value": value, KNOWN: fred_known(filed)})
            for end, filed, value in xbrl.series(document, field, since)]  # fmt: skip


def edgar_events(submissions: dict[str, Any]) -> list[Bar]:
    """The events in an EDGAR submissions document, as bars merged by time.

    Args:
        submissions: The parsed JSON of ``data.sec.gov/submissions/CIK##########.json``.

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
        when = utc_text(recent["acceptanceDateTime"][n])
        for name in found:
            events.setdefault(when, {})[name] = 1.0
        if "8-K 2.02" in found:  # an earnings release: the close that can first react (#567)
            events[when][EARNINGS_CLOSE] = earnings.first_close(datetime.fromisoformat(when))
    for former in submissions.get("formerNames", []):
        events.setdefault(utc_text(former["to"]), {})[NAME_CHANGE] = 1.0
    return [Bar(time, events[time]) for time in sorted(events)]


# The macro calendar's families that take the newest bar: #1396, #1400, #1402 and #1403.
READ_ON = {refunding.FAMILY: refunding.pull, fed_events.FAMILY: fed_events.pull,
           usda.FAMILY: usda.pull, opec.FAMILY: opec.pull}  # fmt: skip


def macro_calendar(symbol: str, horizon: str, last: str | None) -> list[Bar]:
    """Pull one series of the macro calendar: the FOMC, a release, EIA, a bank or NYSE.

    An FOMC series reads each year's historical page from 1936 to 2020, then the calendar
    page (:func:`fomc.fetch`). A release reads its days from FRED (:func:`releases.pull`),
    which skips the pull when FRED_API_KEY isn't set. The store keeps only what is new.

    Args:
        symbol: ``fomc.statement``, ``fomc.minutes``, ``fomc.ahead``, ``release.<id>`` such
            as ``release.50`` or a name (:func:`releases.covers`), an auction's ``auction.<key>`` or
            ``result.<key>``, an EIA report's ``wpsr.<series>`` or ``ngs.<series>``, or a
            central bank's ``<bank>.decision``, ``<bank>.ahead`` or ``<bank>.rate``, or a
            series of NYSE's calendar, ``market.<series>`` (:func:`market_events.pull`), or of
            a family of :data:`READ_ON`, such as ``refunding.sizes`` or ``usda.wasde``.
        horizon: Unused: an event has no horizon.
        last: The newest bar's time. The families of :data:`READ_ON` read on from it.

    Returns:
        The series' events. An auction key that no auction has gives none.

    Raises:
        ValueError: The symbol is none of these, or an EIA report, a bank, the market or the
            refunding has no such series.
    """
    del horizon  # an event has no horizon
    # A symbol with a second dot is refused whichever dot splits it.
    source, _, series = symbol.partition(".")  # pragma: no mutate, equivalent
    if source == market_events.FAMILY:  # NYSE's calendar and its rules' events (#1394)
        return market_events.pull(series)  # with #1685's index reviews, VIX and crypto
    if source in READ_ON:
        return READ_ON[source](series, last)
    if source in central_banks.BANKS:  # the other central banks' decisions (#1399, #1624)
        return bank_rates.series(source, series)
    if source in (auctions.EVENT, auctions.RESULT, eia.WPSR, eia.NGS):  # #1395, EIA's #1397
        pull = auctions.pull if source in (auctions.EVENT, auctions.RESULT) else eia.pull
        return pull(source, series)
    if source == releases.FAMILY and releases.covers(series):  # by FRED's id or a name (#1401)
        return releases.pull(series)
    if source != "fomc" or series not in calendar.SERIES:
        names = ", ".join(f"fomc.{s}" for s in calendar.SERIES)
        raise ValueError(f"{symbol!r} is not one of {names}, or release.<id> of releases.RELEASES")
    return calendar.bars(calendar.fetch(), series)


_sec_paced = spinoffs.paced(_sec)  # shared SEC rate limiter for Form 4 and Form 13F (#566, #909)
Fetcher = Callable[[str, str, str | None], list[Bar]]
# Datasets with files beside their series: the tick passes store.root. _MARKETS keep markets.
_MARKETS = (kalshi, polymarket, polymarket_prices, polymarket_wallets, polymarket_wallet_makers)
ROOTED = frozenset({filings.DATASET, narrative.DATASET, calendars.DATASET, nft.DATASET,
                    "sec-insiders", insider_owners.DATASET,  # these read the closes (#4145)
                    mortgage.DATASET, *(m.DATASET for m in _MARKETS)})  # fmt: skip
FETCHERS: dict[str, Fetcher] = {
    "yahoo-finance": yahoo, "sec-edgar": windowed(sec_edgar),
    "sec-xbrl": windowed(sec_xbrl, since=True),  # with no filing from before its window (#4329)
    "sec-insiders": windowed(functools.partial(insiders.fetch, get=_sec_paced)),  # #2531
    insider_owners.DATASET: windowed(functools.partial(insider_owners.fetch, get=_sec_paced)),
    "sec-13f": functools.partial(sec13f.fetch, get=_sec_paced),
    filer_holdings.DATASET: functools.partial(filer_holdings.fetch, get=_sec_paced),  # #3391
    filer_sizes.DATASET: functools.partial(filer_sizes.fetch, get=_sec_paced),  # #3411
    "macro-calendar": macro_calendar, "index-history": membership.windowed(membership.fetch),
    "alpha-vantage": alpha_vantage, "alpha-vantage-prices": alpha_vantage_prices, "fred": fred,
    wikipedia.DATASET: wikipedia.fetch, "aqr-data-library": aqr.fetch, "french-library": french,
    spincos.DATASET: functools.partial(spincos.fetch, get=_sec_paced, history=yahoo),
    spincos.DELISTED: functools.partial(spincos.fetch, get=_sec_paced,
                                        history=alpha_vantage_prices),  # fmt: skip
    coinbase.DATASET: coinbase.fetch, cot.DATASET: cot.pull, gdelt.DATASET: gdelt.kept,
    alpha_vantage_intraday.DATASET: alpha_vantage_intraday.fetch, cups.DATASET: cups.fetch,
    alpha_vantage_earnings.DATASET: windowed(alpha_vantage_earnings.fetch),  # #3333
    filings.DATASET: windowed(functools.partial(filings.fetch, get=spinoffs.retried(_sec_paced)),
                              since=True),  # fmt: skip
    narrative.DATASET: functools.partial(narrative.fetch, get=spinoffs.retried(_sec_paced)),
    release_forecasts.DATASET: release_forecasts.fetch,  # #1405
    cleveland_nowcast.DATASET: cleveland_nowcast.fetch, **{m.DATASET: m.fetch for m in _MARKETS},
    dukascopy.DATASET: dukascopy.fetch, wallet_positions.DATASET: wallet_positions.fetch,
    alpha_vantage_options.DATASET: alpha_vantage_options.fetch,
    masterworks.DATASET: functools.partial(masterworks.READER.fetch,
                                           get=spinoffs.retried(_sec_paced)),  # fmt: skip
    cboe_indices.DATASET: cboe_indices.fetch, calendars.DATASET: calendars.fetch,
    nft.DATASET: nft.fetch, dtcc.DATASET: dtcc.fetch, mortgage.DATASET: mortgage.fetch,
}  # fmt: skip
