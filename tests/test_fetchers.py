"""The fetchers, with yfinance and FRED's API replaced by fakes: no test uses the network."""

import http.client
import io
import json
import socket
import sys
import time
import tomllib
import types
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pandas as pd
import pytest

from open_familyoffice.data import dukascopy
from open_familyoffice.data.filings import filings, spincos
from open_familyoffice.data.macro import (
    cleveland_nowcast,
    cot,
    gdelt,
    membership,
    release_forecasts,
    wikipedia,
)
from open_familyoffice.data.macro import fred as fredapi
from open_familyoffice.data.markets import (
    alpha_vantage_earnings,
    alpha_vantage_intraday,
    aqr,
    coinbase,
    cups,
    fetchers,
    french_library,
    insider_owners,
    kalshi,
    polymarket,
    polymarket_prices,
    polymarket_wallet_makers,
    polymarket_wallets,
    web,
)
from open_familyoffice.data.markets import alpha_vantage_prices as alpha_vantage_prices_module
from open_familyoffice.data.markets.fetchers import (
    FETCHERS,
    FetchSkipped,
    alpha_vantage,
    dividend_bars,
    edgar_events,
    fred,
    macro_calendar,
    sec_edgar,
    sec_xbrl,
    yahoo,
)
from open_familyoffice.data.markets.french_library import french, french_bars
from open_familyoffice.data.markets.wallets import positions as wallet_positions
from open_familyoffice.store.store import KNOWN, Bar, Store
from open_familyoffice.units import Source


@pytest.fixture
def yf(monkeypatch):
    """A fake yfinance that records each call and returns two hourly bars."""
    calls = []

    class Ticker:
        def __init__(self, symbol):
            self.symbol = symbol

        def history(self, **kwargs):
            calls.append({"symbol": self.symbol, **kwargs})
            index = pd.DatetimeIndex(["2026-01-02 09:30", "2026-01-02 10:30"],
                                     tz="America/New_York")  # fmt: skip
            return pd.DataFrame({"Close": [1.5, float("nan")], "Volume": [10.0, 20.0],
                                 "Dividends": [0.0, 0.2], "Stock Splits": [4.0, 0.0]},
                                index=index)  # fmt: skip

    monkeypatch.setitem(sys.modules, "yfinance", types.SimpleNamespace(Ticker=Ticker))
    return calls


def test_yahoo_gives_bars_in_utc_and_leaves_out_missing_fields(yf):
    bars = yahoo("SPY", "hourly", None)
    assert [b.time for b in bars] == ["2026-01-02T14:30:00+00:00", "2026-01-02T15:30:00+00:00"]
    # An event field of 0 is left out, and so is the NaN close.
    assert bars[0].values == {"Close": 1.5, "Volume": 10.0, "Stock Splits": 4.0}
    assert bars[1].values == {"Volume": 20.0, "Dividends": 0.2}


def test_yahoo_takes_a_time_with_no_zone_as_utc(monkeypatch):
    class Ticker:
        def __init__(self, symbol):
            pass

        def history(self, **kwargs):
            return pd.DataFrame({"Close": [1.0]}, index=pd.DatetimeIndex(["2026-01-02"]))

    monkeypatch.setitem(sys.modules, "yfinance", types.SimpleNamespace(Ticker=Ticker))
    assert yahoo("SPY", "daily", None)[0].time == "2026-01-02T00:00:00+00:00"


@pytest.mark.parametrize(
    ("horizon", "last", "expected"),
    [
        ("hourly", None, {"interval": "1h", "period": "730d"}),
        ("daily", None, {"interval": "1d", "period": "max"}),
        ("daily", "2026-01-10T15:00:00+00:00", {"interval": "1d", "start": "2026-01-03"}),
    ],
)
def test_yahoo_asks_for_all_history_first_then_from_a_week_before_the_last_value(
    yf, horizon, last, expected
):
    yahoo("SPY", horizon, last)
    assert yf == [{"symbol": "SPY", "auto_adjust": False, "actions": True, **expected}]


@pytest.mark.parametrize("horizon", ["weekly", "monthly", "quarterly"])
def test_yahoo_refuses_bars_that_are_not_daily_or_hourly_before_it_calls_yahoo(yf, horizon):
    # Quarterly bars once went into a daily file (#1548). Only daily and hourly have files.
    with pytest.raises(ValueError, match=f"^Yahoo bars are hourly or daily, not '{horizon}'$"):
        yahoo("SPY", horizon, None)
    assert yf == []


def _fake_fred(monkeypatch, vintages, observations):
    """A fake FRED API: its vintage dates, and the observations each window gets.

    ``observations`` maps a window's (start, end) to its rows. Each URL is recorded.
    """
    urls = []

    def urlopen(url, timeout):
        urls.append((url, timeout))
        query = {
            k: v[0] for k, v in urllib.parse.parse_qs(urllib.parse.urlsplit(url).query).items()
        }
        if url.startswith(fredapi.VINTAGES_URL + "?"):
            body = {"vintage_dates": vintages}
        else:
            body = {"observations": observations[query["realtime_start"], query["realtime_end"]]}
        return io.BytesIO(json.dumps(body).encode())

    monkeypatch.setattr(fetchers.urllib.request, "urlopen", urlopen)
    monkeypatch.setenv("FRED_API_KEY", "k")
    return urls


ALL = ("1776-07-04", "9999-12-31")


@pytest.fixture
def api(monkeypatch):
    """A fake FRED API with four vintages, and three observations with a value."""
    rows = [
        {
            "date": "2026-01-01",
            "value": "4.1",
            "realtime_start": "2026-01-01",
            "realtime_end": "2026-02-04",
        },
        {
            "date": "2026-01-01",
            "value": "4.2",
            "realtime_start": "2026-02-05",
            "realtime_end": "9999-12-31",
        },
        {
            "date": "2026-01-02",
            "value": ".",
            "realtime_start": "2026-01-02",
            "realtime_end": "9999-12-31",
        },
        {
            "date": "2026-01-05",
            "value": "4.25",
            "realtime_start": "2026-01-05",
            "realtime_end": "9999-12-31",
        },
    ]
    return _fake_fred(
        monkeypatch, ["2026-01-01", "2026-01-02", "2026-01-05", "2026-02-05"], {ALL: rows}
    )


def test_fred_asks_for_every_vintage_and_says_when_each_became_known(api):
    bars = fred("DGS10", "daily", "2026-01-10T00:00:00+00:00")
    jan2 = datetime(2026, 1, 2, tzinfo=UTC).timestamp()
    assert [(b.time, b.values) for b in bars] == [
        ("2026-01-01T00:00:00+00:00", {"value": 4.1, "known": jan2}),
        (
            "2026-01-01T00:00:00+00:00",
            {"value": 4.2, "known": datetime(2026, 2, 6, tzinfo=UTC).timestamp()},
        ),
        (
            "2026-01-05T00:00:00+00:00",
            {"value": 4.25, "known": datetime(2026, 1, 6, tzinfo=UTC).timestamp()},
        ),
    ]
    (dates_url, t1), (url, t2) = api
    assert dates_url.startswith("https://api.stlouisfed.org/fred/series/vintagedates?")
    assert urllib.parse.parse_qs(urllib.parse.urlsplit(dates_url).query) == {
        "series_id": ["DGS10"],
        "api_key": ["k"],
        "file_type": ["json"],
        "limit": ["10000"],
        "offset": ["0"],
    }
    query = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)
    assert url.startswith("https://api.stlouisfed.org/fred/series/observations?")
    assert query == {
        "series_id": ["DGS10"],
        "api_key": ["k"],
        "file_type": ["json"],
        "realtime_start": ["1776-07-04"],
        "realtime_end": ["9999-12-31"],
        "limit": ["100000"],
        "offset": ["0"],
    }
    assert t1 == t2 == 60 and len(api) == 2


def test_fred_pages_past_its_limit(monkeypatch):
    calls = []

    def urlopen(url, timeout):
        query = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)
        offset = int(query["offset"][0])
        if url.startswith(fredapi.VINTAGES_URL + "?"):
            return io.BytesIO(json.dumps({"vintage_dates": []}).encode())
        calls.append(offset)
        size = 2 if offset == 0 else 1
        rows = [
            {
                "date": f"2026-01-0{offset + i + 1}",
                "value": "1",
                "realtime_start": "2026-02-01",
                "realtime_end": "9999-12-31",
            }
            for i in range(size)
        ]
        return io.BytesIO(json.dumps({"observations": rows}).encode())

    monkeypatch.setattr(fetchers.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(fredapi, "PAGE", 2)
    monkeypatch.setenv("FRED_API_KEY", "k")
    assert [b.time[:10] for b in fred("X", "daily", None)] == [
        "2026-01-01",
        "2026-01-02",
        "2026-01-03",
    ]
    assert calls == [0, 2]


def test_fred_lists_its_vintage_dates_page_by_page(monkeypatch):
    offsets = []

    def urlopen(url, timeout):
        offset = int(urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)["offset"][0])
        offsets.append(offset)
        page = ["2020-01-01", "2020-01-02"] if offset == 0 else ["2020-01-03"]
        return io.BytesIO(json.dumps({"vintage_dates": page}).encode())

    monkeypatch.setattr(fetchers.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(fredapi, "VINTAGE_PAGE", 2)
    assert fredapi.vintages("X", "k") == ["2020-01-01", "2020-01-02", "2020-01-03"]
    assert offsets == [0, 2]


def test_a_long_real_time_window_is_asked_for_in_parts():
    assert fredapi.windows(["2020-01-01"] * fredapi.SPAN) == [ALL]
    dates = [f"2020-01-{d:02d}" for d in range(1, fredapi.SPAN // 400 + 1)]
    assert fredapi.windows(dates) == [ALL]


def test_each_part_spans_at_most_the_limit_of_vintage_dates(monkeypatch):
    monkeypatch.setattr(fredapi, "SPAN", 2)
    dates = ["2020-01-01", "2020-01-05", "2020-02-01", "2020-03-01", "2020-03-02"]
    assert fredapi.windows(dates) == [
        ("1776-07-04", "2020-01-31"),
        ("2020-02-01", "2020-03-01"),
        ("2020-03-02", "9999-12-31"),
    ]
    assert fredapi.windows(dates[:4]) == [
        ("1776-07-04", "2020-01-31"),
        ("2020-02-01", "9999-12-31"),
    ]


def _row(day, value, start, end):
    return {"date": day, "value": value, "realtime_start": start, "realtime_end": end}


def test_a_period_cut_by_a_window_is_joined_again():
    rows = [
        _row("2020-01-01", "5", "2020-02-01", "9999-12-31"),  # the second window's part
        _row("2020-01-01", "5", "2020-01-02", "2020-01-31"),  # the first window's part
        _row("2019-12-31", "4", "2020-01-01", "9999-12-31"),
    ]
    assert fredapi.merge(rows) == [
        _row("2019-12-31", "4", "2020-01-01", "9999-12-31"),
        _row("2020-01-01", "5", "2020-01-02", "9999-12-31"),
    ]


def test_real_vintages_are_never_joined():
    revised = [
        _row("2020-01-01", "5", "2020-01-02", "2020-01-31"),
        _row("2020-01-01", "6", "2020-02-01", "9999-12-31"),
    ]
    assert fredapi.merge(revised) == revised  # a new value is a new vintage
    gap = [
        _row("2020-01-01", "5", "2020-01-02", "2020-01-30"),
        _row("2020-01-01", "5", "2020-02-01", "9999-12-31"),
    ]
    assert fredapi.merge(gap) == gap  # not the day after: not one period
    other = [
        _row("2020-01-01", "5", "2020-01-02", "2020-01-31"),
        _row("2020-01-02", "5", "2020-02-01", "9999-12-31"),
    ]
    assert fredapi.merge(other) == other  # another observation
    still = [
        _row("2020-01-01", "5", "2020-01-02", "9999-12-31"),
        _row("2020-01-01", "5", "2020-02-01", "9999-12-31"),
    ]
    assert fredapi.merge(still) == still  # an open period has no day after


def test_a_daily_series_with_more_vintages_than_a_request_allows_is_pulled_in_parts(monkeypatch):
    monkeypatch.setattr(fredapi, "SPAN", 2)
    first = [
        _row("2020-01-01", "1.5", "2020-01-02", "2020-01-02"),
        _row("2020-01-01", "1.6", "2020-01-03", "2020-01-04"),
    ]
    second = [
        _row("2020-01-01", "1.6", "2020-01-05", "9999-12-31"),
        _row("2020-01-04", "1.7", "2020-01-05", "9999-12-31"),
    ]
    urls = _fake_fred(
        monkeypatch,
        ["2020-01-02", "2020-01-03", "2020-01-05"],
        {("1776-07-04", "2020-01-04"): first, ("2020-01-05", "9999-12-31"): second},
    )
    bars = fred("DGS10", "daily", None)
    assert [(b.time[:10], b.values["value"]) for b in bars] == [
        ("2020-01-01", 1.5),
        ("2020-01-01", 1.6),
        ("2020-01-04", 1.7),
    ]
    assert len(urls) == 3  # the dates, then two windows


def test_fred_known_is_the_start_of_the_next_day_in_utc():
    assert fetchers.fred_known("2026-02-05") == datetime(2026, 2, 6, tzinfo=UTC).timestamp()
    assert (fredapi.PAGE, fredapi.ALL) == (
        100_000, {"realtime_start": "1776-07-04", "realtime_end": "9999-12-31"})  # fmt: skip


@pytest.mark.parametrize("key", [None, ""])
def test_fred_is_skipped_with_no_key(monkeypatch, key):
    if key is None:
        monkeypatch.delenv("FRED_API_KEY", raising=False)
    else:
        monkeypatch.setenv("FRED_API_KEY", key)
    with pytest.raises(FetchSkipped, match="^no key: set FRED_API_KEY$"):
        fred("DGS10", "daily", None)


# Read through windowed (#2531), and index-history through membership.windowed (#2615).
WINDOWED = ("sec-edgar", "sec-xbrl", "sec-insiders", "sec-text", "index-history",
            "alpha-vantage-earnings", "sec-insider-owners")  # fmt: skip


def test_each_dataset_of_the_registry_has_a_fetcher():
    assert {"yahoo-finance": yahoo, "fred": fred, "sec-edgar": sec_edgar, "sec-xbrl": sec_xbrl,
            "sec-insiders": None, "sec-insider-owners": None, "sec-13f": None,
            "sec-13f-filers": None, "sec-13f-filer-sizes": None,
            "macro-calendar": macro_calendar, "french-library": french,
            "alpha-vantage": alpha_vantage,
            "aqr-data-library": aqr.fetch, "index-history": membership.fetch,
            "kalshi": kalshi.fetch, "wikipedia-pageviews": wikipedia.fetch,
            "polymarket": polymarket.fetch, "polymarket-prices": polymarket_prices.fetch,
            "polymarket-wallets": polymarket_wallets.fetch,
            "polymarket-wallet-positions": wallet_positions.fetch,
            "polymarket-wallet-makers": polymarket_wallet_makers.fetch,
            "spinco-prices": None, "sec-text": None, "sec-narrative": None,
            "spinco-prices-av": None, "coinbase-exchange": coinbase.fetch,
            "alpha-vantage-prices": fetchers.alpha_vantage_prices,
            "cftc-cot": cot.pull, "alpha-vantage-intraday": alpha_vantage_intraday.fetch,
            "alpha-vantage-earnings": alpha_vantage_earnings.fetch,
            "alpha-vantage-calendars": fetchers.calendars.fetch,
            "gdelt": gdelt.kept, "international-results": cups.fetch,
            "cleveland-fed-nowcast": cleveland_nowcast.fetch, "dukascopy": dukascopy.fetch,
            "release-forecasts": release_forecasts.fetch,
                "cboe-indices": fetchers.cboe_indices.fetch,
            "alpha-vantage-options": fetchers.alpha_vantage_options.fetch,
            "alpha-vantage-listing-fees": fetchers.listing_fees.fetch,
            "dtcc-swaps": fetchers.dtcc.fetch,  # tests/test_dtcc.py
            "bank-of-england-rates": fetchers.mortgage.fetch,  # tests/test_property_releases.py
            "ethereum-nft-sales": fetchers.nft.fetch,  # tests/test_nft_collections.py
            "masterworks-edgar": FETCHERS["masterworks-edgar"],  # tests/test_masterworks.py
            } == {k: f.__wrapped__ if k in WINDOWED else f for k, f in FETCHERS.items()} | {
                "sec-insiders": None, "sec-insider-owners": None, "sec-13f": None,
                "sec-13f-filers": None, "sec-13f-filer-sizes": None, "spinco-prices": None,
                "sec-text": None, "sec-narrative": None, "spinco-prices-av": None}  # fmt: skip
    assert "sec-insiders" in FETCHERS  # a partial of insiders.fetch (tests/test_insiders.py)
    assert "sec-13f" in FETCHERS  # a partial of holdings.fetch (tests/test_holdings.py)
    spinco = FETCHERS["spinco-prices"]
    assert spinco.func is spincos.fetch
    assert spinco.keywords == {"get": fetchers._sec_paced, "history": yahoo}
    delisted = FETCHERS["spinco-prices-av"]  # the same, from Alpha Vantage (#970)
    assert delisted.func is spincos.fetch
    assert delisted.keywords == {"get": fetchers._sec_paced,
                                 "history": fetchers.alpha_vantage_prices}  # fmt: skip
    text = FETCHERS["sec-text"].__wrapped__  # paced and retried, as sec-text's reader is
    assert text.func is filings.fetch and set(text.keywords) == {"get"}
    owners = FETCHERS["sec-insider-owners"].__wrapped__  # paced and retried (#3385)
    assert owners.func is insider_owners.fetch and owners.keywords == {"get": fetchers._sec_paced}
    narr = FETCHERS["sec-narrative"]
    assert narr.func.__module__ == "open_familyoffice.data.filings.narrative"
    assert set(narr.keywords) == {"get"}


# A French daily file, cut short: notes, the header, three days, then the copyright (#330).
FRENCH_FILE = (
    "This file was created by using the 202609 CRSP database.\r\n"
    "Missing data are indicated by -99.99 or -999.\r\n\r\n"
    ",Mkt-RF,SMB,HML,RF\r\n"
    "19260701,    0.09,   -0.23,   -0.28,    0.01\r\n"
    "19260702,  -99.99,   -0.34,   -0.03,    0.01\r\n"
    "19260706,    0.17, -999,      0.21,    0.01\r\n"
    "\r\nCopyright 2026 Eugene F. Fama and Kenneth R. French\r\n"
)


def test_a_french_column_is_read_as_fractions_without_its_missing_values():
    mkt = french_bars(FRENCH_FILE, "Mkt-RF")
    assert [b.time for b in mkt] == ["1926-07-01T00:00:00+00:00", "1926-07-06T00:00:00+00:00"]
    assert [b.values["value"] for b in mkt] == pytest.approx([0.0009, 0.0017])
    smb = french_bars(FRENCH_FILE, "SMB")
    assert [b.values for b in smb] == [{"value": pytest.approx(-0.0023)},
                                       {"value": pytest.approx(-0.0034)}]  # fmt: skip
    assert len(french_bars(FRENCH_FILE, "RF")) == 3
    cut = french_bars(",Mom\r\n19261103, 0.55", "Mom")  # a file that ends on a row
    assert [(b.time, b.values) for b in cut] == [("1926-11-03T00:00:00+00:00",
                                                 {"value": pytest.approx(0.0055)})]  # fmt: skip


@pytest.mark.parametrize("day", ["19261301", "1926110", "192611031", "00000000"])
def test_a_french_day_that_is_no_date_is_refused(day):
    with pytest.raises(ValueError):
        french_bars(f",Mom\n19261103, 0.55\n{day}, 0.1\n", "Mom")


def test_a_french_industry_is_value_weighted_and_the_second_section_is_not_read(monkeypatch):
    text = (
        "  Average Value Weighted Returns -- Daily\n,Agric,Food \n19260701, 0.56, -0.07\n\n"
        "  Average Equal Weighted Returns -- Daily\n,Agric,Food \n19260701, 9, 9\n"
    )
    urls = []

    def urlopen(url, timeout):
        urls.append((url, timeout))
        return io.BytesIO(_zipped("49_Industry_Portfolios_Daily.csv", text))

    monkeypatch.setattr(fetchers.urllib.request, "urlopen", urlopen)
    assert [(b.time, b.values) for b in french("ind49.Food", "daily", None)] == [
        ("1926-07-01T00:00:00+00:00", {"value": pytest.approx(-0.0007)})
    ]
    assert urls == [(french_library.FRENCH_URL + "49_Industry_Portfolios_daily_CSV.zip", 60)]


def test_a_french_file_needs_its_header_and_the_column():
    with pytest.raises(ValueError, match="^no column 'Mom': the file has Mkt-RF, SMB, HML, RF$"):
        french_bars(FRENCH_FILE, "Mom")
    with pytest.raises(ValueError, match="^no header line: a French file's starts with a comma$"):
        french_bars("Notes only.\r\n19260701, 0.09\r\n", "Mkt-RF")


def test_french_pulls_the_symbols_file_and_reads_its_column(monkeypatch):
    urls = []
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w") as z:
        z.writestr("F-F_Research_Data_5_Factors_2x3_daily.csv", FRENCH_FILE.encode("latin-1"))

    def urlopen(url, timeout):
        urls.append((url, timeout))
        return io.BytesIO(archive.getvalue())

    monkeypatch.setattr(fetchers.urllib.request, "urlopen", urlopen)
    bars = french("ff5.HML", "daily", "2026-01-01T00:00:00+00:00")
    assert [b.values["value"] for b in bars] == pytest.approx([-0.0028, -0.0003, 0.0021])
    assert urls == [
        (french_library.FRENCH_URL + "F-F_Research_Data_5_Factors_2x3_daily_CSV.zip", 60)
    ]
    assert french_library.FRENCH_URL.startswith("https://mba.tuck.dartmouth.edu/")
    with pytest.raises(ValueError, match="^ff4.SMB: the file must be one of ff3, ff5, mom, ind49$"):
        french("ff4.SMB", "daily", None)
    with pytest.raises(ValueError, match="^no column 'Mkt.RF'"):  # the first dot ends the file
        french("ff5.Mkt.RF", "daily", None)
    assert fetchers.BACKFILL["french-library"] == timedelta(days=70)


# An EDGAR submissions document, cut to the fields the fetcher reads.
SUBMISSIONS = {
    "formerNames": [{"name": "OLD CO", "from": "2001-01-02T00:00:00.000Z",
                     "to": "2012-01-27T00:00:00.000Z"}],
    "filings": {"recent": {
        "form": ["8-K", "25-NSE", "10-Q", "8-K", "15-12B", "8-K"],
        "items": ["2.01,3.01,9.01", "", "", "8.01", "", "5.01"],
        "acceptanceDateTime": ["2022-10-28T16:05:12.000Z", "2022-10-28T16:05:12.000Z",
                               "2022-08-01T20:00:00.000Z", "2022-07-01T12:00:00.000Z",
                               "2022-11-07T09:30:00.000Z", "2024-03-01T08:00:00.000Z"],
    }},
}  # fmt: skip


def test_edgar_events_keep_only_the_forms_and_items_that_mark_an_event():
    bars = edgar_events(SUBMISSIONS)
    assert [(b.time, b.values) for b in bars] == [
        ("2012-01-27T00:00:00+00:00", {"name change": 1.0}),
        ("2022-10-28T16:05:12+00:00", {"8-K 2.01": 1.0, "8-K 3.01": 1.0, "25-NSE": 1.0}),
        ("2022-11-07T09:30:00+00:00", {"15-12B": 1.0}),
        ("2024-03-01T08:00:00+00:00", {"8-K 5.01": 1.0}),
    ]  # the 10-Q and the 8-K with only Item 8.01 mark no event


def test_edgar_events_with_no_former_names():
    bars = edgar_events({"filings": SUBMISSIONS["filings"]})
    assert [b.time[:10] for b in bars] == ["2022-10-28", "2022-11-07", "2024-03-01"]


@pytest.fixture
def edgar(monkeypatch):
    """A fake EDGAR that records each request and returns :data:`SUBMISSIONS`."""
    requests = []

    def urlopen(request, timeout):
        requests.append((request, timeout))
        return io.BytesIO(json.dumps(SUBMISSIONS).encode())

    monkeypatch.setattr(fetchers.urllib.request, "urlopen", urlopen)
    monkeypatch.setenv("SEC_USER_AGENT", "A client contact@example.org")
    return requests


def test_sec_edgar_asks_for_the_padded_cik_with_the_contact(edgar):
    bars = sec_edgar("320193", "daily", "2022-11-10T00:00:00+00:00")
    request, timeout = edgar[0]
    assert request.full_url == "https://data.sec.gov/submissions/CIK0000320193.json"
    assert request.get_header("User-agent") == "A client contact@example.org"
    assert timeout == 60
    assert [b.time[:10] for b in bars] == ["2012-01-27", "2022-10-28", "2022-11-07", "2024-03-01"]


def test_sec_edgar_returns_the_events_before_the_last_value_so_the_store_adds_missed_ones(
    edgar, tmp_path
):
    store = Store(tmp_path)
    source = Source("sec-edgar", "320193")
    now = datetime(2024, 3, 2, tzinfo=UTC)
    store.record(source, [Bar("2024-03-01T08:00:00+00:00", {"8-K 5.01": 1.0})], now)
    bars = sec_edgar("320193", "daily", "2024-03-01T08:00:00+00:00")  # an older event was missed
    assert store.record(source, bars, now) == (3, 0)
    assert [b.time[:10] for b in store.bars(source)] == [
        "2012-01-27", "2022-10-28", "2022-11-07", "2024-03-01",
    ]  # fmt: skip


def test_sec_edgar_keeps_the_filings_in_a_cik_s_window(edgar):
    early = FETCHERS["sec-edgar"]("320193@..2022-11-06", "daily", None)
    assert edgar[0][0].full_url == "https://data.sec.gov/submissions/CIK0000320193.json"
    assert [b.time[:10] for b in early] == ["2012-01-27", "2022-10-28"]
    late = FETCHERS["sec-edgar"]("320193@2022-11-07..", "daily", None)
    assert [b.time[:10] for b in late] == ["2022-11-07", "2024-03-01"]


@pytest.mark.parametrize("agent", [None, ""])
def test_sec_edgar_is_skipped_with_no_contact(monkeypatch, agent):
    def no_request(request, timeout):
        raise AssertionError("a pull with no contact made a request")

    monkeypatch.setattr(fetchers.urllib.request, "urlopen", no_request)
    if agent is None:
        monkeypatch.delenv("SEC_USER_AGENT", raising=False)
    else:
        monkeypatch.setenv("SEC_USER_AGENT", agent)
    with pytest.raises(FetchSkipped, match="^no contact: set SEC_USER_AGENT$"):
        sec_edgar("320193", "daily", None)


@pytest.mark.parametrize("agent", ["A client contact@@example.org", "A client contact",
                                   "A client @example.org", "A client contact@example",
                                   "A client contact@.org"])  # fmt: skip
def test_sec_refuses_an_agent_with_no_well_formed_address(monkeypatch, agent):
    def no_request(request, timeout):
        raise AssertionError("a pull with a malformed contact made a request")

    monkeypatch.setattr(fetchers.urllib.request, "urlopen", no_request)
    monkeypatch.setenv("SEC_USER_AGENT", agent)
    with pytest.raises(
        ValueError,
        match=r"^SEC_USER_AGENT has no well-formed e-mail address, "
        r"so www\.sec\.gov answers 403: set it to '<name> <address>' \(#2603\)$",
    ):
        fetchers._sec("https://www.sec.gov/x.zip")


@pytest.mark.parametrize("agent", ["contact@example.org", "A client contact@example.org",
                                   "contact@sub.example.org A client"])  # fmt: skip
def test_sec_takes_an_agent_with_one_well_formed_address(monkeypatch, agent):
    monkeypatch.setattr(fetchers.urllib.request, "urlopen", lambda request, timeout: _Reply(b"x"))
    monkeypatch.setenv("SEC_USER_AGENT", agent)
    assert fetchers._sec("https://www.sec.gov/x.zip") == b"x"


def test_fred_pulls_every_series_without_reading_its_notes(monkeypatch):
    urls = _fake_fred(monkeypatch, [], {ALL: []})
    assert fred("VIXCLS", "daily", None) == []
    assert not any(u.startswith("https://api.stlouisfed.org/fred/series?") for u, _ in urls)


# Alpha Vantage's documented IBM reply, cut short: one row with every date, one with none (#274).
DIVIDENDS = {"symbol": "IBM", "data": [
    {"ex_dividend_date": "2026-11-10", "declaration_date": "2026-10-21",
     "record_date": "2026-11-10", "payment_date": "2026-12-10", "amount": "1.69"},
    {"ex_dividend_date": "1999-02-08", "declaration_date": "None", "record_date": "None",
     "payment_date": "None", "amount": "0.22"},
]}  # fmt: skip


def test_dividend_bars_put_each_dividend_on_its_ex_date_with_its_pay_lag():
    bars = dividend_bars(DIVIDENDS["data"], None)
    assert [(b.time, b.values) for b in bars] == [
        ("1999-02-08T00:00:00+00:00", {"Dividend": 0.22}),
        ("2026-11-10T00:00:00+00:00",
         {"Dividend": 1.69, "Pay lag": 30.0, KNOWN: fetchers.fred_known("2026-10-21")}),
    ]  # fmt: skip


def test_dividend_bars_from_a_start_date():
    assert [b.time[:10] for b in dividend_bars(DIVIDENDS["data"], "2026-11-10")] == ["2026-11-10"]


@pytest.fixture
def av(monkeypatch):
    """A fake Alpha Vantage that records each URL and returns the reply the test sets."""
    state = {"reply": DIVIDENDS, "urls": [], "timeouts": []}

    def urlopen(url, timeout):
        state["urls"].append(url)
        state["timeouts"].append(timeout)
        return io.BytesIO(json.dumps(state["reply"]).encode())

    monkeypatch.setattr(fetchers.urllib.request, "urlopen", urlopen)
    monkeypatch.setenv("ALPHA_VANTAGE_API_KEY", "k")
    state["sleeps"] = []
    monkeypatch.setattr(alpha_vantage_prices_module.time, "sleep", state["sleeps"].append)
    return state


def test_alpha_vantage_asks_for_the_symbols_dividends_with_the_key(av):
    bars = alpha_vantage("IBM", "daily", "2026-11-12T00:00:00+00:00")
    url = urllib.parse.urlparse(av["urls"][0])
    assert f"{url.scheme}://{url.netloc}{url.path}" == "https://www.alphavantage.co/query"
    assert urllib.parse.parse_qs(url.query) == {
        "function": ["DIVIDENDS"], "symbol": ["IBM"], "apikey": ["k"]}  # fmt: skip
    assert av["timeouts"] == [60]
    assert [b.time[:10] for b in bars] == ["2026-11-10"]  # from a week before the last


def test_alpha_vantage_is_skipped_when_the_reply_has_no_data(av):
    av["reply"] = {"Information": "We have detected your API key as " + "x" * 300}
    with pytest.raises(FetchSkipped, match="^no data: We have detected") as caught:
        alpha_vantage("IBM", "daily", None)
    assert len(str(caught.value)) == len("no data: ") + 200
    av["reply"] = {"Note": "slow down", "Information": "try later"}
    with pytest.raises(FetchSkipped, match="^no data: slow down try later$"):
        alpha_vantage("IBM", "daily", None)


@pytest.mark.parametrize("key", [None, ""])
def test_alpha_vantage_is_skipped_with_no_key(monkeypatch, key):
    if key is None:
        monkeypatch.delenv("ALPHA_VANTAGE_API_KEY", raising=False)
    else:
        monkeypatch.setenv("ALPHA_VANTAGE_API_KEY", key)
    with pytest.raises(FetchSkipped, match="^no key: set ALPHA_VANTAGE_API_KEY$"):
        alpha_vantage("IBM", "daily", None)


def test_dividend_bars_take_a_missing_date_as_unknown():
    bars = dividend_bars([{"ex_dividend_date": "2026-01-05", "amount": "1.0"}], None)
    assert [b.values for b in bars] == [{"Dividend": 1.0}]


def _zipped(name, text):
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(name, text)
    return archive.getvalue()


def test_french_refuses_a_download_or_a_file_over_its_cap(monkeypatch):
    data = _zipped("f.csv", "x" * 5000)
    monkeypatch.setattr(fetchers.urllib.request, "urlopen", lambda url, timeout: io.BytesIO(data))
    monkeypatch.setattr(french_library, "FRENCH_MAX", len(data) - 1)
    with pytest.raises(ValueError, match=r"^ff3.SMB: the download is over \d+ bytes$"):
        french("ff3.SMB", "daily", None)
    monkeypatch.setattr(
        french_library, "FRENCH_MAX", len(data)
    )  # the download fits, its file doesn't
    with pytest.raises(ValueError, match=r"^ff3.SMB: the file in the download is over \d+ bytes$"):
        french("ff3.SMB", "daily", None)
    assert french_library.FRENCH_MAX < 5000


def test_french_reads_a_file_exactly_at_its_cap(monkeypatch):
    text = FRENCH_FILE
    data = _zipped("f.csv", text)
    monkeypatch.setattr(fetchers.urllib.request, "urlopen", lambda url, timeout: io.BytesIO(data))
    monkeypatch.setattr(french_library, "FRENCH_MAX", max(len(data), len(text.encode("latin-1"))))
    assert len(french("ff5.HML", "daily", None)) == 3


def test_the_cap_is_forty_megabytes():  # the industries' file has 21 MB
    assert french_library.FRENCH_MAX == 40 * 1024 * 1024


@pytest.mark.parametrize("newurl", ["http://api.example.org/b", "https://evil.example.com/b?x=1"])
def test_a_redirect_off_https_or_the_host_is_refused_without_the_key(newurl):
    request = urllib.request.Request("https://api.example.org/a?api_key=SECRET")
    handler = web.SameHostRedirects()
    body, headers = io.BytesIO(b"moved"), {"Location": newurl}
    with pytest.raises(urllib.error.HTTPError) as error:
        handler.redirect_request(request, body, 302, "Found", headers, newurl)
    assert error.value.hdrs is headers and error.value.fp is body
    where = "://".join(urllib.parse.urlsplit(newurl)[:2]).split("/b")[0]
    assert str(error.value) == f"HTTP Error 302: refused a redirect to {where}"
    assert "SECRET" not in str(error.value) and error.value.url == where


def test_a_redirect_on_the_same_https_host_is_followed():
    request = urllib.request.Request("https://api.example.org/a?api_key=SECRET")
    follow = web.SameHostRedirects().redirect_request(
        request, io.BytesIO(), 302, "Found", {}, "https://api.example.org/b"
    )
    assert follow.full_url == "https://api.example.org/b"


def test_every_pull_s_urlopen_uses_the_redirect_rules():
    import ssl

    handlers = urllib.request._opener.handlers  # noqa: SLF001 (the opener that urlopen uses)
    assert any(isinstance(h, web.SameHostRedirects) for h in handlers)
    https = [h for h in handlers if isinstance(h, urllib.request.HTTPSHandler)]
    assert len(https) == 1
    ctx = https[0]._context  # noqa: SLF001 (HTTPSHandler stores its SSLContext on _context)
    assert ctx is not None
    assert ctx.verify_mode is ssl.CERT_REQUIRED and ctx.check_hostname is True


def test_tls_context_keeps_verification_on_and_loads_certifi(monkeypatch):
    import ssl

    import certifi

    loaded = []
    real_create = ssl.create_default_context

    def spy_create(*args, **kwargs):
        ctx = real_create(*args, **kwargs)
        orig = ctx.load_verify_locations

        def spy_load(*a, **kw):
            loaded.append((a, kw))
            return orig(*a, **kw)

        monkeypatch.setattr(ctx, "load_verify_locations", spy_load)
        return ctx

    monkeypatch.setattr(web.ssl, "create_default_context", spy_create)
    ctx = web.tls_context()
    assert ctx.verify_mode is ssl.CERT_REQUIRED and ctx.check_hostname is True
    assert loaded == [((), {"cafile": certifi.where()})]


def test_redact_hides_a_key_that_was_set_with_a_newline(monkeypatch):
    monkeypatch.setenv("DEEPSEEK_API_KEY", " ab/1\n")
    shown = f"error: Invalid header value {b'Bearer ab/1' + bytes([10])!r}"
    assert web.redact(shown) == shown.replace("ab/1", "***")
    assert web.redact("GET https://x/?key=ab%2F1") == "GET https://x/?key=***"
    monkeypatch.setenv("DEEPSEEK_API_KEY", " \n")
    assert web.redact("two \n words") == "two \n words"
    for name in web.KEYS:
        monkeypatch.delenv(name, raising=False)
    assert web.redact("XXXX and None") == "XXXX and None"


def test_redact_hides_each_set_key(monkeypatch):
    monkeypatch.setenv("FRED_API_KEY", "abc123")
    monkeypatch.setenv("ALPHA_VANTAGE_API_KEY", "")
    text = "GET https://x/?api_key=abc123 and abc123 again"
    assert web.redact(text) == "GET https://x/?api_key=*** and *** again"
    monkeypatch.delenv("FRED_API_KEY")
    monkeypatch.setenv("ALPHA_VANTAGE_API_KEY", "zz9")
    assert web.redact("apikey=zz9") == "apikey=***"
    monkeypatch.setenv("DEEPSEEK_API_KEY", "mm7")
    assert web.redact("Authorization: Bearer mm7") == "Authorization: Bearer ***"
    assert web.KEYS == (
        "FRED_API_KEY",
        "ALPHA_VANTAGE_API_KEY",
        "DEEPSEEK_API_KEY",
        "ODDS_API_KEY",
    )


def test_a_code_that_isn_t_a_redirect_keeps_its_response_in_the_error():
    request = urllib.request.Request("https://api.example.org/a")
    body, headers = io.BytesIO(b"choices"), {"Link": "b"}
    with pytest.raises(urllib.error.HTTPError) as error:
        web.SameHostRedirects().redirect_request(
            request, body, 300, "Multiple Choices", headers, "https://api.example.org/b"
        )
    assert error.value.fp is body and error.value.hdrs is headers


class _Reply(io.BytesIO):
    """A reply that ``urlopen`` returns, as a context manager."""

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def test_read_keeps_a_reply_at_the_cap_and_refuses_one_over_it():
    asked = []

    class Counted(_Reply):
        def read(self, size=-1):
            asked.append(size)
            return super().read(size)

    assert web.read(Counted(b"abcd"), "x", cap=4) == b"abcd"
    assert asked == [5]  # it never reads more than the cap and one byte
    with pytest.raises(ValueError, match="^page: the reply is over 4 bytes$"):
        web.read(_Reply(b"abcde"), "page", cap=4)
    assert web.MAX_BYTES == 128 * 1024 * 1024
    assert web.MAX_PAGES == 1_000


@pytest.mark.parametrize("stated", [5, 100])
def test_read_refuses_a_reply_that_ends_before_its_stated_length(stated):
    ours, theirs = socket.socketpair()
    with ours, theirs:
        theirs.sendall(b"HTTP/1.1 200 OK\r\nContent-Length: %d\r\n\r\n1,234" % stated)
        theirs.shutdown(socket.SHUT_WR)
        with http.client.HTTPResponse(ours) as reply:
            reply.begin()
            if stated == 5:
                assert web.read(reply, "page") == b"1,234"
            else:
                with pytest.raises(ValueError, match=(
                        "^page: the reply was cut short, 95 bytes are missing$")):  # fmt: skip
                    web.read(reply, "page")


def test_each_fetcher_refuses_a_reply_over_its_cap(monkeypatch):
    monkeypatch.setattr(web, "MAX_BYTES", 4)
    monkeypatch.setenv("SEC_USER_AGENT", "test contact@example.org")

    def big(request, timeout):
        return _Reply(b'{"a": 12345}')

    monkeypatch.setattr(urllib.request, "urlopen", big)
    with pytest.raises(ValueError, match="^https://api.stlouisfed.org/x: the reply is over 4"):
        fredapi._get("https://api.stlouisfed.org/x", {"k": "v"})
    with pytest.raises(ValueError, match="^https://data.sec.gov/x.json: the reply is over 4"):
        fetchers._sec("https://data.sec.gov/x.json")


def test_the_fomc_pages_have_their_own_smaller_cap(monkeypatch):
    monkeypatch.setattr(fetchers.calendar, "PAGE_MAX", 4)
    monkeypatch.setattr(urllib.request, "urlopen", lambda request, timeout: _Reply(b"<html>"))
    url = "https://www.federalreserve.gov/x.htm"
    with pytest.raises(ValueError, match=f"^{url}: the reply is over 4 bytes$"):
        fetchers.calendar._read(url)
    monkeypatch.setattr(urllib.request, "urlopen", lambda request, timeout: _Reply(b"<ok>"))
    assert fetchers.calendar._read(url) == "<ok>"


def test_a_paged_pull_with_no_short_page_stops_at_the_limit(monkeypatch):
    monkeypatch.setattr(web, "MAX_PAGES", 3)
    calls = []

    def full(url, query):
        calls.append(query["offset"])
        size = int(query["limit"])
        return {"vintage_dates": ["2020-01-01"] * size, "observations": [{}] * size,
                "release_dates": [{"date": "2020-01-01"}] * size}  # fmt: skip

    monkeypatch.setattr(fredapi, "_get", full)
    monkeypatch.setattr(fredapi, "VINTAGE_PAGE", 2)
    monkeypatch.setattr(fredapi, "PAGE", 2)
    monkeypatch.setattr(fetchers.releases, "PAGE", 2)
    with pytest.raises(ValueError, match="^S vintages: no short page in 3 pages$"):
        fredapi.vintages("S", "k")
    assert calls == ["0", "2", "4"]
    with pytest.raises(ValueError, match="^S observations: no short page in 3 pages$"):
        fredapi.pages("S", "k", "a", "b")
    with pytest.raises(ValueError, match="^release 7 dates: no short page in 3 pages$"):
        fetchers.releases.dates(7, "k")


# Alpha Vantage's daily prices (#970)


def _day(o, c, adj, vol, div="0.0000", split="1.0"):
    return {"1. open": o, "2. high": o, "3. low": c, "4. close": c, "5. adjusted close": adj,
            "6. volume": vol, "7. dividend amount": div, "8. split coefficient": split}  # fmt: skip


DAILY_REPLY = {"Meta Data": {}, "Time Series (Daily)": {
    "2020-01-03": _day("50", "51", "51", "200", split="2.0"),  # a 2-for-1 split on its ex-date
    "2020-01-02": _day("100", "102", "101", "100", div="0.5000"),
    "2020-01-06": _day("52", "nan", "52", "300"),  # not finite: left out
}}  # fmt: skip


def test_alpha_vantage_prices_ask_for_the_whole_daily_history_with_the_key(av):
    av["reply"] = DAILY_REPLY
    bars = fetchers.alpha_vantage_prices("BXLT", "daily", "2020-01-02T05:00:00+00:00")
    url = urllib.parse.urlparse(av["urls"][0])
    assert f"{url.scheme}://{url.netloc}{url.path}" == "https://www.alphavantage.co/query"
    assert urllib.parse.parse_qs(url.query) == {
        "function": ["TIME_SERIES_DAILY_ADJUSTED"], "symbol": ["BXLT"], "outputsize": ["full"],
        "apikey": ["k"]}  # fmt: skip
    assert av["timeouts"] == [60]
    assert av["sleeps"] == [1.0]  # under the smallest premium plan's 75 a minute (#1352)
    assert [(b.time, b.values) for b in bars] == [
        ("2020-01-02T05:00:00+00:00",  # midnight in New York, as Yahoo's daily bars
         {"Open": 50.0, "High": 50.0, "Low": 51.0, "Close": 51.0, "Adj Close": 101.0,
          "Volume": 200.0, "Dividends": 0.25}),
        ("2020-01-03T05:00:00+00:00",
         {"Open": 50.0, "High": 50.0, "Low": 51.0, "Close": 51.0, "Adj Close": 51.0,
          "Volume": 200.0, "Stock Splits": 2.0}),
    ]  # fmt: skip


def test_alpha_vantage_prices_are_skipped_with_no_series_or_no_key(av, monkeypatch):
    av["reply"] = {"Error Message": "Invalid API call. " + "x" * 300}
    with pytest.raises(FetchSkipped, match="^no series: Invalid API call") as caught:
        fetchers.alpha_vantage_prices("GONE", "daily", None)
    assert len(str(caught.value)) == len("no series: ") + 200
    av["reply"] = {"Time Series (Daily)": {}}
    with pytest.raises(FetchSkipped, match="^no series: "):
        fetchers.alpha_vantage_prices("GONE", "daily", None)
    av["reply"] = {"Note": "slow down", "Information": "premium"}  # each note, with a space
    with pytest.raises(FetchSkipped, match="^no series: slow down premium$"):
        fetchers.alpha_vantage_prices("GONE", "daily", None)
    monkeypatch.setenv("ALPHA_VANTAGE_API_KEY", "")
    with pytest.raises(FetchSkipped, match="^no key: set ALPHA_VANTAGE_API_KEY$"):
        fetchers.alpha_vantage_prices("GONE", "daily", None)


def test_alpha_vantage_prices_keep_only_the_bars_in_the_symbols_window(av):
    av["reply"] = DAILY_REPLY
    late = fetchers.alpha_vantage_prices("DD@2020-01-03..", "daily", None)
    assert [b.time[:10] for b in late] == ["2020-01-03"]
    assert urllib.parse.parse_qs(urllib.parse.urlparse(av["urls"][0]).query)["symbol"] == ["DD"]
    early = fetchers.alpha_vantage_prices("DD@..2020-01-02", "daily", None)
    assert [b.time[:10] for b in early] == ["2020-01-02"]
    # The split of 2020-01-03 is after the window, so it doesn't scale the bar (#1352).
    assert early[0].values["Close"] == 102.0
    both = fetchers.alpha_vantage_prices("DD@2020-01-02..2020-01-03", "daily", None)
    assert [b.time[:10] for b in both] == ["2020-01-02", "2020-01-03"]


def test_alpha_vantage_prices_read_a_failed_companys_otc_symbol(av):
    av["reply"] = DAILY_REPLY
    fetchers.alpha_vantage_prices("BBBY", "daily", None)
    fetchers.alpha_vantage_prices("FRC@..2020-01-02", "daily", None)
    fetchers.alpha_vantage_prices("SIVB", "daily", None)
    symbols = [urllib.parse.parse_qs(urllib.parse.urlparse(u).query)["symbol"] for u in av["urls"]]
    assert symbols == [["BBBYQ"], ["FRCB"], ["SIVB"]]


def test_an_alpha_vantage_reply_over_the_cap_names_alpha_vantage(av, monkeypatch):
    monkeypatch.setattr(web, "MAX_BYTES", 10)
    av["reply"] = DAILY_REPLY
    with pytest.raises(ValueError, match="^alpha-vantage: the reply is over 10 bytes$"):
        fetchers.alpha_vantage_prices("BXLT", "daily", None)


def test_two_splits_after_a_bar_both_adjust_it_and_each_bar_is_new_york_s_midnight(monkeypatch):
    monkeypatch.setenv("TZ", "UTC")  # the machine's time zone mustn't stand in for New York's
    time.tzset()
    try:
        bars = alpha_vantage_prices_module.price_bars({
            "2020-01-02": _day("120", "120", "120", "100"),
            "2020-01-03": _day("40", "40", "40", "300", split="3.0"),
            "2020-01-06": _day("20", "20", "20", "600", split="2.0")})  # fmt: skip
    finally:
        monkeypatch.delenv("TZ")
        time.tzset()
    assert [b.values["Close"] for b in bars] == [20.0, 20.0, 20.0]  # over 3 x 2, then over 2
    assert [b.time for b in bars][0] == "2020-01-02T05:00:00+00:00"


def test_certifi_is_a_direct_dependency():
    from packaging.requirements import Requirement

    project = tomllib.loads((Path(__file__).parents[1] / "pyproject.toml").read_text())
    assert "certifi" in {Requirement(dep).name for dep in project["project"]["dependencies"]}
