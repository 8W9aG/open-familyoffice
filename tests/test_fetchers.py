"""The fetchers, with yfinance and FRED's API replaced by fakes: no test uses the network."""

import io
import json
import sys
import types
import urllib.parse

import pandas as pd
import pytest

from open_familyoffice import fetchers
from open_familyoffice.fetchers import (
    FETCHERS,
    FetchSkipped,
    edgar_events,
    fred,
    sec_edgar,
    yahoo,
)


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
        ("weekly", None, {"interval": "1wk", "period": "max"}),
        ("monthly", "2026-01-10T00:00:00+00:00", {"interval": "1mo", "start": "2026-01-03"}),
        ("quarterly", "2026-01-10T15:00:00+00:00", {"interval": "3mo", "start": "2026-01-03"}),
    ],
)
def test_yahoo_asks_for_all_history_first_then_from_a_week_before_the_last_value(
    yf, horizon, last, expected
):
    yahoo("SPY", horizon, last)
    assert yf == [{"symbol": "SPY", "auto_adjust": False, "actions": True, **expected}]


@pytest.fixture
def api(monkeypatch):
    """A fake FRED API that records each URL and returns three observations."""
    urls = []

    def urlopen(url, timeout):
        urls.append((url, timeout))
        body = {"observations": [{"date": "2026-01-01", "value": "4.1"},
                                 {"date": "2026-01-02", "value": "."},
                                 {"date": "2026-01-05", "value": "4.25"}]}  # fmt: skip
        return io.BytesIO(json.dumps(body).encode())

    monkeypatch.setattr(fetchers.urllib.request, "urlopen", urlopen)
    monkeypatch.setenv("FRED_API_KEY", "k")
    return urls


def test_fred_gives_each_observation_and_leaves_out_missing_ones(api):
    bars = fred("DGS10", "daily", None)
    assert [(b.time, b.values) for b in bars] == [
        ("2026-01-01T00:00:00+00:00", {"value": 4.1}),
        ("2026-01-05T00:00:00+00:00", {"value": 4.25}),
    ]
    url, timeout = api[0]
    query = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)
    assert url.startswith("https://api.stlouisfed.org/fred/series/observations?")
    assert query == {"series_id": ["DGS10"], "api_key": ["k"], "file_type": ["json"]}
    assert timeout == 60


def test_fred_starts_a_week_before_the_last_value(api):
    fred("DGS10", "monthly", "2026-01-10T00:00:00+00:00")
    query = urllib.parse.parse_qs(urllib.parse.urlsplit(api[0][0]).query)
    assert query["observation_start"] == ["2026-01-03"]


@pytest.mark.parametrize("key", [None, ""])
def test_fred_is_skipped_with_no_key(monkeypatch, key):
    if key is None:
        monkeypatch.delenv("FRED_API_KEY", raising=False)
    else:
        monkeypatch.setenv("FRED_API_KEY", key)
    with pytest.raises(FetchSkipped, match="no key: set FRED_API_KEY"):
        fred("DGS10", "daily", None)


def test_each_dataset_of_the_registry_has_a_fetcher():
    assert {"yahoo-finance": yahoo, "fred": fred, "sec-edgar": sec_edgar} == FETCHERS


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
    bars = edgar_events(SUBMISSIONS, None)
    assert [(b.time, b.values) for b in bars] == [
        ("2012-01-27T00:00:00+00:00", {"name change": 1.0}),
        ("2022-10-28T16:05:12+00:00", {"8-K 2.01": 1.0, "8-K 3.01": 1.0, "25-NSE": 1.0}),
        ("2022-11-07T09:30:00+00:00", {"15-12B": 1.0}),
        ("2024-03-01T08:00:00+00:00", {"8-K 5.01": 1.0}),
    ]  # the 10-Q and the 8-K with only Item 8.01 mark no event


def test_edgar_events_from_a_start_date_and_with_no_former_names():
    bars = edgar_events({"filings": SUBMISSIONS["filings"]}, "2022-11-07")
    assert [b.time[:10] for b in bars] == ["2022-11-07", "2024-03-01"]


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
    assert [b.time[:10] for b in bars] == ["2022-11-07", "2024-03-01"]  # from a week before


@pytest.mark.parametrize("agent", [None, ""])
def test_sec_edgar_is_skipped_with_no_contact(monkeypatch, agent):
    if agent is None:
        monkeypatch.delenv("SEC_USER_AGENT", raising=False)
    else:
        monkeypatch.setenv("SEC_USER_AGENT", agent)
    with pytest.raises(FetchSkipped, match="^no contact: set SEC_USER_AGENT$"):
        sec_edgar("320193", "daily", None)
