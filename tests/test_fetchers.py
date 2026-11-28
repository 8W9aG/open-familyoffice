"""The fetchers, with yfinance and FRED's API replaced by fakes: no test uses the network."""

import io
import json
import sys
import types
import urllib.parse

import pandas as pd
import pytest

from open_familyoffice import fetchers
from open_familyoffice.fetchers import FETCHERS, FetchSkipped, fred, yahoo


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
    assert {"yahoo-finance": yahoo, "fred": fred} == FETCHERS
